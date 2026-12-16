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
  e amortização constante depois. Contrafactual com saldo cheio até o fim ("valor × prazo"), na robustez; não é limite superior.
- Taxa do contrato = indexador + juros, **somados** (D-027, definição do dicionário do BNDES, p. 1;
  até 03/12 era a composição (1 + indexador) × (1 + juros) − 1, guardada ao lado para comparar).
  TAXA FIXA: `juros` é a taxa cheia. TLP e IPCA viram nominais com o Focus (IPCA esperado 12 meses).
  TJ462 = TJLP + 1% a.a. (Circular BNDES 52/2009; D-027), depois de conferir nos dados que o 1% não
  está dentro de `juros` (`checa_tj462`).
- Cenários: DPMFi (principal, desde dez/2010), Selic, NTN-B 5 anos + Focus (desde dez/2004).
  Desconto pelo próprio cenário. Subsídio negativo é mantido.
- Indexadores sem fórmula verificada ficam fora e vão para a tabela de cobertura.
- Resultado em R$ de 2024 pelo IPCA do mês da contratação.
- Calibração (D-027): o subsídio implícito oficial do Boletim do Tesouro (Tabela I) ao lado do nosso,
  ano a ano, como **ordem de grandeza** (o Tesouro mede o empréstimo da União ao BNDES; nós, a taxa
  cobrada da empresa).

Tudo aqui é DESCRITIVO (uma estimativa contábil de custo), não um efeito causal.

Saídas: `data/processed/t12_subsidio_agregado.csv` (ano × UF × indexador × público × base),
`data/processed/t12b_tj462_juros.csv` (conferência da TJ462), `data/processed/t12b_boletim_oficial.csv`,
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
OUT_EXEMPLO = ROOT / "outputs" / "tables" / "t12_exemplo_contrato.csv"
# Contrato de exemplo (R-07): ilustrativo, com as taxas reais do mês. TJLP + 1,5% a.a., R$ 10 milhões, 2 anos de carência e 8 de amortização.
EXEMPLO = {"mes": "2013-06-01", "indexador": "TJLP", "juros": 1.5, "valor": 10e6, "car": 24, "amo": 96}

ANOS = range(2002, 2024)
MANCHETE = (2011, 2023)  # D-014: a DPMFi começa em dez/2010
CALCULAVEIS_D023 = ("TJLP", "TAXA FIXA", "TLP", "SELIC", "IPCA")  # D-023 (4): a conta de 03/12
CALCULAVEIS = CALCULAVEIS_D023 + ("TJ462",)  # D-027 (2): TJ462 = TJLP + 1% a.a.
TJ462_ADICIONAL = 1.0  # p.p. a.a. sobre a TJLP (Circular BNDES nº 52/2009, p. 1)
F_TJ462 = PROC / "t12b_tj462_juros.csv"
F_BOLETIM = PROC / "t12b_boletim_oficial.csv"
ROTULO_CALIBRACAO = ("ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; "
                     "nós medimos a taxa cobrada da empresa")
CENARIOS = {"dpmfi": "DPMFi (principal)", "selic": "Selic", "ntnb": "NTN-B 5 anos"}
BASES = [("bndes_operacoes_nao_automaticas", "nao_automaticas", "valor_contratado_reais"),
         ("bndes_operacoes_indiretas_automaticas", "indiretas_automaticas", "valor_da_operacao_em_reais")]
USECOLS = ["uf", "data_da_contratacao", "valor_desembolsado_reais", "custo_financeiro", "juros",
           "prazo_carencia_meses", "prazo_amortizacao_meses", "modalidade_de_apoio", "natureza_do_cliente",
           "porte_do_cliente", "forma_de_apoio"]
CHAVES = ["ano", "uf", "indexador", "publico", "base", "status"]  # agregado da T-12 (`OUT_AGG`)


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


def exemplo_contrato(tx: pd.DataFrame | None = None, ex: dict = EXEMPLO) -> tuple[pd.DataFrame, dict]:
    """Um contrato refeito mês a mês, para conferir a fórmula fechada de `subsidio` (R-07 da T-13).

    Convenções, as mesmas da conta principal: taxas do mês da contratação, fixas pela vida do contrato;
    o subsídio do mês m é (b − r) mensal × saldo no início do mês m, pago no fim do mês m e descontado
    por (1 + b)^−m, com b = o custo de oportunidade do próprio cenário. O resultado está em R$ da data da
    contratação; a conversão para R$ de 2024 multiplica pelo fator do IPCA daquele mês.
    """
    tx = taxas() if tx is None else tx
    t = tx.set_index("mes").loc[pd.Timestamp(ex["mes"])]
    r_aa = t[f"idx_{ex['indexador']}"] + ex["juros"]
    linhas, resumo = [], {"r_aa": r_aa, "fator_2024": t["fator_2024"], **ex}
    for c in CENARIOS:
        b_aa = t[f"b_{c}"]
        rb, rr = float(mensal(b_aa)), float(mensal(r_aa))
        n = ex["car"] + ex["amo"]
        m = np.arange(1, n + 1)
        saldo = np.where(m <= ex["car"], 1.0, 1 - (m - ex["car"] - 1) / ex["amo"]) * ex["valor"]
        sub = saldo * (rb - rr)
        desc = (1 + rb) ** -m
        linhas.append(pd.DataFrame({"cenario": c, "mes_do_contrato": m, "saldo_inicio": saldo, "taxa_b_mensal": rb, "taxa_r_mensal": rr,
                                    "subsidio_do_mes": sub, "fator_desconto": desc, "vp_do_mes": sub * desc}))
        resumo[c] = {"b_aa": b_aa, "vp_mes_a_mes": float((sub * desc).sum()),
                     "vp_formula": float(subsidio(np.array([ex["valor"]]), np.array([r_aa]), np.array([b_aa]),
                                                  np.array([ex["car"]]), np.array([ex["amo"]]))[0]),
                     "soma_sem_desconto": float(sub.sum())}
    return pd.concat(linhas, ignore_index=True), resumo


