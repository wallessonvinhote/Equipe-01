from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import Prioridade, StatusTarefa

# Story points na escala de Fibonacci usada em planning poker
PONTOS_VALIDOS = {1, 2, 3, 5, 8, 13, 21}


def _validar_pontos(valor: int | None) -> int | None:
    if valor is not None and valor not in PONTOS_VALIDOS:
        raise ValueError(f"pontos deve ser um destes valores: {sorted(PONTOS_VALIDOS)}")
    return valor


class TarefaIn(BaseModel):
    titulo: str = Field(min_length=3, max_length=160)
    descricao: str | None = Field(default=None, max_length=5000)
    prioridade: Prioridade = Prioridade.MEDIA
    pontos: int | None = None
    sprint_id: int | None = None
    responsavel_id: int | None = None

    _pontos = field_validator("pontos")(_validar_pontos)


class TarefaUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=160)
    descricao: str | None = Field(default=None, max_length=5000)
    prioridade: Prioridade | None = None
    pontos: int | None = None
    sprint_id: int | None = None
    responsavel_id: int | None = None

    _pontos = field_validator("pontos")(_validar_pontos)


class TarefaStatusIn(BaseModel):
    status: StatusTarefa


class TarefaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    projeto_id: int
    sprint_id: int | None
    titulo: str
    descricao: str | None
    status: StatusTarefa
    prioridade: Prioridade
    pontos: int | None
    responsavel_id: int | None
    criado_por_id: int
    criado_em: datetime
    atualizado_em: datetime
