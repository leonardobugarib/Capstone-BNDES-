"""Monta a tabela mensal de taxas de juros (T-19): `data/processed/taxas_mensais.csv`.

Por que existe: o subsídio de cada operação (D-001) compara a taxa do contrato
com um custo de oportunidade. A D-001a manda calcular três cenários (DPMFi,
Selic e NTN-B) sempre juntos. Este script junta num só arquivo mensal tudo
que já foi baixado em `data/raw/`:

- `selic_aa`: Selic acumulada no mês (SGS 4390), anualizada;
- `tjlp_aa`: TJLP (SGS 256), % a.a.;
- `tlp_real_aa`: SGS 27572, série que começa em jan/2018 e bate com a NTN-B de
  5 anos (nome oficial ainda a confirmar, S-009);
- `ipca_mensal`: IPCA (SGS 433), variação % no mês;
- `ntnb_5a_real_aa`: taxa real da NTN-B com prazo de 5 anos, interpolada
  entre os vencimentos do Tesouro Direto e tirada a média do mês (S-010);
- `dpmfi_custo_medio_aa`: custo médio das emissões em oferta pública da DPMFi
  nos últimos 12 meses (S-008, anexo 4.3 do Relatório Mensal da Dívida, lido
  por `src/dpmfi.py`). Começa em dez/2010; vazio antes disso;
- `dpmfi_metodologia`: "antiga" até dez/2020 e "nova" a partir de jan/2021,
  quando o Tesouro trocou a forma de calcular esse custo;
- `ipca_esperado_12m`: mediana do Focus (BCB) para o IPCA dos 12 meses seguintes,
  média do mês (D-023). Converte taxas reais (TLP, IPCA, NTN-B) em nominais.

Interpolar = quando não existe um título que vence exatamente em 5 anos,
pega-se o título que vence um pouco antes e o que vence um pouco depois e
calcula-se a taxa no meio do caminho, proporcional ao prazo.

Uso: python -m src.rates
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.dpmfi import load as dpmfi_load
from src.profile_data import ROOT, latest

OUT = ROOT / "data" / "processed" / "taxas_mensais.csv"
PRAZO_ANOS = 5.0


def sgs(prefix: str) -> pd.Series:
    """Série do BCB salva em JSON -> Series mensal indexada pelo 1º dia do mês."""
    path = latest(prefix, "json")
    d = pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))
    d["data"] = pd.to_datetime(d["data"], dayfirst=True).dt.to_period("M").dt.to_timestamp()
    return pd.to_numeric(d["valor"], errors="coerce").groupby(d["data"]).last()


def ntnb_5_anos() -> pd.Series:
    """Taxa real (% a.a.) da NTN-B de 5 anos, média mensal, interpolada por prazo."""
    path = latest("tesouro_direto_precos_taxas", "csv")
    d = pd.read_csv(path, sep=";", encoding="latin-1", dtype=str)
    d = d[d["Tipo Titulo"].isin(["Tesouro IPCA+", "Tesouro IPCA+ com Juros Semestrais"])].copy()
    d["base"] = pd.to_datetime(d["Data Base"], dayfirst=True)
    d["venc"] = pd.to_datetime(d["Data Vencimento"], dayfirst=True)
    d["taxa"] = pd.to_numeric(d["Taxa Compra Manha"].str.replace(",", ".", regex=False), errors="coerce")
    d["prazo"] = (d["venc"] - d["base"]).dt.days / 365.25
    d = d.dropna(subset=["taxa"])
    d = d[(d["prazo"] > 0.25) & (d["taxa"] > 0)]

    def interp(g: pd.DataFrame) -> float:
        g = g.sort_values("prazo")
        if g["prazo"].min() > PRAZO_ANOS or g["prazo"].max() < PRAZO_ANOS:
            return np.nan  # sem título dos dois lados: não extrapola
        return float(np.interp(PRAZO_ANOS, g["prazo"].values, g["taxa"].values))

    diario = d.groupby("base").apply(interp, include_groups=False)
    mensal = diario.groupby(diario.index.to_period("M").to_timestamp()).mean()
    return mensal.rename("ntnb_5a_real_aa")


def focus_ipca_12m() -> pd.Series:
    """Focus: mediana diária da expectativa de IPCA 12 meses à frente -> média do mês (% a.a.)."""
    path = latest("bcb_focus_ipca_12m", "json")
    d = pd.DataFrame(json.loads(path.read_text(encoding="utf-8"))["value"])
    d = d[(d["Indicador"] == "IPCA") & (d["Suavizada"] == "S") & (d["baseCalculo"] == 0)]
    mes = pd.to_datetime(d["Data"]).dt.to_period("M").dt.to_timestamp()
    return pd.to_numeric(d["Mediana"], errors="coerce").groupby(mes).mean().rename("ipca_esperado_12m")


def main() -> None:
    selic_m = sgs("bcb_selic_mensal")
    tab = pd.DataFrame({
        "selic_aa": ((1 + selic_m / 100) ** 12 - 1) * 100,
        "selic_mensal": selic_m,
        "tjlp_aa": sgs("bcb_tjlp"),
        "tlp_real_aa": sgs("bcb_tlp_27572"),
        "ipca_mensal": sgs("bcb_ipca_mensal"),
    })
    tab = tab.join(ntnb_5_anos(), how="outer")
    dpmfi = dpmfi_load()[["dpmfi_custo_medio_aa", "metodologia"]].rename(columns={"metodologia": "dpmfi_metodologia"})
    dpmfi = dpmfi.dropna(subset=["dpmfi_custo_medio_aa"])  # S-008: só existe a partir de dez/2010
    tab = tab.join(dpmfi, how="outer")
    tab = tab.join(focus_ipca_12m(), how="outer")
    tab = tab[(tab.index >= "2000-01-01")].sort_index()
    tab = tab.round(4)
    tab.index.name = "mes"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tab.to_csv(OUT, encoding="utf-8")
    cob = tab.notna().groupby(tab.index.year).mean().round(2)
    print(f"salvo em {OUT}: {len(tab)} meses, {tab.index.min().date()} a {tab.index.max().date()}")
    print("cobertura por ano (fração de meses com valor): NTN-B 5a | DPMFi")
    print(cob[["ntnb_5a_real_aa", "dpmfi_custo_medio_aa"]].to_string())


if __name__ == "__main__":
    main()
