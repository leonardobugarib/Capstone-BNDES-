"""T-36: fronteira de eficiência por UF (Opção B). DESCRITIVO.

Pergunta: em cada estado, quanto o subsídio custou por R$ 1 mil emprestado e quanto a economia
do estado cresceu em 2011–2023? Pôr as duas coisas no mesmo gráfico mostra quem foi "caro e
cresceu pouco", que é onde o subsídio mais precisa de explicação.

Isto **não** é causa. O painel (T-25) não encontrou efeito do crédito no emprego nem no PIB;
aqui só descrevemos onde cada estado caiu. Um estado pode crescer muito por causa de soja,
petróleo ou minério, sem nenhuma relação com o BNDES.

- Eixo x: subsídio por R$ 1 mil emprestado, 2011–2023, cenário DPMFi (D-001a, D-014), empresas.
  Numerador e denominador vêm da mesma base (contratos com custo calculado, T-12b): é a coluna
  "% do valor, DPMFi" do ranking por UF de `t12_custo_fiscal.csv`, × 10. Contratos com UF `IE`
  ficam fora (D-011). Conferência: a mesma razão com o crédito da base mensal (t33) no denominador.
- Eixo y: crescimento médio anual de 2010 para 2023 do emprego formal (RAIS) e do PIB real
  (IPCA, D-007), em `painel_uf_ano.csv`. Média das 13 variações em log, convertida para %.
- Quadrantes: mediana das 27 UFs em cada eixo. "Caro" = acima da mediana do subsídio;
  "cresce pouco" = abaixo da mediana do crescimento. A UF exatamente na mediana fica do lado
  "barato" ou "cresce muito" (regra fixada antes de olhar o gráfico).

Saídas: `outputs/tables/t36_fronteira.csv`, `outputs/tables/t36_fronteira.md`,
`site/figuras/slide_fronteira.png`. Uso: python -m src.t36_fronteira
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.profile_data import ROOT, _br

TAB = ROOT / "outputs" / "tables"
PAINEL = ROOT / "data" / "processed" / "painel_uf_ano.csv"
PERIODO = (2011, 2023)  # variações de 2010→2011 até 2022→2023
QUADRANTES = ["caro e cresce pouco", "caro e cresce muito", "barato e cresce pouco", "barato e cresce muito"]
# rótulos que se sobrepõem no slide: deslocamento (pontos) e alinhamento, por painel
DESLOCA = {"emprego": {"MG": (5, -15, "left"), "SP": (-6, -12, "right"), "RN": (-6, 4, "right"), "SC": (-6, 4, "right"),
                       "SE": (4, 6, "left"), "GO": (6, 2, "left"), "RR": (-6, -4, "right")},
           "pib": {"AM": (-6, -12, "right"), "MA": (0, 9, "center"), "RN": (-6, 4, "right"), "MG": (0, 8, "center"), "BA": (0, 8, "center"), "SP": (-6, -12, "right"),
                   "RS": (7, 2, "left"), "RR": (-6, -4, "right")}}
EIXOS_Y = {"emprego": ("dlog_emprego", "Emprego formal"), "pib": ("dlog_pib_real", "PIB real (IPCA)")}


def subsidio_por_mil() -> pd.Series:
    """Subsídio DPMFi por R$ 1 mil emprestado, por UF, 2011–2023 (ranking da T-12b)."""
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    u = t[t["tabela"] == "ranking_uf"].set_index("grupo")
    return (10 * u["taxa_subs_dpmfi_pct"]).rename("sub_mil")


def subsidio_por_mil_t33() -> pd.Series:
    """Conferência: subsídio ÷ crédito da base mensal (o denominador usado no painel e na T-35)."""
    d = pd.read_csv(TAB / "t33_painel_dados.csv")
    d = d[(d["cenario"] == "dpmfi") & d["ano"].between(*PERIODO)]
    g = d.groupby("uf")[["subsidio", "credito_real"]].sum()
    return (1000 * g["subsidio"] / g["credito_real"]).rename("sub_mil_t33")


def crescimento(painel: pd.DataFrame, ate: int = PERIODO[1]) -> pd.DataFrame:
    """Crescimento médio anual (%) do emprego e do PIB real, por UF: exp(média das variações em log) − 1."""
    x = painel[painel["ano"].between(PERIODO[0], ate)]
    g = x.groupby(["regiao", "uf"])[[c for c, _ in EIXOS_Y.values()] + ["dlog_pib_volume"]].mean()
    out = 100 * (np.exp(g) - 1)
    out.columns = ["cresc_emprego", "cresc_pib", "cresc_pib_volume"]
    return out.reset_index().set_index("uf")


def quadrante(x: pd.Series, y: pd.Series) -> pd.Series:
    """Classifica cada UF pelos lados da mediana (x = custo, y = crescimento)."""
    caro = x > x.median()
    pouco = y < y.median()
    rot = np.where(caro, "caro", "barato")
    rot2 = np.where(pouco, "cresce pouco", "cresce muito")
    return pd.Series([f"{a} e {b}" for a, b in zip(rot, rot2)], index=x.index)


def monta(painel: pd.DataFrame) -> pd.DataFrame:
    s = subsidio_por_mil()
    c = crescimento(painel)
    n_antes = len(c)
    d = c.join(s, how="inner").join(subsidio_por_mil_t33(), how="left")
    if len(d) != n_antes or d["sub_mil"].isna().any():
        raise ValueError(f"merge UF: {n_antes} UFs no painel, {len(d)} com subsídio")
    d["quad_emprego"] = quadrante(d["sub_mil"], d["cresc_emprego"])
    d["quad_pib"] = quadrante(d["sub_mil"], d["cresc_pib"])
    # robustez: até 2021 (quebra da RAIS em 2022–2023, D-013) e PIB em volume (D-015)
    c21 = crescimento(painel, ate=2021)
    d["cresc_emprego_ate2021"] = c21["cresc_emprego"]
    d["quad_emprego_ate2021"] = quadrante(d["sub_mil"], d["cresc_emprego_ate2021"])
    d["quad_pib_volume"] = quadrante(d["sub_mil"], d["cresc_pib_volume"])
    return d.sort_values("sub_mil", ascending=False)


def resumo(d: pd.DataFrame) -> dict:
    """Números que o site e o texto usam."""
    ambos = d[(d["quad_emprego"] == "caro e cresce pouco") & (d["quad_pib"] == "caro e cresce pouco")]
    rho = {k: float(d["sub_mil"].corr(d[f"cresc_{k}"], method="spearman")) for k in ("emprego", "pib")}
    return {"mediana_sub": float(d["sub_mil"].median()), "mediana_emp": float(d["cresc_emprego"].median()),
            "mediana_pib": float(d["cresc_pib"].median()), "ambos": ambos.index.tolist(),
            "caro_pouco_emp": d.index[d["quad_emprego"] == "caro e cresce pouco"].tolist(),
            "caro_pouco_pib": d.index[d["quad_pib"] == "caro e cresce pouco"].tolist(),
            "rho_emprego": rho["emprego"], "rho_pib": rho["pib"],
            "rho_t33": float(d["sub_mil"].corr(d["sub_mil_t33"], method="spearman")),
            "muda_ate2021": d.index[d["quad_emprego"] != d["quad_emprego_ate2021"]].tolist(),
            "muda_volume": d.index[d["quad_pib"] != d["quad_pib_volume"]].tolist(),
            "firmes": [u for u in ambos.index if d.loc[u, "quad_emprego_ate2021"] == "caro e cresce pouco"
                       and d.loc[u, "quad_pib_volume"] == "caro e cresce pouco"]}


def escreve_md(d: pd.DataFrame, r: dict) -> str:
    L = ["# T-36: fronteira de eficiência por UF (Opção B)", "",
         f"> Rótulo: **DESCRITIVO**, não causal. Período {PERIODO[0]}–{PERIODO[1]}, cenário DPMFi, R$ de 2024. "
         "Gerado por `src/t36_fronteira.py` a partir de `t12_custo_fiscal.csv` (ranking por UF) e `painel_uf_ano.csv`.", "",
         "## O que o gráfico pergunta",
         "Para cada estado: quanto o subsídio custou por R$ 1 mil emprestado (eixo x) e quanto a economia do estado cresceu por ano "
         "(eixo y). A mediana de cada eixo divide os 27 estados em quatro grupos.", "",
         "**Isto não é causa.** O painel (T-25) não encontrou efeito do crédito no emprego nem no PIB. Um estado pode crescer "
         "muito por causa de soja, petróleo ou minério, sem relação com o BNDES. O gráfico só mostra **onde o subsídio merece "
         "explicação**: no quadrante \"caro e cresce pouco\", o Tesouro pagou acima da mediana por real emprestado e a economia "
         "cresceu abaixo da mediana. Pode haver boas razões (um projeto de infraestrutura de prazo longo, por exemplo), mas "
         "é ali que alguém deveria perguntar.", "",
         "Analogia: é como comparar lojas de uma rede pelo desconto médio que deram e pelo crescimento das vendas. "
         "Quem dá muito desconto e vende pouco não está necessariamente errando, mas é a primeira loja que o gerente visita.", "",
         "## Como cada eixo foi medido", "",
         "- **Subsídio por R$ 1 mil emprestado:** subsídio ÷ valor desembolsado dos contratos com custo calculado, 2011–2023, "
         "cenário DPMFi, só empresas (T-12b, D-027). Numerador e denominador vêm da mesma base (contratos). UF `IE` fora (D-011).",
         "- **Crescimento médio anual:** de 2010 para 2023, média das 13 variações anuais em log, convertida para %. "
         "Emprego formal da RAIS (D-006); PIB real pelo IPCA (D-007).",
         f"- **Medianas:** subsídio R$ {_br(r['mediana_sub'], 1)} por R$ 1 mil; emprego {_br(r['mediana_emp'], 2)}% a.a.; "
         f"PIB real {_br(r['mediana_pib'], 2)}% a.a. A UF exatamente na mediana fica do lado \"barato\" ou \"cresce muito\" "
         "(regra fixada antes de olhar o gráfico).", "",
         "## Resultado", "",
         f"- **Caro e cresce pouco no emprego e no PIB ao mesmo tempo:** {', '.join(r['ambos']) if r['ambos'] else 'nenhum estado'}.",
         f"- **Quais resistem às conferências** (emprego até 2021 e PIB em volume): {', '.join(r['firmes']) or 'nenhum'}"
         + (f"; {', '.join(sorted(set(r['ambos']) - set(r['firmes'])))} sai em alguma delas." if set(r['ambos']) - set(r['firmes']) else "."),
         f"- Caro e cresce pouco só no emprego: {', '.join(sorted(set(r['caro_pouco_emp']) - set(r['ambos']))) or 'nenhum'}; "
         f"só no PIB: {', '.join(sorted(set(r['caro_pouco_pib']) - set(r['ambos']))) or 'nenhum'}.",
         f"- **Não há padrão entre custo e crescimento:** correlação de postos (Spearman) entre subsídio por R$ 1 mil e crescimento: "
         f"{_br(r['rho_emprego'], 2)} no emprego e {_br(r['rho_pib'], 2)} no PIB. Estados caros não cresceram nem mais nem menos que os baratos, "
         "o que é coerente com o nulo da T-25.", "",
         "## Os quatro quadrantes", "",
         "| Quadrante | Emprego formal | PIB real (IPCA) |", "|---|---|---|"]
    for q in QUADRANTES:
        e = ", ".join(d.index[d["quad_emprego"] == q])
        p = ", ".join(d.index[d["quad_pib"] == q])
        L.append(f"| {q} | {e or '—'} | {p or '—'} |")
    L += ["", "UFs em ordem decrescente de subsídio por R$ 1 mil.", "",
          "## Tabela por UF", "",
          "| UF | Região | Subsídio por R$ 1 mil | Emprego (% a.a.) | PIB real (% a.a.) | Quadrante (emprego) | Quadrante (PIB) |",
          "|---|---|---:|---:|---:|---|---|"]
    for uf, x in d.iterrows():
        L.append(f"| {uf} | {x['regiao']} | R$ {_br(x['sub_mil'], 1)} | {_br(x['cresc_emprego'], 2)} | {_br(x['cresc_pib'], 2)} | "
                 f"{x['quad_emprego']} | {x['quad_pib']} |")
    L += ["", "## Conferências e limites", "",
          f"- **Outro denominador.** Com o crédito da base mensal (o do painel e da T-35) no lugar do valor dos contratos, a ordem dos "
          f"estados fica parecida, mas não igual (Spearman {_br(r['rho_t33'], 2)}): a base mensal inclui setor público e não tem `IE`.",
          f"- **Quebra da RAIS (D-013).** Com o emprego só até 2021, mudam de quadrante: {', '.join(r['muda_ate2021']) or 'nenhum estado'}.",
          f"- **PIB em volume (D-015).** Com o PIB em volume no lugar do PIB pelo IPCA, mudam de quadrante: {', '.join(r['muda_volume']) or 'nenhum estado'}.",
          "- **Mediana é régua relativa.** Metade dos estados sempre fica acima. \"Caro\" quer dizer caro **perto dos outros estados**, não caro "
          "em termos absolutos.",
          "- **UF do contrato.** É a UF informada no contrato, não necessariamente onde o projeto acontece (D-011).",
          "- **Subsídio negativo (AC).** O contrato médio cobrou mais que o custo do Tesouro; não é erro (D-023).",
          "- **Sem causa.** Crescimento depende de preços de commodities, demografia, investimento público e muito mais. Nada aqui "
          "diz que o subsídio causou (ou deixou de causar) crescimento."]
    return "\n".join(L) + "\n"


def figura(d: pd.DataFrame, r: dict):
    """Slide 16:9: dois painéis (emprego e PIB) com o subsídio no eixo x e quadrantes pela mediana."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.slides_figuras import COR_REGIAO, DPI, FUNDO, GRADE, OUT, QUIETO, TAM, TINTA, estilo, moldura
    estilo()
    fig = plt.figure(figsize=TAM)
    ambos = r["ambos"]
    titulo = (f"{', '.join(ambos[:-1]) + ' e ' + ambos[-1] if len(ambos) > 1 else ambos[0]} "
              f"{'foram' if len(ambos) > 1 else 'foi'} caros e cresceram pouco: é onde o subsídio merece explicação"
              if ambos else "Nenhum estado foi caro e cresceu pouco no emprego e no PIB ao mesmo tempo")
    topo = moldura(fig, titulo,
                   f"Subsídio por R\\$ 1 mil emprestado (DPMFi) × crescimento médio anual, {PERIODO[0]}–{PERIODO[1]}. Linhas = mediana das 27 UFs. "
                   "DESCRITIVO: não é causa; custo e crescimento não andam juntos "
                   f"(Spearman {_br(r['rho_emprego'], 2)} no emprego, {_br(r['rho_pib'], 2)} no PIB).",
                   "Fonte: BNDES (operações e desembolsos), Tesouro (DPMFi), RAIS/MTE, IBGE (PIB, IPCA). Cálculo do projeto (t12, t36).")
    larg, esp, esq = 0.41, 0.09, 0.075
    xmax = d["sub_mil"].max() * 1.08
    xmin = min(0, d["sub_mil"].min()) - 6
    for k, (chave, (_, nome)) in enumerate(EIXOS_Y.items()):
        ax = fig.add_axes([esq + k * (larg + esp), 0.13, larg, topo - 0.2])
        y = d[f"cresc_{chave}"]
        mx, my = d["sub_mil"].median(), y.median()
        ymin, ymax = y.min() - 0.4, y.max() + 0.5
        ax.axvline(mx, color=QUIETO, lw=1.2, ls="--", zorder=1)
        ax.axhline(my, color=QUIETO, lw=1.2, ls="--", zorder=1)
        ax.fill_between([mx, xmax], ymin, my, color="#fbe3d9", zorder=0)  # caro e cresce pouco
        ax.scatter(d["sub_mil"], y, s=95, c=[COR_REGIAO[g] for g in d["regiao"]], edgecolor="white", lw=0.8, zorder=3)
        for uf, x in d.iterrows():
            destaque = x[f"quad_{chave}"] == "caro e cresce pouco"
            dx, dy, ha = DESLOCA[chave].get(uf, (5, 4, "left"))
            ax.annotate(uf, (x["sub_mil"], x[f"cresc_{chave}"]), xytext=(dx, dy), textcoords="offset points", ha=ha,
                        fontsize=12.5 if destaque else 11, fontweight="bold" if destaque else "normal",
                        color=TINTA if destaque else QUIETO, zorder=4)
        kw = dict(fontsize=12, color=QUIETO, style="italic")
        ax.text(xmax - 1, ymin + 0.08, "caro e cresce pouco", ha="right", va="bottom", fontsize=13, color="#b8441a", fontweight="bold")
        ax.text(xmax - 1, ymax - 0.08, "caro e cresce muito", ha="right", va="top", **kw)
        ax.text(xmin + 1, ymin + 0.08, "barato e cresce pouco", ha="left", va="bottom", **kw)
        ax.text(xmin + 1, ymax - 0.08, "barato e cresce muito", ha="left", va="top", **kw)
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_title(nome, loc="left", fontsize=18, fontweight="bold", color=TINTA, pad=4)
        ax.set_xlabel("Subsídio por R\\$ 1 mil emprestado (R\\$)", fontsize=14)
        ax.set_ylabel("Crescimento médio anual (%)", fontsize=14)
        ax.tick_params(labelsize=13)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _br(v, 0)))
        ax.grid(color=GRADE, zorder=0)
        ax.set_axisbelow(True)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", color=c, markersize=10, label=n) for n, c in COR_REGIAO.items()]
    fig.legend(handles=h, loc="lower right", bbox_to_anchor=(0.985, topo - 0.035), ncol=5, frameon=False, fontsize=12,
               handletextpad=0.2, columnspacing=1.0)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "slide_fronteira.png"
    fig.savefig(out, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)
    return out


def main() -> int:
    d = monta(pd.read_csv(PAINEL))
    r = resumo(d)
    d.reset_index().to_csv(TAB / "t36_fronteira.csv", index=False)
    (TAB / "t36_fronteira.md").write_text(escreve_md(d, r), encoding="utf-8")
    print(d[["regiao", "sub_mil", "cresc_emprego", "cresc_pib", "quad_emprego", "quad_pib"]].round(2).to_string())
    print({k: v for k, v in r.items()})
    print("figura:", figura(d, r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
