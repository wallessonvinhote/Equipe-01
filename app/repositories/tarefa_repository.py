from sqlalchemy import select

from app.models import StatusTarefa, Tarefa
from app.repositories.base import BaseRepository


class TarefaRepository(BaseRepository[Tarefa]):
    model = Tarefa

    def listar_por_projeto(
        self,
        projeto_id: int,
        status: StatusTarefa | None = None,
        sprint_id: int | None = None,
        responsavel_id: int | None = None,
    ) -> list[Tarefa]:
        consulta = select(Tarefa).where(Tarefa.projeto_id == projeto_id)
        if status is not None:
            consulta = consulta.where(Tarefa.status == status)
        if sprint_id is not None:
            consulta = consulta.where(Tarefa.sprint_id == sprint_id)
        if responsavel_id is not None:
            consulta = consulta.where(Tarefa.responsavel_id == responsavel_id)
        return list(self.db.scalars(consulta.order_by(Tarefa.id)))

    def listar_por_sprint(self, sprint_id: int) -> list[Tarefa]:
        return list(self.db.scalars(select(Tarefa).where(Tarefa.sprint_id == sprint_id)))
