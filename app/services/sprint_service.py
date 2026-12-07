from app.core.exceptions import ConflitoError, NaoEncontradoError, RegraDeNegocioError
from app.models import Sprint, StatusSprint, StatusTarefa, Usuario
from app.repositories.sprint_repository import SprintRepository
from app.repositories.tarefa_repository import TarefaRepository
from app.schemas.sprint import SprintIn, SprintResumoOut, SprintUpdate
from app.services.permissoes import exigir_dono_do_projeto
from app.services.projeto_service import ProjetoService
from app.services.regras import calcular_percentual, validar_periodo_sprint


class SprintService:
    def __init__(self, sprints: SprintRepository, tarefas: TarefaRepository, projetos: ProjetoService):
        self.sprints = sprints
        self.tarefas = tarefas
        self.projetos = projetos

    def listar_do_projeto(self, projeto_id: int) -> list[Sprint]:
        self.projetos.obter(projeto_id)
        return self.sprints.listar_por_projeto(projeto_id)

    def obter(self, sprint_id: int) -> Sprint:
        sprint = self.sprints.buscar_por_id(sprint_id)
        if sprint is None:
            raise NaoEncontradoError(f"Sprint {sprint_id} não encontrada")
        return sprint

    def criar(self, projeto_id: int, dados: SprintIn, usuario: Usuario) -> Sprint:
        projeto = self.projetos.obter(projeto_id)
        exigir_dono_do_projeto(usuario, projeto)
        validar_periodo_sprint(dados.data_inicio, dados.data_fim)
        return self.sprints.salvar(Sprint(**dados.model_dump(), projeto_id=projeto_id))

    def atualizar(self, sprint_id: int, dados: SprintUpdate, usuario: Usuario) -> Sprint:
        sprint = self.obter(sprint_id)
        exigir_dono_do_projeto(usuario, sprint.projeto)
        if sprint.status == StatusSprint.CONCLUIDA:
            raise RegraDeNegocioError("Sprints concluídas não podem ser alteradas")
        alteracoes = dados.model_dump(exclude_unset=True)
        validar_periodo_sprint(
            alteracoes.get("data_inicio", sprint.data_inicio),
            alteracoes.get("data_fim", sprint.data_fim),
        )
        for campo, valor in alteracoes.items():
            setattr(sprint, campo, valor)
        return self.sprints.salvar(sprint)

    def iniciar(self, sprint_id: int, usuario: Usuario) -> Sprint:
        sprint = self.obter(sprint_id)
        exigir_dono_do_projeto(usuario, sprint.projeto)
        if sprint.status != StatusSprint.PLANEJADA:
            raise RegraDeNegocioError("Apenas sprints planejadas podem ser iniciadas")
        if self.sprints.buscar_ativa_do_projeto(sprint.projeto_id):
            raise ConflitoError("Este projeto já possui uma sprint ativa")
        sprint.status = StatusSprint.ATIVA
        return self.sprints.salvar(sprint)

    def concluir(self, sprint_id: int, usuario: Usuario) -> Sprint:
        sprint = self.obter(sprint_id)
        exigir_dono_do_projeto(usuario, sprint.projeto)
        if sprint.status != StatusSprint.ATIVA:
            raise RegraDeNegocioError("Apenas sprints ativas podem ser concluídas")
        sprint.status = StatusSprint.CONCLUIDA
        # Tarefas não concluídas voltam para o backlog do projeto
        for tarefa in self.tarefas.listar_por_sprint(sprint.id):
            if tarefa.status != StatusTarefa.CONCLUIDA:
                tarefa.sprint_id = None
        return self.sprints.salvar(sprint)

    def remover(self, sprint_id: int, usuario: Usuario) -> None:
        sprint = self.obter(sprint_id)
        exigir_dono_do_projeto(usuario, sprint.projeto)
        if sprint.status == StatusSprint.ATIVA:
            raise RegraDeNegocioError("Não é possível excluir uma sprint ativa")
        self.sprints.remover(sprint)

    def resumo(self, sprint_id: int) -> SprintResumoOut:
        sprint = self.obter(sprint_id)
        tarefas = self.tarefas.listar_por_sprint(sprint.id)
        concluidas = [t for t in tarefas if t.status == StatusTarefa.CONCLUIDA]
        pontos_planejados = sum(t.pontos or 0 for t in tarefas)
        pontos_concluidos = sum(t.pontos or 0 for t in concluidas)
        return SprintResumoOut(
            sprint_id=sprint.id,
            status=sprint.status,
            total_tarefas=len(tarefas),
            tarefas_concluidas=len(concluidas),
            pontos_planejados=pontos_planejados,
            pontos_concluidos=pontos_concluidos,
            percentual_concluido=calcular_percentual(pontos_concluidos, pontos_planejados),
        )
