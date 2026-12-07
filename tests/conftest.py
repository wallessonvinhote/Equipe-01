"""Fixtures compartilhadas pelos testes.

Por padrão os testes usam SQLite em memória (rápido, sem Docker).
Para rodar contra o PostgreSQL: TEST_DATABASE_URL=postgresql+psycopg://... pytest
"""
import os

os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", "sqlite://")
os.environ["JWT_SECRET"] = "chave-de-teste-com-pelo-menos-32-caracteres"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def banco_limpo():
    """Cada teste começa com o banco vazio."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def registrar_e_logar(client: TestClient, email: str, nome: str = "Usuário Teste") -> dict:
    client.post("/auth/register", json={"nome": nome, "email": email, "senha": "senha123"})
    resposta = client.post("/auth/login", json={"email": email, "senha": "senha123"})
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


@pytest.fixture
def auth_headers(client):
    return registrar_e_logar(client, "dono@sprintflow.dev", "Dono do Projeto")


@pytest.fixture
def outro_usuario_headers(client):
    return registrar_e_logar(client, "intruso@sprintflow.dev", "Outro Usuário")


@pytest.fixture
def projeto(client, auth_headers):
    resposta = client.post(
        "/projetos", json={"nome": "App Mobile", "descricao": "Projeto de teste"}, headers=auth_headers
    )
    return resposta.json()
