from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import Prioridade, StatusTarefa


def _enum(tipo):
    return Enum(tipo, native_enum=False, length=20, values_callable=lambda e: [i.value for i in e])


class Tarefa(Base):
    __tablename__ = "tarefas"

    id: Mapped[int] = mapped_column(primary_key=True)
    projeto_id: Mapped[int] = mapped_column(ForeignKey("projetos.id", ondelete="CASCADE"), index=True)
    sprint_id: Mapped[int | None] = mapped_column(
        ForeignKey("sprints.id", ondelete="SET NULL"), nullable=True, index=True
    )
    titulo: Mapped[str] = mapped_column(String(160))
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[StatusTarefa] = mapped_column(_enum(StatusTarefa), default=StatusTarefa.A_FAZER)
    prioridade: Mapped[Prioridade] = mapped_column(_enum(Prioridade), default=Prioridade.MEDIA)
    pontos: Mapped[int | None] = mapped_column(Integer, nullable=True)
    responsavel_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True
    )
    criado_por_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    projeto = relationship("Projeto", back_populates="tarefas")
    sprint = relationship("Sprint", back_populates="tarefas")
