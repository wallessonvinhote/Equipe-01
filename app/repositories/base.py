"""Repositório genérico com as operações comuns de CRUD."""
from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, db: Session):
        self.db = db

    def buscar_por_id(self, entidade_id: int) -> ModelT | None:
        return self.db.get(self.model, entidade_id)

    def listar(self) -> list[ModelT]:
        return list(self.db.scalars(select(self.model).order_by(self.model.id)))

    def salvar(self, entidade: ModelT) -> ModelT:
        self.db.add(entidade)
        self.db.commit()
        self.db.refresh(entidade)
        return entidade

    def remover(self, entidade: ModelT) -> None:
        self.db.delete(entidade)
        self.db.commit()
