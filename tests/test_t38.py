"""Testes da T-38 (subsídio por porte e forma de apoio): classificação, agregação e conferência com a T-12b."""

import numpy as np
import pandas as pd
import pytest


def _chunk(base_forma):
    return pd.DataFrame({
        "uf": ["SP", "BA", "RS", "IE"], "data_da_contratacao": ["2013-01-15"] * 4, "valor_desembolsado_reais": ["1000,00"] * 4,
        "custo_financeiro": ["TJLP"] * 4, "juros": ["2,0"] * 4, "prazo_carencia_meses": ["12"] * 4, "prazo_amortizacao_meses": ["48"] * 4,
        "modalidade_de_apoio": ["REEMBOLSÁVEL"] * 4, "natureza_do_cliente": ["PRIVADA"] * 4,
        "porte_do_cliente": ["GRANDE", "MICRO", "MÉDIA", "PEQUENA"], "forma_de_apoio": base_forma})


def _tx():
    return pd.DataFrame({"mes": [pd.Timestamp("2013-01-01")], "idx_TJLP": [5.0], "idx_TJ462": [6.0], "idx_SELIC": [7.25],
                         "idx_TAXA FIXA": [0.0], "idx_TLP": [np.nan], "idx_IPCA": [5.5], "b_dpmfi": [10.0], "b_selic": [7.25],
                         "b_ntnb": [np.nan], "fator_2024": [1.0]})


def test_porte_e_forma():
    from src.fiscal_cost import forma, porte
    assert list(porte(pd.Series(["GRANDE", "MICRO", "PEQUENA", "MÉDIA", " média ", "", "OUTRO"]))) == \
        ["grande", "mpme", "mpme", "mpme", "mpme", "não informado", "não informado"]
    assert list(forma(pd.Series(["DIRETA", "INDIRETA", "X"]), "nao_automaticas")) == ["direta", "indireta não automática", "não informado"]
    assert list(forma(pd.Series(["INDIRETA", "INDIRETA"]), "indiretas_automaticas")) == ["indireta automática"] * 2


def test_agregacao_nova_nao_muda_o_total():
    """Agregar por porte × forma dá o mesmo subsídio que a agregação da T-12 (só muda o corte)."""
    from src.fiscal_cost import calcula_chunk
    ch = _chunk(["DIRETA", "INDIRETA", "DIRETA", "INDIRETA"])
    a = calcula_chunk(ch, "nao_automaticas", _tx())
    b = calcula_chunk(ch, "nao_automaticas", _tx(), ["ano", "porte", "forma", "publico", "status"]).reset_index()
    assert np.isclose(a["subs_dpmfi"].sum(), b["subs_dpmfi"].sum())
    assert set(zip(b["porte"], b["forma"])) == {("grande", "direta"), ("mpme", "indireta não automática"), ("mpme", "direta")}
    # o default continua com as chaves da T-12 (o agregado `t12_subsidio_agregado.csv` não muda)
    assert list(a.index.names) == ["ano", "uf", "indexador", "publico", "base", "status"]


def test_literatura_cobre_os_seis_grupos():
    from src.t38_subsidio_porte import CLASSES, GRUPOS, LITERATURA
    assert set(LITERATURA) == set(GRUPOS) and len(GRUPOS) == 6
    assert all(c in CLASSES and txt for c, txt in LITERATURA.values())
    # a regra da literatura: MPME indireta automática = positivo; grande direta = nulo
    assert LITERATURA[("mpme", "indireta automática")][0] == "positivo" and LITERATURA[("grande", "direta")][0] == "nulo"


def test_tabela_fecha_e_bate_com_t12b():
    from src.t38_subsidio_porte import AGG, agrega, confere, tabela
    if not AGG.exists():
        pytest.skip("agregado da T-38 não gerado (python -m src.t38_subsidio_porte --refazer)")
    t = tabela(agrega())
    confere(t)  # levanta erro se a soma não bate com a manchete da T-12b
    for per, x in t.groupby("periodo"):
        g = x[x["nivel"] == "grupo"]
        assert abs(g["credito_pct"].sum() - 100) < 1e-6 and abs(g["subsidio_pct"].sum() - 100) < 1e-6, per
        tot = x[x["nivel"] == "total"].iloc[0]
        for nivel in ("porte", "forma"):
            assert np.isclose(x.loc[x["nivel"] == nivel, "subsidio_bi"].sum(), tot["subsidio_bi"])
        assert np.isclose(tot["por_mil"], 1000 * tot["subsidio_bi"] / tot["credito_bi"])
