from app.core.exceptions import NaoEncontradoError
from app.models import Projeto, Usuario
from app.repositories.projeto_repository import ProjetoRepository
from app.schemas.projeto import ProjetoIn, ProjetoUpdate
from app.services.permissoes import exigir_dono_do_projeto


class ProjetoService:
    def __init__(self, projetos: ProjetoRepository):
        self.projetos = projetos

    def listar(self) -> list[Projeto]:
        return self.projetos.listar()

    def obter(self, projeto_id: int) -> Projeto:
        projeto = self.projetos.buscar_por_id(projeto_id)
        if projeto is None:
            raise NaoEncontradoError(f"Projeto {projeto_id} não encontrado")
        return projeto

    def criar(self, dados: ProjetoIn, usuario: Usuario) -> Projeto:
        projeto = Projeto(**dados.model_dump(), dono_id=usuario.id)
        return self.projetos.salvar(projeto)

    def atualizar(self, projeto_id: int, dados: ProjetoUpdate, usuario: Usuario) -> Projeto:
        projeto = self.obter(projeto_id)
        exigir_dono_do_projeto(usuario, projeto)
        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(projeto, campo, valor)
        return self.projetos.salvar(projeto)

    def remover(self, projeto_id: int, usuario: Usuario) -> None:
        projeto = self.obter(projeto_id)
        exigir_dono_do_projeto(usuario, projeto)
        self.projetos.remover(projeto)
