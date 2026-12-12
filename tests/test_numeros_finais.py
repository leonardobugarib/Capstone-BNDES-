"""Teste dos números finais: todo número tem origem e os principais batem com as tabelas."""

import pandas as pd
import pytest


def test_numeros_finais_tem_origem_e_batem(tmp_path, monkeypatch):
    import src.numeros_finais as N
    monkeypatch.setattr(N, "OUT", tmp_path / "numeros_finais.md")
    try:
        N.main()
    except FileNotFoundError:
        pytest.skip("tabelas de saída não geradas")
    txt = (tmp_path / "numeros_finais.md").read_text(encoding="utf-8")
    linhas = [l for l in txt.splitlines() if l.startswith("| ") and not l.startswith("| Número")]
    assert len(linhas) > 40
    assert all(l.rstrip().split("|")[-2].strip() for l in linhas)  # coluna de origem preenchida
    t = pd.read_csv(N.TAB / "t25_coeficientes.csv")
    n = int((t["tipo"] == "familia_holm").sum())
    assert f"| Testes na família de Holm | {n} |" in txt
