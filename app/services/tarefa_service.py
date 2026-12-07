from app.core.exceptions import NaoEncontradoError, RegraDeNegocioError
from app.models import StatusTarefa, Tarefa, Usuario
from app.repositories.sprint_repository import SprintRepository
from app.repositories.tarefa_repository import TarefaRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.schemas.tarefa import TarefaIn, TarefaUpdate
from app.services.permissoes import exigir_pode_editar_tarefa, exigir_pode_excluir_tarefa
from app.services.projeto_service import ProjetoService
from app.services.regras import validar_sprint_aceita_tarefas, validar_transicao_status


class TarefaService:
    def __init__(
        self,
        tarefas: TarefaRepository,
        sprints: SprintRepository,
        usuarios: UsuarioRepository,
        projetos: ProjetoService,
    ):
        self.tarefas = tarefas
        self.sprints = sprints
        self.usuarios = usuarios
        self.projetos = projetos

    # ---------- consultas ----------
    def listar_do_projeto(
        self,
        projeto_id: int,
        status: StatusTarefa | None = None,
        sprint_id: int | None = None,
        responsavel_id: int | None = None,
    ) -> list[Tarefa]:
        self.projetos.obter(projeto_id)
        return self.tarefas.listar_por_projeto(projeto_id, status, sprint_id, responsavel_id)

    def obter(self, tarefa_id: int) -> Tarefa:
        tarefa = self.tarefas.buscar_por_id(tarefa_id)
        if tarefa is None:
            raise NaoEncontradoError(f"Tarefa {tarefa_id} não encontrada")
        return tarefa

    # ---------- comandos ----------
    def criar(self, projeto_id: int, dados: TarefaIn, usuario: Usuario) -> Tarefa:
        self.projetos.obter(projeto_id)
        self._validar_vinculos(projeto_id, dados.sprint_id, dados.responsavel_id)
        tarefa = Tarefa(**dados.model_dump(), projeto_id=projeto_id, criado_por_id=usuario.id)
        return self.tarefas.salvar(tarefa)

    def atualizar(self, tarefa_id: int, dados: TarefaUpdate, usuario: Usuario) -> Tarefa:
        tarefa = self.obter(tarefa_id)
        exigir_pode_editar_tarefa(usuario, tarefa, tarefa.projeto)
        alteracoes = dados.model_dump(exclude_unset=True)
        self._validar_vinculos(
            tarefa.projeto_id, alteracoes.get("sprint_id"), alteracoes.get("responsavel_id")
        )
        for campo, valor in alteracoes.items():
            setattr(tarefa, campo, valor)
        return self.tarefas.salvar(tarefa)

    def alterar_status(self, tarefa_id: int, novo_status: StatusTarefa, usuario: Usuario) -> Tarefa:
        tarefa = self.obter(tarefa_id)
        exigir_pode_editar_tarefa(usuario, tarefa, tarefa.projeto)
        validar_transicao_status(tarefa.status, novo_status)
        tarefa.status = novo_status
        return self.tarefas.salvar(tarefa)

    def remover(self, tarefa_id: int, usuario: Usuario) -> None:
        tarefa = self.obter(tarefa_id)
        exigir_pode_excluir_tarefa(usuario, tarefa, tarefa.projeto)
        self.tarefas.remover(tarefa)

    # ---------- validações internas ----------
    def _validar_vinculos(
        self, projeto_id: int, sprint_id: int | None, responsavel_id: int | None
    ) -> None:
        if sprint_id is not None:
            sprint = self.sprints.buscar_por_id(sprint_id)
            if sprint is None:
                raise NaoEncontradoError(f"Sprint {sprint_id} não encontrada")
            if sprint.projeto_id != projeto_id:
                raise RegraDeNegocioError("A sprint informada pertence a outro projeto")
            validar_sprint_aceita_tarefas(sprint.status)
        if responsavel_id is not None and self.usuarios.buscar_por_id(responsavel_id) is None:
            raise NaoEncontradoError(f"Usuário responsável {responsavel_id} não encontrado")
