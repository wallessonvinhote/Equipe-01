from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import StatusSprint


class SprintIn(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    objetivo: str | None = Field(default=None, max_length=255)
    data_inicio: date
    data_fim: date


class SprintUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    objetivo: str | None = Field(default=None, max_length=255)
    data_inicio: date | None = None
    data_fim: date | None = None


class SprintOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    projeto_id: int
    nome: str
    objetivo: str | None
    data_inicio: date
    data_fim: date
    status: StatusSprint


class SprintResumoOut(BaseModel):
    sprint_id: int
    status: StatusSprint
    total_tarefas: int
    tarefas_concluidas: int
    pontos_planejados: int
    pontos_concluidos: int
    percentual_concluido: float
