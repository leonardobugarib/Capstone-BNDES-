"""Testes da T-11: o estimador por município (projeções alternadas) bate com o PanelOLS da T-10; regra do veredito."""

import numpy as np
import pandas as pd

from src.analysis import soma, twfe
from src.robustness import estima_mun, veredito


def _painel(seed: int = 3) -> pd.DataFrame:
    """Painel de 'municípios' dentro de 'UFs', com um município que entra depois (desbalanceado)."""
    rng = np.random.default_rng(seed)
    linhas = [(uf, uf * 100 + m, a) for uf in range(27) for m in range(4) for a in range(2006, 2024)]
    d = pd.DataFrame(linhas, columns=["uf_cod", "mun7", "ano"])
    d = d[~((d["mun7"] == 101) & (d["ano"] < 2010))].reset_index(drop=True)
    for k in range(5):
        d[f"x{k}"] = rng.normal(size=len(d))
    d["y"] = 0.3 * d["x0"] - 0.1 * d["x2"] + d["mun7"] % 7 * 0.2 + d["ano"] * 0.01 + rng.normal(size=len(d))
    return d


def test_estima_mun_igual_ao_panelols():
    d = _painel()
    xs = [f"x{k}" for k in range(5)]
    r = estima_mun(d, "y", xs, reps=99)
    ref = twfe(d.rename(columns={"mun7": "uf", "uf": "_"}), "y", xs)
    s = soma(ref, xs, d["mun7"].nunique())
    assert abs(r["b"] - s["b"]) < 1e-8
    assert abs(r["b"] - 0.2) < 0.1


def test_veredito():
    ref = pd.Series({"b": 0.001, "p_boot": 0.5})
    assert veredito(pd.Series({"b": 0.002, "p_boot": 0.4}), ref) == "não muda"
    assert veredito(pd.Series({"b": 0.010, "p_boot": 0.01}), ref).startswith("**muda**: passa")
    assert veredito(pd.Series({"b": -0.010, "p_boot": 0.08}), ref).startswith("**muda**: o sinal")
    assert veredito(pd.Series({"b": -0.010, "p_boot": 0.30}), ref) == "não muda"
