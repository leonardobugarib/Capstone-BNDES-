"""T-37: função de reação anticíclica. O desembolso do BNDES num estado reage à economia do estado? DESCRITIVO.

Pergunta: quando a economia de um estado vai mal num ano, o BNDES empresta mais lá no ano
seguinte (age como um seguro, "anticíclico") ou empresta menos (acompanha o ciclo, "pró-cíclico")?

Isto é uma **função de reação**: descreve como o crédito responde à economia, não o efeito do
crédito sobre a economia. Não é causa em nenhum dos dois sentidos.

1. **Painel UF × ano (principal).** Variação em log do desembolso real em t contra a variação em
   log do PIB real (IPCA, D-007) e do emprego formal em t−1 (e, numa segunda versão, também em t−2).
   Efeitos fixos de UF (cada estado comparado com ele mesmo) e de ano (tira o ciclo nacional:
   o que sobra é o estado ir melhor ou pior **que o resto do país**). p-valor por *wild cluster
   bootstrap* restrito por UF (pesos de Webb, como na T-10 e na T-25); intervalo de 95% por
   bootstrap de pares por UF (sorteia estados inteiros com reposição).
   Robustez: PIB em volume (D-015), até 2021 (quebra da RAIS, D-013) e sem efeito de ano (o ciclo
   nacional volta para dentro do coeficiente).
2. **Complemento nacional.** Desembolso total e PIB do Brasil (soma do PIB em volume das UFs) ano
   a ano, com os anos de queda do PIB anual sombreados (2009, 2015–2016, 2020; D-022).

Regra de leitura (fixada antes de rodar): "o BNDES age como seguro na crise" só se o coeficiente
do PIB ou do emprego em t−1 for **negativo** com p de bootstrap < 0,05 e nenhum dos dois for
positivo com p < 0,05. Caso contrário, dizemos que não há reação anticíclica clara.

Saídas: `outputs/tables/t37_anticiclico.csv`, `outputs/tables/t37_anticiclico.md`,
`site/figuras/slide_anticiclico.png`. Uso: python -m src.t37_anticiclico [--reps 9999]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.hypotheses import partial_out, wild_bootstrap
from src.profile_data import ROOT, _br

TAB = ROOT / "outputs" / "tables"
PAINEL = ROOT / "data" / "processed" / "painel_uf_ano.csv"
RECESSOES = (2009, 2015, 2016, 2020)  # queda do PIB anual (IBGE), D-022
Y = "dlog_desembolso_real"
SEED = 20261216
ROTULO = {"pib_l1": "PIB real em t−1", "emp_l1": "Emprego em t−1", "pib_l2": "PIB real em t−2", "emp_l2": "Emprego em t−2",
          "vol_l1": "PIB em volume em t−1"}


def prepara(painel: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta as defasagens (t−1, t−2) das variações em log, dentro de cada UF."""
    d = painel.sort_values(["uf", "ano"]).copy()
    g = d.groupby("uf")
    for k in (1, 2):
        d[f"pib_l{k}"] = g["dlog_pib_real"].shift(k)
        d[f"emp_l{k}"] = g["dlog_emprego"].shift(k)
        d[f"vol_l{k}"] = g["dlog_pib_volume"].shift(k)
    return d


ESPECS = {  # id: (descrição, regressores, efeitos fixos, último ano, testes {nome: pesos})
    "t1": ("Principal: PIB e emprego em t−1", ["pib_l1", "emp_l1"], ["uf", "ano"], 2023,
           {"pib_l1": {"pib_l1": 1}, "emp_l1": {"emp_l1": 1}}),
    "t12": ("Com t−1 e t−2 (soma das duas defasagens)", ["pib_l1", "pib_l2", "emp_l1", "emp_l2"], ["uf", "ano"], 2023,
            {"pib_l1+l2": {"pib_l1": 1, "pib_l2": 1}, "emp_l1+l2": {"emp_l1": 1, "emp_l2": 1}}),
    "vol": ("Robustez: PIB em volume", ["vol_l1", "emp_l1"], ["uf", "ano"], 2023,
            {"vol_l1": {"vol_l1": 1}, "emp_l1": {"emp_l1": 1}}),
    "ate2021": ("Robustez: até 2021 (quebra da RAIS)", ["pib_l1", "emp_l1"], ["uf", "ano"], 2021,
                {"pib_l1": {"pib_l1": 1}, "emp_l1": {"emp_l1": 1}}),
    "sem_ano": ("Robustez: sem efeito de ano (inclui o ciclo nacional)", ["pib_l1", "emp_l1"], ["uf"], 2023,
                {"pib_l1": {"pib_l1": 1}, "emp_l1": {"emp_l1": 1}}),
}


