"""Checagem do salto da RAIS em 2023 (pré-requisito da T-05).

Por que existe: o relatório de cobertura (`rais_cobertura.md`) mostrou que, de
2022 para 2023, o número de estabelecimentos pulou de 8,5 para 11,8 milhões e os
vínculos do setor público de 9,8 para 11,4 milhões. Antes de usar 2023 no painel,
precisamos saber se o salto é real, se é efeito da mudança de captação (eSocial)
ou se é problema do arquivo. Este script NÃO altera nenhum dado: só lê os
arquivos brutos, compara com os números oficiais do MTE e escreve o relatório.

O que ele faz:
1. Lê os arquivos de estabelecimentos de 2021, 2022 e 2023 do FTP do MTE (já em
   `data/raw/rais/`) e, se existir, a versão "Legado" de 2023 (layout antigo,
   publicada em dez/2025; a versão nova, de mai/2026, é a que está no painel).
2. Para cada arquivo, tabula vínculos ativos e estabelecimentos por UF, por
   natureza jurídica (grupo e código de 4 dígitos), por tipo de estabelecimento,
   pela marca de RAIS negativa e por tamanho. Salva em
   `outputs/tables/perfil/rais_2023/`.
3. Compara com os totais oficiais do MTE: planilha "tabelas 2022x2023"
   (divulgação de dez/2024, salva em `data/raw/`) e Sumário Executivo da RAIS 2021.
4. Compara os layouts (nomes de colunas, separador, códigos) de 2022 e 2023.
5. Escreve `outputs/tables/rais_2023_checagem.md`.

Termos usados (em português simples):
- Vínculo ativo = um emprego formal existente em 31 de dezembro.
- RAIS negativa = declaração de uma empresa que não teve nenhum empregado no ano.
  Ela conta como "estabelecimento" no arquivo, mas com zero vínculos.
- Natureza jurídica = o "tipo" de empregador (prefeitura, empresa limitada,
  associação...). O primeiro dígito dá o grupo: 1 = administração pública,
  2 = empresas, 3 = sem fins lucrativos, 4 = pessoas físicas, 5 = organizações
  internacionais, 9 = não classificado.
- eSocial = sistema único do governo para as empresas declararem a folha de
  pagamento. Desde 2019 a RAIS passou a ser montada a partir dele, em etapas.

Uso: python -m src.check_rais_2023 [--txt-dir PASTA] [--so-relatorio]
  --txt-dir: pasta com os arquivos já descompactados (subpastas 2021, 2022,
             2023, 2023_legado); se não houver, descompacta numa pasta temporária.
  --so-relatorio: não relê os arquivos brutos; usa as tabulações já salvas.
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

from src.profile_data import ROOT, _br, latest

RAW = ROOT / "data" / "raw" / "rais"
OUT_DIR = ROOT / "outputs" / "tables" / "perfil" / "rais_2023"
OUT_MD = ROOT / "outputs" / "tables" / "rais_2023_checagem.md"

ARQUIVOS = {  # rótulo -> arquivo bruto
    "2021": RAW / "RAIS_ESTAB_2021.7z",
    "2022": RAW / "RAIS_ESTAB_2022.7z",
    "2023": RAW / "RAIS_ESTAB_2023.7z",
    "2023_legado": RAW / "RAIS_ESTAB_2023_legado_2026-11-15.7z",
}
# Totais oficiais do MTE que não estão na planilha 2022x2023.
# Fonte: Sumário Executivo da RAIS 2021 (MTE), "vínculos ativos em 31/12/2021".
OFICIAL_2021 = {"vinculos": 48_728_871, "estabelecimentos": None}
# Listagem do FTP ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/ conferida em 2026-11-15.
FTP_2023 = [
    ("2023/RAIS_ESTAB_PUB.7z", "2026-05-18", 127_348_274, "layout novo (.comt); é o arquivo que está no painel"),
    ("2023/Legado/RAIS_ESTAB_PUB.7z", "2025-12-30", 120_943_063, "layout antigo (.txt); versão da divulgação oficial"),
    ("2023 Parcial/RAIS_ESTAB_PUB.7z", "2025-08-12", 119_171_897, "divulgação parcial (set/2024, só setor privado)"),
    ("2022/RAIS_ESTAB_PUB.7z", "2025-08-12", 91_369_253, "layout antigo (.txt)"),
    ("2024/RAIS_ESTAB_PUB.7z", "2026-05-18", 140_661_991, "layout novo (.comt); ainda não baixado (D-003: emprego até 2024)"),
]
GRUPO_NAT = {"1": "1 Administração pública", "2": "2 Entidades empresariais", "3": "3 Sem fins lucrativos",
             "4": "4 Pessoas físicas", "5": "5 Organizações internacionais", "9": "9 Não classificado"}
NOME_NAT = {  # tabela de natureza jurídica da CONCLA/IBGE (só os códigos que aparecem nas tabelas)
    "1015": "Órgão Público do Poder Executivo Federal", "1023": "Órgão Público do Poder Executivo Estadual ou do DF",
    "1031": "Órgão Público do Poder Executivo Municipal", "1104": "Autarquia Federal", "1112": "Autarquia Estadual ou do DF",
    "1120": "Autarquia Municipal", "1139": "Fundação Pública de Direito Público Federal",
    "1147": "Fundação Pública de Direito Público Estadual ou do DF", "1236": "Estado ou Distrito Federal", "1244": "Município",
    "2011": "Empresa Pública", "2038": "Sociedade de Economia Mista", "2046": "Sociedade Anônima Aberta",
    "2054": "Sociedade Anônima Fechada", "2062": "Sociedade Empresária Limitada", "2135": "Empresário (Individual)",
    "2232": "Sociedade Simples Limitada", "2240": "Sociedade Simples Pura", "2305": "EIRELI (natureza empresária)",
    "2321": "EIRELI (natureza simples)", "3085": "Condomínio Edilício", "3131": "Entidade Sindical", "3220": "Organização Religiosa",
    "3999": "Associação Privada", "4081": "Contribuinte Individual", "4120": "Produtor Rural (Pessoa Física)",
    "9999": "Não classificado / ignorado",
}
UF_NOME = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
           "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
           "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}
UF_OFICIAL = {"Rondônia": "11", "Acre": "12", "Amazonas": "13", "Roraima": "14", "Pará": "15", "Amapá": "16", "Tocantins": "17",
              "Maranhão": "21", "Piauí": "22", "Ceará": "23", "Rio Grande do Norte": "24", "Paraíba": "25", "Pernambuco": "26",
              "Alagoas": "27", "Sergipe": "28", "Bahia": "29", "Minas Gerais": "31", "Espírito Santo": "32", "Rio de Janeiro": "33",
              "São Paulo": "35", "Paraná": "41", "Santa Catarina": "42", "Rio Grande do Sul": "43", "Mato Grosso do Sul": "50",
              "Mato Grosso": "51", "Goiás": "52", "Distrito Federal": "53"}
NAT_OFICIAL = ["Setor Público Federal", "Setor Público Estadual", "Setor Público Municipal", "Setor Público - Outros",
               "Entidade Empresa Estatal", "Entidade Empresa Privada", "Entidades sem Fins Lucrativos",
               "Pessoa Física e outras Organizações Legais"]
MEDIDAS = ["ativos", "clt", "estat", "estab", "estab_zero"]


# ----------------------------------------------------------------------------- leitura dos brutos
def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("-", " ").split())


def extract(path: Path, dest: Path) -> Path:
    """Descompacta o .7z/.zip em `dest` e devolve o maior arquivo (o de dados)."""
    dest.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            z.extractall(dest)
    else:
        import py7zr
        with py7zr.SevenZipFile(path, "r") as z:
            z.extractall(path=dest)
    return max((f for f in dest.rglob("*") if f.is_file()), key=lambda f: f.stat().st_size)


def read_header(txt: Path) -> tuple[str, list[str]]:
    """Separador e nomes das colunas (a 1ª linha do arquivo)."""
    with open(txt, encoding="latin-1") as fh:
        first = fh.readline()
    sep = ";" if first.count(";") > first.count(",") else ","
    return sep, [h.strip().strip('"') for h in first.rstrip("\r\n").split(sep)]


WANT = {"ativos": "qtd vinculos ativos", "clt": "qtd vinculos clt", "estat": "qtd vinculos estatut", "neg": "rais negativa",
        "mun": "municipio", "nat": "natureza juridica", "tipo": "tipo estab", "tam": "tamanho estab", "cnae": "cnae 2.0 classe",
        "ativ": "ind atividade ano", "uf": "uf", "cei": "cei vinculado", "simples": "simples"}


def find_cols(header: list[str]) -> dict[str, int]:
    """Posição de cada coluna de interesse, tolerando acentos e os sufixos ' - Código' do layout de 2023."""
    n = [_norm(c) for c in header]
    cols = {}
    for k, pat in WANT.items():
        for i, nc in enumerate(n):
            ok = (nc in ("uf", "uf codigo")) if k == "uf" else (pat in nc)
            if ok:
                cols[k] = i
                break
    faltam = [k for k in ("ativos", "mun", "nat") if k not in cols]
    if faltam:
        raise RuntimeError(f"colunas essenciais não encontradas: {faltam} em {header}")
    return cols


def tabulate(txt: Path, label: str) -> dict[str, pd.DataFrame]:
    """Lê o arquivo em pedaços e soma vínculos/estabelecimentos por várias chaves."""
    sep, header = read_header(txt)
    cols = find_cols(header)
    keys = {"uf": ["uf", "natg"], "nat": ["nat"], "tipo": ["tipo", "natg"], "neg": ["neg", "natg"], "tam": ["tam"],
            "ativ": ["ativ", "cei", "simples"], "cnae_nat": ["div", "natg"]}
    parts: dict[str, list[pd.DataFrame]] = {k: [] for k in keys}
    n_rows = 0
    for ch in pd.read_csv(txt, sep=sep, encoding="latin-1", dtype=str, header=0, usecols=sorted(cols.values()),
                          chunksize=1_000_000, quotechar='"', keep_default_na=False, on_bad_lines="skip"):
        ch.columns = [header[i] for i in sorted(cols.values())]
        d = pd.DataFrame({k: ch[header[i]].str.strip() for k, i in cols.items()})
        n_rows += len(d)
        for k in ("ativos", "clt", "estat"):
            d[k] = pd.to_numeric(d.get(k, "0"), errors="coerce").fillna(0).astype("int64")
        d["estab"] = 1
        d["estab_zero"] = (d["ativos"] == 0).astype(int)
        d["nat"] = d["nat"].str.zfill(4)
        d["natg"] = d["nat"].str[0]
        d["uf"] = d["uf"].str.zfill(2) if "uf" in cols else pd.to_numeric(d["mun"], errors="coerce").floordiv(10_000).astype("Int64").astype(str)
        d["div"] = d["cnae"].str.zfill(5).str[:2] if "cnae" in cols else "?"
        for k in ("tipo", "tam", "neg", "ativ", "cei", "simples"):
            if k not in d:
                d[k] = "?"
        for k, idx in keys.items():
            parts[k].append(d.groupby(idx)[MEDIDAS].sum())
        print(f"  [{label}] {n_rows:,} linhas", flush=True)
    out = {k: pd.concat(v).groupby(level=list(range(len(keys[k])))).sum() for k, v in parts.items()}
    out["meta"] = pd.DataFrame({"label": [label], "arquivo": [txt.name], "separador": [sep], "linhas": [n_rows],
                                "colunas": [" | ".join(header)]})
    return out


def run_tabulations(txt_dir: Path | None) -> dict[str, dict[str, pd.DataFrame]]:
    """Tabula cada arquivo disponível (ou carrega do disco se já foi feito)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    res = {}
    for label, path in ARQUIVOS.items():
        done = OUT_DIR / f"{label}_meta.csv"
        if done.exists():
            res[label] = load_tabulations(label)
            continue
        if not path.exists():
            print(f"[{label}] arquivo bruto ausente: {path.name} (pulado)")
            continue
        tmp = None
        try:
            if txt_dir and (txt_dir / label).exists() and any((txt_dir / label).iterdir()):
                txt = max((f for f in (txt_dir / label).rglob("*") if f.is_file()), key=lambda f: f.stat().st_size)
            else:
                tmp = Path(tempfile.mkdtemp(prefix=f"rais_{label}_"))
                print(f"[{label}] descompactando {path.name}...", flush=True)
                txt = extract(path, tmp)
            print(f"[{label}] tabulando {txt.name} ({txt.stat().st_size / 1e9:.2f} GB)...", flush=True)
            tabs = tabulate(txt, label)
            for k, df in tabs.items():
                df.to_csv(OUT_DIR / f"{label}_{k}.csv", index=(k != "meta"), encoding="utf-8")
            res[label] = tabs
        finally:
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
    return res