def secao_exemplo(d: pd.DataFrame, r: dict) -> list[str]:
    """Seção do relatório com a fórmula, a taxa de desconto de cada cenário e o contrato de exemplo."""
    rd = r["dpmfi"]
    x = d[d["cenario"] == "dpmfi"].set_index("mes_do_contrato")
    car, amo = r["car"], r["amo"]
    meses = [1, 2, car, car + 1, car + 2, car + amo]
    L = ["## Como o valor presente é calculado (R-07)", "",
         "**A fórmula.** Para cada contrato e cada cenário, com taxas anuais convertidas em mensais equivalentes ((1 + taxa)^(1/12) − 1):", "",
         "subsídio = Σ_m (b − r) × saldo_m × (1 + b)^−m, para m = 1, …, carência + amortização", "",
         "- **b** é o custo de oportunidade do cenário no mês da contratação: DPMFi (principal), Selic ou NTN-B de 5 anos mais o IPCA esperado pelo Focus. "
         "**A taxa de desconto é o próprio b**: cada cenário desconta pelo seu custo de captação (D-023). Não há uma taxa de desconto separada.",
         "- **r** é a taxa do contrato: indexador + juros (D-027). Indexador e b ficam fixos pela vida do contrato (visão na contratação).",
         "- **saldo_m** é o saldo no início do mês m: o valor inteiro durante a carência e, na amortização, parcelas iguais (o saldo cai em linha reta).",
         "- **Convenção de tempo:** a diferença do mês m é paga no fim do mês m e descontada por m meses até a data da contratação. "
         "O resultado sai em R$ da data da contratação e vai para R$ de 2024 pelo IPCA acumulado desde aquele mês.",
         "- **Fórmula fechada:** o código usa a soma geométrica equivalente (`fator_saldo`), conferida contra a soma mês a mês nos testes.", "",
         f"**Um contrato de exemplo (ilustrativo, com as taxas reais de {pd.Timestamp(r['mes']):%m/%Y}).** R$ {_br(r['valor'] / 1e6, 0)} milhões em {r['indexador']} + "
         f"{_br(r['juros'], 1)}% a.a. = {_br(r['r_aa'], 2)}% a.a.; {car} meses de carência e {amo} de amortização. "
         f"No cenário DPMFi, b = {_br(rd['b_aa'], 2)}% a.a.", "",
         "| Mês | Saldo no início (R$ mil) | b − r ao mês (%) | Subsídio do mês (R$ mil) | Fator de desconto | Valor presente do mês (R$ mil) |",
         "|---|---|---|---|---|---|"]
    for m in meses:
        z = x.loc[m]
        L.append(f"| {m} | {_br(z['saldo_inicio'] / 1e3, 1)} | {_br(100 * (z['taxa_b_mensal'] - z['taxa_r_mensal']), 4)} | "
                 f"{_br(z['subsidio_do_mes'] / 1e3, 2)} | {_br(z['fator_desconto'], 4)} | {_br(z['vp_do_mes'] / 1e3, 2)} |")
    L += ["", "| Cenário | b (% a.a.) | Soma sem desconto (R$ mil) | Valor presente mês a mês (R$ mil) | Valor presente pela fórmula fechada (R$ mil) | % do valor |",
          "|---|---|---|---|---|---|"]
    for c, nome in CENARIOS.items():
        z = r[c]
        L.append(f"| {nome} | {_br(z['b_aa'], 2)} | {_br(z['soma_sem_desconto'] / 1e3, 1)} | {_br(z['vp_mes_a_mes'] / 1e3, 1)} | "
                 f"{_br(z['vp_formula'] / 1e3, 1)} | {_br(100 * z['vp_formula'] / r['valor'], 1)} |")
    dif = max(abs(r[c]["vp_mes_a_mes"] - r[c]["vp_formula"]) for c in CENARIOS)
    L += ["", ("A soma mês a mês e a fórmula fechada dão o mesmo valor (diferença de menos de R$ 0,01). " if dif < 0.01 else f"ATENÇÃO: soma mês a mês e fórmula diferem em R$ {_br(dif, 2)}. ")
          + f"Em R$ de 2024, o subsídio do exemplo no cenário DPMFi é de R$ {_br(rd['vp_formula'] * r['fator_2024'] / 1e3, 1)} mil. "
          f"As {car + amo} linhas de cada cenário estão em `outputs/tables/t12_exemplo_contrato.csv`.", ""]
    return L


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
        "idx_TJLP": t["tjlp_aa"], "idx_TJ462": t["tjlp_aa"] + TJ462_ADICIONAL, "idx_SELIC": t["selic_aa"], "idx_TAXA FIXA": 0.0,
        "idx_TLP": nominal(t["tlp_real_aa"], pi), "idx_IPCA": pi,
        "b_dpmfi": t["dpmfi_custo_medio_aa"], "b_selic": t["selic_aa"], "b_ntnb": nominal(t["ntnb_5a_real_aa"], pi),
    })
    f = ipca_fatores()[["mes", "fator_2024"]]
    return out.merge(f, on="mes", how="left", validate="one_to_one")


