"""T-35: modelo PRESCRITIVO de alocação do crédito do BNDES entre os estados (D-029).

Pergunta: com o mesmo volume de crédito de 2011–2023, como distribuí-lo entre as UFs para
cumprir uma meta de cobertura por habitante ao menor custo fiscal possível?

Por que não "maximizar emprego": o painel (T-25) não encontrou associação entre crédito e
emprego ou PIB. Otimizar empregos seria otimizar um número que os dados não mostram. O que
sobra como objetivo defensável é o que a política diz querer (cobertura regional) e o que ela
custa (subsídio implícito). Isso é programação linear: uma receita de bolo com restrições.

Premissas (todas registradas em outputs/tables/t35_prescritivo.md):
1. A taxa de subsídio de cada UF (subsídio ÷ crédito, 2011–2023, cenário DPMFi) é tratada
   como fixa. Ela reflete a mistura histórica de contratos (porte, indexador, prazo) do estado.
2. Capacidade de absorção: nenhuma UF recebe mais que (1 + delta) vezes o que tomou de fato,
   nem menos que (1 - delta). Sem isso o otimizador mandaria tudo para o estado mais barato.
3. Piso de cobertura: cada UF recebe pelo menos alfa vezes a média nacional por habitante.
4. O volume total é o mesmo observado. Não se cria nem se corta crédito; só se redistribui.

Entrada: outputs/tables/t33_painel_dados.csv (UF × ano × cenário). Saída: t35_prescritivo.csv,
t35_prescritivo.md, t35_sensibilidade.csv e site/figuras/slide_prescritivo.png.
Uso: python -m src.prescritivo
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "outputs" / "tables"
FIG = ROOT / "site" / "figuras"
PERIODO = (2011, 2023)
CENARIO = "dpmfi"
ALFA, DELTA = 0.70, 0.50  # piso de cobertura e banda de absorção do caso principal
ORDEM_REG = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]


def carrega(caminho: Path = TAB / "t33_painel_dados.csv") -> pd.DataFrame:
    """Agrega o painel do simulador por UF no período: crédito, subsídio, população média."""
    d = pd.read_csv(caminho)
    d = d[(d["cenario"] == CENARIO) & d["ano"].between(*PERIODO)]
    g = (d.groupby(["regiao", "uf"], as_index=False)
           .agg(credito=("credito_real", "sum"), subsidio=("subsidio", "sum"), pop=("populacao", "mean")))
    g["taxa_sub"] = g["subsidio"] / g["credito"]          # R$ de subsídio por R$ emprestado
    g["pc_hoje"] = g["credito"] / g["pop"]
    return g.sort_values("uf").reset_index(drop=True)


def politica_populacao(g: pd.DataFrame) -> np.ndarray:
    """Política 'siga a população': cada UF recebe a sua fatia da população."""
    return g["pop"].to_numpy() / g["pop"].sum() * g["credito"].sum()


def politica_otima(g: pd.DataFrame, alfa: float = ALFA, delta: float = DELTA,
                   piso_regional: bool = False) -> tuple[np.ndarray, str]:
    """Menor custo fiscal com piso de cobertura por habitante (e, opcionalmente, por região).

    min  sum(taxa_i * x_i)
    s.a. sum(x_i) = total
         x_i >= alfa * media_pc * pop_i          (piso por habitante)
         (1-delta)*c_i <= x_i <= (1+delta)*c_i    (absorção)
         sum_{i in regiao} x_i >= share_pop_regiao * total   (se piso_regional)
    """
    c = g["credito"].to_numpy()
    pop = g["pop"].to_numpy()
    total = c.sum()
    media_pc = total / pop.sum()
    n = len(g)
    # Onde o piso é maior que a banda de absorção (estados que hoje recebem muito pouco), o piso vence:
    # a UF precisa ser levada até lá. Isso é registrado na sensibilidade.
    lo = [max((1 - delta) * c[i], alfa * media_pc * pop[i]) for i in range(n)]
    bounds = [(lo[i], max((1 + delta) * c[i], lo[i])) for i in range(n)]
    a_ub, b_ub = [], []
    if piso_regional:
        for reg in ORDEM_REG:
            m = (g["regiao"] == reg).to_numpy().astype(float)
            a_ub.append(-m)                                   # -sum(x_reg) <= -share*total
            b_ub.append(-(pop[m == 1].sum() / pop.sum()) * total * 0.999)  # 0,1% de folga numérica: as fatias somam 100%
    res = linprog(c=g["taxa_sub"].to_numpy(), A_ub=np.array(a_ub) if a_ub else None,
                  b_ub=np.array(b_ub) if b_ub else None, A_eq=np.ones((1, n)), b_eq=[total],
                  bounds=bounds, method="highs")
    return (res.x if res.success else np.full(n, np.nan)), res.message


def resume(g: pd.DataFrame, x: np.ndarray, nome: str) -> dict:
    sub = float((g["taxa_sub"] * x).sum())
    return {"politica": nome, "credito_bi": x.sum() / 1e9, "subsidio_bi": sub / 1e9,
            "economia_bi": (g["subsidio"].sum() - sub) / 1e9,
            "min_pc": float((x / g["pop"]).min()), "max_pc": float((x / g["pop"]).max()),
            "razao_max_min": float((x / g["pop"]).max() / (x / g["pop"]).min())}


def roda(g: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Três políticas lado a lado + sensibilidade a alfa e delta."""
    hoje = g["credito"].to_numpy()
    pol = {"Hoje (observado)": hoje, "Siga a população": politica_populacao(g)}
    pol["Menor custo, piso por habitante"], _ = politica_otima(g)
    # Com a banda de ±50% o piso regional é inviável: o Nordeste teria de absorver ~80% mais crédito do
    # que tomou. Por isso essa política é mostrada com banda de ±100% (a demanda dobraria).
    pol["Menor custo, piso por região"], _ = politica_otima(g, delta=1.0, piso_regional=True)
    uf = g[["regiao", "uf", "pop", "credito", "subsidio", "taxa_sub"]].copy()
    for k, v in pol.items():
        uf[f"credito::{k}"] = v
        uf[f"pc::{k}"] = v / g["pop"]
        uf[f"subsidio::{k}"] = v * g["taxa_sub"]
    resumo = pd.DataFrame([resume(g, v, k) for k, v in pol.items()])
    sens = []
    for alfa in (0.5, 0.7, 0.9):
        for delta in (0.25, 0.5, 1.0):
            x, msg = politica_otima(g, alfa, delta, piso_regional=True)
            r = resume(g, x, "regiao") if np.isfinite(x).all() else {"subsidio_bi": np.nan, "economia_bi": np.nan}
            sens.append({"alfa": alfa, "delta": delta, "viavel": np.isfinite(x).all(),
                         "subsidio_bi": r["subsidio_bi"], "economia_bi": r["economia_bi"], "mensagem": msg})
    return uf, resumo, pd.DataFrame(sens)