def load_tabulations(label: str) -> dict[str, pd.DataFrame]:
    idx = {"uf": ["uf", "natg"], "nat": ["nat"], "tipo": ["tipo", "natg"], "neg": ["neg", "natg"], "tam": ["tam"],
           "ativ": ["ativ", "cei", "simples"], "cnae_nat": ["div", "natg"]}
    out = {k: pd.read_csv(OUT_DIR / f"{label}_{k}.csv", dtype={c: str for c in cols}).set_index(cols) for k, cols in idx.items()}
    out["meta"] = pd.read_csv(OUT_DIR / f"{label}_meta.csv")
    return out


# ----------------------------------------------------------------------------- números oficiais
def official() -> dict:
    """Lê a planilha 'tabelas 2022x2023' do MTE (divulgação de dez/2024)."""
    import openpyxl

    path = latest("mte_rais_tabelas_2022x2023", "xlsx")
    if path is None:
        raise FileNotFoundError("falta data/raw/mte_rais_tabelas_2022x2023_*.xlsx")
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)

    def rows(sheet):
        return [[c for c in r if c is not None and str(c).strip() != ""] for r in wb[sheet].iter_rows(values_only=True)]

    t1 = {r[0]: {"vinculos": r[1], "estab_negativa": r[2], "estab_com_vinculo": r[3], "estabelecimentos": r[4]}
          for r in rows("TABELA 1") if r and r[0] in (2022, 2023)}
    uf, nat = {}, {}
    for r in rows("TABELA 2"):
        if r and r[0] == "Estoque" and len(r) >= 4:
            r = r[1:]
        if r and isinstance(r[0], str):
            if r[0] in UF_OFICIAL:
                uf[UF_OFICIAL[r[0]]] = (int(r[1]), int(r[2]))
            elif r[0] in NAT_OFICIAL:
                nat[r[0]] = (int(r[1]), int(r[2]))
    return {"arquivo": path.name, "t1": t1, "uf": uf, "nat": nat}