def _dummies_ols(d: pd.DataFrame, xs: list[str], fes: list[str], grupo: np.ndarray) -> np.ndarray:
    """Coeficientes de xs numa regressão com dummies dos efeitos fixos (grupo = id de UF, que pode vir repetido no bootstrap)."""
    partes = [d[xs].to_numpy(float), pd.get_dummies(grupo).to_numpy(float)]
    if "ano" in fes:
        partes.append(pd.get_dummies(d["ano"], drop_first=True).to_numpy(float))
    X = np.column_stack(partes)
    b = np.linalg.lstsq(X, d[Y].to_numpy(float), rcond=None)[0]
    return b[:len(xs)]


def pares_bootstrap(d: pd.DataFrame, xs: list[str], fes: list[str], reps: int) -> np.ndarray:
    """Bootstrap de pares por UF: sorteia 27 estados com reposição; cada cópia vira um estado novo."""
    rng = np.random.default_rng(SEED)
    ufs = d["uf"].unique()
    blocos = {u: d[d["uf"] == u] for u in ufs}
    out = np.empty((reps, len(xs)))
    for r in range(reps):
        amostra = rng.choice(ufs, size=len(ufs), replace=True)
        dd = pd.concat([blocos[u] for u in amostra], ignore_index=True)
        gid = np.repeat(np.arange(len(amostra)), [len(blocos[u]) for u in amostra])
        out[r] = _dummies_ols(dd, xs, fes, gid)
    return out


def estima(d: pd.DataFrame, reps: int, reps_pares: int) -> pd.DataFrame:
    """Roda todas as especificações e devolve uma linha por teste."""
    linhas = []
    for eid, (desc, xs, fes, fim, testes) in ESPECS.items():
        z = d[d["ano"] <= fim].dropna(subset=[Y] + xs).reset_index(drop=True)
        b = _dummies_ols(z, xs, fes, z["uf"].to_numpy())
        # erro-padrão agrupado por UF (sobre as variáveis sem os efeitos fixos)
        w = partial_out(z, [Y] + xs, fes)
        X, yv = w[xs].to_numpy(), w[Y].to_numpy()
        gid = pd.factorize(z["uf"])[0]
        XtXi = np.linalg.inv(X.T @ X)
        u = yv - X @ (XtXi @ X.T @ yv)
        S = np.zeros((gid.max() + 1, len(xs)))
        np.add.at(S, gid, X * u[:, None])
        G, N = gid.max() + 1, len(z)
        V = G / (G - 1) * (N - 1) / (N - len(xs)) * XtXi @ (S.T @ S) @ XtXi
        bb = pares_bootstrap(z, xs, fes, reps_pares)
        for nome, pesos in testes.items():
            R = np.array([pesos.get(x, 0) for x in xs], float)
            est = float(R @ b)
            dist = bb @ R
            linhas.append({"espec": eid, "descricao": desc, "teste": nome, "b": est, "ep_uf": float(np.sqrt(R @ V @ R)),
                           "p_boot": wild_bootstrap(yv, X, gid, R, reps, seed=SEED),
                           "ic_inf": float(np.quantile(dist, 0.025)), "ic_sup": float(np.quantile(dist, 0.975)),
                           "n": N, "ufs": int(z["uf"].nunique()), "anos": f"{z['ano'].min()}–{z['ano'].max()}",
                           "efeitos_fixos": " + ".join(fes)})
    return pd.DataFrame(linhas)


def nacional(painel: pd.DataFrame) -> pd.DataFrame:
    """Brasil ano a ano: desembolso real e PIB em volume (soma das UFs), níveis e variações (%)."""
    n = painel.groupby("ano")[["desembolso_real", "pib_volume", "pib_real", "emprego_formal"]].sum()
    v = 100 * (np.exp(np.log(n).diff()) - 1)
    v.columns = ["var_desembolso", "var_pib_volume", "var_pib_real", "var_emprego"]
    out = n.join(v)
    out["recessao"] = out.index.isin(RECESSOES)
    return out


def leitura(t: pd.DataFrame) -> dict:
    """Aplica a regra fixada antes de rodar à especificação principal."""
    m = t[t["espec"] == "t1"].set_index("teste")
    neg = ((m["b"] < 0) & (m["p_boot"] < 0.05)).any()
    pos = ((m["b"] > 0) & (m["p_boot"] < 0.05)).any()
    if neg and not pos:
        veredito = "anticiclico"
    elif pos and not neg:
        veredito = "prociclico"
    else:
        veredito = "sem_reacao_clara"
    return {"veredito": veredito, "pib": m.loc["pib_l1"], "emp": m.loc["emp_l1"]}


