"""Testes da T-10: o wild cluster bootstrap rejeita quando há efeito e não rejeita quando não há."""

import numpy as np
import pandas as pd

from src.analysis import demean2, wild_bootstrap_soma


def _painel(efeito: float, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ufs, anos = [f"U{i:02d}" for i in range(27)], range(2006, 2024)
    d = pd.DataFrame([(u, a) for u in ufs for a in anos], columns=["uf", "ano"])
    d["x0"], d["x1"] = rng.normal(size=len(d)), rng.normal(size=len(d))
    choque_uf = d["uf"].map(dict(zip(ufs, rng.normal(size=27))))
    d["y"] = efeito * (d["x0"] + d["x1"]) + choque_uf + rng.normal(size=len(d))
    return d


def test_bootstrap_detecta_efeito():
    assert wild_bootstrap_soma(_painel(0.5), "y", ["x0", "x1"], reps=499) < 0.05


def test_bootstrap_sem_efeito_nao_rejeita():
    assert wild_bootstrap_soma(_painel(0.0), "y", ["x0", "x1"], reps=499) > 0.05


def test_demean2_zera_medias():
    d = demean2(_painel(0.0), ["y"])
    assert abs(d.groupby("uf")["y"].mean()).max() < 1e-10
    assert abs(d.groupby("ano")["y"].mean()).max() < 1e-10
