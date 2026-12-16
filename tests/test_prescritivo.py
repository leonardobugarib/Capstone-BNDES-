"""Testes do modelo prescritivo (T-35, D-029)."""
import numpy as np

from src.prescritivo import ALFA, carrega, politica_otima, politica_populacao, roda


def test_total_conservado():
    g = carrega()
    x, msg = politica_otima(g)
    assert np.isfinite(x).all(), msg
    assert abs(x.sum() - g["credito"].sum()) / g["credito"].sum() < 1e-6


def test_piso_por_habitante_respeitado():
    g = carrega()
    x, _ = politica_otima(g)
    media = g["credito"].sum() / g["pop"].sum()
    assert ((x / g["pop"]) >= ALFA * media * (1 - 1e-6)).all()


def test_otimo_nao_custa_mais_que_hoje():
    g = carrega()
    x, _ = politica_otima(g)
    assert (g["taxa_sub"] * x).sum() <= g["subsidio"].sum() + 1e-6


def test_populacao_iguala_per_capita():
    g = carrega()
    x = politica_populacao(g)
    pc = x / g["pop"]
    assert np.allclose(pc, pc[0])


def test_roda_devolve_tres_tabelas():
    uf, resumo, sens = roda(carrega())
    assert len(uf) == 27 and len(resumo) == 4 and len(sens) == 9
