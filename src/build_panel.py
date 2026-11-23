"""T-08: monta o painel analítico UF x ano (2002 a 2023) e o dicionário de dados.

Por que existe: os modelos (T-10) precisam de uma tabela única em que cada linha é
"um estado em um ano", com o tratamento (desembolso do BNDES), os resultados
(emprego e PIB) e os controles já prontos e na mesma unidade. Este script só monta
a tabela; **não estima nada**. Qualquer número tirado daqui antes da T-10 é DESCRITIVO.

Insumos (gerados por `src/merge_bases.py`, T-05):
- `data/processed/base_uf_ano_t05.csv` (BNDES nominal + RAIS + PIB + população);
- `data/processed/bndes_desembolso_uf_mes.csv` (para deflacionar mês a mês);
- `data/processed/taxas_mensais.csv` (IPCA, `src/rates.py`);
- bases de operações do BNDES em `data/raw/` (dependência de TJLP em 2015-2017).

Decisões usadas (todas APROVADAS): D-003 (período), D-004 e D-011 (crédito elegível,
desembolso observado por UF), D-005 (defasagens 0 a 4), D-006 (estoque RAIS em 31/12),
D-007 (IPCA, R$ de 2024), D-013 (quebra de série em 2022 e 2023).

Saídas: `data/processed/painel_uf_ano.csv` e `outputs/tables/dicionario_painel.md`.

Uso: python -m src.build_panel [--refazer-tjlp]
"""

from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import pandas as pd

from src.merge_bases import ANOS, F_BASE, F_BNDES_MES, PROC
from src.profile_data import ROOT, UFS, _br, _fmt_bi, latest, to_number
from src.reconcile import ELEGIVEL

OUT_PANEL = PROC / "painel_uf_ano.csv"
OUT_DICT = ROOT / "outputs" / "tables" / "dicionario_painel.md"
F_TJLP = PROC / "bndes_tjlp_uf_2015_2017.csv"
ANO_BASE = 2024  # D-007: R$ constantes de 2024
LAGS = range(0, 5)  # D-005: defasagens de 0 a 4 anos
ANOS_QUEBRA = (2022, 2023)  # D-013
ANOS_TJLP = (2015, 2016, 2017)


# ----------------------------------------------------------------------------- deflator
def ipca_fatores() -> pd.DataFrame:
    """Fator que leva R$ de cada mês para R$ médios de 2024.

    Monta um índice de preços encadeando a variação mensal do IPCA (SGS 433) e divide a
    média do índice em 2024 pelo índice do mês. Exemplo: fator 2,0 em jan/2010 quer dizer
    que R$ 1 daquele mês compra o mesmo que R$ 2 em 2024.
    """
    t = pd.read_csv(PROC / "taxas_mensais.csv", parse_dates=["mes"])
    t = t[["mes", "ipca_mensal"]].dropna().sort_values("mes")
    meses = pd.date_range(t["mes"].min(), t["mes"].max(), freq="MS")
    if len(meses) != len(t):
        raise ValueError("IPCA com meses faltando: o índice encadeado ficaria errado")
    if t["mes"].max() < pd.Timestamp(f"{ANO_BASE}-12-01"):
        raise ValueError(f"IPCA não cobre dez/{ANO_BASE}")
    t["indice"] = (1 + t["ipca_mensal"] / 100).cumprod()
    base = t.loc[t["mes"].dt.year == ANO_BASE, "indice"].mean()
    t["fator_2024"] = base / t["indice"]
    t["ano"], t["mes_n"] = t["mes"].dt.year, t["mes"].dt.month
    return t


