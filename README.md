# SprintFlow API — Equipe 01

API RESTful de **Gestão de Tarefas e Sprints** feita em **Python + FastAPI + PostgreSQL**, com autenticação **JWT**, arquitetura em camadas e testes automatizados com **pytest**.

Trabalho Final de Desenvolvimento Back-end — Unidade Didática VI (Objetos 552 a 556).

**Equipe:** Chrisllen Oliveira · Christian Soares · Wallesson Vinhote · Calvin Vinicius

| Item | Tecnologia |
|---|---|
| Linguagem | Python 3.10+ |
| Framework web | FastAPI (Uvicorn como servidor ASGI) |
| Banco de dados | PostgreSQL 16 (via Docker) |
| ORM | SQLAlchemy 2 + driver psycopg 3 |
| Validação / DTOs | Pydantic 2 |
| Segurança | PyJWT (tokens) + bcrypt (hash de senha) |
| Testes | pytest + TestClient (httpx) |
| Gerenciador | pip (`requirements.txt`) |

---

## 1. Como rodar

Pré-requisitos: Python 3.10 ou mais novo e Docker Desktop.

```bash
# 1) Ambiente virtual e dependências
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 2) Variáveis de ambiente
cp .env.example .env          # no Windows: copy .env.example .env

# 3) Banco de dados (PostgreSQL + criação das tabelas via sql/schema.sql)
docker compose up -d

# 4) Servidor
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- **Swagger (documentação interativa):** http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

> Sem Docker? Instale o PostgreSQL localmente, crie o usuário/banco `sprintflow` (senha `sprintflow`) e rode `psql -U sprintflow -d sprintflow -f sql/schema.sql`. No `.env`, troque a porta para `5432`. A API também cria as tabelas sozinha ao iniciar.

## 2. Testes automatizados

```bash
pytest
```

São **30 testes** (unitários + integração). Por padrão usam SQLite em memória, então rodam sem Docker. Para rodar os mesmos testes no PostgreSQL:

```bash
# crie antes um banco vazio chamado sprintflow_test
TEST_DATABASE_URL=postgresql+psycopg://sprintflow:sprintflow@localhost:5433/sprintflow_test pytest
```

| Arquivo | Tipo | O que valida |
|---|---|---|
| `tests/test_regras_unit.py` | Unitário | Transições de status, período da sprint, percentual |
| `tests/test_security_unit.py` | Unitário | Hash bcrypt, JWT válido e JWT forjado |
| `tests/test_auth_api.py` | Integração | Registro 201/409, login 200/401, rota protegida sem token 401 |
| `tests/test_tarefas_api.py` | Integração | CRUD 201/200/204/404, 403, regra de status 400, validação 422 |
| `tests/test_sprints_api.py` | Integração | Uma sprint ativa por projeto (409), datas (400), resumo e conclusão |

## 3. Coleção de requisições

- **Postman:** importe `docs/SprintFlow.postman_collection.json`. Rode **"Login — salva o token"** primeiro: o token vai para a variável `{{token}}` e é enviado como `Bearer` em todas as rotas protegidas. As pastas seguem a ordem do roteiro de demonstração.
- **Swagger:** em `/docs`, clique em **Authorize** e cole o `access_token`.

## 4. Arquitetura em camadas

```
app/
├── main.py                 # cria o app, middleware global, handlers de erro e rotas
├── core/
│   ├── config.py           # configurações lidas do .env
│   ├── database.py         # engine, sessão e Base do SQLAlchemy
│   ├── security.py         # bcrypt + geração/validação de JWT
│   └── exceptions.py       # exceções de domínio + tratamento global (JSON padronizado)
├── api/
│   ├── deps.py             # injeção de dependências + get_usuario_atual (proteção JWT)
│   └── routes/             # Controllers: auth, projetos, sprints, tarefas
├── schemas/                # DTOs Pydantic (entrada/saída e validação)
├── services/               # Regras de negócio e de permissão
│   ├── regras.py           # funções puras (testadas unitariamente)
│   └── permissoes.py       # quem pode alterar o quê (403)
├── repositories/           # Acesso ao banco (padrão Repository)
└── models/                 # Entidades ORM: Usuario, Projeto, Sprint, Tarefa
```

Fluxo de uma requisição: **Rota → (JWT via `Depends`) → Service → Repository → PostgreSQL**. A rota não acessa o banco e o repositório não conhece regras de negócio.

Padrões de projeto usados: **Repository** (genérico em `repositories/base.py`), **Injeção de Dependência** (`Depends`), **DTO** (schemas Pydantic) e **Service Layer**.

## 5. Modelo de dados

- **Usuario** (id, nome, email único, senha_hash, perfil `admin|membro`, criado_em)
- **Projeto** (id, nome, descricao, dono_id → Usuario, criado_em)
- **Sprint** (id, projeto_id → Projeto, nome, objetivo, data_inicio, data_fim, status `planejada|ativa|concluida`)
- **Tarefa** (id, projeto_id → Projeto, sprint_id → Sprint *(opcional = backlog)*, titulo, descricao, status `a_fazer|em_andamento|concluida`, prioridade `baixa|media|alta`, pontos, responsavel_id → Usuario, criado_por_id → Usuario, criado_em, atualizado_em)

Script SQL completo: `sql/schema.sql`.

## 6. Endpoints

| Método | Rota | Auth | Status |
|---|---|---|---|
| POST | `/auth/register` | Pública | 201, 409, 422 |
| POST | `/auth/login` | Pública | 200, 401 |
| GET | `/auth/me` | JWT | 200, 401 |
| GET / POST | `/projetos` | JWT | 200 / 201 |
| GET / PUT / DELETE | `/projetos/{id}` | JWT (alterar: dono ou admin) | 200, 204, 403, 404 |
| GET / POST | `/projetos/{id}/sprints` | JWT (criar: dono ou admin) | 200, 201, 400, 403 |
| GET / PUT / DELETE | `/sprints/{id}` | JWT (alterar: dono ou admin) | 200, 204, 400, 403, 404 |
| PATCH | `/sprints/{id}/iniciar` | JWT | 200, 400, 409 |
| PATCH | `/sprints/{id}/concluir` | JWT | 200, 400 |
| GET | `/sprints/{id}/resumo` | JWT | 200, 404 |
| GET / POST | `/projetos/{id}/tarefas` | JWT (filtros `?status=&sprint_id=&responsavel_id=`) | 200, 201, 400, 404, 422 |
| GET / PUT / DELETE | `/tarefas/{id}` | JWT | 200, 204, 403, 404 |
| PATCH | `/tarefas/{id}/status` | JWT | 200, 400, 403 |

## 7. Regras de negócio

1. Senha guardada só como hash **bcrypt**; e-mail único (409).
2. Só o **dono do projeto** (ou um admin) altera/exclui o projeto e gerencia sprints (403).
3. Tarefa pode ser editada pelo criador, pelo responsável, pelo dono do projeto ou admin; excluída pelo criador, dono ou admin (403).
4. Sprint: `data_fim` depois de `data_inicio` e no máximo 30 dias (400).
5. Cada projeto tem **no máximo uma sprint ativa** (409).
6. Quadro de status: `a_fazer → em_andamento → concluida` (pode voltar um passo, não pode pular) (400).
7. Story points só na escala de Fibonacci: 1, 2, 3, 5, 8, 13, 21 (422).
8. Ao concluir a sprint, as tarefas não concluídas voltam para o backlog. Sprint concluída não recebe tarefas (400).

## 8. Formato padrão de erro

Todo erro volta no mesmo formato JSON:

```json
{ "erro": { "codigo": "SEM_PERMISSAO", "mensagem": "Apenas o criador, o dono do projeto ou um admin pode excluir esta tarefa" } }
```

Códigos: `VALIDACAO` (422), `REGRA_DE_NEGOCIO` (400), `NAO_AUTENTICADO` (401), `SEM_PERMISSAO` (403), `NAO_ENCONTRADO` (404), `CONFLITO` (409).

## 9. Roteiro da demonstração ao vivo (8 min)

1. `docker compose up -d` e `uvicorn app.main:app --reload` (deixar rodando antes da aula).
2. Postman → pasta **1. Autenticação**: registrar, fazer login (token salvo) e mostrar **401 sem token**.
3. Pasta **2. Projetos** e **3. Sprints**: criar projeto, criar e iniciar sprint, mostrar **400 de datas invertidas**.
4. Pasta **4. Tarefas**: criar tarefa, filtrar, mostrar **400 ao pular etapa** e **422 de pontos inválidos**, mover até concluída.
5. Pasta **5. Fechamento**: resumo da sprint (velocity) e exclusões (204).
6. Terminal: `pytest` → 30 testes passando.
