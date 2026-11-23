"""Testes da T-05: leitura do de-para do BNDES e conversão CNAE 1.0 -> 2.0."""

import pandas as pd

from src.merge_bases import _expand_codes, converte_cnae95, norm


def test_expand_codes_intervalo_e_lista():
    assert _expand_codes("A01 a A03") == ["01", "02", "03"]
    assert _expand_codes("H492 e H493") == ["49"]
    assert _expand_codes("L68, M69 e N82") == ["68", "69", "82"]
    assert _expand_codes("H49 (restante)") == ["49"]


def test_norm_tira_acento():
    assert norm(" São  Paulo ") == "SAO PAULO"


def test_conversao_preserva_soma_e_usa_fallback():
    dados = pd.DataFrame({"ano": 2003, "uf": "SP", "natureza": "privada",
                          "cnae95_classe": ["15113", "15999", "99999"], "vinculos_ativos": [100.0, 50.0, 10.0]})
    p_cls = pd.DataFrame({"cnae95_classe": ["15113", "15113"], "cnae20_divisao": ["10", "11"], "peso": [0.8, 0.2]})
    p_div = pd.DataFrame({"cnae95_div": ["15"], "cnae20_divisao": ["10"], "peso": [1.0]})
    out, rep = converte_cnae95(dados, p_cls, p_div)
    s = out.set_index("cnae20_divisao")["vinculos_ativos"]
    assert s["10"] == 80 + 50  # 80% da classe 15113 + a classe 15999 pela divisão 15
    assert s["11"] == 20
    assert s["??"] == 10  # sem peso nenhum: fica marcado, não some
    assert rep["soma_preservada"]
