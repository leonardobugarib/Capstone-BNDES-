"""Testes da fronteira de eficiência (T-36) e da função de reação anticíclica (T-37). DESCRITIVO."""
import numpy as np
import pandas as pd
import pytest

from src.t36_fronteira import PAINEL, QUADRANTES, monta, quadrante, resumo, subsidio_por_mil
from src.t37_anticiclico import ESPECS, RECESSOES, Y, _dummies_ols, estima, leitura, nacional, prepara


@pytest.fixture(scope="module")
def painel():
    return pd.read_csv(PAINEL)


# ----------------------------------------------------------------------------- T-36
def test_fronteira_tem_27_ufs_sem_vazios(painel):
    d = monta(painel)
    assert len(d) == 27 and d.index.is_unique
    assert d[["sub_mil", "cresc_emprego", "cresc_pib"]].notna().all().all()


def test_subsidio_por_mil_bate_com_t12():
    """R$ por mil = 10 × (% do valor): SP na T-12b tem 3,80% → R$ 38,0 por mil."""
    t = pd.read_csv("outputs/tables/t12_custo_fiscal.csv")
    u = t[t["tabela"] == "ranking_uf"].set_index("grupo")
    s = subsidio_por_mil()
    assert np.allclose(s.loc[u.index], 10 * u["taxa_subs_dpmfi_pct"])
    assert "IE" not in s.index


def test_crescimento_e_media_geometrica(painel):
    """Crescimento médio = (emprego 2023 / emprego 2010)^(1/13) − 1."""
    d = monta(painel)
    sp = painel[painel["uf"] == "SP"].set_index("ano")["emprego_formal"]
    esperado = 100 * ((sp[2023] / sp[2010]) ** (1 / 13) - 1)
    assert d.loc["SP", "cresc_emprego"] == pytest.approx(esperado, rel=1e-9)


def test_quadrantes_pela_mediana():
    x = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], index=list("abcde"))
    y = pd.Series([5.0, 1.0, 3.0, 2.0, 4.0], index=list("abcde"))
    q = quadrante(x, y)
    assert q["c"] == "barato e cresce muito"  # exatamente na mediana nos dois eixos: lado "barato" e "cresce muito"
    assert q["d"] == "caro e cresce pouco"
    assert q["a"] == "barato e cresce muito"
    assert set(q) <= set(QUADRANTES)


def test_quadrantes_dividem_ao_meio(painel):
    d = monta(painel)
    caro = d["quad_emprego"].str.startswith("caro").sum()
    assert caro == 13  # 27 UFs: 13 acima da mediana, 14 na mediana ou abaixo
    r = resumo(d)
    assert set(r["firmes"]) <= set(r["ambos"])


# ----------------------------------------------------------------------------- T-37
def test_defasagens_dentro_da_uf(painel):
    d = prepara(painel)
    ac = d[d["uf"] == "AC"].set_index("ano")
    assert ac.loc[2010, "pib_l1"] == pytest.approx(ac.loc[2009, "dlog_pib_real"])
    assert ac.loc[2010, "emp_l2"] == pytest.approx(ac.loc[2008, "dlog_emprego"])
    assert d.groupby("uf")["pib_l1"].apply(lambda s: s.iloc[:2].isna().all()).all()  # 2002 e 2003 sem t−1


def test_dummies_recupera_coeficiente_conhecido():
    """Dado simulado com efeitos fixos de UF e ano: a regressão devolve o coeficiente verdadeiro (−0,7)."""
    rng = np.random.default_rng(0)
    ufs, anos = [f"U{i}" for i in range(10)], list(range(2000, 2015))
    d = pd.DataFrame([(u, a) for u in ufs for a in anos], columns=["uf", "ano"])
    d["x"] = rng.normal(size=len(d))
    fe_u = dict(zip(ufs, rng.normal(size=10)))
    fe_a = dict(zip(anos, rng.normal(size=15)))
    d[Y] = -0.7 * d["x"] + d["uf"].map(fe_u) + d["ano"].map(fe_a) + 0.01 * rng.normal(size=len(d))
    b = _dummies_ols(d, ["x"], ["uf", "ano"], d["uf"].to_numpy())
    assert b[0] == pytest.approx(-0.7, abs=0.01)


def test_estima_e_leitura(painel):
    t = estima(prepara(painel), reps=199, reps_pares=49)
    n_testes = sum(len(e[4]) for e in ESPECS.values())
    assert len(t) == n_testes
    assert (t["ic_inf"] <= t["ic_sup"]).all() and t["p_boot"].between(0, 1).all()
    assert (t.loc[t["espec"] == "t1", "n"] == 27 * 20).all()  # 2004–2023
    assert leitura(t)["veredito"] in {"anticiclico", "prociclico", "sem_reacao_clara"}


def test_nacional_marca_recessoes_com_pib_em_queda(painel):
    n = nacional(painel)
    assert n.loc[list(RECESSOES), "recessao"].all()
    assert (n.loc[list(RECESSOES), "var_pib_volume"] < 0).all()  # a soma do PIB em volume confirma a lista da D-022
    assert n.loc[2003:, "var_desembolso"].notna().all()
