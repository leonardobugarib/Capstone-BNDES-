"""T-12: custo fiscal (subsídio implícito) de cada contrato do BNDES, nos três cenários da D-001a.

Por que existe: a D-001 define o custo fiscal como o valor presente da diferença entre o custo
de oportunidade do Tesouro e a taxa que o contrato cobra, aplicada ao saldo devedor. Em linguagem
de negócio: se o Tesouro capta a 12% e o contrato cobra 7%, cada R$ 100 de saldo custa R$ 5 por
ano ao Tesouro enquanto o contrato estiver vivo. Somamos esse custo mês a mês e trazemos para o dia
da contratação.

Regras (D-001, D-001a, D-004, D-007, D-011, D-014, D-023):
- Contrato a contrato, nas duas bases de operações (não automáticas e indiretas automáticas),
  só reembolsável, contratado de 2002 a 2023. Principal = empresas; setor público = robustez.
- Visão na contratação: taxas do mês da contratação, fixas pela vida do contrato.
- Valor = valor desembolsado, liberado no mês da contratação. Saldo cheio na carência (só juros)
  e amortização constante depois. Teto (robustez) = saldo cheio até o fim ("valor × prazo").
- Taxa do contrato = (1 + indexador) × (1 + juros) − 1. TAXA FIXA: `juros` é a taxa cheia.
  TLP e IPCA viram nominais com o Focus (IPCA esperado 12 meses).
- Cenários: DPMFi (principal, desde dez/2010), Selic, NTN-B 5 anos + Focus (desde dez/2004).
  Desconto pelo próprio cenário. Subsídio negativo é mantido.
- Indexadores sem fórmula verificada ficam fora e vão para a tabela de cobertura.
- Resultado em R$ de 2024 pelo IPCA do mês da contratação.

Tudo aqui é DESCRITIVO (uma estimativa contábil de custo), não um efeito causal.

Saídas: `data/processed/t12_subsidio_agregado.csv` (ano × UF × indexador × público × base),
`outputs/tables/t12_custo_fiscal.md`, `outputs/tables/t12_custo_fiscal.csv`.
Uso: python -m src.fiscal_cost --refazer  (cerca de 1 min: lê as bases de operações inteiras; sem --refazer, só refaz o relatório)
"""

from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import pandas as pd

from src.build_panel import OUT_PANEL, ipca_fatores
from src.profile_data import ROOT, UFS, latest, to_number

PROC = ROOT / "data" / "processed"
OUT_AGG = PROC / "t12_subsidio_agregado.csv"
OUT_MD = ROOT / "outputs" / "tables" / "t12_custo_fiscal.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t12_custo_fiscal.csv"

ANOS = range(2002, 2024)
MANCHETE = (2011, 2023)  # D-014: a DPMFi começa em dez/2010
CALCULAVEIS = ("TJLP", "TAXA FIXA", "TLP", "SELIC", "IPCA")  # D-023 (4)
CENARIOS = {"dpmfi": "DPMFi (principal)", "selic": "Selic", "ntnb": "NTN-B 5 anos"}
BASES = [("bndes_operacoes_nao_automaticas", "nao_automaticas", "valor_contratado_reais"),
         ("bndes_operacoes_indiretas_automaticas", "indiretas_automaticas", "valor_da_operacao_em_reais")]
USECOLS = ["uf", "data_da_contratacao", "valor_desembolsado_reais", "custo_financeiro", "juros",
           "prazo_carencia_meses", "prazo_amortizacao_meses", "modalidade_de_apoio", "natureza_do_cliente"]


# ----------------------------------------------------------------------------- matemática
def mensal(taxa_aa: np.ndarray) -> np.ndarray:
    """Taxa anual em % -> taxa mensal equivalente (fração). Ex.: 12,68% a.a. -> 1,0% a.m."""
    return (1 + np.asarray(taxa_aa, dtype=float) / 100) ** (1 / 12) - 1


