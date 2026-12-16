"""T-12: gráfico do subsídio por ano de contratação, nos três cenários, com as eras ao fundo (D-010, D-022).

- `t12_subsidio_ano.png`: (A) subsídio em R$ bi de 2024 por ano de contratação, DPMFi, Selic e NTN-B,
  com o implícito oficial do Boletim do Tesouro em cinza tracejado (calibração da D-027: só ordem de grandeza);
  (B) taxa média dos contratos contra o custo de oportunidade de cada cenário. DESCRITIVO.

Insumos: `data/processed/t12_subsidio_agregado.csv` e `t12b_boletim_oficial.csv` (gerados por `src/fiscal_cost.py`).
Uso: python -m src.t12_figures
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src.descriptive_figures import FUNDO, TINTA, TINTA2, estilo  # noqa: E402
from src.fiscal_cost import CENARIOS, F_BOLETIM, OUT_AGG, resumo  # noqa: E402
from src.t25_figures import FIG, faixas_eras, legenda_eras, marca_quedas  # noqa: E402
from src.timeline import carrega as carrega_eras  # noqa: E402

COR_C = {"dpmfi": "#0E6E6B", "selic": "#C0712F", "ntnb": "#7D8794"}  # paleta de src/estilo.py


def serie_ano() -> pd.DataFrame:
    """Por ano: subsídio e taxas médias de cada cenário (só empresas, só contratos calculados)."""
    a = pd.read_csv(OUT_AGG)
    a = a[~a["publico"] & a["status"].eq("calculado")]
    r = resumo(a, ["ano"])
    linhas = []
    for c, nome in CENARIOS.items():
        ok = r[f"cobertura_{c}_pct"].fillna(0) >= 50  # ano sem o benchmark na maior parte: fica de fora
        for ano, x in r[ok].iterrows():
            linhas.append({"ano": ano, "cenario": nome, "c": c, "subs": x[f"subs_{c}_bi"],
                           "taxa_contrato": x[f"taxa_contrato_{c}_aa"], "bench": x[f"bench_{c}_aa"]})
    return pd.DataFrame(linhas)


def main() -> int:
    estilo()
    eras = carrega_eras()
    d = serie_ano()
    pal = {CENARIOS[c]: COR_C[c] for c in CENARIOS}
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax in axes:
        faixas_eras(ax, eras)
        marca_quedas(ax)
        ax.set_xlim(2001.5, 2023.5)
        ax.set_xticks(range(2002, 2024, 3))
        ax.set_xlabel("")
    ax = axes[0]
    ax.axhline(0, color=TINTA2, lw=0.8)
    sns.lineplot(data=d, x="ano", y="subs", hue="cenario", palette=pal, ax=ax, lw=2, marker="o", markersize=4, markeredgecolor=FUNDO)
    bol = pd.read_csv(F_BOLETIM)
    bol = bol[bol["ano"].between(2008, 2023)]
    ax.plot(bol["ano"], bol["implicito_uniao_bndes_bi_2024"], color="#6f6c66", lw=1.6, ls="--",
            label="Oficial (Tesouro): só ordem de grandeza")
    ax.set_title("A. Subsídio por ano de contratação (R$ bi de 2024)", loc="left", fontsize=10, fontweight="bold")
    ax.set_ylabel("")
    ax.legend(title="Nosso cálculo, por custo de oportunidade, e a referência oficial:", frameon=False, fontsize=8, title_fontsize=8,
              loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2)
    ax = axes[1]
    tc = d[d["c"] == "selic"].drop_duplicates("ano")  # a Selic cobre todos os anos
    sns.lineplot(x=tc["ano"], y=tc["taxa_contrato"], ax=ax, color=TINTA, lw=2.4, marker="o", markersize=4,
                 markeredgecolor=FUNDO, label="Taxa média dos contratos")
    for c in CENARIOS:
        x = d[d["c"] == c]
        sns.lineplot(x=x["ano"], y=x["bench"], ax=ax, color=COR_C[c], lw=1.6, label=CENARIOS[c])
    ax.set_title("B. Taxa do contrato contra o custo do Tesouro (% ao ano, média ponderada)", loc="left", fontsize=10, fontweight="bold")
    ax.set_ylabel("")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=4)
    for ax in axes:
        ax.set_xlabel("")
    fig.suptitle("Custo fiscal do crédito do BNDES por ano de contratação, 2002–2023", x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.995)
    fig.text(0.01, 0.95, "DESCRITIVO. Subsídio = valor presente, na contratação, de (custo de oportunidade − taxa do contrato) × saldo devedor "
             "(D-001, D-023, D-027). Empresas; reembolsável; TJLP, TJ462, taxa fixa, TLP, Selic e IPCA; taxa = indexador + juros.\nSubsídio positivo = o Tesouro capta mais caro do que o "
             "contrato cobra. Faixas numeradas = eras; triângulos = anos de queda do PIB anual (IBGE).\n" + legenda_eras(eras), fontsize=8.2, color=TINTA2, va="top")
    fig.text(0.01, 0.012, "Fonte: BNDES (operações não automáticas e indiretas automáticas), BCB (Selic, TJLP, TLP, Focus), Tesouro (DPMFi, NTN-B), IBGE (IPCA).\n"
             "Oficial: Boletim de Subsídios do Tesouro ao BNDES, 5º bim. 2026, Tabela I (fluxo anual sobre o estoque emprestado ao BNDES; outra medida).",
             fontsize=7.5, color=TINTA2)
    fig.subplots_adjust(top=0.74, bottom=0.25, left=0.05, right=0.99, wspace=0.14)
    fig.savefig(FIG / "t12_subsidio_ano.png", dpi=200)
    plt.close(fig)
    print("ok: outputs/figures/t12_subsidio_ano.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
