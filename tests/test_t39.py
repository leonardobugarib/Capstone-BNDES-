"""Testes da T-39 (crédito direto × indireto automático por município): bootstrap, de-para, estimador, regra de leitura e saídas."""

import numpy as np
import pandas as pd
import pytest

from src.t39_direto_indireto import (DIRETO, INDIRETO, GRUPO_PRODUTO, MARCA, OUT_CSV, OUT_MD, TIPOS, YS, direcao, estima, holm,
                                     passa, titulo, wild_bootstrap_rapido)


def test_bootstrap_rapido_igual_ao_original():
    """A conta por grupo dá exatamente o p da função usada na T-10, T-11 e T-25 (mesmos sorteios)."""
    from src.hypotheses import wild_bootstrap
    rng = np.random.default_rng(3)
    N, K, G = 1500, 10, 27
    gid = rng.integers(0, G, N)
    X = rng.normal(size=(N, K))
    Y = 0.05 * X @ rng.normal(size=K) + rng.normal(size=N) + rng.normal(size=G)[gid]
    for R in (np.r_[np.ones(5), np.zeros(5)], np.r_[np.zeros(5), np.ones(5)]):
        assert wild_bootstrap_rapido(Y, X, gid, R, 499) == wild_bootstrap(Y, X, gid, R, 499)


def test_todo_produto_elegivel_tem_grupo():
    from src.reconcile import ELEGIVEL, PRODUTO_CATEGORIA
    elegiveis = {p for p, c in PRODUTO_CATEGORIA.items() if c == ELEGIVEL}
    assert elegiveis == set(GRUPO_PRODUTO)
    assert GRUPO_PRODUTO["BNDES FINEM"] == DIRETO
    assert {GRUPO_PRODUTO[p] for p in ("BNDES FINAME", "BNDES AUTOMÁTICO", "CARTÃO BNDES")} == {INDIRETO}


def _painel_simulado(b_dir: float, b_ind: float, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    linhas = []
    for m in range(300):
        uf = m % 27
        fe = rng.normal()
        for a in range(2006, 2016):
            linhas.append({"mun7": m, "uf_cod": 11 + uf, "ano": a, "fe": fe})
    d = pd.DataFrame(linhas)
    d["uf_ano"] = d["uf_cod"] * 10_000 + d["ano"]
    choque_uf_ano = d.groupby("uf_ano")["ano"].transform(lambda s: rng.normal())
    y = d["fe"] + choque_uf_ano + rng.normal(scale=0.05, size=len(d))
    for t, b in ((DIRETO, b_dir), (INDIRETO, b_ind)):
        for k in range(5):
            d[f"{t}_l{k}"] = rng.exponential(size=len(d))
            y = y + b / 5 * d[f"{t}_l{k}"]
    d["dlog_emprego"] = y
    return d


def test_estimador_recupera_coeficientes_conhecidos():
    """Soma das defasagens de cada tipo, com efeitos fixos de município e de UF × ano: recupera −0,2 e +0,5."""
    r = {x["tipo"]: x for x in estima(_painel_simulado(-0.2, 0.5), "dlog_emprego", 99)}
    assert r[DIRETO]["b"] == pytest.approx(-0.2, abs=0.02)
    assert r[INDIRETO]["b"] == pytest.approx(0.5, abs=0.02)
    assert r[INDIRETO]["p_boot"] < 0.05


def _tab(p_ind: float, p_dir: float, b_ind: float = 0.01) -> pd.DataFrame:
    linhas = []
    for y in YS:
        linhas += [{"grupo": "Todos os municípios", "y": y, "tipo": INDIRETO, "b": b_ind, "p_holm": p_ind},
                   {"grupo": "Todos os municípios", "y": y, "tipo": DIRETO, "b": 0.01, "p_holm": p_dir}]
    return pd.DataFrame(linhas)


def test_regra_de_leitura():
    """Há direção só se o indireto passa (positivo) e o direto não."""
    assert all(direcao(_tab(0.01, 0.50)).values())
    assert not any(direcao(_tab(0.01, 0.01)).values())       # os dois passam: sem direção
    assert not any(direcao(_tab(0.50, 0.50)).values())       # nenhum passa
    assert not any(direcao(_tab(0.01, 0.50, -0.01)).values())  # indireto passa com sinal contrário: não conta
    assert titulo(_tab(0.50, 0.50)).startswith("Nenhum dos dois")
    assert titulo(_tab(0.01, 0.50)).startswith("O crédito indireto anda junto com o emprego")


@pytest.mark.skipif(not OUT_CSV.exists(), reason="rode python -m src.t39_direto_indireto")
def test_saidas_consistentes():
    t = pd.read_csv(OUT_CSV)
    assert len(t) == 32 and set(t["tipo"]) == set(TIPOS)
    assert np.allclose(t["p_holm"], holm(t["p_boot"]))
    assert t.apply(passa, axis=1).sum() == (t["p_holm"].lt(0.05) & t["b"].gt(0)).sum()
    txt = OUT_MD.read_text(encoding="utf-8")
    pre = txt.split(MARCA)[0]
    assert '"Há direção se o indireto passar em Holm e o direto não."' in "\n".join(pre.splitlines()[:4])  # a regra fica no topo
    assert txt.count(MARCA) == 1
