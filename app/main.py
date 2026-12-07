"""Ponto de entrada da SprintFlow API (Equipe 01 — Python + FastAPI)."""
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.api.routes import auth, projetos, sprints, tarefas
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.exceptions import registrar_handlers

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger("sprintflow")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Cria as tabelas que ainda não existirem (o script sql/schema.sql faz o mesmo no Docker)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=get_settings().app_name,
    description="API RESTful de Gestão de Tarefas e Sprints — Equipe 01 (Python + FastAPI + PostgreSQL)",
    version="1.0.0",
    lifespan=lifespan,
)

registrar_handlers(app)


@app.middleware("http")
async def medir_tempo_requisicao(request: Request, call_next):
    """Middleware global: registra método, rota, status e tempo de cada requisição."""
    inicio = time.perf_counter()
    resposta = await call_next(request)
    duracao_ms = (time.perf_counter() - inicio) * 1000
    resposta.headers["X-Process-Time-ms"] = f"{duracao_ms:.1f}"
    logger.info("%s %s -> %s (%.1f ms)", request.method, request.url.path, resposta.status_code, duracao_ms)
    return resposta


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(projetos.router)
app.include_router(sprints.router)
app.include_router(tarefas.router)
