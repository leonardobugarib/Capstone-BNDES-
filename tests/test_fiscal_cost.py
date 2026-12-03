"""Testes da T-12: as fórmulas fechadas do valor presente batem com a soma mês a mês."""

import numpy as np

from src.fiscal_cost import fator_saldo, mensal, nominal, subsidio


def _forca_bruta(q: float, car: int, amo: int, teto: bool = False) -> float:
    saldo = [1.0] * car + ([1.0] * amo if teto else [1 - (k - 1) / amo for k in range(1, amo + 1)])
    return sum(s * q ** m for m, s in enumerate(saldo, start=1))


def test_fator_saldo_bate_com_soma_mes_a_mes():
    for q in (1 / 1.008, 1 / 1.0005):
        for car, amo in [(0, 1), (0, 60), (12, 48), (36, 120), (3, 0)]:
            for teto in (False, True):
                got = fator_saldo(np.array([q]), np.array([car]), np.array([amo]), teto)[0]
                assert abs(got - _forca_bruta(q, car, amo, teto)) < 1e-9, (q, car, amo, teto)


def test_subsidio_zero_quando_taxas_iguais_e_sinal():
    v, c, a = np.array([100.0]), np.array([12]), np.array([48])
    assert abs(subsidio(v, np.array([10.0]), np.array([10.0]), c, a)[0]) < 1e-12
    assert subsidio(v, np.array([6.0]), np.array([12.0]), c, a)[0] > 0  # contrato mais barato: custo ao Tesouro
    assert subsidio(v, np.array([14.0]), np.array([12.0]), c, a)[0] < 0  # contrato mais caro: subsídio negativo


def test_subsidio_exemplo_simples():
    # 1 ano de carência, sem amortização, sem desconto relevante: ~ valor × diferença de taxa mensal × 12
    s = subsidio(np.array([1000.0]), np.array([0.0]), np.array([12.68250301]), np.array([12]), np.array([0]))[0]
    assert abs(mensal(np.array([12.68250301]))[0] - 0.01) < 1e-9
    assert abs(s - 1000 * 0.01 * sum(1.01 ** -m for m in range(1, 13))) < 1e-6


def test_nominal():
    assert abs(nominal(np.array([5.0]), np.array([4.0]))[0] - 9.2) < 1e-12
