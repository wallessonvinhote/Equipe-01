from sqlalchemy import select

from app.models import Sprint, StatusSprint
from app.repositories.base import BaseRepository


class SprintRepository(BaseRepository[Sprint]):
    model = Sprint

    def listar_por_projeto(self, projeto_id: int) -> list[Sprint]:
        consulta = select(Sprint).where(Sprint.projeto_id == projeto_id).order_by(Sprint.data_inicio)
        return list(self.db.scalars(consulta))

    def buscar_ativa_do_projeto(self, projeto_id: int) -> Sprint | None:
        consulta = select(Sprint).where(
            Sprint.projeto_id == projeto_id, Sprint.status == StatusSprint.ATIVA
        )
        return self.db.scalar(consulta)
