from app.core.config import get_settings
from app.core.exceptions import ConflitoError, NaoAutenticadoError
from app.core.security import criar_token_acesso, gerar_hash_senha, verificar_senha
from app.models import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.schemas.auth import LoginIn, RegistroIn, TokenOut


class AuthService:
    def __init__(self, usuarios: UsuarioRepository):
        self.usuarios = usuarios

    def registrar(self, dados: RegistroIn) -> Usuario:
        email = dados.email.lower()
        if self.usuarios.buscar_por_email(email):
            raise ConflitoError("Já existe um usuário com este e-mail")
        usuario = Usuario(nome=dados.nome, email=email, senha_hash=gerar_hash_senha(dados.senha))
        return self.usuarios.salvar(usuario)

    def autenticar(self, dados: LoginIn) -> TokenOut:
        usuario = self.usuarios.buscar_por_email(dados.email)
        # Mensagem genérica: não revela se o e-mail existe
        if usuario is None or not verificar_senha(dados.senha, usuario.senha_hash):
            raise NaoAutenticadoError("E-mail ou senha inválidos")
        token = criar_token_acesso(usuario.id, usuario.perfil.value)
        return TokenOut(access_token=token, expira_em_minutos=get_settings().jwt_expires_minutes)
