"""Testes de INTEGRAÇÃO das sprints: regras de ciclo de vida e resumo."""

SPRINT = {"nome": "Sprint 1", "data_inicio": "2026-12-01", "data_fim": "2026-12-14"}


def test_projeto_so_pode_ter_uma_sprint_ativa(client, auth_headers, projeto):
    url = f"/projetos/{projeto['id']}/sprints"
    s1 = client.post(url, json=SPRINT, headers=auth_headers).json()
    s2 = client.post(url, json={**SPRINT, "nome": "Sprint 2"}, headers=auth_headers).json()

    assert client.patch(f"/sprints/{s1['id']}/iniciar", headers=auth_headers).status_code == 200
    conflito = client.patch(f"/sprints/{s2['id']}/iniciar", headers=auth_headers)
    assert conflito.status_code == 409


def test_sprint_com_datas_invertidas_retorna_400(client, auth_headers, projeto):
    resposta = client.post(
        f"/projetos/{projeto['id']}/sprints",
        json={**SPRINT, "data_inicio": "2026-12-14", "data_fim": "2026-12-01"},
        headers=auth_headers,
    )
    assert resposta.status_code == 400


def test_apenas_dono_cria_sprint(client, outro_usuario_headers, projeto):
    resposta = client.post(
        f"/projetos/{projeto['id']}/sprints", json=SPRINT, headers=outro_usuario_headers
    )
    assert resposta.status_code == 403


def test_concluir_sprint_devolve_pendentes_ao_backlog_e_calcula_resumo(client, auth_headers, projeto):
    sprint = client.post(
        f"/projetos/{projeto['id']}/sprints", json=SPRINT, headers=auth_headers
    ).json()
    client.patch(f"/sprints/{sprint['id']}/iniciar", headers=auth_headers)

    url_tarefas = f"/projetos/{projeto['id']}/tarefas"
    feita = client.post(
        url_tarefas, json={"titulo": "Feita", "pontos": 8, "sprint_id": sprint["id"]}, headers=auth_headers
    ).json()
    pendente = client.post(
        url_tarefas, json={"titulo": "Pendente", "pontos": 5, "sprint_id": sprint["id"]}, headers=auth_headers
    ).json()
    for novo in ("em_andamento", "concluida"):
        client.patch(f"/tarefas/{feita['id']}/status", json={"status": novo}, headers=auth_headers)

    resumo = client.get(f"/sprints/{sprint['id']}/resumo", headers=auth_headers).json()
    assert resumo["pontos_planejados"] == 13
    assert resumo["pontos_concluidos"] == 8
    assert resumo["percentual_concluido"] == 61.5

    concluida = client.patch(f"/sprints/{sprint['id']}/concluir", headers=auth_headers)
    assert concluida.json()["status"] == "concluida"
    assert client.get(f"/tarefas/{pendente['id']}", headers=auth_headers).json()["sprint_id"] is None
    assert client.get(f"/tarefas/{feita['id']}", headers=auth_headers).json()["sprint_id"] == sprint["id"]

    # Sprint concluída não aceita novas tarefas
    bloqueada = client.post(
        url_tarefas, json={"titulo": "Atrasada", "sprint_id": sprint["id"]}, headers=auth_headers
    )
    assert bloqueada.status_code == 400
