from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.deps import UsuarioAtual, get_sprint_service
from app.schemas.sprint import SprintIn, SprintOut, SprintResumoOut, SprintUpdate
from app.services.sprint_service import SprintService

router = APIRouter(tags=["Sprints"])
Service = Annotated[SprintService, Depends(get_sprint_service)]


@router.get("/projetos/{projeto_id}/sprints", response_model=list[SprintOut])
def listar_sprints(projeto_id: int, _: UsuarioAtual, service: Service):
    return service.listar_do_projeto(projeto_id)


@router.post(
    "/projetos/{projeto_id}/sprints", response_model=SprintOut, status_code=status.HTTP_201_CREATED
)
def criar_sprint(projeto_id: int, dados: SprintIn, usuario: UsuarioAtual, service: Service):
    return service.criar(projeto_id, dados, usuario)


@router.get("/sprints/{sprint_id}", response_model=SprintOut)
def obter_sprint(sprint_id: int, _: UsuarioAtual, service: Service):
    return service.obter(sprint_id)


@router.put("/sprints/{sprint_id}", response_model=SprintOut)
def atualizar_sprint(sprint_id: int, dados: SprintUpdate, usuario: UsuarioAtual, service: Service):
    return service.atualizar(sprint_id, dados, usuario)


@router.patch("/sprints/{sprint_id}/iniciar", response_model=SprintOut)
def iniciar_sprint(sprint_id: int, usuario: UsuarioAtual, service: Service):
    return service.iniciar(sprint_id, usuario)


@router.patch("/sprints/{sprint_id}/concluir", response_model=SprintOut)
def concluir_sprint(sprint_id: int, usuario: UsuarioAtual, service: Service):
    return service.concluir(sprint_id, usuario)


@router.get("/sprints/{sprint_id}/resumo", response_model=SprintResumoOut)
def resumo_sprint(sprint_id: int, _: UsuarioAtual, service: Service):
    """Progresso da sprint: tarefas e story points concluídos."""
    return service.resumo(sprint_id)


@router.delete("/sprints/{sprint_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_sprint(sprint_id: int, usuario: UsuarioAtual, service: Service):
    service.remover(sprint_id, usuario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
