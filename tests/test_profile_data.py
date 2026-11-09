"""Testes das funções de conferência usadas no perfil dos dados (T-04).

Rodar a partir da raiz do repositório:  python -m pytest tests
"""

import pandas as pd

from src.profile_data import _br, _natureza_grupo, _valid_municipio, to_number


def test_to_number_aceita_virgula_decimal():
    s = pd.Series(["9090000,0", "2,5", "abc", ""])
    out = to_number(s)
    assert out.iloc[0] == 9090000.0
    assert out.iloc[1] == 2.5
    assert out.iloc[2:].isna().all()


def test_municipio_valido_exige_7_digitos_e_uf_existente():
    s = pd.Series(["3550308", "0", "9999999", "1934567", "5300108", "355030"])
    # São Paulo ok; 0 = "SEM MUNICÍPIO"; 9999999 = "DIVERSOS"; 19 não é UF; Brasília ok; 6 dígitos não
    assert _valid_municipio(s).tolist() == [True, False, False, False, True, False]


def test_natureza_separa_privada_e_setor_publico():
    s = pd.Series(["PRIVADA             ", "PÚBLICA INDIRETA",
                   "ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO MUNICIPAL", "----------"])
    assert _natureza_grupo(s).tolist() == [
        "privada", "pública (indireta/empresas públicas)",
        "administração pública direta", "outra/sem informação"]


def test_formato_brasileiro():
    assert _br(1234567.891, 1) == "1.234.567,9"
    assert _br(15.6, 1) == "15,6"
