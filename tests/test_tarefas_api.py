"""Testes de INTEGRAÇÃO do CRUD de tarefas, autorização e regras de status."""


def test_crud_completo_de_tarefa(client, auth_headers, projeto):
    url = f"/projetos/{projeto['id']}/tarefas"

    criada = client.post(url, json={"titulo": "Tela de login", "pontos": 5}, headers=auth_headers)
    assert criada.status_code == 201
    tarefa = criada.json()
    assert tarefa["status"] == "a_fazer"

    lista = client.get(url, headers=auth_headers)
    assert lista.status_code == 200
    assert len(lista.json()) == 1

    atualizada = client.put(
        f"/tarefas/{tarefa['id']}", json={"prioridade": "alta"}, headers=auth_headers
    )
    assert atualizada.status_code == 200
    assert atualizada.json()["prioridade"] == "alta"

    removida = client.delete(f"/tarefas/{tarefa['id']}", headers=auth_headers)
    assert removida.status_code == 204

    assert client.get(f"/tarefas/{tarefa['id']}", headers=auth_headers).status_code == 404


def test_outro_usuario_nao_pode_excluir_tarefa_alheia(
    client, auth_headers, outro_usuario_headers, projeto
):
    tarefa = client.post(
        f"/projetos/{projeto['id']}/tarefas", json={"titulo": "Tarefa do dono"}, headers=auth_headers
    ).json()

    resposta = client.delete(f"/tarefas/{tarefa['id']}", headers=outro_usuario_headers)
    assert resposta.status_code == 403
    assert resposta.json()["erro"]["codigo"] == "SEM_PERMISSAO"


def test_fluxo_de_status_no_quadro(client, auth_headers, projeto):
    tarefa = client.post(
        f"/projetos/{projeto['id']}/tarefas", json={"titulo": "Criar endpoint"}, headers=auth_headers
    ).json()
    url = f"/tarefas/{tarefa['id']}/status"

    # Não pode pular de a_fazer direto para concluida
    pulo = client.patch(url, json={"status": "concluida"}, headers=auth_headers)
    assert pulo.status_code == 400
    assert pulo.json()["erro"]["codigo"] == "REGRA_DE_NEGOCIO"

    assert client.patch(url, json={"status": "em_andamento"}, headers=auth_headers).status_code == 200
    final = client.patch(url, json={"status": "concluida"}, headers=auth_headers)
    assert final.status_code == 200
    assert final.json()["status"] == "concluida"


def test_payload_invalido_retorna_422_padronizado(client, auth_headers, projeto):
    resposta = client.post(
        f"/projetos/{projeto['id']}/tarefas",
        json={"titulo": "ok título", "pontos": 4},  # 4 não é Fibonacci
        headers=auth_headers,
    )
    assert resposta.status_code == 422
    erro = resposta.json()["erro"]
    assert erro["codigo"] == "VALIDACAO"
    assert erro["detalhes"][0]["campo"] == "pontos"


def test_tarefa_em_projeto_inexistente_retorna_404(client, auth_headers):
    resposta = client.post("/projetos/999/tarefas", json={"titulo": "Fantasma"}, headers=auth_headers)
    assert resposta.status_code == 404
