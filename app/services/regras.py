"""Regras de negócio puras (sem banco, sem HTTP) — fáceis de testar unitariamente."""
from datetime import date

from app.core.exceptions import RegraDeNegocioError
from app.models.enums import StatusSprint, StatusTarefa

# Fluxo do quadro: a_fazer -> em_andamento -> concluida (com possibilidade de voltar um passo)
TRANSICOES_TAREFA: dict[StatusTarefa, set[StatusTarefa]] = {
    StatusTarefa.A_FAZER: {StatusTarefa.EM_ANDAMENTO},
    StatusTarefa.EM_ANDAMENTO: {StatusTarefa.A_FAZER, StatusTarefa.CONCLUIDA},
    StatusTarefa.CONCLUIDA: {StatusTarefa.EM_ANDAMENTO},
}


def validar_transicao_status(atual: StatusTarefa, novo: StatusTarefa) -> None:
    if novo == atual:
        raise RegraDeNegocioError(f"A tarefa já está com status '{atual.value}'")
    if novo not in TRANSICOES_TAREFA[atual]:
        raise RegraDeNegocioError(
            f"Transição de status inválida: '{atual.value}' -> '{novo.value}'"
        )


def validar_periodo_sprint(data_inicio: date, data_fim: date, duracao_max_dias: int = 30) -> None:
    if data_fim <= data_inicio:
        raise RegraDeNegocioError("data_fim deve ser posterior a data_inicio")
    if (data_fim - data_inicio).days > duracao_max_dias:
        raise RegraDeNegocioError(f"Uma sprint pode durar no máximo {duracao_max_dias} dias")


def validar_sprint_aceita_tarefas(status_sprint: StatusSprint) -> None:
    if status_sprint == StatusSprint.CONCLUIDA:
        raise RegraDeNegocioError("Não é possível vincular tarefas a uma sprint concluída")


def calcular_percentual(concluidos: int, total: int) -> float:
    if total == 0:
        return 0.0
    return round(concluidos / total * 100, 1)
