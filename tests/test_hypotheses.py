"""Testes da T-25: Holm, bootstrap generalizado, projeções alternadas e eras."""

import numpy as np
import pandas as pd

from src.hypotheses import boot_p, holm, partial_out, secao_da_divisao
from src.timeline import eras


def _painel(efeito: float, seed: int = 2) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ufs, anos = [f"U{i:02d}" for i in range(27)], range(2006, 2024)
    d = pd.DataFrame([(u, a) for u in ufs for a in anos], columns=["uf", "ano"])
    d["x0"], d["x1"] = rng.normal(size=len(d)), rng.normal(size=len(d))
    d["y"] = efeito * d["x0"] + d["uf"].map(dict(zip(ufs, rng.normal(size=27)))) + rng.normal(size=len(d))
    return d


def test_holm_exemplo_classico():
    p = pd.Series([0.01, 0.04, 0.03, 0.20], index=list("abcd"))
    adj = holm(p)
    assert np.allclose(adj.to_numpy(), [0.04, 0.09, 0.09, 0.20])


def test_boot_coeficiente_unico():
    R = np.array([1.0, 0.0])
    assert boot_p(_painel(0.4), "y", ["x0", "x1"], ["uf", "ano"], R, reps=499) < 0.05
    assert boot_p(_painel(0.0), "y", ["x0", "x1"], ["uf", "ano"], R, reps=499) > 0.05


def test_partial_out_desbalanceado_bate_com_dummies():
    d = _painel(0.4).sample(frac=0.8, random_state=1).reset_index(drop=True)
    z = partial_out(d, ["y", "x0"], ["uf", "ano"])
    b_fwl = (z["x0"] @ z["y"]) / (z["x0"] @ z["x0"])
    X = pd.concat([d[["x0"]], pd.get_dummies(d["uf"], dtype=float), pd.get_dummies(d["ano"], drop_first=True, dtype=float)], axis=1)
    b_ols = np.linalg.lstsq(X.to_numpy(), d["y"].to_numpy(), rcond=None)[0][0]
    assert abs(b_fwl - b_ols) < 1e-8


def test_secoes_cnae():
    assert secao_da_divisao("01") == "A" and secao_da_divisao("33") == "C" and secao_da_divisao("84") == "O"
    assert secao_da_divisao("??") is None


def test_eras_continuas():
    e = eras()
    assert e["inicio"].min() == 2002 and e["fim"].max() == 2023 and len(e) == 7


def test_cempre_salario_t29():
    """T-29 (D-027): CEMPRE completo (27 UFs × 2006–2023), fórmula do IBGE e exemplo conferido na fonte."""
    import pytest
    from src.hypotheses import cempre_uf
    try:
        c = cempre_uf()
    except FileNotFoundError:
        pytest.skip("CEMPRE não baixado (python -m src.download --only ibge_cempre)")
    assert len(c) == 27 * 18 and c["ano"].min() == 2006 and c["ano"].max() == 2023
    # a variável 10143 = salários / assalariado médio / 13 (metodologia do IBGE)
    assert (c["conferencia_ibge"] / c["salario_medio_mensal"] - 1).abs().max() < 1e-3
    ro = c.query("uf == 'RO' and ano == 2023").iloc[0]
    assert ro["salario_medio_mensal"] == 3277.32  # conferido na API do IBGE (T-28)
    assert (c.loc[c["ano"] == 2024 - 1, "quebra_serie_cempre"] == 1).all()
    assert (c.loc[c["ano"] <= 2021, "quebra_serie_cempre"] == 0).all()
    # o primeiro ano de cada UF não tem variação
    assert c.groupby("uf")["dlog_salario"].apply(lambda s: s.isna().sum()).eq(1).all()
