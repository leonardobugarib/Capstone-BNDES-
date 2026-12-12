"""Testes da T-33: dados do painel e conferência do JavaScript do painel contra o Python (no Edge, sem internet)."""

import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

EDGE = Path(r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")


@pytest.fixture(scope="module")
def dados():
    from src.t33_painel import dados_painel
    try:
        return dados_painel()
    except FileNotFoundError:
        pytest.skip("insumos da T-12 ou do painel não gerados")


def test_grade_e_cobertura(dados):
    from src.t33_painel import conferencias
    assert len(dados) == 27 * 22 * 3
    dp = dados[dados["cenario"] == "dpmfi"]
    assert dp.loc[dp["ano"] < 2011, "subsidio"].isna().all()  # D-014: sem DPMFi antes de 2011 (vazio, não zero)
    assert dp.loc[dp["ano"] >= 2011, "subsidio"].notna().all()
    conferencias(dados)  # totais 2011–2023 = ranking por UF da T-12


def _esperado(d: pd.DataFrame, cen: str, a0: int, a1: int) -> dict:
    x = d[(d["cenario"] == cen) & d["ano"].between(a0, a1)]
    g = x.groupby("uf").agg(cred=("credito_real", "sum"), pop=("populacao", "mean"), reg=("regiao", "first"))
    top = (g["cred"] / g["pop"]).sort_values(ascending=False).index[:3].tolist()
    r = g.groupby("reg").agg(cred=("cred", "sum"), pop=("pop", "sum"))
    dif = (r["pop"] / r["pop"].sum() * r["cred"].sum() - r["cred"]).to_dict()
    return {"subs_total": float(x["subsidio"].sum()), "top": top, "dif_pop": dif}


def _estado_no_navegador(arquivo: Path, hash_: str, perfil: Path) -> dict:
    out = subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={perfil}",
                          "--host-resolver-rules=MAP * ~NOTFOUND",  # sem internet
                          "--virtual-time-budget=8000", "--dump-dom", arquivo.as_uri() + "#" + hash_],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90).stdout
    m = re.search(r'data-estado="([^"]*)"', out)
    assert m, "o JavaScript do painel não rodou"
    return json.loads(html.unescape(m.group(1)))


@pytest.mark.skipif(not EDGE.exists(), reason="Edge não instalado (teste de navegador)")
@pytest.mark.parametrize("cen,a0,a1", [("dpmfi", 2011, 2023), ("selic", 2018, 2023), ("ntnb", 2002, 2010)])
def test_javascript_bate_com_python(dados, tmp_path, cen, a0, a1):
    from src.t33_painel import geometria, monta_html
    f = tmp_path / "painel.html"
    f.write_text(monta_html(dados, geometria(), "teste"), encoding="utf-8")
    assert f.stat().st_size < 15e6
    e = _estado_no_navegador(f, f"cenario={cen}&de={a0}&ate={a1}&populacao=1", tmp_path / "perfil")
    esp = _esperado(dados, cen, a0, a1)
    assert (e["cen"], e["a0"], e["a1"]) == (cen, a0, a1)
    assert abs(e["subs_total"] - esp["subs_total"]) < 1e3  # R$ (soma de ~bilhões)
    assert e["top"] == esp["top"]
    for r, v in esp["dif_pop"].items():
        assert abs(e["dif_pop"][r] - v) < 1e3
    assert abs(sum(e["dif_pop"].values())) < 1e3  # redistribuir não cria nem some com dinheiro
    shutil.rmtree(tmp_path / "perfil", ignore_errors=True)