def por_regiao(uf: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in uf.columns if c.startswith("credito::")]
    r = uf.groupby("regiao")[["pop", "credito"] + cols].sum()
    r["share_pop"] = r["pop"] / r["pop"].sum() * 100
    for c in cols:
        r["share" + c[7:]] = r[c] / r[c].sum() * 100
    return r.loc[ORDEM_REG]


def conciliacao_t12(sub_hoje_bi: float) -> str:
    """Ponte entre a manchete da T-12 e o subsídio 'hoje' do modelo (revisão T-13, R-08).

    Cada parcela é somada de forma independente no agregado de contratos da T-12 (empresas, custo calculado,
    2011–2023, DPMFi): total, contratos com UF `IE` (não atribuível, D-011) e contratos com UF. O resíduo deve ser zero.
    """
    from src.profile_data import _br
    a = pd.read_csv(ROOT / "data" / "processed" / "t12_subsidio_agregado.csv")
    a = a[~a["publico"] & a["status"].eq("calculado") & a["ano"].between(*PERIODO)]
    total, ie = a["subs_dpmfi"].sum() / 1e9, a.loc[a["uf"] == "IE", "subs_dpmfi"].sum() / 1e9
    ufs = a.loc[a["uf"] != "IE", "subs_dpmfi"].sum() / 1e9
    res = sub_hoje_bi - ufs
    return (f"A manchete da T-12 (R$ {_br(total, 2)} bi, 2011–2023, DPMFi, empresas) = R$ {_br(ie, 2)} bi de contratos com UF `IE` "
            f"(não atribuível a nenhum estado, D-011) + R$ {_br(ufs, 2)} bi de contratos com UF. O modelo parte desta segunda parcela "
            f"(R$ {_br(sub_hoje_bi, 2)} bi; diferença de R$ {_br(abs(res), 2)} bi): só dá para redistribuir o que tem estado. "
            "Nenhuma outra exclusão (setor público e indexadores sem fórmula já estão fora da manchete). As economias da tabela são "
            "calculadas com valores não arredondados; por isso a subtração dos números impressos pode diferir em R$ 0,1 bi.")