def _p(x: float) -> str:
    return "< 0,001" if x < 0.001 else _br(x, 3)


def _num(x: float, casas: int = 2) -> str:
    return ("−" if x < 0 else "+") + _br(abs(x), casas)


def escreve_md(t: pd.DataFrame, nac: pd.DataFrame, lt: dict, reps: int, reps_pares: int) -> str:
    frase = {"anticiclico": "**Sim, há sinal claro de reação anticíclica**: quando a economia do estado vai pior que a do resto do país, "
                            "o desembolso do BNDES lá cresce mais no ano seguinte.",
             "prociclico": "**Não. Se há reação, é no sentido oposto (pró-cíclica)**: quando a economia do estado vai pior que a do resto "
                           "do país, o desembolso lá cresce menos no ano seguinte.",
             "sem_reacao_clara": "**Não há reação anticíclica clara entre os estados.** O desembolso de um estado não responde de forma "
                                 "distinguível de zero ao PIB ou ao emprego do estado no ano anterior."}[lt["veredito"]]
    rec = nac.loc[list(RECESSOES)]
    sem = t[(t["espec"] == "sem_ano") & (t["teste"] == "pib_l1")].iloc[0]
    L = ["# T-37: quando o BNDES empresta? Função de reação anticíclica", "",
         "> Rótulo: **DESCRITIVO** (função de reação: como o crédito responde à economia; não é efeito causal em nenhum sentido). "
         "Gerado por `src/t37_anticiclico.py` a partir de `painel_uf_ano.csv`.", "",
         "## Resposta curta", "", frase, "",
         f"- PIB real do estado em t−1: {_num(lt['pib']['b'], 3)} (p bootstrap {_p(lt['pib']['p_boot'])}; "
         f"IC 95% {_num(lt['pib']['ic_inf'], 2)} a {_num(lt['pib']['ic_sup'], 2)}).",
         f"- Emprego formal do estado em t−1: {_num(lt['emp']['b'], 3)} (p bootstrap {_p(lt['emp']['p_boot'])}; "
         f"IC 95% {_num(lt['emp']['ic_inf'], 2)} a {_num(lt['emp']['ic_sup'], 2)}).",
         "- Como ler: um coeficiente de −1 quer dizer que um estado cujo PIB cresceu 1% a menos que o esperado (dado o estado e o ano) "
         "teria, no ano seguinte, um desembolso 1% maior. Negativo = seguro; positivo = acompanha o ciclo.", "",
         "Analogia: um seguro paga quando a casa pega fogo. Se o BNDES fosse um seguro dos estados, os estados que pioraram "
         "receberiam mais no ano seguinte. É isso que o coeficiente negativo procuraria.", "",
         "## O ciclo nacional (complemento)", "",
         "Os efeitos fixos de ano do painel tiram o ciclo do país inteiro: o painel compara estados entre si. A pergunta \"o BNDES "
         "empresta mais quando o Brasil vai mal?\" fica no gráfico nacional e na especificação sem efeito de ano.", "",
         "| Ano de queda do PIB | PIB em volume (%) | Desembolso real (%) | Emprego formal (%) |", "|---|---:|---:|---:|"]
    for a, r in rec.iterrows():
        L.append(f"| {a} | {_num(r['var_pib_volume'], 1)} | {_num(r['var_desembolso'], 1)} | {_num(r['var_emprego'], 1)} |")
    cor0 = nac["var_desembolso"].corr(nac["var_pib_volume"])
    cor1 = nac["var_desembolso"].corr(nac["var_pib_volume"].shift(1))
    L += ["", f"Correlação, 2003–2023 (Brasil): crescimento do desembolso com o do PIB no mesmo ano {_br(cor0, 2)}; "
          f"com o do PIB do ano anterior {_br(cor1, 2)}. São só 21 anos: leitura descritiva.", "",
          "**Leitura:** o BNDES agiu como seguro em **2009** (o desembolso subiu muito com o PIB parado: o PSI e os aportes do Tesouro) "
          "e, em menor escala, em **2020**. Em **2015–2016** fez o contrário: o desembolso despencou junto com o PIB (fim do PSI, ajuste "
          "fiscal). Ou seja, o comportamento anticíclico foi uma **escolha de política em crises específicas**, não uma regra automática.", "",
          f"Na média de 2004–2023, a especificação sem efeito de ano (que deixa o ciclo nacional dentro do coeficiente) dá "
          f"{_num(sem['b'], 2)} para o PIB em t−1 (p bootstrap {_p(sem['p_boot'])}): "
          + ("depois de um ano de PIB fraco, o desembolso **cresce menos**, isto é, na média o BNDES acompanhou o ciclo. "
             "Esse número mistura o ciclo com as eras de política (o fim do PSI coincide com a recessão de 2015–16): é descrição, não regra."
             if sem["b"] > 0 and sem["p_boot"] < 0.05 else
             "depois de um ano de PIB fraco, o desembolso **cresce mais** (anticíclico na média)."
             if sem["b"] < 0 and sem["p_boot"] < 0.05 else "sem padrão claro na média."), "",
          "## Todas as especificações", "",
          "| Especificação | Coeficiente | Estimativa | EP (UF) | p (bootstrap) | IC 95% (pares por UF) | N | Anos | Efeitos fixos |",
          "|---|---|---:|---:|---:|---|---:|---|---|"]
    nomes = {"pib_l1+l2": "PIB real, t−1 + t−2", "emp_l1+l2": "Emprego, t−1 + t−2", **ROTULO}
    for _, r in t.iterrows():
        L.append(f"| {r['descricao']} | {nomes.get(r['teste'], r['teste'])} | {_num(r['b'], 3)} | {_br(r['ep_uf'], 3)} | {_p(r['p_boot'])} | "
                 f"{_num(r['ic_inf'], 2)} a {_num(r['ic_sup'], 2)} | {r['n']} | {r['anos']} | {r['efeitos_fixos']} |")
    L += ["", f"p (bootstrap): *wild cluster bootstrap* restrito por UF, pesos de Webb, {_br(reps)} repetições. "
          f"IC 95%: bootstrap de pares por UF, {_br(reps_pares)} repetições (percentis 2,5 e 97,5).", "",
          "## Premissas e limites", "",
          "- **Não é causa.** O desembolso responde a muitas coisas ao mesmo tempo (projetos grandes que começam num ano, regras de "
          "política, demanda das empresas). O coeficiente só descreve a correlação com o passado da economia do estado.",
          "- **Desembolso é volátil.** Um único projeto grande muda o desembolso de um estado pequeno em dezenas de por cento. Isso "
          "alarga os intervalos.",
          "- **27 estados.** Poucos grupos: por isso o p de bootstrap é a referência, como nas outras análises.",
          "- **Fora da família de Holm.** Esta pergunta não estava entre as hipóteses registradas (D-016, D-025): é descritiva e "
          "não entra na contagem de 18 testes.",
          "- **PIB nacional = soma das UFs.** O PIB em volume das UFs está ancorado em preços de 2023; somar dá uma aproximação do "
          "PIB nacional em volume, suficiente para marcar os anos de queda (que batem com a lista da D-022)."]
    return "\n".join(L) + "\n"


