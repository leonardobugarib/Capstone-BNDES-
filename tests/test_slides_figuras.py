"""Testes das figuras de slide (D-028): contas dos títulos e saída 16:9."""

import numpy as np
import pandas as pd
import pytest


def test_credito_por_habitante_fatias():
    from src.slides_figuras import credito_por_habitante, painel
    try:
        p = painel()
    except FileNotFoundError:
        pytest.skip("painel não gerado")
    uf, r = credito_por_habitante(p)
    assert len(uf) == 27 and len(r) == 5
    assert abs(r["fatia_cred"].sum() - 100) < 1e-9 and abs(r["fatia_pop"].sum() - 100) < 1e-9
    x = p[p["ano"].between(2011, 2023)]
    assert np.isclose(r["cred"].sum(), x["desembolso_real"].sum())


def test_figuras_16_9(tmp_path, monkeypatch):
    import src.slides_figuras as S
    from PIL import Image
    try:
        S.painel()
    except FileNotFoundError:
        pytest.skip("painel não gerado")
    monkeypatch.setattr(S, "OUT", tmp_path)
    S.main()
    arquivos = sorted(f.name for f in tmp_path.glob("slide_*.png"))
    assert arquivos == sorted(f"slide_{n}.png" for n in ["mapa", "eras", "coeficientes", "custo_fases", "desempenho", "regioes"])
    for f in tmp_path.glob("slide_*.png"):
        w, h = Image.open(f).size
        assert abs(w / h - 16 / 9) < 0.01