# ----------------------------------------------------------------------------- TJLP
def dependencia_tjlp(refazer: bool = False) -> pd.DataFrame:
    """Valor contratado em 2015-2017 por UF: total e em TJLP, nas bases de operações do BNDES.

    Por que 2015-2017: são os três anos antes da troca da TJLP pela TLP (2018). Uma UF em
    que quase todo o crédito era em TJLP sentiu mais a troca; essa medida é a "intensidade"
    para o estudo de evento da D-005. É uma característica fixa da UF (não muda no tempo).

    Escopos (D-004): `empresas` = reembolsável, cliente não público (modelo principal);
    `com_publico` = reembolsável, inclui estados e municípios (robustez).
    TJLP "estrita" = custo financeiro igual a "TJLP"; "ampla" = inclui as variantes TJ462,
    TJ453, TJ6 e TJ3 (menos de 0,4% do valor no período). `IE` = UF não atribuível (D-011):
    fica fora de todas as UFs e é reportado à parte.
    """
    if F_TJLP.exists() and not refazer:
        return pd.read_csv(F_TJLP)
    parts = []
    for prefix, vcol in [("bndes_operacoes_nao_automaticas", "valor_contratado_reais"),
                         ("bndes_operacoes_indiretas_automaticas", "valor_da_operacao_em_reais")]:
        path = latest(prefix, "csv")
        for ch in pd.read_csv(path, sep=";", encoding="latin-1", dtype=str, chunksize=500_000, keep_default_na=False,
                              usecols=["uf", "data_da_contratacao", vcol, "custo_financeiro",
                                       "modalidade_de_apoio", "natureza_do_cliente"]):
            ano = pd.to_numeric(ch["data_da_contratacao"].str[:4], errors="coerce")
            reemb = ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL")
            ch = ch[ano.isin(ANOS_TJLP) & reemb]
            if ch.empty:
                continue
            cf = ch["custo_financeiro"].str.strip().str.upper()
            uf = ch["uf"].str.strip().str.upper()
            publico = ch["natureza_do_cliente"].str.strip().str.upper().str.contains("PÚBLICA|PUBLICA", na=False)
            v = to_number(ch[vcol]).fillna(0)
            df = pd.DataFrame({"uf": uf.where(uf.isin(UFS), "IE (não atribuível)"),
                               "base": prefix.replace("bndes_operacoes_", ""),
                               "publico": publico,
                               "valor": v,
                               "valor_tjlp": v.where(cf.eq("TJLP"), 0),
                               "valor_tjlp_amplo": v.where(cf.str.startswith("TJ"), 0)})
            parts.append(df.groupby(["uf", "base", "publico"])[["valor", "valor_tjlp", "valor_tjlp_amplo"]].sum())
    out = pd.concat(parts).groupby(level=[0, 1, 2]).sum().reset_index()
    out.to_csv(F_TJLP, index=False, encoding="utf-8")
    return out


def tjlp_por_uf(tj: pd.DataFrame) -> pd.DataFrame:
    """Participação (%) da TJLP no valor contratado 2015-2017, por UF, nos dois escopos."""
    def share(d: pd.DataFrame, col: str) -> pd.Series:
        g = d.groupby("uf")[["valor", col]].sum()
        return 100 * g[col] / g["valor"]

    emp = tj[~tj["publico"]]
    return pd.DataFrame({
        "dep_tjlp_1517": share(emp, "valor_tjlp"),
        "dep_tjlp_1517_com_publico": share(tj, "valor_tjlp"),
        "contratado_1517_nominal": emp.groupby("uf")["valor"].sum(),
    }).rename_axis("uf").reset_index()