def escreve_md(uf: pd.DataFrame, resumo: pd.DataFrame, sens: pd.DataFrame, reg: pd.DataFrame) -> str:
    from src.profile_data import _br
    hoje = resumo.iloc[0]
    linhas = ["# T-35: para onde o crédito deveria ir? Um modelo PRESCRITIVO de alocação (D-029)", "",
              f"> Rótulo: **PRESCRITIVO**. Período {PERIODO[0]}–{PERIODO[1]}, cenário DPMFi, R$ de 2024. "
              "Gerado por `src/prescritivo.py` a partir de `t33_painel_dados.csv`.", "",
              "## A pergunta e por que ela é esta",
              "O painel (T-25) não encontrou associação entre o crédito e o emprego ou o PIB dos estados. "
              "Por isso o modelo **não** otimiza empregos: seria otimizar um número que os dados não mostram. "
              "Ele otimiza o que a política diz querer (cobertura regional) contra o que ela custa (subsídio).", "",
              "Analogia: é a conta de um distribuidor que precisa atender todas as regiões com o mesmo caminhão, "
              "gastando o mínimo de combustível. Ninguém fica sem entrega, mas a rota muda.", "",
              "## Premissas", "",
              f"1. A taxa de subsídio de cada UF (subsídio ÷ crédito) fica fixa: é a mistura histórica de contratos do estado.",
              f"2. Absorção: cada UF recebe entre {1-DELTA:.0%} e {1+DELTA:.0%} do que tomou de fato.",
              f"3. Piso: cada UF recebe pelo menos {ALFA:.0%} da média nacional por habitante. Quando o piso passa da banda "
              "de absorção, o piso vence (o estado é levado até lá).",
              "4. Mesmo volume total: só redistribui.", "",
              "## Resultado", "",
              "| Política | Subsídio (R$ bi) | Economia vs. hoje (R$ bi) | Mín. por hab. | Máx. por hab. | Máx ÷ mín |",
              "|---|---:|---:|---:|---:|---:|"]
    for _, r in resumo.iterrows():
        linhas.append(f"| {r['politica']} | {_br(r['subsidio_bi'], 1)} | {_br(r['economia_bi'], 1)} | "
                      f"R$ {_br(r['min_pc'], 0)} | R$ {_br(r['max_pc'], 0)} | {_br(r['razao_max_min'], 1)} |")
    linhas += ["", "## Fatia de cada região (%)", "", "| Região | População | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região |",
               "|---|---:|---:|---:|---:|---:|"]
    for reg_nome, r in reg.iterrows():
        linhas.append(f"| {reg_nome} | {_br(r['share_pop'], 0)} | {_br(r['share::Hoje (observado)'], 0)} | "
                      f"{_br(r['share::Siga a população'], 0)} | {_br(r['share::Menor custo, piso por habitante'], 0)} | "
                      f"{_br(r['share::Menor custo, piso por região'], 0)} |")
    linhas += ["", "## Sensibilidade (política com piso por região)", "",
               "| Piso por hab. (alfa) | Banda de absorção (delta) | Viável | Subsídio (R$ bi) | Economia (R$ bi) |", "|---:|---:|---|---:|---:|"]
    for _, r in sens.iterrows():
        linhas.append(f"| {r['alfa']:.0%} | ±{r['delta']:.0%} | {'sim' if r['viavel'] else 'não'} | "
                      f"{_br(r['subsidio_bi'], 1) if pd.notna(r['subsidio_bi']) else '—'} | "
                      f"{_br(r['economia_bi'], 1) if pd.notna(r['economia_bi']) else '—'} |")
    linhas += ["", "## Como ler", "",
               f"- Hoje o estado que mais recebe por habitante recebe {_br(hoje['razao_max_min'], 0)} vezes o que recebe o que menos recebe.",
               f"- **Por que R$ {_br(hoje['subsidio_bi'], 1)} bi e não a manchete da T-12?** {conciliacao_t12(hoje['subsidio_bi'])}",
               "- O piso por região (cada região com pelo menos a sua fatia da população) é **inviável** com a banda de ±50%: "
               "o Nordeste teria de tomar cerca de 80% mais crédito do que tomou. A restrição não é dinheiro, é demanda "
               "(projetos elegíveis). A política 'piso por região' da tabela usa banda de ±100%.",
               "- A economia de subsídio vem de mover crédito de estados com contratos caros (muito PSI e TJLP, prazo longo) "
               "para estados com contratos baratos. Isso **não** é um juízo sobre as empresas do estado.",
               "- Limites: taxas fixas (a mistura de contratos mudaria com a realocação); sem efeito em emprego ou PIB "
               "(coerente com a T-25); período já passado (o exercício é 'e se', não previsão)."]
    return "\n".join(linhas) + "\n"


