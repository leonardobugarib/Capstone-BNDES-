"""Baixa a RAIS (estabelecimentos) do FTP do MTE e agrega o estoque de empregos (T-18, D-012).

Por que existe: a RAIS é o "censo" anual do emprego formal. O arquivo de
estabelecimentos de cada ano traz, para cada empresa, quantos vínculos
estavam ativos em 31/12, o município, a atividade (CNAE) e a natureza
jurídica. Agregando por UF, setor e ano, temos a variável de resultado
(H1) sem precisar de Google Cloud.

Fluxo, para cada ano:
1. baixa o arquivo compactado para `data/raw/rais/` (retoma se cair; nunca sobrescreve);
2. extrai o texto (~1 GB) numa pasta temporária;
3. lê em pedaços, acha as colunas pelo nome (o layout muda ao longo dos anos),
   soma os vínculos ativos por UF x divisão CNAE (2 dígitos) x natureza (pública/privada);
4. salva `data/processed/rais/rais_{ano}.csv` e apaga o texto extraído.

No fim junta tudo em `data/processed/rais_uf_cnae_ano.csv` e escreve o relatório
de cobertura em `outputs/tables/rais_cobertura.md` (quais colunas foram usadas
em cada ano, total de vínculos, quebra de CNAE 1.0 -> 2.0 em 2006).

Uso: python -m src.download_rais [--anos 2002-2023] [--so-agregar]
"""

from __future__ import annotations

import argparse
import json
import datetime as dt
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pandas as pd

from src.profile_data import ROOT, _br

RAW = ROOT / "data" / "raw" / "rais"
PROC = ROOT / "data" / "processed" / "rais"
TMP = RAW / "_extraido"
OUT_PANEL = ROOT / "data" / "processed" / "rais_uf_cnae_ano.csv"
OUT_REPORT = ROOT / "outputs" / "tables" / "rais_cobertura.md"
FTP = "ftp://ftp.mtps.gov.br/pdet/microdados/RAIS"

UF_IBGE = {11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO", 21: "MA", 22: "PI", 23: "CE",
           24: "RN", 25: "PB", 26: "PE", 27: "AL", 28: "SE", 29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP",
           41: "PR", 42: "SC", 43: "RS", 50: "MS", 51: "MT", 52: "GO", 53: "DF"}


def remote_name(ano: int) -> str:
    """Nome do arquivo de estabelecimentos no FTP, lido da listagem (o nome muda entre anos)."""
    r = subprocess.run(["curl", "-s", "-m", "120", "--list-only", f"{FTP}/{ano}/"], capture_output=True, text=True)
    nomes = [n.strip() for n in r.stdout.splitlines() if n.strip()]
    cands = [n for n in nomes if n.lower().startswith(("estb", "rais_estab"))]
    if not cands:
        raise RuntimeError(f"{ano}: nenhum arquivo de estabelecimentos na listagem {nomes[:5]}...")
    return f"{ano}/{cands[0]}"


def download(ano: int) -> Path:
    """Baixa com curl (retoma de onde parou). Devolve o caminho local."""
    RAW.mkdir(parents=True, exist_ok=True)
    nome = remote_name(ano)
    dest = RAW / f"RAIS_ESTAB_{ano}{Path(nome).suffix}"
    if dest.exists():
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    for tentativa in range(6):
        r = subprocess.run(["curl", "-s", "-m", "3600", "-C", "-", "-o", str(tmp), f"{FTP}/{nome}"])
        if r.returncode == 0:
            tmp.rename(dest)
            return dest
        print(f"  curl falhou (rc={r.returncode}), tentativa {tentativa + 1}/6", file=sys.stderr)
    raise RuntimeError(f"download de {ano} falhou")


def extract(path: Path) -> Path:
    """Extrai o único arquivo de texto do .7z ou .zip para TMP e devolve o caminho."""
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            z.extractall(TMP)
    else:
        import py7zr
        with py7zr.SevenZipFile(path, "r") as z:
            z.extract(path=TMP)
    files = [f for f in TMP.rglob("*") if f.is_file()]
    return max(files, key=lambda f: f.stat().st_size)


def _norm(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("-", " ").split())


