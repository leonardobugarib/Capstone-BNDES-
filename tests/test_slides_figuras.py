"""Testes das figuras de slide (D-028): contas, formato da figura e títulos gravados para o HTML."""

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


def test_figuras_formato_e_titulos(tmp_path, monkeypatch):
    import json
    import src.estilo as E
    import src.slides_figuras as S
    from PIL import Image
    try:
        S.painel()
    except FileNotFoundError:
        pytest.skip("painel não gerado")
    monkeypatch.setattr(S, "OUT", tmp_path)
    monkeypatch.setattr(E, "TEXTOS", tmp_path / "textos.json")
    S.main()
    nomes = ["mapa", "eras", "coeficientes", "custo_fases", "desempenho", "regioes"]
    assert sorted(f.name for f in tmp_path.glob("slide_*.png")) == sorted(f"slide_{n}.png" for n in nomes)
    for f in tmp_path.glob("slide_*.png"):
        w, h = Image.open(f).size
        assert abs(w / h - E.TAM[0] / E.TAM[1]) < 0.01
    textos = json.loads((tmp_path / "textos.json").read_text(encoding="utf-8"))
    for n in nomes:  # o título sai da imagem e vai para o HTML: tem de existir e não pode trazer a barra do matplotlib
        assert textos[n]["titulo"] and r"\$" not in textos[n]["titulo"] and textos[n]["fonte"]