# ----------------------------------------------------------------------------- contratos
def porte(x: pd.Series) -> np.ndarray:
    """Porte do cliente na base do BNDES -> 'mpme' (micro, pequena, média), 'grande' ou 'não informado'."""
    x = x.str.strip().str.upper()
    return np.select([x.eq("GRANDE"), x.str.match(r"^(MICRO|PEQUENA|M.DIA)$")], ["grande", "mpme"], "não informado")


def forma(x: pd.Series, base: str) -> np.ndarray:
    """Forma de apoio (T-38): a base automática é toda indireta; a não automática separa DIRETA e INDIRETA."""
    x = x.str.strip().str.upper()
    if base == "indiretas_automaticas":
        return np.where(x.eq("INDIRETA") | x.eq(""), "indireta automática", "não informado")
    return np.select([x.eq("DIRETA"), x.eq("INDIRETA")], ["direta", "indireta não automática"], "não informado")


def calcula_chunk(ch: pd.DataFrame, base: str, tx: pd.DataFrame, chaves: list[str] = CHAVES) -> pd.DataFrame:
    """Subsídio de cada contrato de um pedaço da base, já agregado pelas `chaves`.

    Padrão: ano × UF × indexador × público × base × status (T-12). A T-38 usa ano × porte × forma × público × status.
    """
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
        "porte": porte(ch.get("porte_do_cliente", pd.Series("", index=ch.index))),
        "forma": forma(ch.get("forma_de_apoio", pd.Series("", index=ch.index)), base),
        "v": to_number(ch["valor_desembolsado_reais"]).fillna(0).to_numpy(),
        "juros": to_number(ch["juros"]).to_numpy(),
        "car": pd.to_numeric(ch["prazo_carencia_meses"], errors="coerce").to_numpy(),
        "amo": pd.to_numeric(ch["prazo_amortizacao_meses"], errors="coerce").to_numpy(),
    })
    d = d.merge(tx, on="mes", how="left", validate="many_to_one")
    d["v_real"] = d["v"] * d["fator_2024"]
    calc = d["indexador"].isin(CALCULAVEIS)
    idx = np.select([d["indexador"].eq(c) for c in CALCULAVEIS], [d[f"idx_{c}"] for c in CALCULAVEIS], np.nan)
    d["r"] = np.where(calc, idx + d["juros"], np.nan)  # D-027: custo total = indexador + juros (soma)
    d["r_comp"] = np.where(calc, ((1 + idx / 100) * (1 + d["juros"] / 100) - 1) * 100, np.nan)  # D-023, só para comparar
    for c in ("r", "r_comp"):
        d.loc[d["indexador"].eq("TAXA FIXA"), c] = d["juros"]  # taxa cheia (dicionário do BNDES, p. 1)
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
        for col, suf in [("r0", "_semspread"), ("r_comp", "_comp")]:
            s0 = np.zeros(len(d))
            s0[tem.to_numpy()] = subsidio(d.loc[tem, "v_real"], d.loc[tem, col], b[tem], d.loc[tem, "car"], d.loc[tem, "amo"])
            d[f"subs_{c}{suf}"] = s0
            cols[f"subs_{c}{suf}"] = (f"subs_{c}{suf}", "sum")
        d[f"vb_{c}"] = np.where(tem, d["v_real"], 0.0)  # valor com benchmark (denominador da taxa de subsídio)
        d[f"vr_{c}"] = np.where(tem, d["v_real"] * d["r"], 0.0)  # para a taxa média do contrato
        d[f"vbb_{c}"] = np.where(tem, d["v_real"] * b, 0.0)  # para o custo de oportunidade médio
        d[f"vprazo_{c}"] = np.where(tem, d["v_real"] * (d["car"] + d["amo"]), 0.0)
        for k in ("vb", "vr", "vbb", "vprazo"):
            cols[f"{k}_{c}"] = (f"{k}_{c}", "sum")
    return d.groupby(chaves).agg(**cols)


def calcula_tudo(chaves: list[str] = CHAVES) -> pd.DataFrame:
    """Lê as duas bases de operações em pedaços e devolve o agregado pelas `chaves`."""
    tx = taxas()
    partes = []
    for prefix, base, _ in BASES:
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000,
                              keep_default_na=False, usecols=USECOLS):
            partes.append(calcula_chunk(ch, base, tx, chaves))
    agg = pd.concat(partes).groupby(level=list(range(len(chaves)))).sum().reset_index()
    return agg