def fator_saldo(q: np.ndarray, car: np.ndarray, amo: np.ndarray, teto: bool = False) -> np.ndarray:
    """Soma descontada do saldo devedor por R$ 1 desembolsado: Σ_m saldo_m · q^m.

    `q` = 1/(1 + custo de oportunidade mensal). Saldo do mês m = saldo no início do mês (é sobre ele
    que se paga juro). Carência: saldo 1 por `car` meses. Amortização: `amo` parcelas iguais, então o
    saldo no início da k-ésima é 1 − (k−1)/amo. Com `teto=True`, saldo 1 durante car + amo meses.
    Fórmulas fechadas das somas geométricas (conferidas contra a soma mês a mês em tests/).
    """
    q, car, amo = (np.asarray(x, dtype=float) for x in (q, car, amo))
    g = lambda n: q * (1 - q ** n) / (1 - q)  # Σ_{m=1}^{n} q^m  # noqa: E731
    if teto:
        return g(car + amo)
    # Σ_{k=1}^{A} (k−1) q^k = q · Σ_{j=0}^{A−1} j q^j = q · q(1 − A q^{A−1} + (A−1) q^A) / (1−q)^2
    with np.errstate(divide="ignore", invalid="ignore"):
        s_j = q * q * (1 - amo * q ** (amo - 1) + (amo - 1) * q ** amo) / (1 - q) ** 2
        amort = np.where(amo > 0, q ** car * (g(amo) - s_j / np.where(amo > 0, amo, 1)), 0.0)
    return g(car) + amort


def subsidio(valor: np.ndarray, taxa_contrato_aa: np.ndarray, bench_aa: np.ndarray,
             car: np.ndarray, amo: np.ndarray, teto: bool = False) -> np.ndarray:
    """Valor presente (na contratação) do subsídio: valor × (b − r) mensal × soma descontada do saldo."""
    rb, rr = mensal(bench_aa), mensal(taxa_contrato_aa)
    return np.asarray(valor, dtype=float) * (rb - rr) * fator_saldo(1 / (1 + rb), car, amo, teto)


def nominal(real_aa: pd.Series, inflacao_aa: pd.Series) -> pd.Series:
    """Taxa real + inflação esperada -> nominal (% a.a.): (1 + real)(1 + π) − 1."""
    return ((1 + real_aa / 100) * (1 + inflacao_aa / 100) - 1) * 100


# ----------------------------------------------------------------------------- taxas
def taxas() -> pd.DataFrame:
    """Taxas do mês da contratação (% a.a.) + fator para R$ de 2024."""
    t = pd.read_csv(PROC / "taxas_mensais.csv", parse_dates=["mes"])
    pi = t["ipca_esperado_12m"]
    out = pd.DataFrame({
        "mes": t["mes"],
        "idx_TJLP": t["tjlp_aa"], "idx_SELIC": t["selic_aa"], "idx_TAXA FIXA": 0.0,
        "idx_TLP": nominal(t["tlp_real_aa"], pi), "idx_IPCA": pi,
        "b_dpmfi": t["dpmfi_custo_medio_aa"], "b_selic": t["selic_aa"], "b_ntnb": nominal(t["ntnb_5a_real_aa"], pi),
    })
    f = ipca_fatores()[["mes", "fator_2024"]]
    return out.merge(f, on="mes", how="left", validate="one_to_one")


