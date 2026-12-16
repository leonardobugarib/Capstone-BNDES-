"""Testes da T-32: validação fora do tempo, modelos simples e bootstrap por UF."""

import numpy as np
import pandas as pd

from src.t32_predicao import TESTE, TREINO, bootstrap_uf, divide, erros, prev_ingenuo, prev_linear


def _painel(seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ufs, anos = [f"U{i:02d}" for i in range(27)], range(TREINO[0], TESTE[1] + 1)
    d = pd.DataFrame([(u, a) for u in ufs for a in anos], columns=["uf", "ano"])
    efeito_uf = d["uf"].map(dict(zip(ufs, rng.normal(0, 2, 27))))
    d["x"] = rng.normal(size=len(d))
    d["y"] = efeito_uf + 1.5 * d["x"] + rng.normal(0, 0.1, len(d))
    return d


def test_fora_do_tempo():
    tr, te = divide(_painel())
    assert tr["ano"].max() == TREINO[1] and te["ano"].min() == TESTE[0]
    assert set(tr["ano"]).isdisjoint(set(te["ano"]))


def test_ingenuo_e_a_media_do_estado_no_treino():
    tr, te = divide(_painel())
    p = prev_ingenuo(tr, te, "y")
    esperado = te["uf"].map(tr.groupby("uf")["y"].mean()).to_numpy()
    assert np.allclose(p, esperado)


def test_linear_com_efeito_fixo_recupera_o_modelo():
    tr, te = divide(_painel())
    p = prev_linear(tr, te, "y", ["x"])
    assert np.abs(p - te["y"]).mean() < 0.15  # ruído de 0,1: o linear com a variável certa quase acerta
    p0 = prev_linear(tr, te, "y", [])
    assert np.abs(p0 - te["y"]).mean() > 0.8  # sem a variável, erra muito mais


def test_bootstrap_modelos_iguais_da_zero():
    tr, te = divide(_painel())
    prev = te[["uf", "ano"]].copy()
    prev["real"] = te["y"].to_numpy()
    for k in "abcd":
        prev[k] = prev_linear(tr, te, "y", ["x"])
    b = bootstrap_uf(prev, reps=199)
    assert np.allclose(b[["dif", "ic_baixo", "ic_alto"]].to_numpy(), 0)
    e = erros(prev)
    assert np.allclose(e["mae"], e.loc["a", "mae"])


def test_bootstrap_detecta_modelo_melhor():
    tr, te = divide(_painel())
    prev = te[["uf", "ano"]].copy()
    prev["real"] = te["y"].to_numpy()
    prev["a"] = prev_ingenuo(tr, te, "y")
    prev["b"] = prev_linear(tr, te, "y", [])
    prev["c"] = prev_linear(tr, te, "y", ["x"])
    prev["d"] = prev["c"]
    b = bootstrap_uf(prev, reps=499).set_index(["comparacao", "metrica"])
    assert b.loc[("c − b", "mae"), "ic_alto"] < 0  # (c) tem a variável certa: erra menos, com intervalo abaixo de zero


def test_resumo_separa_mae_e_rmse():
    """Revisão T-13, R-09: o resumo do emprego cita o RMSE quando a conclusão muda de métrica."""
    from pathlib import Path
    txt = (Path(__file__).resolve().parents[1] / "outputs" / "tables" / "t32_desempenho.md").read_text(encoding="utf-8")
    linha = next(l for l in txt.splitlines() if l.startswith("- **Emprego formal:**"))
    assert "pelo MAE" in linha and "Pelo RMSE" in linha


def test_bootstrap_por_ano_e_mais_largo_ou_igual_com_choque_comum():
    """R-12 (T-13): o bootstrap aceita sortear anos; um choque comum a todos os estados alarga o intervalo."""
    rng = np.random.default_rng(1)
    linhas = []
    for ano in range(2017, 2024):
        choque = rng.normal(0, 3)
        for uf in [f"U{i}" for i in range(27)]:
            real = rng.normal(0, 1) + choque
            linhas.append({"uf": uf, "ano": ano, "real": real, "a": 0.0, "b": rng.normal(0, 1), "c": rng.normal(0, 1) + 0.5 * choque, "d": 0.0})
    prev = pd.DataFrame(linhas)
    bu = bootstrap_uf(prev, reps=499).set_index(["comparacao", "metrica"]).loc[("c − b", "mae")]
    ba = bootstrap_uf(prev, reps=499, grupo="ano").set_index(["comparacao", "metrica"]).loc[("c − b", "mae")]
    assert abs(bu["dif"] - ba["dif"]) < 1e-12
    assert (ba["ic_alto"] - ba["ic_baixo"]) > (bu["ic_alto"] - bu["ic_baixo"])
