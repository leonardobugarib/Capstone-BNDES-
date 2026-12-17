"""T-38: para quem foi o subsídio? Por porte da empresa e por forma de apoio. Análise descritiva.

Por que existe: a literatura acha efeito do BNDES em micro, pequenas e médias empresas (MPME)
atendidas pelos bancos repassadores (operação indireta) e efeito nulo em grandes empresas,
sobretudo nas operações diretas (research/literature_review.md). O nosso painel não acha efeito
no total do estado. A pergunta natural é: **quanto do subsídio foi para cada um desses grupos?**
Se a maior parte foi para onde a literatura não acha efeito, o nulo agregado faz sentido e a
política tem onde melhorar.

Como:
- O mesmo cálculo contrato a contrato da T-12b (`src/fiscal_cost.py`, D-001, D-023, D-027), agora
  agregado por ano × porte × forma de apoio. Cenário DPMFi (principal, D-001a, D-014), empresas,
  contratos com custo calculado (a mesma base da manchete de R$ 70 bi; UF `IE` incluída).
- **Porte** = `porte_do_cliente` do BNDES (classificação do banco pela receita bruta anual):
  MPME = micro + pequena + média; grande = grande.
- **Forma de apoio**: direta (o BNDES empresta à empresa), indireta não automática (um banco
  repassa, com análise do BNDES caso a caso) e indireta automática (o banco repassa por linhas
  padronizadas, como Finame e BNDES Automático, sem análise prévia do BNDES). As duas primeiras vêm
  da base de operações não automáticas (`forma_de_apoio`); a terceira é a base de indiretas automáticas.
- Períodos: 2011–2017 (PSI e TJLP, subsídio positivo) e 2018–2023 (TLP, contratos cobram acima
  do custo do Tesouro). A soma dos grupos tem de bater com a T-12b, ou o script para.

Ligação com a literatura: cada grupo recebe o que os estudos acham para ele (positivo, nulo ou misto).
Isso é uma leitura de **outros estudos**, não uma estimativa nossa de efeito.

Saídas: `data/processed/t38_subsidio_porte_forma.csv` (agregado), `outputs/tables/t38_subsidio_porte.md`,
`outputs/tables/t38_subsidio_porte.csv`, `site/figuras/slide_subsidio_porte.png`.
Uso: python -m src.t38_subsidio_porte [--refazer]  (--refazer relê as bases de operações, cerca de 40 s)
"""
from __future__ import annotations

import argparse
import datetime as dt

import pandas as pd

from src.fiscal_cost import resumo
from src.profile_data import ROOT, _br

PROC = ROOT / "data" / "processed"
TAB = ROOT / "outputs" / "tables"
AGG = PROC / "t38_subsidio_porte_forma.csv"
OUT_MD = TAB / "t38_subsidio_porte.md"
OUT_CSV = TAB / "t38_subsidio_porte.csv"
CHAVES = ["ano", "porte", "forma", "publico", "status"]
PERIODOS = [(2011, 2017), (2018, 2023)]
TOTAL = (2011, 2023)
NOME_PORTE = {"mpme": "MPME", "grande": "Grandes"}
NOME_FORMA = {"direta": "direta", "indireta automática": "indireta automática", "indireta não automática": "indireta não automática"}
GRUPOS = [(p, f) for p in NOME_PORTE for f in NOME_FORMA]

# O que a literatura acha para cada grupo (research/literature_review.md, seções 1, 2 e 2b).
LITERATURA = {
    ("mpme", "indireta automática"): (
        "positivo",
        "Efeito positivo no emprego da firma, de +1,4% a +5,8% (avaliação BNDES/Sebrae; Martini et al.; Grimaldi et al., 2018), "
        "e no PIB municipal pelo crédito indireto (Ehrl, Pereira e Zanchi, 2022)."),
    ("mpme", "indireta não automática"): (
        "positivo",
        "Porte com efeito positivo nos estudos de firma, mas a evidência vem das linhas automáticas; grupo quase sem crédito."),
    ("mpme", "direta"): (
        "misto",
        "Nenhum estudo isola MPME em operação direta: o porte sugere efeito, a forma direta é nula no PIB municipal (Ehrl, Pereira e Zanchi, 2022)."),
    ("grande", "direta"): (
        "nulo",
        "Sem efeito: Lazzarini et al. (2015) e Bonomo, Brito e Martins (2015) em grandes empresas; crédito direto não significativo "
        "no PIB municipal (Ehrl, Pereira e Zanchi, 2022)."),
    ("grande", "indireta não automática"): (
        "nulo",
        "Financiamento não automático a firmas maiores: nulo (Gonçalves, 2013, na revisão de Barboza et al., 2023); grandes sem efeito "
        "(Bonomo, Brito e Martins, 2015)."),
    ("grande", "indireta automática"): (
        "misto",
        "Porte grande sem efeito nos estudos de firma (Bonomo, Brito e Martins, 2015), mas a forma indireta tem efeito no PIB municipal "
        "(Ehrl, Pereira e Zanchi, 2022) e o Finame gera R$ 0,73 de investimento por R$ 1 (Barboza e Vasconcelos, 2019)."),
}
CLASSES = {"positivo": "a literatura acha efeito positivo", "nulo": "a literatura acha efeito nulo", "misto": "evidência mista ou ausente"}