# ----------------------------------------------------------------------------- painel
def build(refazer_tjlp: bool = False) -> tuple[pd.DataFrame, dict]:
    base = pd.read_csv(F_BASE)
    fat = ipca_fatores()

    # desembolso real: deflaciona cada mês antes de somar o ano
    mes = pd.read_csv(F_BNDES_MES)
    mes = mes[(mes["categoria"] == ELEGIVEL) & mes["ano"].isin(ANOS)]
    mes = mes.merge(fat[["ano", "mes_n", "fator_2024"]], left_on=["ano", "mes"], right_on=["ano", "mes_n"], how="left")
    if mes["fator_2024"].isna().any():
        raise ValueError("mês do BNDES sem IPCA")
    mes["valor_real"] = mes["valor"] * mes["fator_2024"]
    real = mes.groupby(["uf", "ano"]).agg(desembolso_real=("valor_real", "sum"), _nom=("valor", "sum")).reset_index()

    p = base.merge(real, on=["uf", "ano"], how="left", validate="one_to_one")
    if not np.allclose(p["_nom"], p["desembolso_nominal"]):
        raise ValueError("desembolso nominal do painel difere da soma mensal")
    p = p.drop(columns="_nom")

    # PIB real: deflator = IPCA médio do ano (mesma régua do desembolso, D-007)
    fat_ano = fat.groupby("ano")["indice"].mean()
    fator_ano = fat_ano[ANO_BASE] / fat_ano
    p["pib_real"] = p["pib_nominal"] * p["ano"].map(fator_ano)
    # PIB em volume (D-015, robustez da H2): índice encadeado levado a R$ a preços de 2023
    base23 = p[p["ano"] == 2023].set_index("uf")
    p["pib_volume"] = p["uf"].map(base23["pib_nominal"]) * p["pib_volume_idx"] / p["uf"].map(base23["pib_volume_idx"])

    # tratamento normalizado
    p["desemb_real_pc"] = p["desembolso_real"] / p["populacao"]
    p["desemb_pct_pib"] = 100 * p["desembolso_nominal"] / p["pib_nominal"]

    # variações em log (ano contra ano anterior, dentro da UF)
    p = p.sort_values(["uf", "ano"]).reset_index(drop=True)
    g = p.groupby("uf")
    for col, nome in [("emprego_formal", "dlog_emprego"), ("emprego_privado", "dlog_emprego_privado"),
                      ("pib_real", "dlog_pib_real"), ("pib_volume", "dlog_pib_volume"),
                      ("desembolso_real", "dlog_desembolso_real")]:
        p[nome] = np.log(p[col]) - np.log(g[col].shift(1))

    # defasagens 0 a 4 do desembolso (D-005)
    for col, pref in [("desemb_real_pc", "desemb_pc"), ("desemb_pct_pib", "desemb_pib")]:
        for k in LAGS:
            p[f"{pref}_l{k}"] = g[col].shift(k)

    p["quebra_serie_rais"] = p["ano"].isin(ANOS_QUEBRA).astype(int)

    tj = dependencia_tjlp(refazer_tjlp)
    p = p.merge(tjlp_por_uf(tj), on="uf", how="left", validate="many_to_one")

    ordem = (["uf", "regiao", "ano", "desembolso_nominal", "desembolso_real", "populacao", "pop_fonte",
              "desemb_real_pc", "desemb_pct_pib", "pib_nominal", "pib_real", "pib_volume", "emprego_formal",
              "emprego_privado", "emprego_publico", "estab_com_vinculo", "dlog_emprego", "dlog_emprego_privado",
              "dlog_pib_real", "dlog_pib_volume", "dlog_desembolso_real"]
             + [f"desemb_pc_l{k}" for k in LAGS] + [f"desemb_pib_l{k}" for k in LAGS]
             + ["quebra_serie_rais", "dep_tjlp_1517", "dep_tjlp_1517_com_publico", "contratado_1517_nominal"])
    p = p[[c for c in ordem if c in p.columns]]
    p.to_csv(OUT_PANEL, index=False, encoding="utf-8")
    return p, {"fator_ano": fator_ano, "tj": tj}


