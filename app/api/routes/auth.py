from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import UsuarioAtual, get_auth_service
from app.schemas.auth import LoginIn, RegistroIn, TokenOut, UsuarioOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticação"])
Service = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/register", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def registrar(dados: RegistroIn, service: Service):
    """Cadastra um usuário (senha salva com hash bcrypt). Rota pública."""
    return service.registrar(dados)


@router.post("/login", response_model=TokenOut)
def login(dados: LoginIn, service: Service):
    """Valida e-mail/senha e devolve um JWT. Rota pública."""
    return service.autenticar(dados)


@router.get("/me", response_model=UsuarioOut)
def meu_perfil(usuario: UsuarioAtual):
    """Retorna o usuário dono do token. Rota protegida."""
    return usuario
