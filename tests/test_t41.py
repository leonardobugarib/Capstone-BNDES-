"""Testes da T-41 (previsão do emprego por setor e estado)."""

import numpy as np
import pandas as pd
import pytest

from src import t41_setor_preditivo as t41


def _boot(dif, lo, hi, comp="d − b", met="mae"):
    return pd.DataFrame([{"comparacao": comp, "metrica": met, "dif": dif, "ic_baixo": lo, "ic_alto": hi}])


def test_regra_de_leitura():
    assert t41.passa(_boot(-0.3, -0.6, -0.01), "d − b")
    assert not t41.passa(_boot(-0.3, -0.6, 0.01), "d − b")
    assert not t41.passa(_boot(0.1, 0.05, 0.2), "d − b")


def test_linear_recupera_coeficiente():
    """Com efeito fixo por célula e y = 2x + ruído, o linear prevê bem fora da amostra."""
    rng = np.random.default_rng(1)
    n = 400
    d = pd.DataFrame({"uf_setor": np.repeat([f"c{i}" for i in range(20)], n // 20), "x": rng.normal(size=n)})
    alfa = d["uf_setor"].map({f"c{i}": i for i in range(20)})
    d[t41.Y] = alfa + 2 * d["x"] + rng.normal(scale=0.01, size=n)
    tr, te = d.iloc[::2], d.iloc[1::2]
    prev = t41.prev_linear(tr, te, ["x"])
    assert np.abs(prev - te[t41.Y]).max() < 0.1


def test_bootstrap_sinal():
    """Se um modelo é sempre melhor, a diferença e o intervalo ficam abaixo de zero."""
    rng = np.random.default_rng(2)
    prev = pd.DataFrame({"uf": np.repeat(list("ABCDE"), 50), "real": rng.normal(size=250)})
    for k in t41.MODELOS:
        prev[k] = prev["real"] + rng.normal(scale=1.0, size=250)
    prev["d"] = prev["real"] + rng.normal(scale=0.1, size=250)
    b = t41.bootstrap_uf(prev, 499)
    r = b[(b.comparacao == "d − b") & (b.metrica == "mae")].iloc[0]
    assert r["dif"] < 0 and r["ic_alto"] < 0


def test_registro_previo_preservado():
    import subprocess
    antes = subprocess.run(["git", "show", "2d2762e:outputs/tables/t41_setor_preditivo.md"], capture_output=True,
                           cwd=t41.ROOT).stdout.decode("utf-8").replace("\r\n", "\n")
    if not antes:
        pytest.skip("sem histórico do git")
    agora = t41.OUT_MD.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert antes.split(t41.MARCA)[0] == agora.split(t41.MARCA)[0]
    assert agora.count(t41.MARCA) == 1


@pytest.mark.skipif(not t41.OUT_SETOR.exists(), reason="rode python -m src.t41_setor_preditivo antes")
def test_saidas_coerentes():
    s = pd.read_csv(t41.OUT_SETOR)
    assert len(s) == len(set(s["setor"]))
    assert (s["n"] > 0).all()