# ----------------------------------------------------------------------------- conferência da TJ462 (D-027)
def checa_tj462() -> pd.DataFrame:
    """O 1% da TJ462 já está dentro de `juros`? Compara o `juros` de contratos TJ462 e TJLP do mesmo tipo.

    Ideia: dentro de uma mesma célula (base × produto × instrumento × ano), contratos TJLP e TJ462
    passam pelo mesmo canal e pagam o mesmo tipo de spread. Se o `juros` da TJ462 já trouxesse o
    1% a.a. embutido, ele ficaria cerca de 1 p.p. acima do da TJLP. Se ficar perto de zero, o 1%
    está no custo financeiro (o indexador), e somá-lo não conta nada duas vezes.
    Só células com ao menos 20 contratos de cada indexador, 2009–2013 (anos da TJ462).
    """
    partes = []
    for prefix, base, _ in BASES:
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000, keep_default_na=False,
                              usecols=["data_da_contratacao", "valor_desembolsado_reais", "custo_financeiro", "juros", "produto",
                                       "instrumento_financeiro", "modalidade_de_apoio"]):
            cf = ch["custo_financeiro"].str.strip().str.upper()
            ok = cf.isin(["TJ462", "TJLP"]) & ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL")
            ch = ch[ok]
            partes.append(pd.DataFrame({
                "indexador": cf[ok].to_numpy(), "ano": pd.to_numeric(ch["data_da_contratacao"].str[:4], errors="coerce").to_numpy(),
                "celula": (base + " | " + ch["produto"].str.strip() + " | " + ch["instrumento_financeiro"].str.strip()).to_numpy(),
                "juros": to_number(ch["juros"]).to_numpy(), "v": to_number(ch["valor_desembolsado_reais"]).fillna(0).to_numpy()}))
    d = pd.concat(partes, ignore_index=True)
    d = d[d["ano"].between(2009, 2013)]
    g = d.groupby(["celula", "ano", "indexador"]).agg(n=("v", "size"), valor=("v", "sum"), juros_mediana=("juros", "median")).unstack("indexador")
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    g = g.dropna()
    g = g[(g["n_TJ462"] >= 20) & (g["n_TJLP"] >= 20)].reset_index()
    g["dif_juros_pp"] = g["juros_mediana_TJ462"] - g["juros_mediana_TJLP"]
    g["valor_tj462_total"] = d.loc[d["indexador"].eq("TJ462"), "v"].sum()
    return g


def dif_tj462(g: pd.DataFrame) -> dict:
    """Resumo da conferência: diferença de `juros` TJ462 − TJLP (p.p.), mediana e ponderada pelo valor TJ462."""
    return {"celulas": len(g), "mediana": float(g["dif_juros_pp"].median()),
            "ponderada": float(np.average(g["dif_juros_pp"], weights=g["valor_TJ462"])),
            "p25": float(g["dif_juros_pp"].quantile(.25)), "p75": float(g["dif_juros_pp"].quantile(.75)),
            "cobre_pct": float(100 * g["valor_TJ462"].sum() / g["valor_tj462_total"].iloc[0])}


# ----------------------------------------------------------------------------- calibração (D-027)
def boletim_oficial() -> pd.DataFrame:
    """Tabela I do Boletim de Subsídios do Tesouro ao BNDES (5º bim. 2026, p. 4), lida do PDF oficial.

    Colunas (R$ correntes): equalização ao BNDES (a), à FINEP (b), total (c); implícito = "Empréstimo
    da União ao BNDES" (e). Convertidas para R$ médios de 2024 pelo IPCA médio do ano (D-007),
    a mesma régua do resto do projeto (o Boletim atualiza até 31/10/2026; não usamos essa coluna).
    """
    import re
    import pypdf
    f = latest("tesouro_boletim_subsidios_bndes_5bim2026", "pdf")
    if f is None:
        raise FileNotFoundError("Boletim do Tesouro não baixado: python -m src.download --only tesouro_boletim")
    txt = pypdf.PdfReader(f).pages[3].extract_text()
    if "Tabela I" not in txt:
        raise ValueError("p. 4 do Boletim não traz a Tabela I")
    num = lambda x: np.nan if x.strip() == "-" else float(x.replace(".", ""))  # noqa: E731
    linhas = []
    for m in re.finditer(r"^\s*(20\d\d)\s+(.+)$", txt, flags=re.M):
        ano, resto = int(m.group(1)), m.group(2).split()
        if ano > 2025 or len(resto) != 7:  # 2026 é parcial (até outubro)
            continue
        a, b, c, _, e, _, _ = resto
        linhas.append({"ano": ano, "equalizacao_bndes": num(a), "equalizacao_finep": num(b), "equalizacao_total": num(c), "implicito_uniao_bndes": num(e)})
    t = pd.DataFrame(linhas)
    if not (t["ano"].min() == 2008 and t["ano"].max() == 2025 and len(t) == 18):
        raise ValueError(f"Tabela I lida com anos {t['ano'].tolist()}")
    # conferência com a fonte (T-30, conferido pelo Claude no PDF em 12/12): 2015
    r15 = t.set_index("ano").loc[2015]
    assert r15["equalizacao_bndes"] == 9_571_532_242 and r15["implicito_uniao_bndes"] == 18_969_018_983
    fat = ipca_fatores()
    idx = fat.groupby("ano")["indice"].mean()
    t["fator_2024"] = t["ano"].map(idx[2024] / idx)
    for c in ["equalizacao_bndes", "equalizacao_total", "implicito_uniao_bndes"]:
        t[f"{c}_bi_2024"] = t[c] * t["fator_2024"] / 1e9
    return t