def figura(uf: pd.DataFrame, reg: pd.DataFrame, resumo: pd.DataFrame) -> Path:
    """Slide: fatia de cada região hoje × população × política ótima com piso regional."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.slides_figuras import AZUL, CINZA, COR_REGIAO, DPI, LARANJA, QUIETO, TAM, TINTA, estilo, moldura
    from src.profile_data import _br
    estilo()
    fig = plt.figure(figsize=TAM)
    eco = resumo.set_index("politica").loc["Menor custo, piso por habitante", "economia_bi"]
    top = moldura(fig, f"Garantir um piso de crédito por habitante a todo estado custaria R$ {_br(eco, 0)} bi a menos em subsídio",
                  f"Fatia de cada região no crédito do BNDES, {PERIODO[0]}–{PERIODO[1]}: hoje, se seguisse a população e na alocação de menor "
                  f"custo fiscal com piso de {ALFA:.0%} da média por habitante. PRESCRITIVO (D-029); taxas de subsídio fixas, absorção ±{DELTA:.0%}.",
                  "Fonte: BNDES (desembolsos por UF), IBGE (população), cálculo do projeto (t33, t35). Programação linear (scipy/HiGHS).")
    ax = fig.add_axes([0.13, 0.12, 0.55, top - 0.2])
    y = np.arange(len(ORDEM_REG))
    h = 0.26
    ax.barh(y + h, reg["share_pop"], h, color=CINZA, label="Fatia da população")
    ax.barh(y, reg["share::Hoje (observado)"], h, color=[COR_REGIAO[r] for r in ORDEM_REG], label="Crédito hoje")
    ax.barh(y - h, reg["share::Menor custo, piso por habitante"], h, color=TINTA, alpha=0.85, label="Menor custo, piso por habitante")
    for i, r in enumerate(ORDEM_REG):
        for off, col in ((h, "share_pop"), (0, "share::Hoje (observado)"), (-h, "share::Menor custo, piso por habitante")):
            v = reg.loc[r, col]
            ax.text(v + 0.6, i + off, f"{v:.0f}%", va="center", fontsize=13, color=TINTA)
    ax.set_yticks(y, ORDEM_REG)
    ax.invert_yaxis()
    ax.set_xlim(0, 50)
    ax.set_xlabel("% do total")
    ax.grid(axis="x", color="#E6E6E6")
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=13)
    # painel lateral: subsídio por política
    ax2 = fig.add_axes([0.76, 0.12, 0.21, top - 0.2])
    nomes = ["Hoje", "Siga a\npopulação", "Menor custo,\npiso por hab."]
    vals = resumo["subsidio_bi"].to_numpy()[[0, 1, 2]]
    cores = [CINZA, AZUL, LARANJA]
    ax2.bar(nomes, vals, color=cores, width=0.65)
    for i, v in enumerate(vals):
        ax2.text(i, v + 1, f"R$ {_br(v, 0)} bi", ha="center", fontsize=13, color=TINTA, fontweight="bold")
    ax2.set_title("Subsídio total (R$ bi)", fontsize=15, color=QUIETO, loc="left")
    ax2.set_ylim(0, max(vals) * 1.25)
    ax2.tick_params(axis="x", labelsize=12)
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    FIG.mkdir(parents=True, exist_ok=True)
    out = FIG / "slide_prescritivo.png"
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    return out


def main() -> None:
    g = carrega()
    uf, resumo, sens = roda(g)
    reg = por_regiao(uf)
    uf.to_csv(TAB / "t35_prescritivo.csv", index=False)
    sens.to_csv(TAB / "t35_sensibilidade.csv", index=False)
    (TAB / "t35_prescritivo.md").write_text(escreve_md(uf, resumo, sens, reg), encoding="utf-8")
    print(resumo.round(1).to_string(index=False))
    print(reg[[c for c in reg.columns if c.startswith("share")]].round(0).to_string())
    print("figura:", figura(uf, reg, resumo))


if __name__ == "__main__":
    main()