# ----------------------------------------------------------------------------- dicionário
DICIONARIO = [
    # (coluna, descrição, unidade, fonte / construção)
    ("uf", "Sigla da Unidade da Federação", "texto", "IBGE"),
    ("regiao", "Grande região (Norte, Nordeste, Sudeste, Sul, Centro-Oeste)", "texto", "1º dígito do código IBGE da UF"),
    ("ano", "Ano civil", "ano", "2002 a 2023 (D-003)"),
    ("desembolso_nominal", "Desembolso do BNDES em crédito elegível no ano (\"desembolso observado por UF\")", "R$ correntes",
     "Base de desembolsos mensais do BNDES; exclui EXIM, não reembolsável e Mercado de Capitais (D-004, D-011)"),
    ("desembolso_real", "O mesmo desembolso, em reais de 2024", "R$ de 2024",
     "Cada mês multiplicado pelo fator do IPCA (média de 2024 ÷ índice do mês) e somado no ano (D-007)"),
    ("populacao", "População residente em 1º de julho", "pessoas", "Projeções da População, revisão 2024, IBGE (D-015)"),
    ("pop_fonte", "Fonte da população", "texto", "Igual em todos os anos (D-015)"),
    ("desemb_real_pc", "**Desembolso real por habitante**", "R$ de 2024 por pessoa", "desembolso_real ÷ populacao"),
    ("desemb_pct_pib", "**Desembolso em % do PIB da UF**", "% do PIB", "100 × desembolso_nominal ÷ pib_nominal (nominal sobre nominal: não depende de deflator)"),
    ("pib_nominal", "PIB da UF a preços correntes", "R$ correntes", "SIDRA 5938, v37 (vem em R$ mil; × 1.000)"),
    ("pib_real", "PIB da UF deflacionado pelo IPCA", "R$ de 2024",
     "pib_nominal × (IPCA médio de 2024 ÷ IPCA médio do ano). Medida principal da H2 (D-007). **Não é PIB em volume**"),
    ("pib_volume", "PIB da UF em volume (produção física, sem efeito de preços)", "R$ a preços de 2023",
     "Série encadeada do volume, Contas Regionais 2002–2023 (Tabela 3), ancorada no PIB nominal de 2023. Robustez da H2 (D-015)"),
    ("emprego_formal", "**Emprego formal**: vínculos ativos em 31/12", "vínculos", "RAIS, arquivo de estabelecimentos (D-006); 2023 = arquivo Legado (D-013)"),
    ("emprego_privado", "Vínculos ativos em 31/12 fora do setor público", "vínculos", "RAIS; natureza jurídica não começa com 1"),
    ("emprego_publico", "Vínculos ativos em 31/12 no setor público", "vínculos", "RAIS; natureza jurídica começa com 1. Quebra forte em 2023"),
    ("estab_com_vinculo", "Estabelecimentos que tiveram empregado no ano (sem RAIS negativa)", "estabelecimentos", "RAIS (D-013, item 3)"),
    ("dlog_emprego", "Variação em log do emprego formal (≈ crescimento %/100)", "log", "ln(emprego_t) − ln(emprego_t−1), dentro da UF; vazio em 2002"),
    ("dlog_emprego_privado", "Variação em log do emprego privado", "log", "idem, com emprego_privado"),
    ("dlog_pib_real", "Variação em log do PIB real", "log", "idem, com pib_real"),
    ("dlog_pib_volume", "Variação em log do PIB em volume (≈ crescimento real oficial do IBGE)", "log", "idem, com pib_volume"),
    ("dlog_desembolso_real", "Variação em log do desembolso real", "log", "idem, com desembolso_real"),
] + [(f"desemb_pc_l{k}", f"Desembolso real por habitante defasado {k} ano(s)" + (" (= valor do próprio ano)" if k == 0 else ""),
      "R$ de 2024 por pessoa", f"desemb_real_pc do ano t−{k}, mesma UF (D-005)" + (f"; vazio nos {k} primeiros anos" if k else ""))
     for k in LAGS] + [
    (f"desemb_pib_l{k}", f"Desembolso em % do PIB defasado {k} ano(s)", "% do PIB", f"desemb_pct_pib do ano t−{k}, mesma UF (D-005)")
    for k in LAGS] + [
    ("quebra_serie_rais", "1 em 2022 e 2023 (quebra de série da RAIS declarada pelo MTE: eSocial)", "0/1", "D-013"),
    ("dep_tjlp_1517", "**Dependência de TJLP**: % do valor contratado em 2015-2017 com custo financeiro TJLP", "% (fixo por UF)",
     "Bases de operações do BNDES; reembolsável, clientes não públicos (D-004 principal); UF `IE` fora"),
    ("dep_tjlp_1517_com_publico", "Dependência de TJLP incluindo estados e municípios como clientes", "% (fixo por UF)", "Idem, robustez da D-004"),
    ("contratado_1517_nominal", "Valor contratado 2015-2017 (denominador da dependência de TJLP, escopo principal)", "R$ correntes", "Bases de operações do BNDES"),
]


