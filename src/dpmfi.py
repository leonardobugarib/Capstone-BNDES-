"""Lê a série do custo médio de emissão da DPMFi no anexo do Relatório Mensal da Dívida (S-008, D-001a).

Por que existe: a D-001a define como cenário principal do custo de oportunidade
o "custo médio das emissões em oferta pública da DPMFi nos últimos 12 meses"
(Tabela 4.2 do texto do Relatório Mensal da Dívida, RMD, do Tesouro Nacional).
Essa série não está nos dados abertos do Tesouro; ela vem na planilha de anexos
do RMD, aba "4.3" (a numeração do anexo não coincide com a do texto do relatório).

O que a série mede, em português simples: a taxa média que o Tesouro pagou nos
títulos que vendeu ao mercado (leilões e Tesouro Direto) nos 12 meses anteriores,
já somando a variação dos indexadores (inflação, Selic). É o "custo de captação"
do governo. Desde jan/2021 o Tesouro calcula esse número com uma metodologia
nova (pondera taxa, indexador e volume de forma uniforme na janela de 12 meses);
antes, a conta era outra. A coluna `metodologia` marca essa troca.

Entrada: o zip mais recente `data/raw/tesouro_rmd_anexo_dez2025_*.zip` (arquivo oficial
do Tesouro, salvo com a data de download no nome).
Saída: `data/processed/dpmfi_custo_medio.csv`, uma linha por mês, com:
- `dpmfi_custo_medio_aa`: custo médio das emissões em oferta pública da DPMFi,
  12 meses, % a.a. (anexo 4.3; começa em dez/2010);
- `ltn_aa`, `ntnf_aa`, `ntnb_aa`, `lft_aa`: o mesmo, por título;
- `metodologia`: "antiga" até dez/2020, "nova" a partir de jan/2021;
- `dpmfi_custo_estoque_12m_aa`: custo médio do ESTOQUE da DPMFi acumulado em 12
  meses (anexo 4.2; começa em dez/2005). Não é o benchmark da D-001a; fica aqui
  só como referência para a discussão do buraco 2002-2010.

Uso: python -m src.dpmfi
"""

from __future__ import annotations

import io
import re
import zipfile

import pandas as pd

from src.profile_data import ROOT, latest

OUT = ROOT / "data" / "processed" / "dpmfi_custo_medio.csv"
MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
         "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}
RE_MES = re.compile(r"^([A-Za-z]{3})/(\d{2})$")
NOVA_METODOLOGIA = pd.Timestamp("2021-01-01")


def _mes(label) -> pd.Timestamp | None:
    """'Jan/21' -> Timestamp('2021-01-01'); devolve None se não for um rótulo de mês."""
    if not isinstance(label, str):
        return None
    m = RE_MES.match(label.strip())
    if not m or m.group(1).lower() not in MESES:
        return None
    return pd.Timestamp(year=2000 + int(m.group(2)), month=MESES[m.group(1).lower()], day=1)


def open_annex() -> tuple[dict[str, list[tuple]], str]:
    """Abre o zip mais recente do anexo e devolve {aba: linhas} e o nome do arquivo."""
    import openpyxl

    path = latest("tesouro_rmd_anexo_dez2025", "zip")
    if path is None:
        raise FileNotFoundError("nenhum data/raw/tesouro_rmd_anexo_dez2025_*.zip; baixe o anexo do RMD")
    with zipfile.ZipFile(path) as z:
        name = [n for n in z.namelist() if n.lower().endswith(".xlsx")][0]
        wb = openpyxl.load_workbook(io.BytesIO(z.read(name)), data_only=True, read_only=True)
    sheets = {ws.title.strip(): list(ws.iter_rows(values_only=True)) for ws in wb.worksheets
              if ws.title.strip() in ("4.2", "4.3")}
    return sheets, f"{path.name} / {name}"


def _row(rows: list[tuple], label: str) -> tuple | None:
    for r in rows:
        if r and isinstance(r[0], str) and r[0].strip().lower() == label.lower():
            return r
    return None


def emissao_12m(rows: list[tuple]) -> pd.DataFrame:
    """Aba 4.3: custo médio das emissões em oferta pública da DPMFi (12 meses).

    Layout da aba: até dez/2020 há uma coluna por mês (rótulo na linha 6);
    de jan/2021 em diante cada mês ocupa três colunas (Taxa média, Variação do
    Indexador, CME) e o rótulo do mês fica na linha 5. Usamos a coluna CME
    (custo médio de emissão), que é o número publicado na Tabela 4.2 do RMD.
    """
    r5, r6 = rows[4], rows[5]
    col_mes: dict[int, pd.Timestamp] = {}
    ultimo_mes_r5 = None
    for j in range(1, len(r6)):
        if j < len(r5) and _mes(r5[j]) is not None:
            ultimo_mes_r5 = _mes(r5[j])
        if _mes(r6[j]) is not None:
            col_mes[j] = _mes(r6[j])
        elif isinstance(r6[j], str) and r6[j].strip().upper() == "CME" and ultimo_mes_r5 is not None:
            col_mes[j] = ultimo_mes_r5
    series = {"dpmfi_custo_medio_aa": "DPMFi", "ltn_aa": "LTN", "ntnf_aa": "NTN-F", "ntnb_aa": "NTN-B", "lft_aa": "LFT"}
    out = {}
    for col, label in series.items():
        r = _row(rows, label)
        if r is None:
            continue
        out[col] = {mes: pd.to_numeric(r[j], errors="coerce") for j, mes in col_mes.items() if j < len(r)}
    df = pd.DataFrame(out).sort_index()
    df.index.name = "mes"
    df["metodologia"] = ["nova" if m >= NOVA_METODOLOGIA else "antiga" for m in df.index]
    return df


def estoque_12m(rows: list[tuple]) -> pd.Series:
    """Aba 4.2: custo médio do estoque da DPMFi acumulado em 12 meses (uma coluna por mês, rótulo na linha 5)."""
    r5 = rows[4]
    r = _row(rows, "DPMFi")
    vals = {_mes(r5[j]): pd.to_numeric(r[j], errors="coerce") for j in range(1, min(len(r5), len(r))) if _mes(r5[j]) is not None}
    s = pd.Series(vals).sort_index()
    s.index.name = "mes"
    return s.rename("dpmfi_custo_estoque_12m_aa")


def load() -> pd.DataFrame:
    """Série mensal completa (emissão + estoque), indexada pelo 1º dia do mês."""
    sheets, _ = open_annex()
    df = emissao_12m(sheets["4.3"]).join(estoque_12m(sheets["4.2"]), how="outer")
    df.index.name = "mes"
    return df


def main() -> None:
    sheets, origem = open_annex()
    df = emissao_12m(sheets["4.3"]).join(estoque_12m(sheets["4.2"]), how="outer")
    df.index.name = "mes"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.round(4).to_csv(OUT, encoding="utf-8")
    em = df["dpmfi_custo_medio_aa"].dropna()
    es = df["dpmfi_custo_estoque_12m_aa"].dropna()
    print(f"origem: {origem}")
    print(f"salvo em {OUT}: {len(df)} meses")
    print(f"custo médio das emissões (anexo 4.3): {em.index.min():%b/%Y} a {em.index.max():%b/%Y}, {len(em)} meses; "
          f"nova metodologia desde {NOVA_METODOLOGIA:%b/%Y}")
    print(f"custo médio do estoque (anexo 4.2):   {es.index.min():%b/%Y} a {es.index.max():%b/%Y}, {len(es)} meses")
    print(em.tail(3).to_string())


if __name__ == "__main__":
    main()
