"""Conexão com o banco de dados (SQLAlchemy 2.0)."""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Classe base de todos os modelos ORM."""


def _criar_engine(url: str):
    if url.startswith("sqlite"):
        # SQLite em memória (usado nos testes): uma única conexão compartilhada
        return create_engine(url, connect_args={"check_same_thread": False}, poolclass=StaticPool)
    return create_engine(url, pool_pre_ping=True)


engine = _criar_engine(get_settings().database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Abre uma sessão por requisição e garante o fechamento (injetada via Depends)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