def write_dictionary(p: pd.DataFrame, extra: dict) -> None:
    fat = extra["fator_ano"]
    tj = extra["tj"]
    faltam = p.isna().sum()
    tj_tot = tj["valor"].sum()
    tj_ie = tj.loc[tj["uf"].str.startswith("IE"), "valor"].sum()
    emp = tj[~tj["publico"]]
    amplo = 100 * (emp["valor_tjlp_amplo"].sum() - emp["valor_tjlp"].sum()) / emp["valor"].sum()
    dep = p.drop_duplicates("uf").set_index("uf")["dep_tjlp_1517"].sort_values()
    pop_nac = p.groupby("ano")["populacao"].sum()
    L = ["# Dicionário de dados: `data/processed/painel_uf_ano.csv`", "",
         f"> Gerado por `src/build_panel.py` em {dt.date.today().isoformat()} (T-08). Cada linha é **um estado em um ano**. "
         f"{len(p)} linhas = {p['uf'].nunique()} UFs × {p['ano'].nunique()} anos ({p['ano'].min()} a {p['ano'].max()}). "
         "**Nenhum modelo foi rodado.** Qualquer número tirado desta tabela é **DESCRITIVO**.", "",
         "## Como ler", "",
         "- **Tratamento** (o que queremos saber se \"faz efeito\"): desembolso do BNDES, em duas versões. *Por habitante* responde \"quanto chegou por pessoa\"; "
         "*% do PIB* responde \"quão grande é o crédito perto da economia do estado\". As duas existem porque um real pesa diferente no Acre e em São Paulo.",
         "- **Resultados**: emprego formal (RAIS) e PIB real.",
         "- **Variação em log**: diferença dos logaritmos de um ano para o outro. Para variações pequenas é quase igual à taxa de crescimento: 0,03 ≈ +3%.",
         "- **Defasagem** (lag): o valor de anos anteriores na mesma linha. `desemb_pc_l2` em 2010 é o desembolso por habitante de 2008. "
         "Serve para testar se o efeito do crédito aparece com atraso (uma fábrica financiada hoje contrata daqui a um ou dois anos).",
         "- **R$ de 2024**: valores corrigidos pela inflação (IPCA) para o poder de compra médio de 2024 (D-007).", "",
         "## Variáveis", "", "| Coluna | O que é | Unidade | Fonte / construção | Vazios |", "|---|---|---|---|---|"]
    for col, desc, un, fonte in DICIONARIO:
        if col in p.columns:
            L.append(f"| `{col}` | {desc} | {un} | {fonte} | {int(faltam[col])} |")
    L += ["", "## Checagens feitas pelo script", "",
          f"- Chave única: {'sim' if not p.duplicated(['uf', 'ano']).any() else 'NÃO'} (uma linha por UF-ano).",
          f"- Desembolso nominal anual = soma dos meses da base mensal: conferido (o script para se não bater).",
          f"- Desembolso elegível 2002–2023: R$ {_fmt_bi(p['desembolso_nominal'].sum())} bi nominais = R$ {_fmt_bi(p['desembolso_real'].sum())} bi em R$ de 2024.",
          "- Fator do IPCA para R$ de 2024 (média anual): " + "; ".join(f"{a} = {_br(fat[a], 3)}" for a in (2002, 2010, 2018, 2023, 2024)) + ".",
          f"- Vazios esperados: variações em log em 2002 (não há ano anterior no painel) e defasagens nos primeiros k anos de cada UF. "
          "Com as 4 defasagens, a amostra completa começa em 2006.",
          f"- Dependência de TJLP: valor reembolsável contratado em 2015–2017 = R$ {_fmt_bi(tj_tot)} bi, dos quais R$ {_fmt_bi(tj_ie)} bi "
          f"({_br(100 * tj_ie / tj_tot, 1)}%) com UF `IE`, fora de todas as UFs (D-011). Incluir as variantes TJ462/TJ453/TJ6/TJ3 mudaria a medida em "
          f"{_br(amplo, 2)} ponto percentual no agregado; ficamos com a TJLP estrita. Varia de {_br(dep.iloc[0], 1)}% ({dep.index[0]}) a {_br(dep.iloc[-1], 1)}% ({dep.index[-1]}). "
          "Em UFs com pouco crédito contratado (RR, AC, AL) a medida se apoia em poucos contratos.", "",
          "## Premissas e limites (leia antes de usar)", "",
          "1. **Dois PIBs \"reais\".** `pib_real` deflaciona pelo IPCA (D-007, medida principal): se os preços de um estado sobem mais que o IPCA "
          "(por exemplo, um estado agrícola num ano de commodities caras), ele cresce mais do que a produção física. `pib_volume` é a produção física "
          f"medida pelo IBGE (robustez, D-015). Correlação entre `dlog_pib_real` e `dlog_pib_volume`: {_br(p[['dlog_pib_real', 'dlog_pib_volume']].corr().iloc[0, 1], 2)}.",
          "2. **População projetada** (revisão 2024 do IBGE, D-015): uma fonte só, coerente com o Censo 2022, sem buracos nem degrau "
          f"(Brasil: {_br(100 * (pop_nac[2022] / pop_nac[2021] - 1), 1)}% de 2021 para 2022). Nos anos entre Censos é estimativa, não contagem.",
          "3. **Desembolso observado por UF** (D-011): é o local registrado pelo BNDES, não necessariamente o do projeto. A base mensal não tem `IE`.",
          "4. **O crédito elegível inclui estados e municípios**: a base mensal não separa o setor público (limite da D-004).",
          "5. **`desemb_pct_pib` usa valores nominais nos dois lados**, por isso não depende do deflator.",
          "6. **Quebra de série da RAIS em 2022 e 2023** (D-013): use `quebra_serie_rais` no modelo e reestime até 2021 na robustez. "
          "O emprego público é o mais afetado (entrada dos órgãos públicos no eSocial em 2023).",
          "7. **Dependência de TJLP** mede contratos (base de operações), não desembolsos: é uma régua diferente da do tratamento (D-011). "
          "Serve como intensidade da exposição à troca TJLP→TLP; é fixa por UF.", "",
          "## Dependência de TJLP por UF (2015–2017, escopo principal)", "",
          "| UF | % em TJLP | % em TJLP (com setor público) | Contratado 2015–17 (R$ bi nominais) |", "|---|---|---|---|"]
    t = p.drop_duplicates("uf").sort_values("dep_tjlp_1517", ascending=False)
    for _, r in t.iterrows():
        L.append(f"| {r['uf']} | {_br(r['dep_tjlp_1517'], 1)} | {_br(r['dep_tjlp_1517_com_publico'], 1)} | {_fmt_bi(r['contratado_1517_nominal'])} |")
    L.append("")
    OUT_DICT.write_text("\n".join(L), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--refazer-tjlp", action="store_true", help="relê as bases de operações mesmo com cache")
    args = a.parse_args(argv)
    p, extra = build(args.refazer_tjlp)
    write_dictionary(p, extra)
    print(f"painel: {OUT_PANEL} ({len(p)} linhas, {p.shape[1]} colunas); dicionário: {OUT_DICT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
