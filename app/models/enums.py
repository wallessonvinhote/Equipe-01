"""Enumerações do domínio."""
from enum import Enum


class PerfilUsuario(str, Enum):
    ADMIN = "admin"
    MEMBRO = "membro"


class StatusSprint(str, Enum):
    PLANEJADA = "planejada"
    ATIVA = "ativa"
    CONCLUIDA = "concluida"


class StatusTarefa(str, Enum):
    A_FAZER = "a_fazer"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"


class Prioridade(str, Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
