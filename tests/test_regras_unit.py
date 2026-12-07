"""Testes UNITÁRIOS das regras de negócio puras (sem banco e sem HTTP)."""
from datetime import date

import pytest

from app.core.exceptions import RegraDeNegocioError
from app.models.enums import StatusSprint, StatusTarefa
from app.services.regras import (
    calcular_percentual,
    validar_periodo_sprint,
    validar_sprint_aceita_tarefas,
    validar_transicao_status,
)


@pytest.mark.parametrize(
    "atual, novo",
    [
        (StatusTarefa.A_FAZER, StatusTarefa.EM_ANDAMENTO),
        (StatusTarefa.EM_ANDAMENTO, StatusTarefa.CONCLUIDA),
        (StatusTarefa.EM_ANDAMENTO, StatusTarefa.A_FAZER),
        (StatusTarefa.CONCLUIDA, StatusTarefa.EM_ANDAMENTO),
    ],
)
def test_transicoes_de_status_permitidas(atual, novo):
    validar_transicao_status(atual, novo)  # não deve lançar exceção


@pytest.mark.parametrize(
    "atual, novo",
    [
        (StatusTarefa.A_FAZER, StatusTarefa.CONCLUIDA),  # pular etapa
        (StatusTarefa.CONCLUIDA, StatusTarefa.A_FAZER),
        (StatusTarefa.A_FAZER, StatusTarefa.A_FAZER),  # mesmo status
    ],
)
def test_transicoes_de_status_proibidas(atual, novo):
    with pytest.raises(RegraDeNegocioError):
        validar_transicao_status(atual, novo)


def test_periodo_de_sprint_valido():
    validar_periodo_sprint(date(2026, 12, 1), date(2026, 12, 14))


def test_sprint_com_data_fim_antes_do_inicio_e_rejeitada():
    with pytest.raises(RegraDeNegocioError, match="posterior"):
        validar_periodo_sprint(date(2026, 12, 14), date(2026, 12, 1))


def test_sprint_com_mais_de_30_dias_e_rejeitada():
    with pytest.raises(RegraDeNegocioError, match="30 dias"):
        validar_periodo_sprint(date(2026, 12, 1), date(2027, 1, 15))


def test_sprint_concluida_nao_aceita_tarefas():
    with pytest.raises(RegraDeNegocioError):
        validar_sprint_aceita_tarefas(StatusSprint.CONCLUIDA)
    validar_sprint_aceita_tarefas(StatusSprint.ATIVA)


def test_calculo_de_percentual():
    assert calcular_percentual(8, 21) == 38.1
    assert calcular_percentual(0, 0) == 0.0
