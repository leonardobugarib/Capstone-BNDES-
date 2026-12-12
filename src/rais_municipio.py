"""T-11 (a): RAIS agregada por município × ano, para o teste de robustez com o município como unidade (D-002).

Por que existe: o painel principal é por UF. A D-002 pede o município como robustez. Para isso
precisamos do estoque de vínculos ativos em 31/12 por município, que a agregação da T-18
(`src/download_rais.py`, por UF × CNAE) não guarda.

Usa os mesmos arquivos brutos (`data/raw/rais/`, nunca alterados), as mesmas regras de leitura
de `download_rais.py` (colunas achadas pelo nome; 2023 = arquivo Legado, D-013) e a mesma
separação pública/privada (natureza jurídica começa com 1 = pública).

Saída: `data/processed/rais_mun/rais_mun_{ano}.csv` (um por ano) e
`data/processed/rais_mun_ano.csv` (junta tudo). Cada ano leva de 1 a 3 minutos.

Uso: python -m src.rais_municipio [--anos 2002-2023] [--refazer]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys

import pandas as pd

from src.download_rais import LEGADO, RAW, find_columns
from src.profile_data import ROOT

PROC = ROOT / "data" / "processed" / "rais_mun"
OUT = ROOT / "data" / "processed" / "rais_mun_ano.csv"
TMP = RAW / "_extraido_mun"  # pasta temporária própria (apagada no fim de cada ano)


def arquivo_bruto(ano: int):
    """Arquivo bruto já baixado na T-18 (2023 = Legado). Não baixa nada novo."""
    if ano in LEGADO:
        return LEGADO[ano][1]
    c = sorted(RAW.glob(f"RAIS_ESTAB_{ano}.*"))
    if not c:
        raise FileNotFoundError(f"{ano}: arquivo bruto da RAIS não encontrado em {RAW}")
    return c[0]


def extrair(path):
    """Extrai o texto do .7z/.zip para TMP e devolve o maior arquivo (o de estabelecimentos)."""
    import zipfile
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
    return max((f for f in TMP.rglob("*") if f.is_file()), key=lambda f: f.stat().st_size)


def agrega(txt, ano: int) -> tuple[pd.DataFrame, dict]:
    """Soma vínculos ativos por município (código IBGE de 6 dígitos) × natureza."""
    with open(txt, encoding="latin-1") as fh:
        first = fh.readline()
    sep = ";" if first.count(";") > first.count(",") else ","
    header = [h.strip().strip('"') for h in first.rstrip("\r\n").split(sep)]
    cols = find_columns(header)
    usecols = [c for c in (cols["vinculos"], cols["municipio"], cols["natureza"]) if c]
    partes, n = [], 0
    for ch in pd.read_csv(txt, sep=sep, encoding="latin-1", dtype=str, usecols=usecols, chunksize=500_000,
                          quotechar='"', keep_default_na=False, on_bad_lines="skip"):
        n += len(ch)
        vinc = pd.to_numeric(ch[cols["vinculos"]].str.strip(), errors="coerce").fillna(0)
        mun = pd.to_numeric(ch[cols["municipio"]].str.strip(), errors="coerce")
        nat = ch[cols["natureza"]].str.strip().str.zfill(4).str[0] if cols["natureza"] else pd.Series("?", index=ch.index)
        df = pd.DataFrame({"mun6": mun, "publico": (nat == "1"), "vinculos": vinc})
        partes.append(df.groupby(["mun6", "publico"], dropna=False)["vinculos"].sum())
    s = pd.concat(partes).groupby(level=[0, 1], dropna=False).sum().unstack("publico", fill_value=0)
    s = s.rename(columns={False: "emprego_privado", True: "emprego_publico"})
    for c in ("emprego_privado", "emprego_publico"):
        if c not in s:
            s[c] = 0
    s["emprego_formal"] = s["emprego_privado"] + s["emprego_publico"]
    out = s.reset_index().assign(ano=ano)[["ano", "mun6", "emprego_formal", "emprego_privado", "emprego_publico"]]
    info = {"ano": ano, "arquivo": txt.name, "linhas": n, "colunas": {k: v for k, v in cols.items() if v},
            "vinculos_total": int(out["emprego_formal"].sum()),
            "sem_municipio": int(out.loc[out["mun6"].isna(), "emprego_formal"].sum()), "municipios": int(out["mun6"].notna().sum())}
    return out, info


def roda_ano(ano: int, refazer: bool) -> None:
    f = PROC / f"rais_mun_{ano}.csv"
    if f.exists() and not refazer:
        print(f"[{ano}] já existe", flush=True)
        return
    PROC.mkdir(parents=True, exist_ok=True)
    txt = extrair(arquivo_bruto(ano))
    out, info = agrega(txt, ano)
    out.to_csv(f, index=False, encoding="utf-8")
    f.with_suffix(".info.json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"[{ano}] ok: {info['municipios']} municípios, {info['vinculos_total']:,} vínculos", flush=True)


def junta() -> pd.DataFrame:
    p = pd.concat([pd.read_csv(f) for f in sorted(PROC.glob("rais_mun_*.csv"))], ignore_index=True)
    p.to_csv(OUT, index=False, encoding="utf-8")
    return p


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--anos", default="2002-2023")
    a.add_argument("--refazer", action="store_true")
    args = a.parse_args(argv)
    ini, fim = (int(x) for x in args.anos.split("-"))
    falhas = []
    for ano in range(ini, fim + 1):
        try:
            roda_ano(ano, args.refazer)
        except Exception as e:
            print(f"[{ano}] FALHOU: {e}", file=sys.stderr, flush=True)
            falhas.append(ano)
            shutil.rmtree(TMP, ignore_errors=True)
    p = junta()
    print(f"{OUT}: {len(p):,} linhas; falhas: {falhas or 'nenhuma'}")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
