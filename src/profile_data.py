"""Gera o perfil dos dados brutos (T-04): `outputs/tables/data_profile.md`.

Por que existe: antes de montar o painel, precisamos saber o que cada base
tem de verdade: quantas linhas, quais colunas, quanto falta, quais anos e
estados cobre. É o "raio-X" dos dados. Nada aqui altera `data/raw/`.

Também roda o teste do **gate de 11/11**: dá para calcular o subsídio por
operação? Para isso cada operação precisa ter custo financeiro, juros e
prazo preenchidos. O teste mostra, ano a ano, quanto do valor contratado
tem esses campos.

Privacidade (LGPD): nomes de clientes, CNPJs e descrições de projeto nunca
aparecem nas saídas; só contagens.

Uso (a partir da raiz do repositório):
    python -m src.profile_data
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "tables"
PERFIL = OUT / "perfil"  # tabelas intermediárias do raio-X

MISSING_MARKERS = {"", "----------", "-", "NAN", "NONE", "NULL"}
SENSITIVE = {"cliente", "cnpj", "descricao_do_projeto", "numero_do_contrato",
             "cnpj_da_instituicao_financeira_credenciada", "cpf_cnpj", "cnpj_do_agente_financeiro"}
UFS = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG",
       "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"}
TOP_N = 12
MAX_TRACKED = 300  # acima disso, a coluna é tratada como "alta cardinalidade"


def latest(prefix: str, ext: str) -> Path | None:
    """Arquivo mais recente de uma fonte em data/raw (ou None)."""
    files = sorted(RAW.glob(f"{prefix}_????-??-??.{ext}"))
    return files[-1] if files else None


def to_number(s: pd.Series) -> pd.Series:
    """Converte texto no padrão brasileiro ("1234,5") para número."""
    return pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce")


# --------------------------------------------------------------------------
# Perfil genérico de CSV grande, lido em pedaços
# --------------------------------------------------------------------------
class ColumnStats:
    """Acumula estatísticas de uma coluna ao longo dos pedaços do arquivo."""

    def __init__(self, name: str):
        self.name = name
        self.missing = 0
        self.counter: Counter | None = Counter()
        self.n_numeric = 0
        self.n_nonmissing = 0
        self.min = None
        self.max = None

    def update(self, s: pd.Series) -> None:
        clean = s.str.strip()
        miss = clean.isna() | clean.str.upper().isin(MISSING_MARKERS)
        self.missing += int(miss.sum())
        vals = clean[~miss]
        self.n_nonmissing += len(vals)
        num = to_number(vals)
        ok = num.notna()
        self.n_numeric += int(ok.sum())
        if ok.any():
            lo, hi = num[ok].min(), num[ok].max()
            self.min = lo if self.min is None else min(self.min, lo)
            self.max = hi if self.max is None else max(self.max, hi)
        if self.counter is not None:
            self.counter.update(vals.value_counts().to_dict())
            if len(self.counter) > MAX_TRACKED:
                self.counter = None  # alta cardinalidade: paramos de contar

    def is_numeric(self) -> bool:
        return self.n_nonmissing > 0 and self.n_numeric / self.n_nonmissing > 0.98


def profile_operations(path: Path, chunksize: int = 400_000) -> dict:
    """Perfil de uma base de operações do BNDES + teste do gate por ano."""
    stats: dict[str, ColumnStats] = {}
    gate_parts, d004_parts, custo_parts, uf_parts = [], [], [], []
    n_rows = 0
    reader = pd.read_csv(path, sep=";", encoding="latin-1", dtype=str,
                         chunksize=chunksize, keep_default_na=False)
    for chunk in reader:
        n_rows += len(chunk)
        for c in chunk.columns:
            stats.setdefault(c, ColumnStats(c)).update(chunk[c])
        gate_parts.append(_gate_chunk(chunk))
        d004_parts.append(_d004_chunk(chunk))
        cu = _custo_chunk(chunk)
        custo_parts.append(cu.groupby("custo_financeiro")[["n_operacoes", "valor_contratado"]].sum())
        uf_parts.append(cu.groupby("uf")[["n_operacoes", "valor_contratado"]].sum())
    gate = pd.concat(gate_parts).groupby("ano").sum()
    d004 = pd.concat(d004_parts).groupby(["modalidade", "forma", "natureza"]).sum()
    custo = pd.concat(custo_parts).groupby(level=0).sum().sort_values("valor_contratado", ascending=False)
    ufs = pd.concat(uf_parts).groupby(level=0).sum().sort_values("valor_contratado", ascending=False)
    return {"path": path, "rows": n_rows, "stats": stats, "gate": gate, "d004": d004,
            "custo": custo, "ufs": ufs}


def _col(chunk: pd.DataFrame, *names: str) -> pd.Series | None:
    for n in names:
        if n in chunk.columns:
            return chunk[n]
    return None


def _is_missing(s: pd.Series) -> pd.Series:
    t = s.str.strip()
    return t.isna() | t.str.upper().isin(MISSING_MARKERS)


def _gate_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    """Por ano: valor contratado total e quanto dele tem taxa e prazo utilizáveis."""
    data = _col(chunk, "data_da_contratacao")
    ano = pd.to_datetime(data, errors="coerce").dt.year if data is not None else to_number(_col(chunk, "ano"))
    valor = to_number(_col(chunk, "valor_contratado_reais", "valor_da_operacao_em_reais")).fillna(0)
    custo = _col(chunk, "custo_financeiro")
    juros = to_number(_col(chunk, "juros"))
    car = to_number(_col(chunk, "prazo_carencia_meses")).fillna(0)
    amo = to_number(_col(chunk, "prazo_amortizacao_meses")).fillna(0)
    uf = _col(chunk, "uf").str.strip().str.upper()
    mun = _col(chunk, "municipio_codigo")

    has_custo = ~_is_missing(custo)
    has_juros = juros.notna()
    has_prazo = (car + amo) > 0
    usable = has_custo & has_juros & has_prazo
    uf_ok = uf.isin(UFS)
    mun_ok = _valid_municipio(mun) if mun is not None else pd.Series(False, index=chunk.index)
    df = pd.DataFrame({
        "ano": ano,
        "n_operacoes": 1,
        "valor_contratado": valor,
        "valor_com_custo": valor.where(has_custo, 0),
        "valor_com_juros": valor.where(has_juros, 0),
        "valor_com_prazo": valor.where(has_prazo, 0),
        "valor_utilizavel": valor.where(usable, 0),
        "valor_uf_invalida": valor.where(~uf_ok, 0),
        "valor_municipio_invalido": valor.where(~mun_ok, 0),
    })
    return df.dropna(subset=["ano"]).groupby("ano").sum()


# Códigos IBGE de UF (os 2 primeiros dígitos do código de município)
UF_IBGE = {11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29,
           31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53}


def _valid_municipio(s: pd.Series) -> pd.Series:
    """Código IBGE de município válido: 7 dígitos e começa com um código de UF."""
    n = to_number(s.str.strip())
    return n.between(1_000_000, 5_399_999) & (n // 100_000).isin(UF_IBGE)


def _custo_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    """Valor contratado por custo financeiro e por UF bruta (para ver o peso de cada um)."""
    valor = to_number(_col(chunk, "valor_contratado_reais", "valor_da_operacao_em_reais")).fillna(0)
    return pd.DataFrame({
        "custo_financeiro": _col(chunk, "custo_financeiro").str.strip(),
        "uf": _col(chunk, "uf").str.strip().str.upper(),
        "n_operacoes": 1,
        "valor_contratado": valor,
    })


def _natureza_grupo(s: pd.Series) -> pd.Series:
    """Agrupa a natureza do cliente: privada, administração pública direta, outra pública."""
    t = s.str.strip().str.upper()
    out = pd.Series("outra/sem informação", index=s.index)
    out[t.str.contains("PRIVAD", na=False)] = "privada"
    out[t.str.contains("PÚBLICA|PUBLICA", na=False)] = "pública (indireta/empresas públicas)"
    out[t.str.contains("ADMINISTRAÇÃO PÚBLICA DIRETA|ADMINISTRACAO PUBLICA DIRETA", na=False)] = "administração pública direta"
    return out


def _d004_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    """Valor contratado por modalidade × forma de apoio × natureza (teste da D-004)."""
    valor = to_number(_col(chunk, "valor_contratado_reais", "valor_da_operacao_em_reais")).fillna(0)
    mod = _col(chunk, "modalidade_de_apoio")
    forma = _col(chunk, "forma_de_apoio")
    nat = _col(chunk, "natureza_do_cliente")
    df = pd.DataFrame({
        "modalidade": mod.str.strip() if mod is not None else "(sem coluna)",
        "forma": forma.str.strip() if forma is not None else "(sem coluna)",
        "natureza": _natureza_grupo(nat) if nat is not None else "(sem coluna)",
        "n_operacoes": 1,
        "valor_contratado": valor,
    })
    return df.groupby(["modalidade", "forma", "natureza"]).sum()


def profile_desembolsos(path: Path, chunksize: int = 1_000_000) -> dict:
    """Desembolsos mensais: cobertura por ano, UF, município e produto."""
    by_year, by_uf, by_prod = [], [], []
    n_rows = 0
    cols = None
    for chunk in pd.read_csv(path, sep=";", encoding="latin-1", dtype=str,
                             chunksize=chunksize, keep_default_na=False):
        cols = list(chunk.columns)
        n_rows += len(chunk)
        v = to_number(chunk["desembolsos_reais"]).fillna(0)
        uf = chunk["uf"].str.strip().str.upper()
        mun_ok = _valid_municipio(chunk["municipio_codigo"])
        df = pd.DataFrame({"ano": chunk["ano"].astype(int), "uf": uf,
                           "produto": chunk["produto"].str.strip(), "n": 1, "valor": v,
                           "valor_mun_invalido": v.where(~mun_ok, 0)})
        by_year.append(df.groupby("ano")[["n", "valor", "valor_mun_invalido"]].sum())
        by_uf.append(df.groupby("uf")[["n", "valor"]].sum())
        by_prod.append(df.groupby("produto")[["n", "valor"]].sum())
    agg = lambda parts: pd.concat(parts).groupby(level=0).sum()
    return {"path": path, "rows": n_rows, "cols": cols, "ano": agg(by_year),
            "uf": agg(by_uf).sort_values("valor", ascending=False),
            "produto": agg(by_prod).sort_values("valor", ascending=False)}


def section_desembolsos(p: dict, oficial: pd.Series | None) -> list[str]:
    L = ["## BNDES: desembolsos mensais", "",
         f"Arquivo `{p['path'].name}` · **{_br(p['rows'])} linhas**. Desembolso é o dinheiro que efetivamente saiu, mês a mês "
         "(diferente do valor contratado, que é a promessa no contrato). A base é agregada: não tem cliente, modalidade nem natureza do cliente.", "",
         "Colunas: " + ", ".join(f"`{c}`" for c in p["cols"]), ""]
    total = p["uf"]["valor"].sum()
    L += ["### Por ano, e conferência com o total oficial por UF", "",
          "A coluna *oficial* vem de `bndes_desembolsos_por_uf` (R$ milhões). Se as duas bases batem, a diferença fica perto de zero.", "",
          "| Ano | Linhas | Desembolsado (R$ bi, nominal) | Oficial (R$ bi) | Diferença | Sem município válido |", "|---|---|---|---|---|---|"]
    for ano, r in p["ano"].iterrows():
        if not 2002 <= ano <= 2026:
            continue
        of = oficial.get(ano) * 1e6 if oficial is not None and ano in oficial.index else None
        dif = _pct(r["valor"] - of, of) if of else "—"
        L.append(f"| {ano} | {_br(r['n'])} | {_fmt_bi(r['valor'])} | {_fmt_bi(of) if of else '—'} | {dif} | {_pct(r['valor_mun_invalido'], r['valor'])} |")
    L.append("")
    L += ["### Valores do campo `uf`", "", "| UF | Linhas | Desembolsado (R$ bi) | % do valor |", "|---|---|---|---|"]
    for k, r in p["uf"].iterrows():
        L.append(f"| {k or '(vazio)'} | {_br(r['n'])} | {_fmt_bi(r['valor'])} | {_pct(r['valor'], total)} |")
    L += ["", "### Produtos (para separar exportação e não reembolsável, D-004)", "",
          "| Produto | Linhas | Desembolsado (R$ bi) | % do valor |", "|---|---|---|---|"]
    for k, r in p["produto"].iterrows():
        L.append(f"| {k} | {_br(r['n'])} | {_fmt_bi(r['valor'])} | {_pct(r['valor'], total)} |")
    L.append("")
    return L


# --------------------------------------------------------------------------
# Séries pequenas (BCB, IBGE, totais do BNDES por UF)
# --------------------------------------------------------------------------
def profile_sgs(path: Path) -> dict:
    d = pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))
    d["data"] = pd.to_datetime(d["data"], dayfirst=True)
    d["valor"] = pd.to_numeric(d["valor"], errors="coerce")
    full = pd.date_range(d["data"].min(), d["data"].max(), freq="MS")
    missing = sorted(set(full) - set(d["data"]))
    return {"n": len(d), "ini": d["data"].min().date(), "fim": d["data"].max().date(),
            "faltantes": len(missing), "nulos": int(d["valor"].isna().sum()),
            "min": d["valor"].min(), "max": d["valor"].max(), "dup": int(d["data"].duplicated().sum())}


def profile_sidra(path: Path) -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))
    d = pd.DataFrame(raw[1:])  # a 1ª linha do SIDRA é o cabeçalho
    d["valor"] = pd.to_numeric(d["V"], errors="coerce")
    anos = sorted(d["D3C"].astype(int).unique())
    ufs = d["D1C"].nunique()
    gaps = [a for a in range(anos[0], anos[-1] + 1) if a not in anos]
    return {"n": len(d), "ufs": ufs, "anos": f"{anos[0]}–{anos[-1]}", "anos_ausentes": gaps,
            "nulos": int(d["valor"].isna().sum()), "unidade": d["MN"].iloc[0],
            "variavel": d["D2N"].iloc[0]}


def profile_bndes_uf(path: Path) -> dict:
    d = pd.read_csv(path, sep=";", dtype=str)
    ufs = [c for c in d.columns if c not in ("ano", "mes")]
    vals = d[ufs].apply(to_number)
    d["ano"] = d["ano"].astype(int)
    anual = vals.groupby(d["ano"]).sum().sum(axis=1)
    return {"n": len(d), "ufs": len(ufs), "anos": f"{d['ano'].min()}–{d['ano'].max()}",
            "nulos": int(vals.isna().sum().sum()), "anual": anual,
            "meses_ultimo_ano": int((d["ano"] == d["ano"].max()).sum())}


# --------------------------------------------------------------------------
# Relatório
# --------------------------------------------------------------------------
def _br(x: float, dec: int = 0) -> str:
    """Número no padrão brasileiro: 1.234,5."""
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _fmt_bi(x: float) -> str:
    return _br(x / 1e9, 1)


def _pct(a: float, b: float) -> str:
    return "—" if not b else f"{_br(100 * a / b, 1)}%"


def section_operations(title: str, p: dict) -> list[str]:
    L = [f"## {title}", "", f"Arquivo: `{p['path'].name}` · **{_br(p['rows'])} linhas** (cada linha é um subcrédito: a parte de um contrato com condições próprias).", ""]
    L += ["### Colunas", "", "| Coluna | Tipo | Faltantes | Valores |", "|---|---|---|---|"]
    for c, s in p["stats"].items():
        tipo = "número" if s.is_numeric() else "texto"
        falt = _pct(s.missing, p["rows"])
        if c in SENSITIVE:
            vals = "(omitido: dado identificável)"
        elif s.is_numeric() and s.min is not None:
            vals = f"mín {_br(s.min, 2)} · máx {_br(s.max, 2)}"
        elif s.counter is None:
            vals = f"mais de {MAX_TRACKED} valores distintos"
        else:
            top = s.counter.most_common(5)
            vals = f"{len(s.counter)} distintos; ex.: " + "; ".join(f"{k} ({_br(v)})" for k, v in top)
        L.append(f"| `{c}` | {tipo} | {falt} | {vals.replace('|', '/')} |")
    L.append("")

    total_valor = p["custo"]["valor_contratado"].sum()
    L += ["### Custo financeiro, por valor contratado", "",
          "É o indexador do contrato (TJLP, TLP, Selic, taxa fixa...). O subsídio depende dele: cada indexador precisa de uma série de juros para ser calculado.", "",
          "| Custo financeiro | Subcréditos | Contratado (R$ bi, nominal) | % do valor |", "|---|---|---|---|"]
    for k, r in p["custo"].head(TOP_N).iterrows():
        L.append(f"| {k} | {_br(r['n_operacoes'])} | {_fmt_bi(r['valor_contratado'])} | {_pct(r['valor_contratado'], total_valor)} |")
    resto = p["custo"].iloc[TOP_N:]
    if len(resto):
        L.append(f"| outros {len(resto)} valores | {_br(resto['n_operacoes'].sum())} | {_fmt_bi(resto['valor_contratado'].sum())} | {_pct(resto['valor_contratado'].sum(), total_valor)} |")
    L.append("")

    bad_uf = p["ufs"][~p["ufs"].index.isin(UFS)]
    if len(bad_uf):
        L += ["### Valores de UF que não são estados", "",
              "| Valor no campo `uf` | Subcréditos | Contratado (R$ bi) | % do valor |", "|---|---|---|---|"]
        for k, r in bad_uf.iterrows():
            L.append(f"| {k or '(vazio)'} | {_br(r['n_operacoes'])} | {_fmt_bi(r['valor_contratado'])} | {_pct(r['valor_contratado'], total_valor)} |")
        L.append("")

    g = p["gate"]
    g = g[(g.index >= 1995) & (g.index <= 2026)]
    L += ["### Teste do gate: o valor contratado tem taxa e prazo?", "",
          "Para calcular o subsídio de uma operação, precisamos de três campos: custo financeiro, juros e prazo (carência + amortização). "
          "A coluna **utilizável** é a parte do valor contratado que tem os três. As duas últimas colunas mostram a parte do valor "
          "sem UF válida e sem código IBGE de município válido. Valores nominais, em R$ bilhões.", "",
          "| Ano | Subcréditos | Contratado (R$ bi) | Com custo | Com juros | Com prazo | **Utilizável** | Sem UF válida | Sem município válido |",
          "|---|---|---|---|---|---|---|---|---|"]
    for ano, r in g.iterrows():
        vc = r["valor_contratado"]
        L.append(f"| {int(ano)} | {_br(r['n_operacoes'])} | {_fmt_bi(vc)} | {_pct(r['valor_com_custo'], vc)} | "
                 f"{_pct(r['valor_com_juros'], vc)} | {_pct(r['valor_com_prazo'], vc)} | **{_pct(r['valor_utilizavel'], vc)}** | "
                 f"{_pct(r['valor_uf_invalida'], vc)} | {_pct(r['valor_municipio_invalido'], vc)} |")
    tot = g.sum()
    per = g.loc[2002:2023].sum()
    L += ["", f"**Total 2002–2023:** utilizável = {_pct(per['valor_utilizavel'], per['valor_contratado'])} do valor contratado; "
          f"sem UF válida = {_pct(per['valor_uf_invalida'], per['valor_contratado'])}; "
          f"sem município válido = {_pct(per['valor_municipio_invalido'], per['valor_contratado'])}. "
          f"Período inteiro: utilizável = {_pct(tot['valor_utilizavel'], tot['valor_contratado'])}.", ""]

    d = p["d004"].reset_index().sort_values("valor_contratado", ascending=False)
    L += ["### Teste da D-004: dá para separar as categorias?", "",
          "A D-004 pede crédito reembolsável para empresas no modelo principal e o setor público à parte. "
          "A tabela mostra se os campos de modalidade, forma de apoio e natureza do cliente fazem essa separação.", "",
          "| Modalidade | Forma de apoio | Natureza do cliente | Operações | Contratado (R$ bi, nominal) |", "|---|---|---|---|---|"]
    for _, r in d.iterrows():
        L.append(f"| {r['modalidade']} | {r['forma']} | {r['natureza']} | {_br(r['n_operacoes'])} | {_fmt_bi(r['valor_contratado'])} |")
    L.append("")
    return L


def build_report() -> str:
    L = ["# Perfil dos dados brutos (T-04)", "",
         "> Gerado por `src/profile_data.py`. Não edite à mão; rode o script de novo.", "",
         "**Rótulo:** DESCRITIVO. Aqui só contamos e conferimos; nenhum número mede efeito.", ""]

    ops = [("BNDES: operações não automáticas (diretas e indiretas)", "bndes_operacoes_nao_automaticas"),
           ("BNDES: operações indiretas automáticas", "bndes_operacoes_indiretas_automaticas")]
    for title, prefix in ops:
        path = latest(prefix, "csv")
        if path is None:
            L += [f"## {title}", "", "**Arquivo ainda não baixado.** Rode `python -m src.download`.", ""]
            continue
        print(f"perfilando {path.name}...")
        p = profile_operations(path)
        p["gate"].to_csv(PERFIL / f"gate_{prefix}.csv")
        p["d004"].to_csv(PERFIL / f"d004_{prefix}.csv")
        p["custo"].to_csv(PERFIL / f"custo_financeiro_{prefix}.csv")
        L += section_operations(title, p)

    path = latest("bndes_desembolsos_por_uf", "csv")
    b = profile_bndes_uf(path) if path else None

    dpath = latest("bndes_desembolsos_mensais", "csv")
    if dpath:
        print(f"perfilando {dpath.name}...")
        dp = profile_desembolsos(dpath)
        dp["ano"].to_csv(PERFIL / "desembolsos_mensais_por_ano.csv")
        L += section_desembolsos(dp, b["anual"] if b else None)
    else:
        L += ["## BNDES: desembolsos mensais", "", "**Arquivo ainda não baixado.**", ""]

    if path:
        L += ["## BNDES: total oficial de desembolsos por UF (para conciliação)", "",
              f"Arquivo `{path.name}` · {b['n']} linhas (ano × mês) · {b['ufs']} UFs em colunas · {b['anos']} · "
              f"{b['nulos']} valores vazios · {b['meses_ultimo_ano']} meses no último ano.",
              "Unidade: R$ milhões nominais (confirmado: a soma anual bate com a base de desembolsos mensais, em reais).", "",
              "| Ano | Total (soma das UFs) |", "|---|---|"]
        for ano, v in b["anual"].items():
            if 2002 <= ano <= 2026:
                L.append(f"| {ano} | {_br(v)} |")
        L.append("")

    L += ["## Banco Central (SGS): juros e inflação", "",
          "| Série | Registros | Início | Fim | Meses faltando | Nulos | Mín | Máx |", "|---|---|---|---|---|---|---|---|"]
    for name, prefix in [("Selic acumulada no mês, % (SGS 4390)", "bcb_selic_mensal"),
                         ("TJLP, % a.a. (SGS 256)", "bcb_tjlp"),
                         ("IPCA, variação mensal % (SGS 433)", "bcb_ipca_mensal")]:
        path = latest(prefix, "json")
        if path:
            s = profile_sgs(path)
            L.append(f"| {name} | {s['n']} | {s['ini']} | {s['fim']} | {s['faltantes']} | {s['nulos']} | {s['min']} | {s['max']} |")
    L.append("")

    L += ["## IBGE (SIDRA): PIB e população por UF", "",
          "| Série | Registros | UFs | Anos | Anos ausentes | Nulos | Unidade |", "|---|---|---|---|---|---|---|"]
    for prefix in ["ibge_pib_uf", "ibge_populacao_uf"]:
        path = latest(prefix, "json")
        if path:
            s = profile_sidra(path)
            gaps = ", ".join(map(str, s["anos_ausentes"])) or "nenhum"
            L.append(f"| {s['variavel']} | {s['n']} | {s['ufs']} | {s['anos']} | {gaps} | {s['nulos']} | {s['unidade']} |")
    L.append("")
    return "\n".join(L)


def main() -> None:
    PERFIL.mkdir(parents=True, exist_ok=True)
    report = build_report()
    (OUT / "data_profile.md").write_text(report, encoding="utf-8")
    print(f"salvo em {OUT / 'data_profile.md'}")


if __name__ == "__main__":
    main()
