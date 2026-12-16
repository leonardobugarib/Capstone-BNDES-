"""Testes da T-12: as fórmulas fechadas do valor presente batem com a soma mês a mês."""

import numpy as np
import pytest

from src.fiscal_cost import fator_saldo, mensal, nominal, subsidio


def _forca_bruta(q: float, car: int, amo: int, teto: bool = False) -> float:
    saldo = [1.0] * car + ([1.0] * amo if teto else [1 - (k - 1) / amo for k in range(1, amo + 1)])
    return sum(s * q ** m for m, s in enumerate(saldo, start=1))


def test_fator_saldo_bate_com_soma_mes_a_mes():
    for q in (1 / 1.008, 1 / 1.0005):
        for car, amo in [(0, 1), (0, 60), (12, 48), (36, 120), (3, 0)]:
            for teto in (False, True):
                got = fator_saldo(np.array([q]), np.array([car]), np.array([amo]), teto)[0]
                assert abs(got - _forca_bruta(q, car, amo, teto)) < 1e-9, (q, car, amo, teto)


def test_subsidio_zero_quando_taxas_iguais_e_sinal():
    v, c, a = np.array([100.0]), np.array([12]), np.array([48])
    assert abs(subsidio(v, np.array([10.0]), np.array([10.0]), c, a)[0]) < 1e-12
    assert subsidio(v, np.array([6.0]), np.array([12.0]), c, a)[0] > 0  # contrato mais barato: custo ao Tesouro
    assert subsidio(v, np.array([14.0]), np.array([12.0]), c, a)[0] < 0  # contrato mais caro: subsídio negativo


def test_subsidio_exemplo_simples():
    # 1 ano de carência, sem amortização, sem desconto relevante: ~ valor × diferença de taxa mensal × 12
    s = subsidio(np.array([1000.0]), np.array([0.0]), np.array([12.68250301]), np.array([12]), np.array([0]))[0]
    assert abs(mensal(np.array([12.68250301]))[0] - 0.01) < 1e-9
    assert abs(s - 1000 * 0.01 * sum(1.01 ** -m for m in range(1, 13))) < 1e-6


def test_nominal():
    assert abs(nominal(np.array([5.0]), np.array([4.0]))[0] - 9.2) < 1e-12


# ----------------------------------------------------------------------------- T-12b (D-027)
def _chunk_sintetico():
    """Três contratos de jan/2013: TJLP, TJ462 e TAXA FIXA, com juros de 2% (formato texto da base do BNDES)."""
    import pandas as pd
    return pd.DataFrame({
        "uf": ["SP", "SP", "SP"], "data_da_contratacao": ["2013-01-15"] * 3, "valor_desembolsado_reais": ["1000,00"] * 3,
        "custo_financeiro": ["TJLP", "TJ462", "TAXA FIXA"], "juros": ["2,0", "2,0", "3,0"],
        "prazo_carencia_meses": ["12"] * 3, "prazo_amortizacao_meses": ["48"] * 3,
        "modalidade_de_apoio": ["REEMBOLSÁVEL"] * 3, "natureza_do_cliente": ["PRIVADA"] * 3})


def test_t12b_soma_tj462_e_taxa_fixa():
    """Taxa = indexador + juros (soma); TJ462 = TJLP + 1 p.p.; TAXA FIXA = juros; a composição fica só como comparação."""
    import pandas as pd
    from src.fiscal_cost import TJ462_ADICIONAL, calcula_chunk
    tjlp = 5.0
    tx = pd.DataFrame({"mes": [pd.Timestamp("2013-01-01")], "idx_TJLP": [tjlp], "idx_TJ462": [tjlp + TJ462_ADICIONAL],
                       "idx_SELIC": [7.25], "idx_TAXA FIXA": [0.0], "idx_TLP": [np.nan], "idx_IPCA": [5.5],
                       "b_dpmfi": [10.0], "b_selic": [7.25], "b_ntnb": [np.nan], "fator_2024": [1.0]})
    a = calcula_chunk(_chunk_sintetico(), "teste", tx).reset_index().set_index("indexador")
    assert (a["status"] == "calculado").all()
    taxa = {"TJLP": tjlp + 2.0, "TJ462": tjlp + 1.0 + 2.0, "TAXA FIXA": 3.0}  # soma, não composição
    for ix, r in taxa.items():
        esperado = subsidio(np.array([1000.0]), np.array([r]), np.array([10.0]), np.array([12]), np.array([48]))[0]
        assert abs(a.loc[ix, "subs_dpmfi"] - esperado) < 1e-9, ix
    comp = ((1 + tjlp / 100) * 1.02 - 1) * 100  # composição antiga (D-023): cobra mais, subsídio menor
    assert comp > tjlp + 2.0
    assert a.loc["TJLP", "subs_dpmfi_comp"] < a.loc["TJLP", "subs_dpmfi"]
    assert abs(a.loc["TAXA FIXA", "subs_dpmfi_comp"] - a.loc["TAXA FIXA", "subs_dpmfi"]) < 1e-12  # taxa fixa não muda


def test_boletim_oficial_le_a_tabela_i():
    import pytest
    from src.fiscal_cost import boletim_oficial
    try:
        b = boletim_oficial()
    except FileNotFoundError:
        pytest.skip("Boletim do Tesouro não baixado")
    b = b.set_index("ano")
    assert b.index.min() == 2008 and b.index.max() == 2025
    assert b.loc[2023, "implicito_uniao_bndes"] == 2_003_641_661  # conferido no PDF, p. 4
    assert np.isnan(b.loc[2008, "equalizacao_bndes"])  # "-" na fonte não vira zero


def test_tlp_ntnb_frase_bate_com_a_tabela():
    """Revisão T-13, R-04: 'perto de zero' só vale sem spread; com spread, o texto traz o valor negativo da tabela."""
    from pathlib import Path
    import pandas as pd
    raiz = Path(__file__).resolve().parents[1]
    t = pd.read_csv(raiz / "outputs" / "tables" / "t12_custo_fiscal.csv")
    tlp = t[(t["tabela"] == "por_indexador") & (t["grupo"] == "TLP")].iloc[0]
    txt = (raiz / "outputs" / "tables" / "t12_custo_fiscal.md").read_text(encoding="utf-8")
    assert abs(tlp["semspread_ntnb_bi"]) < 0.1 * abs(tlp["subs_ntnb_bi"])  # sem spread, de fato perto de zero
    valor = f"{abs(tlp['subs_ntnb_bi']):.1f}".replace(".", ",")
    assert f"−R$ {valor} bi" in txt and "**sem o spread**" in txt


def test_exemplo_contrato_mes_a_mes_bate_com_a_formula():
    """R-07 (T-13): o contrato de exemplo refeito mês a mês dá o mesmo valor presente da fórmula fechada."""
    from src.fiscal_cost import CENARIOS, EXEMPLO, exemplo_contrato
    try:
        d, r = exemplo_contrato()
    except FileNotFoundError:
        pytest.skip("taxas mensais não geradas")
    assert len(d) == len(CENARIOS) * (EXEMPLO["car"] + EXEMPLO["amo"])
    for c in CENARIOS:
        assert abs(r[c]["vp_mes_a_mes"] - r[c]["vp_formula"]) < 0.01
        x = d[d["cenario"] == c]
        assert x["saldo_inicio"].iloc[0] == EXEMPLO["valor"] and x["saldo_inicio"].iloc[-1] < EXEMPLO["valor"] / EXEMPLO["amo"] + 1