def figura(t: pd.DataFrame, nac: pd.DataFrame, lt: dict):
    """Slide 16:9: à esquerda, Brasil ano a ano (desembolso e PIB, recessões sombreadas); à direita, o painel por UF."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.slides_figuras import AZUL, DPI, FUNDO, GRADE, LARANJA, OUT, QUIETO, TAM, TINTA, estilo, moldura
    estilo()
    fig = plt.figure(figsize=TAM)
    titulo = {"anticiclico": "O BNDES age como seguro: empresta mais onde a economia piorou",
              "prociclico": "O BNDES acompanha o ciclo: empresta menos onde a economia piorou",
              "sem_reacao_clara": "O BNDES não é um seguro automático: foi em 2009, não em 2015–16, e não reage à economia de cada estado"}[lt["veredito"]]
    topo = moldura(fig, titulo,
                   "Esquerda: Brasil, variação anual (%); faixas = anos de queda do PIB (D-022). Direita: painel UF × ano, efeitos fixos "
                   "de UF e ano, IC 95% por bootstrap de UF. DESCRITIVO (função de reação, não causa).",
                   "Fonte: BNDES (desembolsos por UF, base mensal), IBGE (PIB em volume e IPCA), RAIS/MTE. Cálculo do projeto (t37).")
    a = nac.loc[2003:]
    altura = topo - 0.13
    ax1 = fig.add_axes([0.075, 0.13 + altura * 0.52, 0.5, altura * 0.42])
    ax2 = fig.add_axes([0.075, 0.13, 0.5, altura * 0.42], sharex=ax1)
    for ax, col, cor, nome in ((ax1, "var_desembolso", AZUL, "Desembolso do BNDES"), (ax2, "var_pib_volume", LARANJA, "PIB do Brasil")):
        for r in RECESSOES:
            ax.axvspan(r - 0.5, r + 0.5, color="#ece9e1", zorder=0)
        ax.bar(a.index, a[col], color=[cor if v >= 0 else "#8a8f9c" for v in a[col]], width=0.72, zorder=2)
        ax.axhline(0, color=TINTA, lw=0.8)
        ax.set_title(nome + " (variação anual, %)", loc="left", fontsize=15, fontweight="bold", color=TINTA, pad=3)
        lo, hi = a[col].min(), a[col].max()
        ax.set_ylim(lo - 0.22 * (hi - lo), hi + 0.22 * (hi - lo))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("−" if v < 0 else "") + _br(abs(v), 0)))
        ax.tick_params(labelsize=12)
        ax.grid(axis="y", color=GRADE)
        ax.set_axisbelow(True)
    for r in (2009, 2016, 2020):
        v = a.loc[r, "var_desembolso"]
        ax1.annotate(f"{_num(v, 0)}%", (r, v), xytext=(0, 4 if v >= 0 else -14), textcoords="offset points", ha="center",
                     fontsize=12, fontweight="bold", color=TINTA)
    plt.setp(ax1.get_xticklabels(), visible=False)
    ax2.set_xticks(range(2003, 2024, 4))
    ax2.set_xlim(2002.4, 2023.6)
    # direita: coeficientes do painel
    ax3 = fig.add_axes([0.655, 0.13, 0.315, altura * 0.86])
    linhas = [("t1", "pib_l1", "PIB do estado, t−1"), ("t1", "emp_l1", "Emprego do estado, t−1"),
              ("t12", "pib_l1+l2", "PIB, t−1 e t−2"), ("t12", "emp_l1+l2", "Emprego, t−1 e t−2"),
              ("sem_ano", "pib_l1", "PIB, t−1, sem efeito de ano")]
    sel = pd.concat([t[(t["espec"] == e) & (t["teste"] == k)] for e, k, _ in linhas])
    xlo, xhi = min(sel["ic_inf"].min(), -1) - 0.9, max(sel["ic_sup"].max(), 1) + 1.0
    for i, (e, k, nome) in enumerate(linhas):
        r = t[(t["espec"] == e) & (t["teste"] == k)].iloc[0]
        y = len(linhas) - 1 - i
        cor = TINTA if r["p_boot"] < 0.05 else QUIETO
        ax3.plot([r["ic_inf"], r["ic_sup"]], [y, y], color=cor, lw=3, solid_capstyle="round")
        ax3.plot(r["b"], y, "o", color=AZUL if i < 2 else cor, markersize=11, zorder=3)
        ax3.text(xlo + 0.1, y + 0.2, nome, fontsize=12.5, color=TINTA, ha="left", va="bottom", fontweight="bold" if i < 2 else "normal")
        ax3.text(xhi - 0.1, y + 0.2, f"{_num(r['b'], 2)} (p {_p(r['p_boot'])})", fontsize=11.5, color=cor, ha="right", va="bottom")
    ax3.axvline(0, color=TINTA, lw=1)
    ax3.set_yticks([])
    ax3.spines["left"].set_visible(False)
    ax3.set_xlim(xlo, xhi)
    ax3.set_ylim(-0.5, len(linhas) - 0.25)
    ax3.axhline(0.55, color=GRADE, lw=1.2, ls=":")
    ax3.set_title("Reação do desembolso do estado", loc="left", fontsize=15, fontweight="bold", color=TINTA, pad=3)
    ax3.set_xlabel("← seguro (anticíclico)   |   acompanha o ciclo →", fontsize=12)
    ax3.tick_params(axis="x", labelsize=12)
    ax3.grid(axis="x", color=GRADE)
    ax3.set_axisbelow(True)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "slide_anticiclico.png"
    fig.savefig(out, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)
    return out


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--reps", type=int, default=9999, help="repetições do wild bootstrap")
    a.add_argument("--reps-pares", type=int, default=1999, help="repetições do bootstrap de pares (IC)")
    args = a.parse_args(argv)
    painel = pd.read_csv(PAINEL)
    d = prepara(painel)
    t = estima(d, args.reps, args.reps_pares)
    nac = nacional(painel)
    lt = leitura(t)
    t.to_csv(TAB / "t37_anticiclico.csv", index=False)
    nac.reset_index().to_csv(TAB / "t37_nacional.csv", index=False)
    (TAB / "t37_anticiclico.md").write_text(escreve_md(t, nac, lt, args.reps, args.reps_pares), encoding="utf-8")
    print(t[["espec", "teste", "b", "ep_uf", "p_boot", "ic_inf", "ic_sup", "n"]].round(3).to_string(index=False))
    print("veredito:", lt["veredito"])
    print("figura:", figura(t, nac, lt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