# ----------------------------------------------------------------------------- dados
def agrega(refazer: bool = False) -> pd.DataFrame:
    """Agregado ano × porte × forma × público × status (refaz a partir das bases de operações se pedido)."""
    if refazer or not AGG.exists():
        from src.fiscal_cost import calcula_tudo
        a = calcula_tudo(CHAVES)
        a.to_csv(AGG, index=False, encoding="utf-8")
    return pd.read_csv(AGG)


def base_manchete(a: pd.DataFrame) -> pd.DataFrame:
    """Empresas, contratos com custo calculado (a base da manchete da T-12b)."""
    return a[~a["publico"].astype(bool) & a["status"].eq("calculado")]


def tabela(a: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por período × grupo (os 6 grupos, os subtotais por porte e por forma e o total)."""
    e = base_manchete(a)
    linhas = []
    for a0, a1 in PERIODOS + [TOTAL]:
        x = e[e["ano"].between(a0, a1)]
        tot = resumo(x).iloc[0]
        cel = resumo(x, ["porte", "forma"])
        sub_p = resumo(x, ["porte"])
        sub_f = resumo(x, ["forma"])

        def linha(nivel: str, porte: str, forma: str, r: pd.Series) -> dict:
            classe, texto = LITERATURA.get((porte, forma), ("", ""))
            return {"periodo": f"{a0}-{a1}", "nivel": nivel, "porte": porte, "forma": forma, "n": int(r["n"]),
                    "credito_bi": r["valor_bi"], "credito_pct": 100 * r["valor_bi"] / tot["valor_bi"],
                    "subsidio_bi": r["subs_dpmfi_bi"], "subsidio_pct": 100 * r["subs_dpmfi_bi"] / tot["subs_dpmfi_bi"],
                    "por_mil": 10 * r["taxa_subs_dpmfi_pct"], "semspread_bi": r["semspread_dpmfi_bi"],
                    "taxa_contrato_aa": r["taxa_contrato_dpmfi_aa"], "custo_tesouro_aa": r["bench_dpmfi_aa"],
                    "prazo_anos": r["prazo_dpmfi_anos"], "literatura": classe, "literatura_texto": texto}
        for p, f in GRUPOS:
            if (p, f) in cel.index:
                linhas.append(linha("grupo", p, f, cel.loc[(p, f)]))
        for p in sub_p.index:
            linhas.append(linha("porte", p, "todas", sub_p.loc[p]))
        for f in sub_f.index:
            linhas.append(linha("forma", "todos", f, sub_f.loc[f]))
        linhas.append(linha("total", "todos", "todas", tot))
    return pd.DataFrame(linhas)


def confere(t: pd.DataFrame) -> dict:
    """A soma dos grupos tem de bater com a manchete da T-12b (mesmo cálculo, outra agregação)."""
    t12 = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    per = t12[t12["tabela"] == "manchete_periodos"].set_index("grupo")
    dif = {}
    for g in per.index:
        x = t[(t["periodo"] == g) & (t["nivel"] == "grupo")]
        dif[g] = {"credito": float(x["credito_bi"].sum() - per.loc[g, "valor_bi"]),
                  "subsidio": float(x["subsidio_bi"].sum() - per.loc[g, "subs_dpmfi_bi"])}
        if max(abs(v) for v in dif[g].values()) > 0.01:
            raise ValueError(f"T-38 não bate com a T-12b em {g}: {dif[g]}")
    return dif


def cobertura(a: pd.DataFrame) -> pd.Series:
    """Parte do crédito a empresas de cada grupo com custo calculado, 2011–2023 (%)."""
    e = a[~a["publico"].astype(bool) & a["ano"].between(*TOTAL)]
    g = e.groupby(["porte", "forma"])
    return 100 * g.apply(lambda x: x.loc[x["status"].eq("calculado"), "valor_real"].sum() / x["valor_real"].sum())


def resumo_t38(t: pd.DataFrame) -> dict:
    """Números de manchete para o site, o deck e o relatório."""
    out = {}
    for a0, a1 in PERIODOS + [TOTAL]:
        g = t[(t["periodo"] == f"{a0}-{a1}") & (t["nivel"] == "grupo")].set_index(["porte", "forma"])
        po = t[(t["periodo"] == f"{a0}-{a1}") & (t["nivel"] == "porte")].set_index("porte")
        fo = t[(t["periodo"] == f"{a0}-{a1}") & (t["nivel"] == "forma")].set_index("forma")
        cls = g.groupby("literatura")[["credito_pct", "subsidio_pct", "subsidio_bi", "credito_bi"]].sum()
        out[f"{a0}-{a1}"] = {"grupos": g, "porte": po, "forma": fo, "classe": cls}
    return out


# ----------------------------------------------------------------------------- texto
def _pct(x: float, casas: int = 0) -> str:
    return _br(x, casas) + "%"


def _mil(x: float) -> str:
    return ("−" if round(x) < 0 else "") + "R$ " + _br(abs(x), 0)


def _bi(x: float, casas: int = 1) -> str:
    return ("−" if x < 0 else "") + "R$ " + _br(abs(x), casas) + " bi"


def nome_grupo(p: str, f: str) -> str:
    if p == "todos" and f == "todas":
        return "**Total**"
    if f == "todas":
        return f"*{NOME_PORTE[p]}, todas as formas*"
    if p == "todos":
        return f"*Todos os portes, {NOME_FORMA[f]}*"
    return f"{NOME_PORTE[p]} · {NOME_FORMA[f]}"


def escreve_md(t: pd.DataFrame, r: dict, dif: dict, cob: pd.Series) -> str:
    hoje = dt.date.today().isoformat()
    p1 = r["2011-2017"]
    gd = p1["grupos"].loc[("grande", "direta")]
    pos, nul = p1["classe"].loc["positivo"], p1["classe"].loc["nulo"]
    L = ["# T-38: para quem foi o subsídio? Porte da empresa e forma de apoio", "",
         f"> Gerado por `src/t38_subsidio_porte.py` em {hoje}. **DESCRITIVO**: quanto do subsídio estimado (T-12b, cenário DPMFi, R$ de 2024, "
         "empresas) foi para cada grupo. A coluna da literatura resume **outros estudos** (`research/literature_review.md`); "
         "não é uma estimativa nossa de efeito.", "",
         "## Resumo em uma tela", "",
         f"- **Em 2011–2017, {_pct(gd['subsidio_pct'])} do subsídio ({_bi(gd['subsidio_bi'])}) foi para grandes empresas em operações diretas**, "
         f"o grupo em que a literatura acha efeito nulo. Esse grupo levou {_pct(gd['credito_pct'])} do crédito: recebeu mais subsídio que crédito, "
         f"porque cada R$ 1 mil emprestado a ele custou R$ {_br(gd['por_mil'], 0)} ao Tesouro.",
         f"- **Onde a literatura acha efeito positivo** (MPME atendidas por bancos repassadores): {_pct(pos['subsidio_pct'])} do subsídio de 2011–2017 "
         f"({_bi(pos['subsidio_bi'])}) e {_pct(pos['credito_pct'])} do crédito.",
         f"- **Onde ela acha efeito nulo** (grandes, em operação direta ou indireta não automática): {_pct(nul['subsidio_pct'])} do subsídio "
         f"({_bi(nul['subsidio_bi'])}).",
         f"- **Grandes empresas, todas as formas:** {_pct(p1['porte'].loc['grande', 'subsidio_pct'])} do subsídio de 2011–2017.",
         "- **Desde 2018 o sinal se inverte** em todos os grupos: com a TLP, o contrato mais o spread passa a cobrar acima do custo do Tesouro. "
         f"Em 2018–2023, as grandes em operação direta respondem por {_pct(r['2018-2023']['grupos'].loc[('grande', 'direta'), 'subsidio_pct'])} "
         "desse excedente.", "",
         "**Por que isso importa.** O painel não acha efeito do crédito no emprego nem no PIB do estado. A literatura acha efeito numa fatia "
         "específica: empresas pequenas atendidas pelos bancos. Se a maior parte do subsídio foi para a fatia em que ninguém acha efeito, um "
         "total perto de zero no estado é o esperado. E a política tem onde melhorar sem gastar mais: concentrar o subsídio onde há evidência.", "",
         "## Como foi feito", "",
         "- **Mesmo cálculo da T-12b**, contrato a contrato: (custo de captação do Tesouro − taxa do contrato) × saldo devedor, mês a mês, trazido a "
         "valor presente na contratação. Cenário DPMFi (principal). Só empresas e só contratos com custo calculado: a mesma base da manchete.",
         "- **Porte:** a classificação do próprio BNDES (`porte_do_cliente`, pela receita bruta anual). MPME = micro + pequena + média.",
         "- **Forma de apoio:** *direta* = o BNDES empresta à empresa; *indireta não automática* = um banco repassa, com análise do BNDES caso a caso; "
         "*indireta automática* = o banco repassa por linhas padronizadas (nesta base: Finame, BNDES Automático e Crédito Rural; o Cartão BNDES não está nela), sem análise prévia do BNDES.",
         "- **Subsídio por R$ 1 mil** = subsídio ÷ crédito do grupo × 1.000. Positivo: o Tesouro deixou de ganhar; negativo: o contrato cobrou acima do custo do Tesouro.",
         "- **% do subsídio** = parte do subsídio líquido do período. Em 2018–2023 o total é negativo e todos os grupos também; ali, a % é a parte de cada grupo no excedente cobrado.", ""]
    for a0, a1 in PERIODOS + [TOTAL]:
        g = f"{a0}-{a1}"
        L += [f"## {a0}–{a1}" + (" (os dois períodos somados)" if (a0, a1) == TOTAL else ""), "",
              "| Grupo | Crédito (R$ bi) | % do crédito | Subsídio (R$ bi) | % do subsídio | Subsídio por R$ 1 mil | O que a literatura acha |",
              "|---|---:|---:|---:|---:|---:|---|"]
        x = t[t["periodo"] == g]
        for _, z in x.iterrows():
            lit = f"**{z['literatura']}**: {z['literatura_texto']}" if z["nivel"] == "grupo" else ""
            L.append(f"| {nome_grupo(z['porte'], z['forma'])} | {_br(z['credito_bi'], 1)} | {_br(z['credito_pct'], 1)}% | {_br(z['subsidio_bi'], 1)} | "
                     f"{_br(z['subsidio_pct'], 1)}% | {_mil(z['por_mil'])} | {lit} |")
        L.append("")
    L += ["## Por que um real emprestado a uma grande em operação direta custou mais", "",
          "| Grupo | Taxa média do contrato (% a.a.) | Custo do Tesouro (% a.a.) | Prazo médio (anos) | Subsídio sem spread (R$ bi) |",
          "|---|---:|---:|---:|---:|"]
    for _, z in t[(t["periodo"] == "2011-2017") & (t["nivel"] == "grupo")].iterrows():
        L.append(f"| {nome_grupo(z['porte'], z['forma'])} | {_br(z['taxa_contrato_aa'], 2)} | {_br(z['custo_tesouro_aa'], 2)} | "
                 f"{_br(z['prazo_anos'], 1)} | {_br(z['semspread_bi'], 1)} |")
    L += ["", "2011–2017. O subsídio por real cresce com a diferença entre o custo do Tesouro e a taxa do contrato **e** com o prazo: "
          "o mesmo desconto, cobrado por mais anos, custa mais. Médias ponderadas pelo valor.", "",
          "## O que a literatura acha, grupo a grupo", "",
          "| Grupo | Leitura | Estudos |", "|---|---|---|"]
    for (p, f), (c, txt) in LITERATURA.items():
        L.append(f"| {nome_grupo(p, f)} | {CLASSES[c]} | {txt} |")
    L += ["", "Resumo da literatura: efeito positivo em MPME e no crédito indireto; nulo em grandes e no crédito direto. Detalhe e links em "
          "`research/literature_review.md`.", "",
          "## Conferências e limites", "",
          "- **A soma bate com a T-12b:** diferença máxima de "
          + _br(max(abs(v) for d in dif.values() for v in d.values()) * 1e3, 3) + " R$ milhão em crédito e subsídio, nos três períodos.",
          "- **Cobertura por grupo (2011–2023, parte do crédito com custo calculado):** "
          + "; ".join(f"{nome_grupo(p, f)} {_br(v, 0)}%" for (p, f), v in cob.items()) + ". "
          "A MPME em operação direta tem a menor cobertura (mais contratos em moeda estrangeira ou indexadores sem fórmula).",
          "- **O porte é o do BNDES**, na data do contrato, pela receita bruta. Uma empresa média pode pertencer a um grupo grande.",
          "- **A literatura é de outros estudos**, com outros desenhos (firma, município). Não testamos aqui se o efeito existe em cada grupo; "
          "o nosso teste por porte (associação, H7) não achou efeito no emprego do estado nem para MPME nem para grandes.",
          "- **Sem causa.** Esta tabela diz para onde foi o subsídio, não o que ele produziu.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------- figura
def figura(t: pd.DataFrame, r: dict):
    """16:9: para cada grupo, % do crédito e % do subsídio em 2011–2017, com o que a literatura acha."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from src.estilo import COR, aplica, br, registra_texto, salva
    from src.slides_figuras import OUT
    aplica()
    g = t[(t["periodo"] == "2011-2017") & (t["nivel"] == "grupo")].sort_values("subsidio_pct")
    fig, ax = plt.subplots(figsize=(8.4, 8.4 * 9 / 16))
    fig.subplots_adjust(left=0.30, right=0.80, top=0.90, bottom=0.10)
    y = np.arange(len(g))
    h = 0.36
    ax.barh(y + h / 2, g["credito_pct"], h, color=COR["neutro"], label="% do crédito")
    ax.barh(y - h / 2, g["subsidio_pct"], h, color=COR["destaque"], label="% do subsídio")
    for i, (_, z) in enumerate(g.iterrows()):
        ax.text(z["credito_pct"] + 0.6, i + h / 2, br(z["credito_pct"], 0) + "%", va="center", fontsize=9.5, color=COR["texto2"])
        ax.text(max(z["subsidio_pct"], 0) + 0.6, i - h / 2, br(z["subsidio_pct"], 0) + "%", va="center", fontsize=9.5,
                color=COR["destaque"], fontweight="semibold")
        cor = {"positivo": COR["acento"], "nulo": COR["destaque"], "misto": COR["mudo"]}[z["literatura"]]
        ax.text(1.02, i, {"positivo": "efeito positivo", "nulo": "efeito nulo", "misto": "misto ou sem estudo"}[z["literatura"]],
                transform=ax.get_yaxis_transform(), va="center", fontsize=10, color=cor, fontweight="semibold")
    ax.text(1.02, len(g) - 0.35, "A literatura acha", transform=ax.get_yaxis_transform(), va="bottom", fontsize=9.5, color=COR["texto2"])
    ax.set_yticks(y, [f"{NOME_PORTE[p]}\n{NOME_FORMA[f]}" for p, f in zip(g["porte"], g["forma"])], fontsize=10)
    ax.set_xlim(0, max(g["credito_pct"].max(), g["subsidio_pct"].max()) * 1.15)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v) + "%"))
    ax.tick_params(length=0)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, handlelength=1.2, borderaxespad=0.2)
    p1 = r["2011-2017"]
    gd = p1["grupos"].loc[("grande", "direta")]
    pos = p1["classe"].loc["positivo"]
    registra_texto("subsidio_porte",
                   f"{br(gd['subsidio_pct'], 0)}% do subsídio de 2011–2017 foi para grandes empresas em operações diretas, "
                   "onde a literatura não acha efeito",
                   f"Parte de cada grupo no crédito e no subsídio estimado (cenário DPMFi, empresas), 2011–2017. As MPME atendidas por bancos, onde a "
                   f"literatura acha efeito, ficaram com {br(pos['subsidio_pct'], 0)}% do subsídio. Desde 2018 todos os grupos pagam acima do custo do "
                   "Tesouro. Análise descritiva; a leitura da literatura resume outros estudos.",
                   "BNDES (operações não automáticas e indiretas automáticas), Tesouro (DPMFi), IPCA. Cálculo do projeto, contrato a contrato.")
    return salva(fig, OUT / "slide_subsidio_porte.png")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refazer", action="store_true", help="relê as bases de operações")
    a = agrega(ap.parse_args(argv).refazer)
    t = tabela(a)
    dif = confere(t)
    r = resumo_t38(t)
    t.to_csv(OUT_CSV, index=False, encoding="utf-8")
    OUT_MD.write_text(escreve_md(t, r, dif, cobertura(a)), encoding="utf-8")
    print(t[t["nivel"] == "grupo"][["periodo", "porte", "forma", "credito_bi", "credito_pct", "subsidio_bi", "subsidio_pct", "por_mil"]]
          .round(1).to_string(index=False))
    print("figura:", figura(t, r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