def find_columns(header: list[str]) -> dict[str, str | None]:
    """Acha as colunas pelo nome, tolerando acentos e variações de layout."""
    n = {c: _norm(c) for c in header}

    def pick(*cands: str) -> str | None:
        for cand in cands:
            for c, nc in n.items():
                if cand in nc:
                    return c
        return None

    return {
        "vinculos": pick("qtd vinculos ativos", "vinculos ativos", "qtd vinc ativ", "estoque"),
        "cnae20": pick("cnae 2.0 classe", "cnae20 classe", "cnae 2 0 classe"),
        "cnae95": pick("cnae 95 classe", "cnae95 classe", "cnae 1.0 classe", "clas cnae 95"),
        "municipio": pick("municipio codigo", "municipio", "codemun", "cod mun"),
        "uf": pick("uf codigo", "uf"),
        "natureza": pick("natureza juridica", "nat juridica", "natjur"),
        "negativa": pick("rais negativa"),
    }


def aggregate(txt: Path, ano: int) -> tuple[pd.DataFrame, dict]:
    """Soma vínculos ativos por UF x divisão CNAE x natureza, lendo em pedaços."""
    with open(txt, encoding="latin-1") as fh:
        first = fh.readline()
    sep = ";" if first.count(";") > first.count(",") else ","
    header = [h.strip().strip('"') for h in first.rstrip("\r\n").split(sep)]
    cols = find_columns(header)
    if not cols["vinculos"] or not cols["municipio"]:
        raise RuntimeError(f"{ano}: não achei colunas essenciais em {header}")
    usecols = [c for c in cols.values() if c]
    parts, n_rows = [], 0
    for chunk in pd.read_csv(txt, sep=sep, encoding="latin-1", dtype=str, usecols=usecols,
                             chunksize=500_000, quotechar='"', keep_default_na=False, on_bad_lines="skip"):
        n_rows += len(chunk)
        vinc = pd.to_numeric(chunk[cols["vinculos"]].str.strip(), errors="coerce").fillna(0)
        mun = pd.to_numeric(chunk[cols["municipio"]].str.strip(), errors="coerce")
        uf = (mun // 10_000).map(UF_IBGE)  # código IBGE de 6 dígitos: 2 primeiros = UF
        if cols["cnae20"]:
            cnae_v, cnae = "2.0", chunk[cols["cnae20"]].str.strip().str.zfill(5).str[:2]
        else:
            cnae_v, cnae = "1.0", chunk[cols["cnae95"]].str.strip().str.zfill(5).str[:2]
        nat = chunk[cols["natureza"]].str.strip().str.zfill(4).str[0] if cols["natureza"] else "?"
        natureza = pd.Series("privada", index=chunk.index).where(nat != "1", "pública")
        df = pd.DataFrame({"ano": ano, "uf": uf, "cnae_versao": cnae_v, "cnae_divisao": cnae,
                           "natureza": natureza, "vinculos_ativos": vinc, "estabelecimentos": 1})
        parts.append(df.groupby(["ano", "uf", "cnae_versao", "cnae_divisao", "natureza"], dropna=False).sum())
    agg = pd.concat(parts).groupby(level=[0, 1, 2, 3, 4], dropna=False).sum().reset_index()
    info = {"ano": ano, "linhas": n_rows, "sep": sep, "colunas": {k: v for k, v in cols.items() if v},
            "vinculos_total": int(agg["vinculos_ativos"].sum()),
            "sem_uf": int(agg.loc[agg["uf"].isna(), "vinculos_ativos"].sum())}
    return agg, info


def run_year(ano: int) -> dict:
    out = PROC / f"rais_{ano}.csv"
    PROC.mkdir(parents=True, exist_ok=True)
    if out.exists():
        print(f"[{ano}] já agregado")
        return {"ano": ano, "status": "já existia"}
    print(f"[{ano}] baixando...", flush=True)
    path = download(ano)
    print(f"[{ano}] extraindo {path.name} ({path.stat().st_size / 1e6:.0f} MB)...", flush=True)
    txt = extract(path)
    print(f"[{ano}] agregando {txt.name} ({txt.stat().st_size / 1e9:.2f} GB)...", flush=True)
    agg, info = aggregate(txt, ano)
    agg.to_csv(out, index=False, encoding="utf-8")
    out.with_suffix(".info.json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"[{ano}] ok: {info['linhas']:,} estabelecimentos, {info['vinculos_total']:,} vínculos ativos", flush=True)
    return info


def build_panel_and_report(infos: list[dict]) -> None:
    files = sorted(PROC.glob("rais_*.csv"))
    infos = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(PROC.glob("rais_*.info.json"))]
    panel = pd.concat([pd.read_csv(f, dtype={"cnae_divisao": str}) for f in files])
    panel.to_csv(OUT_PANEL, index=False, encoding="utf-8")
    por_ano = panel.groupby("ano").agg(vinculos=("vinculos_ativos", "sum"), estab=("estabelecimentos", "sum"),
                                       ufs=("uf", "nunique"), cnae=("cnae_versao", "first"))
    publico = panel[panel["natureza"] == "pública"].groupby("ano")["vinculos_ativos"].sum()
    L = ["# RAIS: cobertura do estoque de vínculos ativos em 31/12 (T-18)", "",
         f"> Gerado por `src/download_rais.py` em {dt.date.today().isoformat()}. **DESCRITIVO.** Fonte: S-002, FTP do MTE, arquivos de estabelecimentos.", "",
         "Vínculo ativo = um emprego formal existente em 31 de dezembro. Somamos os vínculos de todos os estabelecimentos por UF, divisão da CNAE (2 dígitos) e natureza jurídica (pública = código começa com 1).", "",
         "| Ano | Estabelecimentos | Vínculos ativos | dos quais setor público | UFs | Versão da CNAE |", "|---|---|---|---|---|---|"]
    for ano, r in por_ano.iterrows():
        L.append(f"| {ano} | {_br(r['estab'])} | {_br(r['vinculos'])} | {_br(publico.get(ano, 0))} | {int(r['ufs'])} | {r['cnae']} |")
    L += ["", "## Colunas encontradas em cada ano", "", "| Ano | Separador | Vínculos | CNAE | Município | Natureza | Linhas sem UF (vínculos) |", "|---|---|---|---|---|---|---|"]
    for i in infos:
        if "colunas" not in i:
            continue
        c = i["colunas"]
        L.append(f"| {i['ano']} | `{i['sep']}` | {c.get('vinculos')} | {c.get('cnae20') or c.get('cnae95')} | {c.get('municipio')} | {c.get('natureza', '—')} | {_br(i['sem_uf'])} |")
    L += ["", "## Armadilhas conhecidas", "",
          "- **Quebra da CNAE em 2006:** até 2005 a RAIS usa a CNAE 1.0 (95); de 2006 em diante, a CNAE 2.0. As divisões de 2 dígitos **não** são comparáveis entre as duas versões sem uma tabela de conversão (tarefa da T-05).",
          "- O total nacional deve ser conferido contra o número oficial do MTE de cada ano antes de ir para o relatório.",
          "- **2023 tem um salto** de estabelecimentos (8,5 para 11,8 milhões) e de vínculos no setor público (9,8 para 11,4 milhões) que não aparece nos anos anteriores. Pode ser mudança no arquivo público (inclusão de MEI/CEI ou recodificação da natureza jurídica). **Conferir contra o total oficial do MTE antes de usar 2023.**",
          "- Estabelecimentos com RAIS negativa (sem empregados) entram com zero vínculos; não distorcem a soma.", ""]
    OUT_REPORT.write_text("\n".join(L), encoding="utf-8")
    print(f"painel: {OUT_PANEL} ({len(panel):,} linhas); relatório: {OUT_REPORT}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--anos", default="2002-2023", help="intervalo, ex.: 2018-2023")
    p.add_argument("--so-agregar", action="store_true", help="não baixa; só monta o painel e o relatório")
    a = p.parse_args(argv)
    ini, fim = (int(x) for x in a.anos.split("-"))
    infos, falhas = [], []
    if not a.so_agregar:
        for ano in range(ini, fim + 1):
            try:
                infos.append(run_year(ano))
            except Exception as e:
                print(f"[{ano}] FALHOU: {e}", file=sys.stderr)
                falhas.append(ano)
                shutil.rmtree(TMP, ignore_errors=True)
    build_panel_and_report(infos)
    if falhas:
        print(f"Anos com falha: {falhas}", file=sys.stderr)
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
