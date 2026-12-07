from app.models import Projeto
from app.repositories.base import BaseRepository


class ProjetoRepository(BaseRepository[Projeto]):
    model = Projeto