# ----------------------------------------------------------------------------- tabelas
def _br(x: float, casas: int = 1) -> str:
    if pd.isna(x):
        return "—"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _rs_bi(x: float) -> str:
    """−1,3 -> '−R$ 1,3 bi' (sinal tipográfico antes do R$)."""
    return ("−" if x < 0 else "") + f"R$ {_br(abs(x), 1)} bi"


def resumo(d: pd.DataFrame, por: list[str] | None = None) -> pd.DataFrame:
    """Soma e indicadores (R$ bi de 2024, taxa de subsídio, taxas médias) por grupo."""
    g = d.groupby(por) if por else d.assign(_t="total").groupby("_t")
    s = g.sum(numeric_only=True)
    out = pd.DataFrame({"n": s["n"], "valor_bi": s["valor_real"] / 1e9})
    for c in CENARIOS:
        out[f"subs_{c}_bi"] = s[f"subs_{c}"] / 1e9
        out[f"teto_{c}_bi"] = s[f"subs_{c}_teto"] / 1e9
        out[f"semspread_{c}_bi"] = s[f"subs_{c}_semspread"] / 1e9
        out[f"comp_{c}_bi"] = s[f"subs_{c}_comp"] / 1e9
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


def relatorio(agg: pd.DataFrame, tj: dict, bol: pd.DataFrame) -> tuple[str, pd.DataFrame]:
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
    cob_d023 = 100 * calc.loc[calc["indexador"].isin(CALCULAVEIS_D023), "valor_real"].sum() / emp["valor_real"].sum()
    cob_nova = 100 * calc["valor_real"].sum() / emp["valor_real"].sum()

    L = ["# T-12: custo fiscal (subsídio implícito) dos contratos do BNDES, 2002 a 2023", "",
         f"> Gerado por `src/fiscal_cost.py` em {hoje}. **DESCRITIVO**: uma estimativa contábil de quanto o crédito do BNDES custou ao "
         "Tesouro, não um efeito causal. Regras: D-001, D-001a (três cenários sempre juntos), D-004, D-007, D-011, D-014 e D-023. "
         "Análise separada do modelo de emprego (D-011): aqui não há razão custo por emprego. "
         "**Atualizado na T-12b (D-027):** TJ462 entra como TJLP + 1% a.a. e o custo do contrato é o indexador **somado** aos juros; a seção 0 mostra o que mudou.", "",
         "## Resumo em uma tela", "",
         "**A pergunta.** Quanto o Tesouro deixou de ganhar ao emprestar, via BNDES, mais barato do que o próprio custo de captação? "
         "Um exemplo simples: quem toma dinheiro a 12% ao ano e empresta a 7% arca com a diferença, "
         "5% ao ano sobre o saldo, enquanto houver dívida.", "",
         "**Como.** Para cada contrato: (custo de oportunidade do Tesouro − taxa do contrato) × saldo devedor, mês a mês, "
         "trazido a valor presente na data da contratação. O custo de oportunidade tem três versões (D-001a): "
         "**DPMFi** (o custo médio a que o Tesouro emitiu dívida nos 12 meses anteriores; é a régua oficial do Tesouro e a principal), "
         "**Selic** (juro de curto prazo) e **NTN-B de 5 anos** (juro real de longo prazo mais a inflação esperada).", "",
         f"**Manchete ({MANCHETE[0]} a {MANCHETE[1]}, empresas, cenário DPMFi).** Contratos com R$ {_br(tot['valor_bi'], 0)} bi desembolsados "
         f"(R$ de 2024) geraram, pela nossa estimativa, um subsídio implícito de **R$ {_br(tot['subs_dpmfi_bi'], 0)} bi**, ou "
         f"**{_br(tot['taxa_subs_dpmfi_pct'])}% do valor emprestado**. É uma estimativa: quanto o Tesouro deixou de ganhar, dado o custo de captação "
         "do cenário. Não é um gasto do Orçamento observado nem o custo que a União registra pelo empréstimo ao BNDES (esse aparece na calibração). "
         f"Nos outros cenários: Selic R$ {_br(tot['subs_selic_bi'], 0)} bi ({_br(tot['taxa_subs_selic_pct'])}%); "
         f"NTN-B R$ {_br(tot['subs_ntnb_bi'], 0)} bi ({_br(tot['taxa_subs_ntnb_pct'])}%).", "",
         f"**Por que esse tamanho.** Em média, o contrato cobrava {_br(tot['taxa_contrato_dpmfi_aa'])}% ao ano, enquanto o Tesouro captava a "
         f"{_br(tot['bench_dpmfi_aa'])}% (DPMFi). O prazo médio foi de {_br(tot['prazo_dpmfi_anos'])} anos, mas o saldo cai durante a amortização.", "",
         "| Cenário | Subsídio 2011–2023 (R$ bi de 2024) | % do valor | Saldo cheio até o fim, contrafactual (R$ bi) | Taxa média do contrato (% a.a.) | Custo de oportunidade médio (% a.a.) |",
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

    # 0. o que mudou (T-12b)
    d023 = calc[calc["indexador"].isin(CALCULAVEIS_D023)]
    L += ["## 0. O que mudou desde 03/12 (T-12b, D-027)", "",
          "Duas mudanças, aprovadas pelo Leonardo em 12/12, ambas para seguir a definição do próprio BNDES em vez de uma escolha nossa:", "",
          "1. **Soma em vez de composição.** O dicionário de dados do BNDES (p. 1) define o custo total do cliente como a **soma** do custo financeiro (o indexador) com os juros. "
          "Até 03/12 nós **compúnhamos** as duas taxas, como se faz com juros sobre juros. Exemplo: TJLP de 6% e juros de 2% dão 8,00% na soma e 8,12% na composição. "
          "A soma cobra um pouco **menos** do cliente, então o subsídio sobe um pouco.",
          "2. **TJ462 volta para a conta** como TJLP + 1% a.a. (Circular BNDES nº 52/2009). Ela era 6% do valor e ficava fora por falta de definição verificada. "
          "Quase toda é de 2009 a 2012, a fase mais subsidiada.", "",
          f"**Conferência pedida pela D-027: o 1% já estava dentro de `juros`?** Não, pelo que os dados mostram. Comparamos contratos TJ462 e TJLP do mesmo canal "
          f"(mesma base, produto, instrumento e ano; {tj['celulas']} células com pelo menos 20 contratos de cada, {_br(tj['cobre_pct'], 0)}% do valor TJ462). "
          f"Se o 1% estivesse embutido, o `juros` da TJ462 ficaria cerca de 1 p.p. acima. A diferença mediana é de **{_br(tj['mediana'], 2)} p.p.** "
          f"(ponderada pelo valor: {_br(tj['ponderada'], 2)} p.p.; metade das células entre {_br(tj['p25'], 2)} e {_br(tj['p75'], 2)} p.p.). "
          "Ou seja, o spread é o mesmo, e o 1% está no indexador. Somá-lo não conta nada duas vezes. Detalhe: `data/processed/t12b_tj462_juros.csv`.", "",
          f"**Cobertura.** Passa de {_br(cob_d023)}% para **{_br(cob_nova)}%** do valor reembolsável das empresas (2002–2023).", "",
          "| Período | Cenário | Até 03/12 (composição, sem TJ462) | Efeito da soma | Efeito da TJ462 | Agora (T-12b) | Sem spread até 03/12 | Sem spread agora |",
          "|---|---|---|---|---|---|---|---|"]
    for a0, a1 in [(2011, 2017), (2018, 2023), MANCHETE]:
        x0 = resumo(d023[d023["ano"].between(a0, a1)]).iloc[0]
        x1 = resumo(calc[calc["ano"].between(a0, a1)]).iloc[0]
        for c, nome in CENARIOS.items():
            ant, soma_, novo = x0[f"comp_{c}_bi"], x0[f"subs_{c}_bi"], x1[f"subs_{c}_bi"]
            L.append(f"| {a0}–{a1} | {nome} | {_br(ant, 1)} | {_br(soma_ - ant, 1)} | {_br(novo - soma_, 1)} | **{_br(novo, 1)}** | "
                     f"{_br(x0[f'semspread_{c}_bi'], 1)} | {_br(x1[f'semspread_{c}_bi'], 1)} |")
            csv.append({"tabela": "mudanca_t12b", "grupo": f"{a0}-{a1} {nome}", "anterior_bi": ant, "efeito_soma_bi": soma_ - ant,
                        "efeito_tj462_bi": novo - soma_, "novo_bi": novo, "semspread_anterior_bi": x0[f"semspread_{c}_bi"], "semspread_novo_bi": x1[f"semspread_{c}_bi"]})
    xm0, xm1 = resumo(d023[d023["ano"].between(*MANCHETE)]).iloc[0], resumo(man).iloc[0]
    L += ["", f"**Em linguagem simples.** No cenário principal (DPMFi, 2011–2023), o subsídio líquido passa de R$ {_br(xm0['comp_dpmfi_bi'], 0)} bi "
          f"para R$ {_br(xm1['subs_dpmfi_bi'], 0)} bi. A troca da composição pela soma acrescenta R$ {_br(xm0['subs_dpmfi_bi'] - xm0['comp_dpmfi_bi'], 0)} bi: "
          "em cada contrato a diferença é de décimos de ponto percentual, mas ela se repete por anos em centenas de bilhões de reais. "
          f"A TJ462 acrescenta R$ {_br(xm1['subs_dpmfi_bi'] - xm0['subs_dpmfi_bi'], 0)} bi (no cenário DPMFi, que só começa em 2011, fica de fora a TJ462 de 2009 e 2010). "
          "Os números de 03/12 continuam no histórico do repositório; a partir daqui, valem os desta versão.", ""]

    # calibração (D-027 (3))
    nos = resumo(calc, ["ano"])
    cal = bol.set_index("ano").join(nos[["subs_dpmfi_bi", "semspread_dpmfi_bi", "subs_selic_bi"]], how="left")
    cal = cal.loc[MANCHETE[0]:MANCHETE[1]]
    L += ["## Calibração: o nosso número ao lado do oficial (D-001, D-027)", "",
          f"> **{ROTULO_CALIBRACAO[0].upper() + ROTULO_CALIBRACAO[1:]}.** Não é um teste de acerto: as duas contas medem elos diferentes da mesma corrente.", "",
          "**O que é cada coluna.** O **implícito oficial** é o que o Tesouro publica no Boletim de Subsídios (Tabela I, \"Empréstimo da União ao BNDES\"): "
          "quanto a União deixou de ganhar, **no ano**, por ter emprestado ao BNDES a uma taxa abaixo do próprio custo de captação. "
          "O **nosso** é, para os contratos **assinados** naquele ano, o valor presente de toda a diferença entre o custo do Tesouro e a taxa cobrada da **empresa**. "
          "Analogia: o oficial é a conta de luz de cada mês; o nosso é o custo de todos os aparelhos comprados naquele mês, pela vida útil deles. "
          "A **equalização** (subsídio explícito do PSI) é paga à parte pelo Tesouro e não entra no implícito.", "",
          "| Ano | Nosso, DPMFi (com spread) | Nosso, DPMFi sem spread | Implícito oficial (União → BNDES) | Equalização do PSI ao BNDES (explícito) |",
          "|---|---|---|---|---|"]
    for a, r in cal.iterrows():
        L.append(f"| {a} | {_br(r['subs_dpmfi_bi'], 1)} | {_br(r['semspread_dpmfi_bi'], 1)} | {_br(r['implicito_uniao_bndes_bi_2024'], 1)} | {_br(r['equalizacao_bndes_bi_2024'], 1)} |")
        csv.append({"tabela": "calibracao", "grupo": a, "nosso_dpmfi_bi": r["subs_dpmfi_bi"], "nosso_semspread_bi": r["semspread_dpmfi_bi"],
                    "oficial_implicito_bi": r["implicito_uniao_bndes_bi_2024"], "oficial_equalizacao_bndes_bi": r["equalizacao_bndes_bi_2024"]})
    for a0, a1 in [(2011, 2017), (2018, 2023), MANCHETE]:
        z = cal.loc[a0:a1].sum()
        L.append(f"| **{a0}–{a1}** | **{_br(z['subs_dpmfi_bi'], 0)}** | **{_br(z['semspread_dpmfi_bi'], 0)}** | **{_br(z['implicito_uniao_bndes_bi_2024'], 0)}** | **{_br(z['equalizacao_bndes_bi_2024'], 0)}** |")
        csv.append({"tabela": "calibracao", "grupo": f"{a0}-{a1}", "nosso_dpmfi_bi": z["subs_dpmfi_bi"], "nosso_semspread_bi": z["semspread_dpmfi_bi"],
                    "oficial_implicito_bi": z["implicito_uniao_bndes_bi_2024"], "oficial_equalizacao_bndes_bi": z["equalizacao_bndes_bi_2024"]})
    zt = cal.sum()
    L += ["", "R$ bi de 2024 (o oficial, em R$ correntes no Boletim, foi levado a 2024 pelo IPCA médio do ano, a mesma régua do nosso). "
          "Fonte oficial: Boletim de Subsídios do Tesouro Nacional ao BNDES e à FINEP, 5º bimestre de 2026, Tabela I, p. 4 (`data/raw/`).", "",
          f"**Leitura.** Em 2011–2023, o implícito oficial soma R$ {_br(zt['implicito_uniao_bndes_bi_2024'], 0)} bi; o nosso, R$ {_br(zt['subs_dpmfi_bi'], 0)} bi "
          f"com spread e R$ {_br(zt['semspread_dpmfi_bi'], 0)} bi sem spread. De 2011 a 2014 as duas séries ficam na mesma faixa "
          f"(R$ {_br(cal.loc[2011:2014, ['subs_dpmfi_bi', 'implicito_uniao_bndes_bi_2024']].min().min(), 0)} a "
          f"{_br(cal.loc[2011:2014, ['subs_dpmfi_bi', 'implicito_uniao_bndes_bi_2024']].max().max(), 0)} bi por ano). "
          f"De 2015 a 2017 o nosso cai (R$ {_br(cal.loc[2015:2017, 'subs_dpmfi_bi'].min(), 0)} a {_br(cal.loc[2015:2017, 'subs_dpmfi_bi'].max(), 0)} bi), "
          f"porque olha só os contratos **novos**, que ficaram menores e mais caros, enquanto o oficial continua alto "
          f"(R$ {_br(cal.loc[2015:2017, 'implicito_uniao_bndes_bi_2024'].min(), 0)} a {_br(cal.loc[2015:2017, 'implicito_uniao_bndes_bi_2024'].max(), 0)} bi), "
          f"porque cobra juros sobre o **estoque** que a União já tinha emprestado ao BNDES. De 2018 em diante o oficial cai para poucos bilhões e o nosso fica negativo"]
    L[-1] += (". Três motivos para não baterem: (1) o oficial é o fluxo de cada ano sobre o **estoque** emprestado ao BNDES (inclusive contratos antigos); "
              "o nosso põe todo o custo futuro no ano da assinatura; (2) o oficial cobre só o dinheiro que o Tesouro emprestou ao BNDES, e não o FAT nem os recursos próprios do banco; "
              "(3) depois de 2018 o nosso fica negativo porque o spread cobrado da empresa passa o custo do Tesouro, enquanto o oficial continua medindo o elo União → BNDES.")
    L.append("")

    # 1. cobertura
    ex_d, ex_r = exemplo_contrato()
    ex_d.to_csv(OUT_EXEMPLO, index=False, encoding="utf-8")
    L += secao_exemplo(ex_d, ex_r)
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
    tlp = pi.loc["TLP"] if "TLP" in pi.index else None
    frase_tlp = ("" if tlp is None else
                 f" A TLP foi desenhada para acompanhar o custo de mercado (a NTN-B). Por isso, no cenário NTN-B, o subsídio da TLP **sem o spread** "
                 f"(só o indexador contra a NTN-B) fica perto de zero ({_rs_bi(tlp['semspread_ntnb_bi'])}), como a D-001a previa. "
                 f"**Com o spread** (a margem de risco e de trabalho do banco, somada à TLP), o contrato cobra mais que a NTN-B e o subsídio "
                 f"fica negativo: {_rs_bi(tlp['subs_ntnb_bi'])} ({_br(tlp['taxa_subs_ntnb_pct'], 1).replace('-', '−')}% do valor). Revisão T-13 (R-04), 16/12.")
    L += [f"## 3. Por indexador ({MANCHETE[0]}–{MANCHETE[1]})", "",
          "Onde está o subsídio. Taxa fixa (PSI) e TJLP eram bem mais baratas que o custo do Tesouro." + frase_tlp, ""]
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
        "Saldo cheio até o fim (\"valor × prazo\"), contrafactual": resumo(man).iloc[0].rename(lambda k: k),
        "Sem spread (só o indexador contra o custo do Tesouro)": resumo(man).iloc[0],
        "Com o setor público (D-004, robustez)": resumo(todos).iloc[0],
        "Só o setor público": resumo(pub).iloc[0] if len(pub) else np.nan,
    }).T
    for c in CENARIOS:
        rb.loc["Saldo cheio até o fim (\"valor × prazo\"), contrafactual", f"subs_{c}_bi"] = rb.loc["Saldo cheio até o fim (\"valor × prazo\"), contrafactual", f"teto_{c}_bi"]
        rb.loc["Saldo cheio até o fim (\"valor × prazo\"), contrafactual", f"taxa_subs_{c}_pct"] = np.nan
        rb.loc["Sem spread (só o indexador contra o custo do Tesouro)", f"subs_{c}_bi"] = rb.loc["Sem spread (só o indexador contra o custo do Tesouro)", f"semspread_{c}_bi"]
    L += [f"## 5. Robustez ({MANCHETE[0]}–{MANCHETE[1]})", "",
          "A linha do saldo cheio até o fim mostra quanto pesa a premissa do saldo. É um contrafactual, não um limite superior: ela muda o peso "
          "de cada mês, e como há contratos com subsídio negativo, o total líquido pode subir ou cair (no cenário Selic, cai). "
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
          "real de liberações e pagamentos. O contrafactual com saldo cheio (seção 5) mostra o peso dessa premissa.",
          "4. **Taxa do contrato (D-027).** Indexador + juros, somados, como define o dicionário do BNDES (p. 1). Na TAXA FIXA, `juros` é a taxa cheia "
          "(confirmado no mesmo dicionário, p. 1, na T-30). TJ462 = TJLP + 1% a.a. "
          "O spread (`juros`) inclui a margem de risco do BNDES e, nas indiretas, a remuneração do banco repassador. Ele paga risco e trabalho, não é ganho do Tesouro, "
          "e por isso faz o subsídio parecer **menor** (e negativo na era da TLP). A versão sem spread (resumo e seção 5) mostra o tamanho disso.",
          "5. **Custo de oportunidade.** A DPMFi mede bem o custo do dinheiro que o Tesouro emprestou ao BNDES. Para recursos do FAT ou próprios do banco, "
          "é uma premissa (D-001a). A troca de metodologia da DPMFi em jan/2021 está marcada na tabela de juros.",
          "6. **Inflação esperada (D-023).** Focus do BCB, IPCA 12 meses à frente, usado para TLP, IPCA e NTN-B, mesmo em contratos longos.",
          f"7. **Cobertura (D-023, D-027).** Com a TJ462, a conta cobre {_br(cob_nova)}% do valor. Moeda estrangeira e outros códigos continuam fora (seção 1). "
          "A conferência de que o 1% da TJ462 não está em `juros` usa só as células com contratos dos dois indexadores; nas demais, é premissa.",
          "8. **Risco de crédito não entra.** Calote e perdas esperadas não estão na conta; o spread cobrado em parte cobre esse risco.",
          "9. **UF do contrato.** Pode ser a sede do cliente, não o local do investimento (D-011).",
          f"10. **Calibração (D-027).** Feita como {ROTULO_CALIBRACAO} (seção logo depois da 0). Ela mostra se a ordem de grandeza e o desenho no tempo fazem sentido; "
          "não prova que o nosso número está certo.", ""]
    return "\n".join(L), pd.DataFrame(csv)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refazer", action="store_true", help="relê as bases de operações (senão usa o agregado salvo)")
    a = ap.parse_args(argv)
    if a.refazer or not OUT_AGG.exists():
        agg = calcula_tudo()
        agg.to_csv(OUT_AGG, index=False, encoding="utf-8")
        checa_tj462().to_csv(F_TJ462, index=False, encoding="utf-8")
    agg = pd.read_csv(OUT_AGG)
    bol = boletim_oficial()
    bol.to_csv(F_BOLETIM, index=False, encoding="utf-8")
    md, csv = relatorio(agg, dif_tj462(pd.read_csv(F_TJ462)), bol)
    OUT_MD.write_text(md, encoding="utf-8")
    csv.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
