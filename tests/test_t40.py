"""Testes da T-40 (prescritivo sob incerteza sobre os coeficientes da T-39)."""

import numpy as np
import pandas as pd
import pytest

from src import t40_retorno as t40


def test_cvar_media_dos_piores():
    g = np.arange(100, dtype=float)          # 0..99; os 10% piores são 0..9
    assert t40.cvar(g) == pytest.approx(4.5)


def test_cvar_sem_incerteza_igual_a_media():
    """Se todos os cenários são iguais, a solução CVaR tem o mesmo valor da solução pela média."""
    xo = np.array([10.0, 10.0, 10.0, 10.0])
    s = np.array([0.13, 0.10, 0.13, 0.10])
    ind = np.array([0.0, 1.0, 0.0, 1.0])
    g = np.array([0.1, 0.5, 0.2, 0.3])
    x_m, v_m = t40.resolve_media(g, xo, s, ind)
    x_c, v_c = t40.resolve_cvar(np.tile(g, (50, 1)), xo, s, ind)
    assert v_c == pytest.approx(v_m, rel=1e-6)
    assert g @ (x_c - xo) == pytest.approx(v_m, rel=1e-6)


def test_cvar_evita_celula_arriscada():
    """Duas células com a mesma média; a de efeito incerto deve receber menos na solução CVaR."""
    rng = np.random.default_rng(0)
    xo = np.array([10.0, 10.0, 10.0])
    s = np.array([0.10, 0.10, 0.10])
    ind = np.array([1.0, 1.0, 1.0])
    G = np.column_stack([np.full(2000, 1.0), rng.normal(1.0, 3.0, 2000), np.zeros(2000)])
    x, _ = t40.resolve_cvar(G, xo, s, ind)
    assert x[0] > x[1]


@pytest.mark.skipif(not t40.F_AVAL.exists(), reason="rode python -m src.t40_retorno antes")
def test_solucoes_respeitam_restricoes():
    a = pd.read_csv(t40.F_AVAL)
    cel = pd.read_csv(t40.F_CEL)
    s = t40.taxas_subsidio()
    p = t40.problema(pd.read_csv(t40.F_COEF), cel, s)
    for _, r in a.iterrows():
        x = np.array([r[f"x_{rg}_{tp}"] for rg, tp in t40.CELULAS])
        assert x.sum() == pytest.approx(p["xo"].sum(), rel=1e-9)
        assert (x >= 0.5 * p["xo"] - 1e-6).all() and (x <= 1.5 * p["xo"] + 1e-6).all()
        assert x @ p["ind"] >= p["xo"] @ p["ind"] - 1e-6
        assert x @ p["s"] <= p["xo"] @ p["s"] + 1e-6


@pytest.mark.skipif(not t40.F_COEF.exists(), reason="rode python -m src.t40_retorno antes")
def test_coeficientes_batem_com_t39():
    assert t40.confere_t39(pd.read_csv(t40.F_COEF)) < 1e-9


def test_regra_de_leitura():
    base = {"objetivo": "pib", "solucao": "cvar"}
    ok = pd.DataFrame([{**base, "pib_p_ganho": 0.95, "pib_cvar": 0.0}])
    nao_p = pd.DataFrame([{**base, "pib_p_ganho": 0.89, "pib_cvar": 1.0}])
    nao_c = pd.DataFrame([{**base, "pib_p_ganho": 0.99, "pib_cvar": -0.01}])
    assert t40.passa_regra(ok, "pib")
    assert not t40.passa_regra(nao_p, "pib")
    assert not t40.passa_regra(nao_c, "pib")


def test_registro_previo_preservado():
    txt = t40.OUT_MD.read_text(encoding="utf-8")
    topo = "\n".join(txt.splitlines()[:5])
    assert "A divisão CVaR vira recomendação só se, em 10.000 cenários novos, ganhar da divisão atual em pelo menos 90% deles" in topo
    assert txt.count(t40.MARCA) == 1
