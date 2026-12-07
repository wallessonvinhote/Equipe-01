"""Injeção de dependências: sessão do banco, serviços e o "middleware" de autenticação JWT."""
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import NaoAutenticadoError
from app.core.security import decodificar_token
from app.models import Usuario
from app.repositories.projeto_repository import ProjetoRepository
from app.repositories.sprint_repository import SprintRepository
from app.repositories.tarefa_repository import TarefaRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.services.auth_service import AuthService
from app.services.projeto_service import ProjetoService
from app.services.sprint_service import SprintService
from app.services.tarefa_service import TarefaService

DbSession = Annotated[Session, Depends(get_db)]

# auto_error=False para devolvermos 401 padronizado (e não o erro padrão do FastAPI)
bearer_scheme = HTTPBearer(auto_error=False, description="Cole aqui o access_token do /auth/login")


def get_usuario_atual(
    db: DbSession,
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> Usuario:
    """Equivalente ao middleware `verifyToken` do Express: protege a rota que o declara."""
    if credenciais is None or credenciais.scheme.lower() != "bearer":
        raise NaoAutenticadoError("Token de acesso não informado")
    payload = decodificar_token(credenciais.credentials)
    usuario = UsuarioRepository(db).buscar_por_id(int(payload["sub"]))
    if usuario is None:
        raise NaoAutenticadoError("Usuário do token não existe mais")
    return usuario


UsuarioAtual = Annotated[Usuario, Depends(get_usuario_atual)]


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UsuarioRepository(db))


def get_projeto_service(db: DbSession) -> ProjetoService:
    return ProjetoService(ProjetoRepository(db))


def get_sprint_service(db: DbSession) -> SprintService:
    return SprintService(SprintRepository(db), TarefaRepository(db), get_projeto_service(db))


def get_tarefa_service(db: DbSession) -> TarefaService:
    return TarefaService(
        TarefaRepository(db), SprintRepository(db), UsuarioRepository(db), get_projeto_service(db)
    )
