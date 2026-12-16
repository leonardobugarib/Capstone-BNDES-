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


def test_ponte_com_a_manchete_da_t12_fecha():
    """Revisão T-13, R-08: manchete da T-12 = contratos com UF `IE` + contratos com UF; o modelo parte da segunda parcela."""
    import pandas as pd
    from src.prescritivo import PERIODO, ROOT, TAB
    a = pd.read_csv(ROOT / "data" / "processed" / "t12_subsidio_agregado.csv")
    a = a[~a["publico"] & a["status"].eq("calculado") & a["ano"].between(*PERIODO)]
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    man = t.loc[(t["tabela"] == "manchete_2011_2023") & (t["grupo"] == "DPMFi (principal)"), "subs_dpmfi_bi"].iloc[0] * 1e9
    ie = a.loc[a["uf"] == "IE", "subs_dpmfi"].sum()
    assert abs(man - (ie + a.loc[a["uf"] != "IE", "subs_dpmfi"].sum())) < 1e3
    assert abs(carrega()["subsidio"].sum() - (man - ie)) < 1e3  # menos de R$ 1 mil de diferença