# ----------------------------------------------------------------------------- contratos
def calcula_chunk(ch: pd.DataFrame, base: str, tx: pd.DataFrame) -> pd.DataFrame:
    """Subsídio de cada contrato de um pedaço da base, já agregado por ano × UF × indexador × público."""
    mes = pd.to_datetime(ch["data_da_contratacao"].str[:7] + "-01", errors="coerce")
    reemb = ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL")
    ok = reemb & mes.dt.year.isin(ANOS)
    ch, mes = ch[ok], mes[ok]
    if ch.empty:
        return pd.DataFrame()
    uf = ch["uf"].str.strip().str.upper()
    cf = ch["custo_financeiro"].str.strip().str.upper()
    d = pd.DataFrame({
        "ano": mes.dt.year.to_numpy(), "mes": mes.to_numpy(), "base": base,
        "uf": uf.where(uf.isin(UFS), "IE").to_numpy(),
        "indexador": cf.to_numpy(),
        "publico": ch["natureza_do_cliente"].str.strip().str.upper().str.contains("PÚBLICA|PUBLICA", na=False).to_numpy(),
        "v": to_number(ch["valor_desembolsado_reais"]).fillna(0).to_numpy(),
        "juros": to_number(ch["juros"]).to_numpy(),
        "car": pd.to_numeric(ch["prazo_carencia_meses"], errors="coerce").to_numpy(),
        "amo": pd.to_numeric(ch["prazo_amortizacao_meses"], errors="coerce").to_numpy(),
    })
    d = d.merge(tx, on="mes", how="left", validate="many_to_one")
    d["v_real"] = d["v"] * d["fator_2024"]
    calc = d["indexador"].isin(CALCULAVEIS)
    idx = np.select([d["indexador"].eq(c) for c in CALCULAVEIS], [d[f"idx_{c}"] for c in CALCULAVEIS], np.nan)
    d["r"] = np.where(calc, ((1 + idx / 100) * (1 + d["juros"] / 100) - 1) * 100, np.nan)
    d.loc[d["indexador"].eq("TAXA FIXA"), "r"] = d["juros"]  # taxa cheia (D-023)
    # robustez "sem spread": só o custo financeiro (o indexador), como na relação Tesouro → BNDES
    d["r0"] = np.where(d["indexador"].eq("TAXA FIXA"), d["juros"], idx)
    prazo_ok = d["car"].notna() & d["amo"].notna() & (d["car"] >= 0) & (d["amo"] >= 0)
    d["status"] = np.select(
        [~calc, d["r"].isna(), ~prazo_ok],
        ["fora: indexador sem fórmula", "fora: taxa do indexador ausente no mês", "fora: prazo ausente"], "calculado")
    cols = {"n": ("v", "size"), "valor_nominal": ("v", "sum"), "valor_real": ("v_real", "sum")}
    calc_ok = d["status"].eq("calculado")
    for c in CENARIOS:
        b = d[f"b_{c}"]
        tem = calc_ok & b.notna()
        for teto, suf in [(False, ""), (True, "_teto")]:
            s = np.zeros(len(d))
            s[tem.to_numpy()] = subsidio(d.loc[tem, "v_real"], d.loc[tem, "r"], b[tem], d.loc[tem, "car"], d.loc[tem, "amo"], teto)
            d[f"subs_{c}{suf}"] = s
            cols[f"subs_{c}{suf}"] = (f"subs_{c}{suf}", "sum")
        s0 = np.zeros(len(d))
        s0[tem.to_numpy()] = subsidio(d.loc[tem, "v_real"], d.loc[tem, "r0"], b[tem], d.loc[tem, "car"], d.loc[tem, "amo"])
        d[f"subs_{c}_semspread"] = s0
        cols[f"subs_{c}_semspread"] = (f"subs_{c}_semspread", "sum")
        d[f"vb_{c}"] = np.where(tem, d["v_real"], 0.0)  # valor com benchmark (denominador da taxa de subsídio)
        d[f"vr_{c}"] = np.where(tem, d["v_real"] * d["r"], 0.0)  # para a taxa média do contrato
        d[f"vbb_{c}"] = np.where(tem, d["v_real"] * b, 0.0)  # para o custo de oportunidade médio
        d[f"vprazo_{c}"] = np.where(tem, d["v_real"] * (d["car"] + d["amo"]), 0.0)
        for k in ("vb", "vr", "vbb", "vprazo"):
            cols[f"{k}_{c}"] = (f"{k}_{c}", "sum")
    return d.groupby(["ano", "uf", "indexador", "publico", "base", "status"]).agg(**cols)


