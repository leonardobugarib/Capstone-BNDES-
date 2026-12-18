"""T-35: modelo PRESCRITIVO de alocação do crédito do BNDES entre os estados (D-029).

Pergunta: com o mesmo volume de crédito de 2011–2023, como distribuí-lo entre as UFs para
cumprir uma meta de cobertura por habitante ao menor custo fiscal possível?

Objetivo (D-029): cobertura regional contra custo fiscal. O modelo não estima efeitos em emprego
ou PIB e não supõe que sejam zero; o nulo do painel (T-25) é contexto, não justificativa.
Resolvido por programação linear (scipy/HiGHS).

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


# Restrições de cada política (R-14 da T-13): impressas em cada linha da tabela de resultados.
RESTRICOES = {
    "Hoje (observado)": {"banda": "—", "piso_hab": "—", "piso_reg": "não", "delta": None},
    "Siga a população": {"banda": "—", "piso_hab": "—", "piso_reg": "sim (por construção)", "delta": None},
    "Menor custo, piso por habitante": {"banda": f"±{DELTA:.0%}", "piso_hab": f"{ALFA:.0%} da média", "piso_reg": "não", "delta": DELTA},
    "Menor custo, piso por região": {"banda": "±100%", "piso_hab": f"{ALFA:.0%} da média", "piso_reg": "sim", "delta": 1.0},
}


def _pc(r: float) -> str:
    from src.profile_data import _br
    return _br(100 * r, 1) + "%"


def situacao(g: pd.DataFrame, x: np.ndarray, delta: float, alfa: float = ALFA, tol: float = 1e-6) -> pd.Series:
    """Em que restrição cada UF parou na solução (R-16): confere a banda e o piso UF a UF."""
    c, pop = g["credito"].to_numpy(), g["pop"].to_numpy()
    piso = alfa * c.sum() / pop.sum() * pop
    lo_b, hi_b = (1 - delta) * c, (1 + delta) * c
    out = []
    for i in range(len(g)):
        r = x[i] / max(c[i], 1)
        if piso[i] > hi_b[i] * (1 + tol):
            out.append("piso acima da banda: o piso vence" if abs(x[i] - piso[i]) <= tol * piso[i] else "ERRO: abaixo do piso")
        elif x[i] < piso[i] * (1 - tol) or x[i] < lo_b[i] * (1 - tol) or x[i] > hi_b[i] * (1 + tol):
            out.append("ERRO: fora das restrições")
        elif abs(x[i] - piso[i]) <= tol * piso[i] and piso[i] >= lo_b[i]:
            out.append("no piso por habitante")
        elif abs(x[i] - lo_b[i]) <= tol * lo_b[i]:
            out.append(f"no limite inferior da banda ({1 - delta:.0%})")
        elif abs(x[i] - hi_b[i]) <= tol * hi_b[i]:
            out.append(f"no limite superior da banda ({1 + delta:.0%})")
        else:
            out.append(f"dentro da banda ({_pc(r)} do observado)")
    return pd.Series(out, index=g["uf"])


def resume(g: pd.DataFrame, x: np.ndarray, nome: str) -> dict:
    sub = float((g["taxa_sub"] * x).sum())
    return {"politica": nome, "credito_bi": x.sum() / 1e9, "subsidio_bi": sub / 1e9, **{k: v for k, v in RESTRICOES.get(nome, {}).items() if k != "delta"},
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
    for k in ("Menor custo, piso por habitante", "Menor custo, piso por região"):
        uf[f"sit::{k}"] = situacao(g, pol[k], RESTRICOES[k]["delta"]).to_numpy()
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
              "## A pergunta",
              "O objetivo é o definido na D-029: cumprir uma meta de cobertura regional (crédito por habitante) ao menor custo fiscal "
              "(subsídio implícito). O modelo não estima efeitos em emprego ou PIB e não supõe que esses efeitos sejam zero. Ele responde "
              "só quanto custa cada regra de distribuição.", "",
              "O painel (T-25) não encontrou associação distinguível de zero entre o crédito e o emprego ou o PIB "
              "dos estados, de modo que não há um efeito estimado para pôr no objetivo.", "",
              "## Premissas", "",
              f"1. A taxa de subsídio de cada UF (subsídio ÷ crédito) fica fixa: é a mistura histórica de contratos do estado.",
              f"2. Absorção: cada UF recebe entre {1-DELTA:.0%} e {1+DELTA:.0%} do que tomou de fato.",
              f"3. Piso: cada UF recebe pelo menos {ALFA:.0%} da média nacional por habitante. Quando o piso passa da banda "
              "de absorção, o piso vence (o estado é levado até lá).",
              "4. Mesmo volume total: só redistribui.", "",
              "**As restrições, por escrito (R-14).** Para cada UF i, com crédito observado c_i, população p_i e média nacional m = Σc ÷ Σp:", "",
              "- limite inferior: x_i ≥ max{(1 − δ)·c_i ; α·m·p_i};",
              "- limite superior: x_i ≤ max{(1 + δ)·c_i ; limite inferior};",
              "- volume: Σx_i = Σc_i (igualdade);",
              "- piso por região (só na política que o tem): para cada região, Σx_i ≥ fatia da população × Σc_i.", "",
              "Ordem de precedência: o volume total e os pisos são obrigatórios. Se o piso por habitante de um estado passa do teto da banda, "
              "o teto sobe até o piso (o piso vence). O piso por região não afrouxa a banda: se não cabe nela, a política é inviável, "
              "e é por isso que ela aparece com δ = 100%. α e δ de cada política estão na tabela de resultados.", "",
              "## Resultado", "",
              "| Política | Banda de absorção (δ) | Piso por habitante (α) | Piso por região | Crédito total (R$ bi) | Subsídio (R$ bi) | Economia vs. hoje (R$ bi) | Mín. por hab. | Máx. por hab. | Máx ÷ mín |",
              "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in resumo.iterrows():
        linhas.append(f"| {r['politica']} | {r['banda']} | {r['piso_hab']} | {r['piso_reg']} | {_br(r['credito_bi'], 1)} | {_br(r['subsidio_bi'], 1)} | {_br(r['economia_bi'], 1)} | "
                      f"R$ {_br(r['min_pc'], 0)} | R$ {_br(r['max_pc'], 0)} | {_br(r['razao_max_min'], 1)} |")
    dif_tot = max(abs(uf[f"credito::{k}"].sum() - uf["credito"].sum()) for k in RESTRICOES)
    linhas += ["", f"Em todas as políticas, o crédito total é o observado, R$ {_br(uf['credito'].sum() / 1e9, 2)} bi "
               + ("(a soma por UF bate com o total, com diferença de menos de R$ 1 mil)." if dif_tot < 1e3 else f"(ATENÇÃO: diferença de R$ {_br(dif_tot, 0)}).")]
    linhas += ["", "## Fatia de cada região (%)", "", "| Região | População | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região |",
               "|---|---:|---:|---:|---:|---:|"]
    for reg_nome, r in reg.iterrows():
        linhas.append(f"| {reg_nome} | {_br(r['share_pop'], 0)} | {_br(r['share::Hoje (observado)'], 0)} | "
                      f"{_br(r['share::Siga a população'], 0)} | {_br(r['share::Menor custo, piso por habitante'], 0)} | "
                      f"{_br(r['share::Menor custo, piso por região'], 0)} |")
    # R-16: alocação por UF e conferência das restrições
    linhas += ["", "## Alocação por UF (R-16)", "",
               "Crédito de 2011–2023 em R$ bi de 2024. Taxa de subsídio = subsídio ÷ crédito do estado (cenário DPMFi), fixa em todas as políticas. "
               "As duas últimas colunas dizem em que restrição cada estado parou na solução de menor custo.", "",
               "| UF | Região | População (mi) | Taxa de subsídio | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região | Situação (piso por hab., δ = ±50%) | Situação (piso por região, δ = ±100%) |",
               "|---|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for _, r in uf.sort_values(["regiao", "uf"], key=lambda s: s.map({k: i for i, k in enumerate(ORDEM_REG)}) if s.name == "regiao" else s).iterrows():
        linhas.append(f"| {r['uf']} | {r['regiao']} | {_br(r['pop'] / 1e6, 2)} | {_br(100 * r['taxa_sub'], 1)}% | {_br(r['credito'] / 1e9, 1)} | "
                      f"{_br(r['credito::Siga a população'] / 1e9, 1)} | {_br(r['credito::Menor custo, piso por habitante'] / 1e9, 1)} | "
                      f"{_br(r['credito::Menor custo, piso por região'] / 1e9, 1)} | {r['sit::Menor custo, piso por habitante']} | {r['sit::Menor custo, piso por região']} |")
    erros = [c for c in uf.columns if c.startswith("sit::") and uf[c].str.startswith("ERRO").any()]
    vence = uf.loc[uf["sit::Menor custo, piso por habitante"].str.startswith("piso acima"), "uf"].tolist()
    linhas += ["", ("Conferência: todas as UFs respeitam as restrições impressas. " if not erros else f"ATENÇÃO: há UF fora das restrições em {erros}. ")
               + (f"Exceção prevista pela regra de precedência: em {', '.join(vence)}, o piso por habitante passa do teto da banda de ±50%, e o estado é levado até o piso."
                  if vence else "Nenhum estado precisou passar do teto da banda para cumprir o piso.")]
    linhas += ["", "## Sensibilidade (política com piso por região)", "",
               "| Piso por hab. (alfa) | Banda de absorção (delta) | Viável | Subsídio (R$ bi) | Economia (R$ bi) |", "|---:|---:|---|---:|---:|"]
    for _, r in sens.iterrows():
        linhas.append(f"| {r['alfa']:.0%} | ±{r['delta']:.0%} | {'sim' if r['viavel'] else 'não'} | "
                      f"{_br(r['subsidio_bi'], 1) if pd.notna(r['subsidio_bi']) else '—'} | "
                      f"{_br(r['economia_bi'], 1) if pd.notna(r['economia_bi']) else '—'} |")
    linhas += ["", "## Como ler", "",
               f"- Hoje, o crédito por habitante do estado mais atendido é {_br(hoje['razao_max_min'], 0)} vezes o do estado menos atendido.",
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
    """Halteres por região: população, crédito hoje e crédito na regra de menor custo com piso; ao lado, o subsídio de cada política.

    Mesma gramática e mesma ordem do slide de regiões: o traço vai do crédito de hoje ao crédito com piso.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.estilo import COR, TAM, aplica, br, registra_texto, rs, salva
    from src.slides_figuras import halteres
    aplica()
    fig = plt.figure(figsize=TAM)
    eco = resumo.set_index("politica").loc["Menor custo, piso por habitante", "economia_bi"]
    hoje, piso = "share::Hoje (observado)", "share::Menor custo, piso por habitante"
    ordem = (reg[hoje] - reg["share_pop"]).sort_values(ascending=False).index.tolist()
    ax = fig.add_axes([0.13, 0.1, 0.44, 0.76])
    halteres(ax, ordem, [(reg["share_pop"], "População", COR["neutro"]), (reg[hoje], "Crédito hoje", COR["acento"]),
                         (reg[piso], "Crédito com piso", COR["destaque"])], ref=1, alvo=2, rotulos=(),
             xlim=(0, 50))
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), markerscale=0.8, handletextpad=0.2, columnspacing=1.0)
    y = np.arange(len(ordem))[::-1]
    for x, col, nome, cor in ((1.05, "share_pop", "Pop.", COR["texto2"]), (1.17, hoje, "Hoje", COR["acento"]),
                              (1.31, piso, "Com piso", COR["destaque"])):
        ax.text(x, len(ordem) - 0.45, nome, transform=ax.get_yaxis_transform(), ha="center", va="bottom", fontsize=10,
                color=COR["texto2"])
        for yy, r in zip(y, ordem):
            ax.text(x, yy, f"{reg.loc[r, col]:.0f}%", transform=ax.get_yaxis_transform(), ha="center", va="center",
                    fontsize=12, color=cor, fontweight="normal" if col == "share_pop" else "semibold")
    ax2 = fig.add_axes([0.77, 0.12, 0.21, 0.68])
    nomes = ["Hoje", "Siga a\npopulação", "Com piso"]
    vals = resumo["subsidio_bi"].to_numpy()[[0, 1, 2]]
    ax2.bar(nomes, vals, color=[COR["acento"], COR["neutro"], COR["destaque"]], width=0.62)
    for i, v in enumerate(vals):
        ax2.text(i, v + 1, rs(v, 0, "bi"), ha="center", fontsize=11, color=COR["tinta"], fontweight="semibold")
    ax2.set_title("Subsídio total, 2011–2023", fontsize=11.5, color=COR["texto2"], fontweight="normal")
    ax2.set_ylim(0, max(vals) * 1.22)
    ax2.tick_params(axis="x", labelsize=10, length=0)
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    registra_texto("prescritivo", f"Garantir um piso de crédito por habitante a todo estado custaria R$ {br(eco)} bi a menos em subsídio",
                   f"Fatia de cada região no crédito do BNDES, {PERIODO[0]}–{PERIODO[1]}: população (cinza), crédito hoje (verde) e crédito na "
                   f"alocação de menor custo fiscal com piso de {ALFA:.0%} da média por habitante (laranja); o traço vai de hoje à regra. "
                   f"Análise prescritiva; taxas de subsídio fixas, absorção ±{DELTA:.0%}.",
                   "BNDES (desembolsos por UF), IBGE (população), cálculo do projeto. Programação linear (scipy/HiGHS).")
    return salva(fig, FIG / "slide_prescritivo.png")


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
