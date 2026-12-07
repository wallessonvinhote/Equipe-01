from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import StatusSprint


class Sprint(Base):
    __tablename__ = "sprints"

    id: Mapped[int] = mapped_column(primary_key=True)
    projeto_id: Mapped[int] = mapped_column(ForeignKey("projetos.id", ondelete="CASCADE"), index=True)
    nome: Mapped[str] = mapped_column(String(120))
    objetivo: Mapped[str | None] = mapped_column(String(255), nullable=True)
    data_inicio: Mapped[date] = mapped_column(Date)
    data_fim: Mapped[date] = mapped_column(Date)
    status: Mapped[StatusSprint] = mapped_column(
        Enum(StatusSprint, native_enum=False, length=20, values_callable=lambda e: [i.value for i in e]),
        default=StatusSprint.PLANEJADA,
    )

    projeto = relationship("Projeto", back_populates="sprints")
    tarefas = relationship("Tarefa", back_populates="sprint")