def calcula_tudo() -> pd.DataFrame:
    """Lê as duas bases de operações em pedaços e devolve o agregado."""
    tx = taxas()
    partes = []
    for prefix, base, _ in BASES:
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000,
                              keep_default_na=False, usecols=USECOLS):
            partes.append(calcula_chunk(ch, base, tx))
    agg = pd.concat(partes).groupby(level=list(range(6))).sum().reset_index()
    return agg


# ----------------------------------------------------------------------------- tabelas
def _br(x: float, casas: int = 1) -> str:
    if pd.isna(x):
        return "—"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def resumo(d: pd.DataFrame, por: list[str] | None = None) -> pd.DataFrame:
    """Soma e indicadores (R$ bi de 2024, taxa de subsídio, taxas médias) por grupo."""
    g = d.groupby(por) if por else d.assign(_t="total").groupby("_t")
    s = g.sum(numeric_only=True)
    out = pd.DataFrame({"n": s["n"], "valor_bi": s["valor_real"] / 1e9})
    for c in CENARIOS:
        out[f"subs_{c}_bi"] = s[f"subs_{c}"] / 1e9
        out[f"teto_{c}_bi"] = s[f"subs_{c}_teto"] / 1e9
        out[f"semspread_{c}_bi"] = s[f"subs_{c}_semspread"] / 1e9
        out[f"taxa_subs_{c}_pct"] = 100 * s[f"subs_{c}"] / s[f"vb_{c}"].replace(0, np.nan)
        out[f"cobertura_{c}_pct"] = 100 * s[f"vb_{c}"] / s["valor_real"].replace(0, np.nan)
        out[f"taxa_contrato_{c}_aa"] = s[f"vr_{c}"] / s[f"vb_{c}"].replace(0, np.nan)
        out[f"bench_{c}_aa"] = s[f"vbb_{c}"] / s[f"vb_{c}"].replace(0, np.nan)
        out[f"prazo_{c}_anos"] = s[f"vprazo_{c}"] / s[f"vb_{c}"].replace(0, np.nan) / 12
    return out


