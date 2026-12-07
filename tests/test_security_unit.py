"""Testes UNITÁRIOS de segurança: hash de senha e JWT."""
import jwt
import pytest

from app.core.exceptions import NaoAutenticadoError
from app.core.security import (
    criar_token_acesso,
    decodificar_token,
    gerar_hash_senha,
    verificar_senha,
)


def test_senha_e_salva_com_hash_e_pode_ser_verificada():
    senha_hash = gerar_hash_senha("minhaSenha!")
    assert senha_hash != "minhaSenha!"
    assert senha_hash.startswith("$2b$")  # formato bcrypt
    assert verificar_senha("minhaSenha!", senha_hash)
    assert not verificar_senha("senhaErrada", senha_hash)


def test_token_jwt_carrega_id_e_perfil_do_usuario():
    token = criar_token_acesso(usuario_id=42, perfil="membro")
    payload = decodificar_token(token)
    assert payload["sub"] == "42"
    assert payload["perfil"] == "membro"
    assert "exp" in payload


def test_token_assinado_com_outra_chave_e_rejeitado():
    token_falso = jwt.encode({"sub": "1", "perfil": "admin"}, "chave-errada-de-um-atacante-qualquer-123", algorithm="HS256")
    with pytest.raises(NaoAutenticadoError, match="inválido"):
        decodificar_token(token_falso)
