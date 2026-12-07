from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.deps import UsuarioAtual, get_projeto_service
from app.schemas.projeto import ProjetoIn, ProjetoOut, ProjetoUpdate
from app.services.projeto_service import ProjetoService

router = APIRouter(prefix="/projetos", tags=["Projetos"])
Service = Annotated[ProjetoService, Depends(get_projeto_service)]


@router.get("", response_model=list[ProjetoOut])
def listar_projetos(_: UsuarioAtual, service: Service):
    return service.listar()


@router.post("", response_model=ProjetoOut, status_code=status.HTTP_201_CREATED)
def criar_projeto(dados: ProjetoIn, usuario: UsuarioAtual, service: Service):
    return service.criar(dados, usuario)


@router.get("/{projeto_id}", response_model=ProjetoOut)
def obter_projeto(projeto_id: int, _: UsuarioAtual, service: Service):
    return service.obter(projeto_id)


@router.put("/{projeto_id}", response_model=ProjetoOut)
def atualizar_projeto(projeto_id: int, dados: ProjetoUpdate, usuario: UsuarioAtual, service: Service):
    return service.atualizar(projeto_id, dados, usuario)


@router.delete("/{projeto_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_projeto(projeto_id: int, usuario: UsuarioAtual, service: Service):
    service.remover(projeto_id, usuario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