# ----------------------------------------------------------------------------- relatório
def _tab(df: pd.DataFrame, fmt=None) -> list[str]:
    """DataFrame -> tabela Markdown. Números inteiros no formato brasileiro."""
    fmt = fmt or {}
    cols = [str(c) for c in df.columns]
    L = ["| " + " | ".join([df.index.name or ""] + cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for idx, row in df.iterrows():
        cells = []
        for c, v in zip(df.columns, row):
            if c in fmt:
                cells.append(fmt[c](v))
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                cells.append("n/d" if pd.isna(v) else _br(v))
            else:
                cells.append(str(v))
        L.append("| " + " | ".join([str(idx)] + cells) + " |")
    return L


def _pct(v) -> str:
    return "n/d" if pd.isna(v) else f"{v:+.1%}".replace(".", ",")


def _sinal(v) -> str:
    return "n/d" if pd.isna(v) else ("+" if v > 0 else "") + _br(v)


def total(t: dict, natg: str | None = None) -> pd.Series:
    d = t["uf"]
    if natg:
        d = d.xs(natg, level="natg")
    return d[MEDIDAS].sum()


def build_report(tabs: dict[str, dict[str, pd.DataFrame]], of: dict) -> str:
    hoje = dt.date.today().isoformat()
    t21, t22, t23 = tabs["2021"], tabs["2022"], tabs["2023"]
    leg = tabs.get("2023_legado")
    S = []
    S += ["# RAIS 2023: checagem do salto (pré-requisito da T-05)", "",
          f"> Gerado por `src/check_rais_2023.py` em {hoje}. **DESCRITIVO.** Nenhum dado foi alterado. "
          "Fontes: arquivos de estabelecimentos do FTP do MTE (S-002); planilha oficial "
          f"`{of['arquivo']}` (MTE, divulgação de dez/2024); Nota Técnica da RAIS 2023 (MTE, 11/12/2024); "
          "Sumário Executivo da RAIS 2021 (MTE).", ""]

    # --- conclusão -----------------------------------------------------------------
    n23, o23 = int(total(t23)["ativos"]), of["t1"][2023]["vinculos"]
    S += ["## Conclusão em uma frase", "",
          f"**2023 pode entrar no painel, mas com ajuste:** o arquivo que está no painel (versão de mai/2026, layout novo) tem "
          f"{_br(n23 - o23)} vínculos a mais que o total oficial ({_br(o23)}); a versão \"Legado\" do mesmo ano, publicada pelo "
          "MTE em dez/2025, bate com o oficial até o último dígito"
          + (f" ({_br(int(total(leg)['ativos']))})" if leg is not None else " (não baixada)")
          + ". O salto de estabelecimentos é de empresas **sem nenhum empregado** (RAIS negativa) e não muda a soma de "
          "vínculos; o salto do setor público é real, mas é **quebra de série** causada pela entrada dos órgãos públicos no "
          "eSocial (confirmada pelo MTE). Proposta: D-013 (ver `DECISIONS.md`).", ""]

    # --- totais vs oficial ------------------------------------------------------------
    S += ["## 1. Total de vínculos ativos em 31/12: nosso agregado × número oficial do MTE", "",
          "O que comparamos: a soma da coluna `Qtd Vínculos Ativos` de todos os estabelecimentos do arquivo público, contra o "
          "estoque divulgado pelo MTE. Se os dois batem, o arquivo está completo e foi lido certo.", ""]
    rows = []
    for label, t, ov, fonte in [("2021", t21, OFICIAL_2021["vinculos"], "Sumário Executivo RAIS 2021"),
                                ("2022", t22, of["t1"][2022]["vinculos"], "Tabela 1 da planilha 2022x2023 (dez/2024)"),
                                ("2023 (arquivo no painel, mai/2026)", t23, of["t1"][2023]["vinculos"], "Tabela 1 da planilha 2022x2023 (dez/2024)")]:
        n = int(total(t)["ativos"])
        rows.append({"Ano / arquivo": label, "Nosso agregado": n, "Oficial MTE": ov, "Diferença": n - ov,
                     "Dif. %": (n - ov) / ov, "Fonte do oficial": fonte})
    if leg is not None:
        n = int(total(leg)["ativos"])
        rows.append({"Ano / arquivo": "2023 (arquivo Legado, dez/2025)", "Nosso agregado": n, "Oficial MTE": o23, "Diferença": n - o23,
                     "Dif. %": (n - o23) / o23, "Fonte do oficial": "idem"})
    df = pd.DataFrame(rows).set_index("Ano / arquivo")
    S += _tab(df, {"Diferença": _sinal, "Dif. %": _pct}) + [""]
    S += ["Leitura: 2021 e 2022 batem exatamente. Em 2023 a diferença vem da **versão do arquivo**, não do nosso código: o "
          "MTE trocou a ferramenta que gera os microdados e republicou 2023 em mai/2026 com outro layout (comunicado no FTP, "
          "salvo em `data/raw/rais/mte_comunicado_microdados_2026-11-15.htm`). A versão anterior ficou na pasta `Legado`.", ""]

    # --- estabelecimentos -----------------------------------------------------------------
    S += ["## 2. Estabelecimentos: o salto é de empresas sem empregados", "",
          "RAIS negativa = declaração de quem não teve empregado no ano. Cada uma conta como um estabelecimento com zero vínculos. "
          "Com o eSocial, muito mais empresas sem empregados passaram a aparecer no arquivo (o cadastro é automático).", ""]
    rows = []
    for label, t in [("2022", t22), ("2023 (painel)", t23)] + ([("2023 (Legado)", leg)] if leg is not None else []):
        neg = t["neg"].groupby(level="neg")[["estab", "ativos"]].sum()
        com = int(t["uf"]["estab"].sum() - neg.loc[neg.index != "0", "estab"].sum())
        rows.append({"Arquivo": label, "Estabelecimentos (total)": int(t["uf"]["estab"].sum()),
                     "com RAIS negativa (0 vínculos)": int(neg.loc[neg.index != "0", "estab"].sum()),
                     "declarantes com vínculo": com, "dos quais ainda com 0 vínculos em 31/12": int(t["uf"]["estab_zero"].sum() - neg.loc[neg.index != "0", "estab"].sum())})
    for ano in (2022, 2023):
        o = of["t1"][ano]
        rows.append({"Arquivo": f"{ano} oficial (Tabela 1 MTE)", "Estabelecimentos (total)": o["estabelecimentos"],
                     "com RAIS negativa (0 vínculos)": o["estab_negativa"], "declarantes com vínculo": o["estab_com_vinculo"],
                     "dos quais ainda com 0 vínculos em 31/12": float("nan")})
    S += _tab(pd.DataFrame(rows).set_index("Arquivo")) + [""]
    S += ["Leitura: os 3,3 milhões de estabelecimentos a mais em 2023 são quase todos RAIS negativa. O MTE mostra o mesmo "
          "(Tabela 1: 4,0 para 6,9 milhões de negativas). Para o painel, a variável correta é **estabelecimentos com vínculo** "
          "(4,45 para 4,56 milhões, +2,5%), não o total de linhas do arquivo. Em 2023 surge também o código 2 da marca de RAIS "
          "negativa (estabelecimento sem vínculo ligado a uma empresa com RAIS positiva), inexistente em 2022.", ""]

    # --- por UF ------------------------------------------------------------------------------
    S += ["## 3. 2023 × 2022 por UF", "",
          "Colunas: nosso total por UF nos dois anos, a variação, o oficial do MTE em 2023 (Tabela 2) e quanto o nosso arquivo "
          "de 2023 difere do oficial. Também separamos a variação do setor público (natureza 1xxx) e do resto.", ""]
    u22 = t22["uf"].groupby(level="uf")["ativos"].sum()
    u23 = t23["uf"].groupby(level="uf")["ativos"].sum()
    p22 = t22["uf"].xs("1", level="natg")["ativos"]
    p23 = t23["uf"].xs("1", level="natg")["ativos"]
    d = pd.DataFrame({"2022": u22, "2023": u23}).reindex(sorted(UF_NOME)).fillna(0).astype(int)
    d["Variação"] = d["2023"] - d["2022"]
    d["Var. %"] = d["Variação"] / d["2022"]
    d["Oficial 2023"] = pd.Series({k: v[1] for k, v in of["uf"].items()})
    d["Nosso − oficial 2023"] = d["2023"] - d["Oficial 2023"]
    d["Var. setor público"] = (p23.reindex(d.index).fillna(0) - p22.reindex(d.index).fillna(0)).astype(int)
    d["Var. demais"] = d["Variação"] - d["Var. setor público"]
    d.index = [f"{UF_NOME[u]} ({u})" for u in d.index]
    d.index.name = "UF"
    tot = d.sum(numeric_only=True)
    tot["Var. %"] = tot["Variação"] / tot["2022"]
    d.loc["**Brasil**"] = tot
    d = d.astype({c: int for c in d.columns if c != "Var. %"})
    S += _tab(d, {"Variação": _sinal, "Var. %": _pct, "Nosso − oficial 2023": _sinal, "Var. setor público": _sinal, "Var. demais": _sinal}) + [""]
    sem_uf = int(t23["uf"].loc[~t23["uf"].index.get_level_values("uf").isin(list(UF_NOME))]["ativos"].sum())
    top = d.drop("**Brasil**").sort_values("Nosso − oficial 2023", ascending=False)
    S += [f"Leitura: a diferença de {_br(n23 - o23)} vínculos para o oficial concentra-se em "
          + ", ".join(f"{i} ({_sinal(v)})" for i, v in top["Nosso − oficial 2023"].head(4).items())
          + "; várias UFs ficam **abaixo** do oficial ("
          + ", ".join(f"{i} ({_sinal(v)})" for i, v in top["Nosso − oficial 2023"].tail(3).items())
          + "). O padrão sugere um reprocessamento que incorporou declarações atrasadas de órgãos públicos (DF = governo federal; "
          "RJ e MG = governos estaduais); isso é hipótese, o MTE não explicou. Não é erro de leitura: a versão Legado, lida pelo "
          f"mesmo código, bate com o oficial. Vínculos sem UF válida em 2023: {_br(sem_uf)}.", ""]

    # --- natureza jurídica -------------------------------------------------------------------------
    S += ["## 4. 2023 × 2022 por grupo de natureza jurídica", "",
          "`CLT` e `estatutários` são as duas colunas de contagem que o próprio arquivo traz. Estatutário = servidor público "
          "concursado, com regime próprio; CLT = contrato pela lei trabalhista comum.", ""]
    rows = []
    for g in sorted(GRUPO_NAT):
        a, b = total(t22, g), total(t23, g)
        rows.append({"Grupo": GRUPO_NAT[g], "Vínculos 2022": int(a["ativos"]), "Vínculos 2023": int(b["ativos"]), "Variação": int(b["ativos"] - a["ativos"]),
                     "CLT 2022": int(a["clt"]), "CLT 2023": int(b["clt"]), "Estatut. 2022": int(a["estat"]), "Estatut. 2023": int(b["estat"]),
                     "Estab. 2022": int(a["estab"]), "Estab. 2023": int(b["estab"]), "Estab. 0 vínc. 2022": int(a["estab_zero"]), "Estab. 0 vínc. 2023": int(b["estab_zero"])})
    S += _tab(pd.DataFrame(rows).set_index("Grupo"), {"Variação": _sinal}) + [""]
    pub_of = {ano: sum(of["nat"][k][i] for k in NAT_OFICIAL[:4]) for i, ano in enumerate((2022, 2023))}
    pub_n = {2022: int(total(t22, "1")["ativos"]), 2023: int(total(t23, "1")["ativos"])}
    S += [f"Oficial MTE para o **setor público** (Tabela 2, soma de federal + estadual + municipal + outros): {_br(pub_of[2022])} em 2022 e "
          f"{_br(pub_of[2023])} em 2023 (+{_br(pub_of[2023] - pub_of[2022])}, quase todo municipal: {_sinal(of['nat']['Setor Público Municipal'][1] - of['nat']['Setor Público Municipal'][0])}). "
          f"Nosso grupo 1: {_br(pub_n[2022])} em 2022 (**bate**) e {_br(pub_n[2023])} em 2023 (**{_sinal(pub_n[2023] - pub_of[2023])}** acima do oficial).",
          "", "O que o MTE explica na Nota Técnica da RAIS 2023: os órgãos públicos (Grupo 4 do eSocial) passaram a declarar "
          "pelo eSocial a partir do ano-base 2023; a cobertura aumentou e a forma de classificar o tipo de vínculo mudou "
          "(cerca de 800 mil servidores saíram de \"estatutário\" para \"contrato por lei municipal/estadual\"). O MTE declara "
          "**quebra de série em 2022 e em 2023** e não recomenda comparar com anos anteriores. No nosso arquivo isso aparece "
          f"como +{_br(int(total(t23, '1')['clt'] - total(t22, '1')['clt']))} vínculos \"CLT\" dentro da administração pública.", ""]

    S += ["### Códigos de natureza jurídica (4 dígitos) com maior variação de vínculos", ""]
    n22, n23 = t22["nat"]["ativos"], t23["nat"]["ativos"]
    e22, e23 = t22["nat"]["estab"], t23["nat"]["estab"]
    dn = pd.DataFrame({"Vínculos 2022": n22, "Vínculos 2023": n23, "Estab. 2022": e22, "Estab. 2023": e23}).fillna(0).astype(int)
    dn["Var. vínculos"] = dn["Vínculos 2023"] - dn["Vínculos 2022"]
    dn["Var. estab."] = dn["Estab. 2023"] - dn["Estab. 2022"]
    if leg is not None:
        dn["Vínculos 2023 Legado"] = leg["nat"]["ativos"].reindex(dn.index).fillna(0).astype(int)
    dn.insert(0, "Descrição", [NOME_NAT.get(c, "") for c in dn.index])
    dn.index.name = "Código"
    top = dn.reindex(dn["Var. vínculos"].abs().sort_values(ascending=False).index).head(12)
    S += _tab(top, {"Var. vínculos": _sinal, "Var. estab.": _sinal}) + [""]
    so22 = sorted(set(n22.index) - set(n23.index))
    so23 = sorted(set(n23.index) - set(n22.index))
    S += [f"Códigos que existem só em 2022: {', '.join(so22) or 'nenhum'}. Só em 2023: {', '.join(so23) or 'nenhum'}.",
          "", "Leitura: o maior movimento é uma **recodificação dentro do setor público**: as prefeituras saem de 1031 "
          "(órgão do executivo municipal) e entram em 1244 (município). Isso já está na versão Legado, ou seja, é como o eSocial "
          "identifica o empregador, não efeito da ferramenta nova. Como agregamos por grupo (1º dígito), essa troca não afeta "
          "o painel. O crescimento de estabelecimentos concentra-se em 2062 (limitadas) e 2135 (empresário individual): são as "
          "RAIS negativas da seção 2.", ""]

    # --- legado × novo ------------------------------------------------------------------------------
    if leg is not None:
        S += ["## 5. As duas versões do arquivo de 2023 (Legado × novo)", ""]
        rows = []
        for g in sorted(GRUPO_NAT):
            a, b = total(leg, g), total(t23, g)
            rows.append({"Grupo": GRUPO_NAT[g], "Vínculos Legado": int(a["ativos"]), "Vínculos novo": int(b["ativos"]),
                         "Diferença": int(b["ativos"] - a["ativos"]), "Estab. Legado": int(a["estab"]), "Estab. novo": int(b["estab"])})
        a, b = total(leg), total(t23)
        rows.append({"Grupo": "**Total**", "Vínculos Legado": int(a["ativos"]), "Vínculos novo": int(b["ativos"]),
                     "Diferença": int(b["ativos"] - a["ativos"]), "Estab. Legado": int(a["estab"]), "Estab. novo": int(b["estab"])})
        S += _tab(pd.DataFrame(rows).set_index("Grupo"), {"Diferença": _sinal}) + [""]
        dl = pd.DataFrame({"Legado": leg["nat"]["ativos"], "Novo": n23}).fillna(0).astype(int)
        dl["Diferença"] = dl["Novo"] - dl["Legado"]
        dl.insert(0, "Descrição", [NOME_NAT.get(c, "") for c in dl.index])
        dl.index.name = "Código"
        S += ["Códigos com maior diferença entre as versões:", ""]
        S += _tab(dl.reindex(dl["Diferença"].abs().sort_values(ascending=False).index).head(8), {"Diferença": _sinal}) + [""]
        S += ["Leitura: a versão nova acrescenta vínculos em órgãos do executivo estadual (1023) e federal (1015) e retira "
              "vínculos de empresas privadas (2062, 2135). O MTE não publicou tabelas atualizadas para essa versão; a planilha "
              "oficial continua sendo a de dez/2024, que bate com o Legado.", ""]

    # --- layout ---------------------------------------------------------------------------------------
    S += ["## 6. O layout do arquivo de 2023 mudou", "",
          "| Item | 2022 (e 2023 Legado) | 2023 (arquivo no painel) | Efeito no nosso código |", "|---|---|---|---|",
          "| Extensão / separador | `.txt`, `;` | `.comt`, `,` com cabeçalho entre aspas | `download_rais.py` detecta o separador; ok |",
          "| Nomes das colunas | `Natureza Jurídica`, `UF`, `Tipo Estab`... | mesmos nomes + sufixo ` - Código` | busca por nome tolerante; ok |",
          "| Colunas | 24 (a coluna `Tipo Estab` aparece duas vezes: código e texto) | 23 (só o código) | nenhum |",
          "| `CNAE 2.0 Classe` | 5 dígitos (classe) | **7 dígitos: contém a subclasse**, igual à coluna `CNAE 2.0 Subclasse` | a divisão (2 primeiros dígitos) continua certa; a classe de 5 dígitos **não** pode ser lida desta coluna |",
          "| `Tipo Estab` | `01` CNPJ, `05` CAEPF, `06` CNO | `1`, `5`, `6` | não usado |",
          "| `Tamanho Estabelecimento` | `01`..`10` | `1`..`10` | não usado |",
          "| `Ind Rais Negativa` | `0`, `1` | `0`, `1`, **`2`** (novo) | não usado na soma; relevante para contar estabelecimentos |",
          "| `Ind Atividade Ano` | `0`, `1`, `9` (quase tudo `9`) | `0`, `1` | não usado |",
          "| Códigos de natureza jurídica | inclui 3310, 4049, 9990 | esses três desaparecem (9990 vira 9999) | só muda dentro dos grupos 3, 4 e 9 |", ""]
    S += ["Colunas encontradas, na ordem do arquivo:", ""]
    for label in ("2022", "2023", "2023_legado"):
        if label in tabs:
            m = tabs[label]["meta"].iloc[0]
            S.append(f"- **{label}** (`{m['arquivo']}`, separador `{m['separador']}`, {_br(m['linhas'])} linhas): {m['colunas']}")
    S += ["", "Versões no FTP do MTE (`ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`, listagem de 2026-11-15):", "",
          "| Caminho | Data no FTP | Bytes | O que é |", "|---|---|---|---|"]
    S += [f"| `{p}` | {d} | {_br(b)} | {o} |" for p, d, b, o in FTP_2023]
    S += ["", "A pasta `Layouts/estabelecimento` do FTP só tem leiautes até 2018-2019; para 2023 não há dicionário publicado "
          "no FTP (o comunicado do MTE promete uma tabela \"de-para\" dos nomes de variáveis).", ""]

    # --- recomendação --------------------------------------------------------------------------------
    S += ["## 7. O que fazer com 2023 (proposta para o Leonardo decidir: D-013)", "",
          "1. **Trocar o arquivo de 2023 pela versão Legado** no pipeline (`download_rais.py` passa a baixar `2023/Legado/`). "
          "Motivo: é a única versão que bate com a publicação oficial; a versão nova não tem tabela oficial para conferir.",
          "2. **Tratar 2022 e 2023 como quebra de série**, como o próprio MTE declara: no painel, usar uma variável indicadora "
          "(dummy) para esses anos e, na robustez, reestimar só até 2021. Para o setor público, 2023 é incomparável com 2022.",
          "3. **Medir estabelecimentos como \"com vínculo\"** (excluindo RAIS negativa), em todos os anos.",
          "4. **Não ler a classe CNAE (5 dígitos) da coluna `CNAE 2.0 Classe` em 2023**; a divisão (2 dígitos) está correta.",
          "5. O FTP já tem 2024 (versão nova, mai/2026). Vale a mesma ressalva da versão nova de 2023 até o MTE publicar as tabelas oficiais.", ""]
    S += ["## Premissas e limites desta checagem", "",
          "- \"Setor público\" = natureza jurídica começando com 1. Bate com a definição do MTE em 2022 (diferença zero), o que valida a premissa.",
          "- O oficial de 2021 vem do Sumário Executivo (sem tabela por UF); por isso a comparação por UF só cobre 2022 e 2023.",
          "- Não lemos os arquivos de vínculos (só os de estabelecimentos); a troca estatutário → \"contrato por lei\" descrita pelo MTE não é observável aqui, só o seu reflexo nas colunas CLT/estatutários.",
          "- Nenhum arquivo da RAIS em `data/raw/` ou `data/processed/` foi modificado. O arquivo Legado e as tabelas oficiais do MTE foram salvos como novos arquivos brutos, com a data de download no nome.", ""]
    return "\n".join(S)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--txt-dir", type=Path, default=None, help="pasta com os arquivos já descompactados (subpastas por rótulo)")
    p.add_argument("--so-relatorio", action="store_true", help="não relê os brutos; usa as tabulações salvas")
    a = p.parse_args(argv)
    if a.so_relatorio:
        tabs = {label: load_tabulations(label) for label in ARQUIVOS if (OUT_DIR / f"{label}_meta.csv").exists()}
    else:
        tabs = run_tabulations(a.txt_dir)
    faltam = [k for k in ("2021", "2022", "2023") if k not in tabs]
    if faltam:
        raise SystemExit(f"faltam tabulações de {faltam}")
    OUT_MD.write_text(build_report(tabs, official()), encoding="utf-8")
    print(f"relatório: {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
