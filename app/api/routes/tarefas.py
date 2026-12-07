from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import UsuarioAtual, get_tarefa_service
from app.models import StatusTarefa
from app.schemas.tarefa import TarefaIn, TarefaOut, TarefaStatusIn, TarefaUpdate
from app.services.tarefa_service import TarefaService

router = APIRouter(tags=["Tarefas"])
Service = Annotated[TarefaService, Depends(get_tarefa_service)]


@router.get("/projetos/{projeto_id}/tarefas", response_model=list[TarefaOut])
def listar_tarefas(
    projeto_id: int,
    _: UsuarioAtual,
    service: Service,
    status_tarefa: Annotated[StatusTarefa | None, Query(alias="status")] = None,
    sprint_id: int | None = None,
    responsavel_id: int | None = None,
):
    """Lista tarefas do projeto. Filtros opcionais: ?status=&sprint_id=&responsavel_id="""
    return service.listar_do_projeto(projeto_id, status_tarefa, sprint_id, responsavel_id)


@router.post(
    "/projetos/{projeto_id}/tarefas", response_model=TarefaOut, status_code=status.HTTP_201_CREATED
)
def criar_tarefa(projeto_id: int, dados: TarefaIn, usuario: UsuarioAtual, service: Service):
    return service.criar(projeto_id, dados, usuario)


@router.get("/tarefas/{tarefa_id}", response_model=TarefaOut)
def obter_tarefa(tarefa_id: int, _: UsuarioAtual, service: Service):
    return service.obter(tarefa_id)


@router.put("/tarefas/{tarefa_id}", response_model=TarefaOut)
def atualizar_tarefa(tarefa_id: int, dados: TarefaUpdate, usuario: UsuarioAtual, service: Service):
    return service.atualizar(tarefa_id, dados, usuario)


@router.patch("/tarefas/{tarefa_id}/status", response_model=TarefaOut)
def alterar_status_tarefa(
    tarefa_id: int, dados: TarefaStatusIn, usuario: UsuarioAtual, service: Service
):
    """Move a tarefa no quadro (a_fazer -> em_andamento -> concluida)."""
    return service.alterar_status(tarefa_id, dados.status, usuario)


@router.delete("/tarefas/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_tarefa(tarefa_id: int, usuario: UsuarioAtual, service: Service):
    service.remover(tarefa_id, usuario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