def tabela_md(t: pd.DataFrame, rotulo: str, cols: list[tuple[str, str, int]]) -> list[str]:
    L = ["| " + rotulo + " | " + " | ".join(c[1] for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for i, r in t.iterrows():
        L.append(f"| {i} | " + " | ".join(_br(r[c[0]], c[2]) for c in cols) + " |")
    return L


COLS3 = [("valor_bi", "Desembolsado (R$ bi)", 1), ("subs_dpmfi_bi", "Subsídio DPMFi (R$ bi)", 1),
         ("subs_selic_bi", "Subsídio Selic (R$ bi)", 1), ("subs_ntnb_bi", "Subsídio NTN-B (R$ bi)", 1),
         ("taxa_subs_dpmfi_pct", "% do valor, DPMFi", 1), ("taxa_subs_selic_pct", "% Selic", 1), ("taxa_subs_ntnb_pct", "% NTN-B", 1)]


def populacao_media() -> pd.Series:
    p = pd.read_csv(OUT_PANEL, usecols=["uf", "ano", "populacao"])
    return p[p["ano"].between(*MANCHETE)].groupby("uf")["populacao"].mean()


def relatorio(agg: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    hoje = dt.date.today().isoformat()
    emp = agg[~agg["publico"]]
    calc = emp[emp["status"].eq("calculado")]
    man = calc[calc["ano"].between(*MANCHETE)]
    tot = resumo(man).iloc[0]
    tot_all = resumo(calc).iloc[0]
    csv = []

    # cobertura
    cob = emp.groupby("status")["valor_real"].sum() / 1e9
    cob_idx = emp[~emp["indexador"].isin(CALCULAVEIS)].groupby("indexador")["valor_real"].sum().sort_values(ascending=False) / 1e9
    v_emp = emp["valor_real"].sum() / 1e9
    v_pub = agg.loc[agg["publico"], "valor_real"].sum() / 1e9

    L = ["# T-12: custo fiscal (subsídio implícito) dos contratos do BNDES, 2002 a 2023", "",
         f"> Gerado por `src/fiscal_cost.py` em {hoje}. **DESCRITIVO**: uma estimativa contábil de quanto o crédito do BNDES custou ao "
         "Tesouro, não um efeito causal. Regras: D-001, D-001a (três cenários sempre juntos), D-004, D-007, D-011, D-014 e D-023. "
         "Análise separada do modelo de emprego (D-011): aqui não há razão custo por emprego.", "",
         "## Resumo em uma tela", "",
         "**A pergunta.** Quanto o Tesouro deixou de ganhar ao emprestar, via BNDES, mais barato do que o próprio custo de captação? "
         "Analogia: um pai que pega dinheiro no banco a 12% ao ano e empresta ao filho a 7%. O custo para o pai é a diferença, "
         "5% ao ano sobre o saldo, enquanto o filho estiver devendo.", "",
         "**Como.** Para cada contrato: (custo de oportunidade do Tesouro − taxa do contrato) × saldo devedor, mês a mês, "
         "trazido a valor presente na data da contratação. O custo de oportunidade tem três versões (D-001a): "
         "**DPMFi** (o custo médio a que o Tesouro emitiu dívida nos 12 meses anteriores; é a régua oficial do Tesouro e a principal), "
         "**Selic** (juro de curto prazo; costuma ser o teto) e **NTN-B de 5 anos** (juro real de longo prazo mais a inflação esperada).", "",
         f"**Manchete ({MANCHETE[0]} a {MANCHETE[1]}, empresas, cenário DPMFi).** Contratos com R$ {_br(tot['valor_bi'], 0)} bi desembolsados "
         f"(R$ de 2024) geraram um subsídio de **R$ {_br(tot['subs_dpmfi_bi'], 0)} bi**, ou **{_br(tot['taxa_subs_dpmfi_pct'])}% do valor emprestado**. "
         f"Nos outros cenários: Selic R$ {_br(tot['subs_selic_bi'], 0)} bi ({_br(tot['taxa_subs_selic_pct'])}%); "
         f"NTN-B R$ {_br(tot['subs_ntnb_bi'], 0)} bi ({_br(tot['taxa_subs_ntnb_pct'])}%).", "",
         f"**Por que esse tamanho.** Em média, o contrato cobrava {_br(tot['taxa_contrato_dpmfi_aa'])}% ao ano, enquanto o Tesouro captava a "
         f"{_br(tot['bench_dpmfi_aa'])}% (DPMFi). O prazo médio foi de {_br(tot['prazo_dpmfi_anos'])} anos, mas o saldo cai durante a amortização.", "",
         "| Cenário | Subsídio 2011–2023 (R$ bi de 2024) | % do valor | Teto: saldo cheio até o fim (R$ bi) | Taxa média do contrato (% a.a.) | Custo de oportunidade médio (% a.a.) |",
         "|---|---|---|---|---|---|"]
    for c, nome in CENARIOS.items():
        L.append(f"| {nome} | {_br(tot[f'subs_{c}_bi'], 1)} | {_br(tot[f'taxa_subs_{c}_pct'])} | {_br(tot[f'teto_{c}_bi'], 1)} | "
                 f"{_br(tot[f'taxa_contrato_{c}_aa'], 2)} | {_br(tot[f'bench_{c}_aa'], 2)} |")
        csv.append({"tabela": "manchete_2011_2023", "grupo": nome, **{k: tot[k] for k in tot.index}})
    L += ["", "**Atenção: o total líquido esconde dois períodos opostos.** Até 2017 os contratos (PSI, TJLP) cobravam menos que o custo do Tesouro. "
          "A partir de 2018, com a TLP, a taxa do contrato passa a ficar **acima** do custo do Tesouro, porque inclui o spread: a margem que o BNDES e o "
          "banco repassador cobram pelo risco de calote e pelo trabalho. Esse spread não é lucro do Tesouro; é o preço do risco. Por isso mostramos "
          "também a versão **sem spread** (só o indexador contra o custo do Tesouro), que isola a parte que é política de juros.", "",
          "| Período | Desembolsado (R$ bi) | DPMFi | Selic | NTN-B | DPMFi sem spread | Selic sem spread | NTN-B sem spread |", "|---|---|---|---|---|---|---|---|"]
    for a0, a1 in [(2011, 2017), (2018, 2023), MANCHETE]:
        x = resumo(calc[calc["ano"].between(a0, a1)]).iloc[0]
        L.append(f"| {a0}–{a1} | {_br(x['valor_bi'], 0)} | " + " | ".join(_br(x[f'subs_{c}_bi'], 1) for c in CENARIOS) + " | "
                 + " | ".join(_br(x[f'semspread_{c}_bi'], 1) for c in CENARIOS) + " |")
        csv.append({"tabela": "manchete_periodos", "grupo": f"{a0}-{a1}", **x.to_dict()})
    L += ["", "Valores em R$ bi de 2024, empresas. \"Sem spread\" é robustez: a D-001 manda usar a taxa do contrato, que é a versão principal.", ""]
    L += [f"Período inteiro (2002–2023, só Selic e NTN-B têm cobertura antes de dez/2010): Selic R$ {_br(tot_all['subs_selic_bi'], 0)} bi; "
          f"NTN-B R$ {_br(tot_all['subs_ntnb_bi'], 0)} bi (este só desde dez/2004).", ""]

    # 1. cobertura
    L += ["## 1. O que entrou na conta (cobertura)", "",
          f"Reembolsável de 2002 a 2023: R$ {_br(v_emp + v_pub, 0)} bi desembolsados (R$ de 2024), dos quais R$ {_br(v_pub, 0)} bi com o setor público "
          f"(fora do principal pela D-004; entra na robustez, seção 5). Para empresas: R$ {_br(v_emp, 0)} bi.", "",
          "| Situação | R$ bi de 2024 | % |", "|---|---|---|"]
    for k, v in cob.sort_values(ascending=False).items():
        L.append(f"| {k} | {_br(v, 1)} | {_br(100 * v / v_emp)} |")
    L += ["", "Indexadores fora da conta (D-023: sem fórmula verificada; nenhum valor inventado):", "",
          "| Indexador | R$ bi de 2024 | % do valor das empresas |", "|---|---|---|"]
    for k, v in cob_idx.head(12).items():
        L.append(f"| {k} | {_br(v, 1)} | {_br(100 * v / v_emp, 2)} |")
    resto = cob_idx.iloc[12:].sum()
    if resto > 0:
        L.append(f"| outros ({len(cob_idx) - 12} códigos) | {_br(resto, 1)} | {_br(100 * resto / v_emp, 2)} |")
    L += ["", "As bases de operações não têm exportação (EXIM) nem Mercado de Capitais: esses itens só existem na base mensal de desembolsos (D-004, D-011).", ""]

    # 2. por ano
    pa = resumo(calc, ["ano"])
    L += ["## 2. Por ano de contratação", "",
          "O subsídio fica no ano em que o contrato foi assinado, mesmo que o custo se espalhe pelos anos seguintes (visão na contratação, D-023). "
          "Antes de 2011 não há DPMFi (D-014) e antes de 2005 não há NTN-B: aparece \"—\".", ""]
    pa_show = pa.copy()
    for c in CENARIOS:
        sem = pa_show[f"cobertura_{c}_pct"].fillna(0) < 50
        pa_show.loc[sem, [f"subs_{c}_bi", f"taxa_subs_{c}_pct"]] = np.nan
    L += tabela_md(pa_show, "Ano", COLS3)
    L += ["", "Leitura: o subsídio se concentra em 2009 a 2015 (PSI, taxa fixa baixa, e TJLP bem abaixo do custo do Tesouro). "
          "Depois de 2018 a TLP aproxima a taxa do contrato do custo de mercado, e o subsídio cai perto de zero ou fica negativo. "
          "Ver o gráfico `outputs/figures/t12_subsidio_ano.png`.", ""]
    for i, r in pa.iterrows():
        csv.append({"tabela": "por_ano", "grupo": i, **r.to_dict()})

    # 3. por indexador
    pi = resumo(man, ["indexador"]).sort_values("subs_dpmfi_bi", ascending=False)
    L += [f"## 3. Por indexador ({MANCHETE[0]}–{MANCHETE[1]})", "",
          "Onde está o subsídio. Taxa fixa (PSI) e TJLP eram bem mais baratas que o custo do Tesouro; a TLP foi desenhada para acompanhar o "
          "custo de mercado (por isso, no cenário NTN-B, o subsídio da TLP fica perto de zero, como a D-001a previa).", ""]
    L += tabela_md(pi, "Indexador", COLS3 + [("taxa_contrato_dpmfi_aa", "Taxa média do contrato (% a.a.)", 2)])
    L.append("")
    for i, r in pi.iterrows():
        csv.append({"tabela": "por_indexador", "grupo": i, **r.to_dict()})

    # 4. ranking UF
    pu = resumo(man, ["uf"])
    pop = populacao_media()
    pu["pc_dpmfi"] = pu["subs_dpmfi_bi"] * 1e9 / pop.reindex(pu.index)
    ie = pu.loc["IE"] if "IE" in pu.index else None
    pu = pu.drop(index="IE", errors="ignore").sort_values("subs_dpmfi_bi", ascending=False)
    pu.insert(0, "pos", range(1, len(pu) + 1))
    L += [f"## 4. Ranking por UF ({MANCHETE[0]}–{MANCHETE[1]}, empresas)", "",
          "UF = a informada no contrato (não necessariamente onde o projeto acontece). Contratos com UF `IE` (não atribuível, D-011) "
          "ficam fora do ranking" + (f": R$ {_br(ie['subs_dpmfi_bi'], 1)} bi de subsídio DPMFi sobre R$ {_br(ie['valor_bi'], 0)} bi." if ie is not None else ".")
          + " Por habitante = subsídio total do período dividido pela população média do período (D-015).", ""]
    L += tabela_md(pu, "UF", [("pos", "Posição", 0)] + COLS3[:2] + [("pc_dpmfi", "Subsídio DPMFi por habitante (R$)", 0),
                                                                     ("taxa_subs_dpmfi_pct", "% do valor, DPMFi", 1),
                                                                     ("subs_selic_bi", "Selic (R$ bi)", 1), ("subs_ntnb_bi", "NTN-B (R$ bi)", 1)])
    L.append("")
    for i, r in pu.iterrows():
        csv.append({"tabela": "ranking_uf", "grupo": i, **r.to_dict()})

    # 5. robustez
    pub = agg[agg["publico"] & agg["status"].eq("calculado") & agg["ano"].between(*MANCHETE)]
    todos = pd.concat([man, pub])
    rb = pd.DataFrame({
        "Principal (empresas; saldo cai na amortização)": resumo(man).iloc[0],
        "Teto: saldo cheio até o fim (\"valor × prazo\")": resumo(man).iloc[0].rename(lambda k: k),
        "Sem spread (só o indexador contra o custo do Tesouro)": resumo(man).iloc[0],
        "Com o setor público (D-004, robustez)": resumo(todos).iloc[0],
        "Só o setor público": resumo(pub).iloc[0] if len(pub) else np.nan,
    }).T
    for c in CENARIOS:
        rb.loc["Teto: saldo cheio até o fim (\"valor × prazo\")", f"subs_{c}_bi"] = rb.loc["Teto: saldo cheio até o fim (\"valor × prazo\")", f"teto_{c}_bi"]
        rb.loc["Teto: saldo cheio até o fim (\"valor × prazo\")", f"taxa_subs_{c}_pct"] = np.nan
        rb.loc["Sem spread (só o indexador contra o custo do Tesouro)", f"subs_{c}_bi"] = rb.loc["Sem spread (só o indexador contra o custo do Tesouro)", f"semspread_{c}_bi"]
    L += [f"## 5. Robustez ({MANCHETE[0]}–{MANCHETE[1]})", "",
          "O teto mostra quanto a premissa do saldo pesa: se ninguém amortizasse antes do fim, o subsídio seria maior. "
          "O setor público (estados e municípios) entra só como teste (D-004).", ""]
    L += tabela_md(rb, "Versão", COLS3[:4])
    L.append("")
    for i, r in rb.iterrows():
        csv.append({"tabela": "robustez", "grupo": i, **r.to_dict()})

    # 6. premissas
    L += ["## 6. Premissas, falhas e limites", "",
          "1. **DESCRITIVO.** É uma estimativa do custo para o Tesouro, não o efeito do crédito na economia. Não há razão custo por emprego (D-011).",
          "2. **Visão na contratação (D-023).** As taxas do mês da contratação valem pela vida inteira do contrato. Se depois a Selic caiu, "
          "o custo realizado foi menor; se subiu, maior. É o padrão de \"subsídio na concessão\".",
          "3. **Saldo (D-023).** Liberação inteira no mês da contratação, carência só com juros e amortização constante. A base não traz o cronograma "
          "real de liberações e pagamentos. O teto (seção 5) mostra o tamanho dessa premissa.",
          "4. **Taxa do contrato.** (1 + indexador) × (1 + juros) − 1. Na TAXA FIXA, `juros` é tratado como a taxa cheia (premissa conferida nos dados: "
          "a mediana segue as taxas do PSI, como 3% em 2013, e depois as de mercado; falta confirmação no dicionário do BNDES). "
          "O spread (`juros`) inclui a margem de risco do BNDES e, nas indiretas, a remuneração do banco repassador. Ele paga risco e trabalho, não é ganho do Tesouro, "
          "e por isso faz o subsídio parecer **menor** (e negativo na era da TLP). A versão sem spread (resumo e seção 5) mostra o tamanho disso.",
          "5. **Custo de oportunidade.** A DPMFi mede bem o custo do dinheiro que o Tesouro emprestou ao BNDES. Para recursos do FAT ou próprios do banco, "
          "é uma premissa (D-001a). A troca de metodologia da DPMFi em jan/2021 está marcada na tabela de juros.",
          "6. **Inflação esperada (D-023).** Focus do BCB, IPCA 12 meses à frente, usado para TLP, IPCA e NTN-B, mesmo em contratos longos.",
          "7. **Cobertura (D-023).** TJ462, moeda estrangeira e outros códigos ficam fora (seção 1). TJ462 é quase todo de 2009 a 2012, a fase mais "
          "subsidiada: o total de 2009–2012 está subestimado.",
          "8. **Risco de crédito não entra.** Calote e perdas esperadas não estão na conta; o spread cobrado em parte cobre esse risco.",
          "9. **UF do contrato.** Pode ser a sede do cliente, não o local do investimento (D-011).",
          "10. **Calibração (D-001) ainda não feita.** Os números oficiais do Tesouro (Boletim de Subsídios) estão só em PDF e medem outra coisa "
          "(o subsídio dos empréstimos do Tesouro ao BNDES e a equalização do PSI, ano a ano, não o subsídio na concessão de cada contrato). "
          "A comparação de ordem de grandeza depende de extrair essa série (tarefa do Perplexity).", ""]
    return "\n".join(L), pd.DataFrame(csv)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refazer", action="store_true", help="relê as bases de operações (senão usa o agregado salvo)")
    a = ap.parse_args(argv)
    if a.refazer or not OUT_AGG.exists():
        agg = calcula_tudo()
        agg.to_csv(OUT_AGG, index=False, encoding="utf-8")
    agg = pd.read_csv(OUT_AGG)
    md, csv = relatorio(agg)
    OUT_MD.write_text(md, encoding="utf-8")
    csv.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
