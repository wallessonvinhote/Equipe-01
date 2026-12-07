"""Testes de INTEGRAÇÃO do fluxo de autenticação (HTTP + banco)."""


def test_registro_retorna_201_sem_expor_a_senha(client):
    resposta = client.post(
        "/auth/register", json={"nome": "Ana", "email": "Ana@Email.com", "senha": "senha123"}
    )
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["email"] == "ana@email.com"
    assert corpo["perfil"] == "membro"
    assert "senha" not in corpo and "senha_hash" not in corpo


def test_email_duplicado_retorna_409(client):
    dados = {"nome": "Ana", "email": "ana@email.com", "senha": "senha123"}
    client.post("/auth/register", json=dados)
    resposta = client.post("/auth/register", json=dados)
    assert resposta.status_code == 409
    assert resposta.json()["erro"]["codigo"] == "CONFLITO"


def test_login_valido_retorna_token_e_permite_acessar_rota_protegida(client):
    client.post("/auth/register", json={"nome": "Ana", "email": "ana@email.com", "senha": "senha123"})
    login = client.post("/auth/login", json={"email": "ana@email.com", "senha": "senha123"})
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ana@email.com"


def test_login_com_senha_errada_retorna_401(client):
    client.post("/auth/register", json={"nome": "Ana", "email": "ana@email.com", "senha": "senha123"})
    resposta = client.post("/auth/login", json={"email": "ana@email.com", "senha": "errada"})
    assert resposta.status_code == 401


def test_rota_protegida_sem_token_retorna_401(client):
    resposta = client.get("/projetos")
    assert resposta.status_code == 401
    assert resposta.json()["erro"]["mensagem"] == "Token de acesso não informado"


def test_rota_protegida_com_token_invalido_retorna_401(client):
    resposta = client.get("/projetos", headers={"Authorization": "Bearer token.falso.qualquer"})
    assert resposta.status_code == 401
