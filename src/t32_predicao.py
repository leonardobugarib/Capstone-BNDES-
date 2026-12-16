"""T-32: desempenho preditivo (exigido pelo edital). O crédito do BNDES melhora a PREVISÃO do crescimento por UF?

Por que existe: o edital pede o desempenho de um modelo. A pergunta aqui não é "o crédito causa
crescimento?" (isso é a H1/H2, e deu nulo), e sim uma pergunta de previsão: **se eu souber quanto o
BNDES emprestou a um estado, consigo prever melhor quanto o emprego e o PIB dele vão crescer?**
Analogia: um meteorologista testa se acrescentar um sensor novo diminui o erro da previsão de amanhã.
Se o erro não cai, o sensor não ajuda a prever, mesmo que pareça interessante.

**Rótulo: PREDITIVO, não causal.** Um modelo pode prever bem com uma variável que não causa nada
(e vice-versa).

Desenho (fixado antes de rodar, D-026):
- Unidade: UF × ano. Alvos: crescimento anual (Δlog) do emprego formal (RAIS), do PIB real pelo
  IPCA e do PIB em volume (D-017: as duas medidas de PIB lado a lado).
- **Treino 2006–2016, teste 2017–2023 (fora do tempo):** o modelo nunca vê os anos em que é
  avaliado. Só entra informação conhecida antes do ano previsto, exceto o desembolso do próprio ano
  (defasagem 0), que é a mesma variável do modelo da D-005; a robustez "só defasagens 1 a 4" tira isso.
  Não há efeito fixo de ano: o choque nacional de um ano futuro não é conhecido de antemão.
- Quatro modelos:
  (a) **ingênuo**: a média de crescimento do estado no treino;
  (b) **painel linear SEM o BNDES**: efeito fixo de UF + crescimento do emprego e do PIB no ano anterior;
  (c) **painel linear COM o BNDES**: (b) + desembolso em % do PIB, defasagens 0 a 4 (D-005);
  (d) **LightGBM COM o BNDES**: as variáveis de (c), com a média do estado no treino no lugar do efeito
      fixo; hiperparâmetros fixos e conservadores (poucos dados), sem nenhum ajuste olhando o teste.
- Erro no teste: MAE (erro absoluto médio) e RMSE (raiz do erro quadrático médio, que pune mais os
  erros grandes), em pontos percentuais de crescimento.
- Pergunta principal: o erro de (c) é menor que o de (b)? E o de (d)? Intervalo de 95% por bootstrap
  por UF (sorteia estados com reposição, porque os erros de um mesmo estado andam juntos).
- SHAP só para **descrever** o modelo (d): quanto cada variável move a previsão, em média. Não é efeito.

Saídas: `outputs/tables/t32_desempenho.md`, `t32_desempenho.csv`, `outputs/figures/t32_erro_modelos.png`,
`t32_shap.png`. Uso: python -m src.t32_predicao [--reps 4999]
"""

from __future__ import annotations

import argparse
import datetime as dt

import lightgbm as lgb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src.build_panel import OUT_PANEL  # noqa: E402
from src.descriptive_figures import FUNDO, TINTA, TINTA2, estilo  # noqa: E402
from src.profile_data import ROOT, _br  # noqa: E402

OUT_MD = ROOT / "outputs" / "tables" / "t32_desempenho.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t32_desempenho.csv"
FIG = ROOT / "outputs" / "figures"
SEED = 20261212
TREINO = (2006, 2016)
TESTE = (2017, 2023)
ALVOS = {"dlog_emprego": "Emprego formal", "dlog_pib_real": "PIB real (IPCA)", "dlog_pib_volume": "PIB em volume"}
BNDES_0A4 = [f"desemb_pib_l{k}" for k in range(5)]
BNDES_1A4 = BNDES_0A4[1:]
DEFASADAS = ["emp_l1", "pib_l1"]
MODELOS = {"a": "(a) Ingênuo: média do estado", "b": "(b) Painel linear SEM BNDES", "c": "(c) Painel linear COM BNDES",
           "d": "(d) LightGBM COM BNDES"}
# Fixados antes de rodar; conservadores porque o treino tem ~300 linhas (D-026: exploratório).
LGB_PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=7, max_depth=3, min_child_samples=15,
                  subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0, random_state=SEED, verbose=-1)
COR = {"a": "#9a9893", "b": "#84b9f3", "c": "#2a78d6", "d": "#eb6834"}


# ----------------------------------------------------------------------------- dados
def carrega() -> pd.DataFrame:
    """Painel UF × ano com os alvos (em %), as defasagens dos alvos e o desembolso (% do PIB, D-005)."""
    p = pd.read_csv(OUT_PANEL).sort_values(["uf", "ano"]).reset_index(drop=True)
    for c in ALVOS:
        p[c] = 100 * p[c]  # crescimento em % (pontos percentuais), para o erro ficar em p.p.
    g = p.groupby("uf")
    p["emp_l1"] = g["dlog_emprego"].shift(1)
    p["pib_l1"] = g["dlog_pib_real"].shift(1)
    p["vol_l1"] = g["dlog_pib_volume"].shift(1)
    return p[p["ano"].between(TREINO[0], TESTE[1])].reset_index(drop=True)


def divide(p: pd.DataFrame, fim_teste: int = TESTE[1]) -> tuple[pd.DataFrame, pd.DataFrame]:
    tr = p[p["ano"].between(*TREINO)].copy()
    te = p[p["ano"].between(TESTE[0], fim_teste)].copy()
    assert tr["ano"].max() < te["ano"].min()  # fora do tempo: nenhum ano do teste no treino
    return tr, te


# ----------------------------------------------------------------------------- modelos
def prev_ingenuo(tr: pd.DataFrame, te: pd.DataFrame, y: str) -> np.ndarray:
    """(a) média de crescimento de cada estado no treino."""
    return te["uf"].map(tr.groupby("uf")[y].mean()).to_numpy()


def _matriz_linear(d: pd.DataFrame, xs: list[str], ufs: list[str]) -> np.ndarray:
    dummies = (d["uf"].to_numpy()[:, None] == np.array(ufs)[None, :]).astype(float)  # efeito fixo de UF
    return np.column_stack([dummies, d[xs].to_numpy(dtype=float)])


def prev_linear(tr: pd.DataFrame, te: pd.DataFrame, y: str, xs: list[str]) -> np.ndarray:
    """(b) e (c): MQO com efeito fixo de UF (uma dummy por UF, sem constante) e as variáveis `xs`."""
    ufs = sorted(tr["uf"].unique())
    b = np.linalg.lstsq(_matriz_linear(tr, xs, ufs), tr[y].to_numpy(dtype=float), rcond=None)[0]
    return _matriz_linear(te, xs, ufs) @ b


def feats_lgb(tr: pd.DataFrame, d: pd.DataFrame, y: str, xs: list[str]) -> pd.DataFrame:
    """Variáveis do (d): as de (c) + a média do estado no treino (no lugar do efeito fixo de UF)."""
    f = d[xs].copy()
    f["media_uf_treino"] = d["uf"].map(tr.groupby("uf")[y].mean())
    return f


def ajusta_lgb(tr: pd.DataFrame, y: str, xs: list[str]) -> lgb.LGBMRegressor:
    m = lgb.LGBMRegressor(**LGB_PARAMS)
    m.fit(feats_lgb(tr, tr, y, xs), tr[y])
    return m


def previsoes(tr: pd.DataFrame, te: pd.DataFrame, y: str, bndes: list[str]) -> tuple[pd.DataFrame, lgb.LGBMRegressor]:
    """Previsão dos 4 modelos para o teste. Linhas sem alguma variável ficam fora (de todos os modelos)."""
    xs_sem, xs_com = DEFASADAS, DEFASADAS + bndes
    tr = tr.dropna(subset=[y] + xs_com)
    te = te.dropna(subset=[y] + xs_com)
    m = ajusta_lgb(tr, y, xs_com)
    out = te[["uf", "ano", y]].rename(columns={y: "real"}).copy()
    out["a"] = prev_ingenuo(tr, te, y)
    out["b"] = prev_linear(tr, te, y, xs_sem)
    out["c"] = prev_linear(tr, te, y, xs_com)
    out["d"] = m.predict(feats_lgb(tr, te, y, xs_com))
    return out.reset_index(drop=True), m


# ----------------------------------------------------------------------------- erro e bootstrap
def erros(prev: pd.DataFrame) -> pd.DataFrame:
    """MAE e RMSE (p.p.) de cada modelo no teste."""
    linhas = []
    for k in MODELOS:
        e = prev[k] - prev["real"]
        linhas.append({"modelo": k, "mae": float(e.abs().mean()), "rmse": float(np.sqrt((e ** 2).mean()))})
    return pd.DataFrame(linhas).set_index("modelo")


def bootstrap_uf(prev: pd.DataFrame, reps: int, seed: int = SEED, grupo: str = "uf") -> pd.DataFrame:
    """Diferença de erro entre modelos, com IC de 95% sorteando grupos (UFs, por padrão) com reposição.

    Por que por UF: os erros de um estado em anos seguidos andam juntos (um estado difícil de prever
    é difícil todo ano). Sortear estados inteiros respeita isso. Diferença < 0 = o primeiro modelo erra menos.
    Os modelos NÃO são reestimados: sorteiam-se os erros já calculados no teste. Por isso o intervalo mede a
    incerteza sobre quais estados entraram, e não sobre o ajuste do modelo. Com `grupo="ano"`, sorteiam-se os
    anos do teste (choques comuns a todos os estados); com só 7 anos, é uma conferência grosseira (R-12).
    """
    ufs = prev[grupo].unique()
    pares = [("c", "b"), ("d", "b"), ("d", "c"), ("b", "a")]
    # soma do erro absoluto e do quadrado por UF, para recombinar rápido
    ae = {k: (prev[k] - prev["real"]).abs().groupby(prev[grupo]).sum().reindex(ufs).to_numpy() for k in MODELOS}
    se = {k: ((prev[k] - prev["real"]) ** 2).groupby(prev[grupo]).sum().reindex(ufs).to_numpy() for k in MODELOS}
    n = prev.groupby(grupo).size().reindex(ufs).to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ufs), size=(reps, len(ufs)))
    N = n[idx].sum(1)
    linhas = []
    for m1, m2 in pares:
        mae = (ae[m1][idx].sum(1) - ae[m2][idx].sum(1)) / N
        rmse = np.sqrt(se[m1][idx].sum(1) / N) - np.sqrt(se[m2][idx].sum(1) / N)
        e = erros(prev)
        for met, dist, pt in [("mae", mae, e.loc[m1, "mae"] - e.loc[m2, "mae"]), ("rmse", rmse, e.loc[m1, "rmse"] - e.loc[m2, "rmse"])]:
            linhas.append({"comparacao": f"{m1} − {m2}", "metrica": met, "dif": pt,
                           "ic_baixo": float(np.quantile(dist, 0.025)), "ic_alto": float(np.quantile(dist, 0.975)),
                           "prob_menor": float((dist < 0).mean())})
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------- SHAP
def shap_medio(m: lgb.LGBMRegressor, X: pd.DataFrame) -> tuple[pd.Series, dict]:
    """Média do valor absoluto do SHAP por variável, nas linhas do teste, em p.p. de crescimento anual. DESCRITIVO.

    Agregado (R-11): para cada linha do teste, o SHAP de uma variável é quanto ela desloca a previsão em relação
    ao valor-base (a previsão média do modelo no treino), em p.p.; a tabela é a média do valor absoluto desses
    deslocamentos. Conferência: valor-base + soma dos SHAP de cada linha = previsão do modelo.
    """
    import shap
    ex = shap.TreeExplainer(m)
    v = ex.shap_values(X)
    base = float(np.ravel(ex.expected_value)[0])
    dif = float(np.abs(base + v.sum(1) - m.predict(X)).max())
    info = {"base": base, "dif_max": dif, "n": len(X), "assinado": pd.Series(v.mean(0), index=X.columns)}
    return pd.Series(np.abs(v).mean(0), index=X.columns).sort_values(ascending=False), info


NOME_VAR = {"emp_l1": "Crescimento do emprego no ano anterior", "pib_l1": "Crescimento do PIB no ano anterior",
            "media_uf_treino": "Média do estado no treino", **{f"desemb_pib_l{k}": f"BNDES, % do PIB (t−{k})" for k in range(5)}}


# ----------------------------------------------------------------------------- execução
def roda(p: pd.DataFrame, reps: int) -> tuple[pd.DataFrame, pd.DataFrame, dict, dict, dict]:
    """Todas as combinações: alvo × versão (principal, só defasagens 1–4, teste até 2021)."""
    res, boots, shaps, prevs, shap_info = [], [], {}, {}, {}
    versoes = [("principal", BNDES_0A4, TESTE[1]), ("so_defasadas", BNDES_1A4, TESTE[1]), ("ate_2021", BNDES_0A4, 2021)]
    for y in ALVOS:
        for ver, bndes, fim in versoes:
            tr, te = divide(p, fim)
            prev, m = previsoes(tr, te, y, bndes)
            e = erros(prev).reset_index().assign(alvo=y, versao=ver, n_teste=len(prev), n_treino=int(tr.dropna(subset=[y] + DEFASADAS + bndes).shape[0]))
            res.append(e)
            boots.append(bootstrap_uf(prev, reps).assign(alvo=y, versao=ver))
            if ver == "principal":
                boots.append(bootstrap_uf(prev, reps, grupo="ano").assign(alvo=y, versao="principal_sorteio_anos"))
                prevs[y] = prev
                trd = tr.dropna(subset=[y] + DEFASADAS + bndes)
                ted = te.dropna(subset=[y] + DEFASADAS + bndes)
                shaps[y], shap_info[y] = shap_medio(m, feats_lgb(trd, ted, y, DEFASADAS + bndes))
    return pd.concat(res, ignore_index=True), pd.concat(boots, ignore_index=True), shaps, prevs, shap_info


def erro_por_ano(prevs: dict) -> pd.DataFrame:
    """MAE de cada modelo em cada ano do teste (R-12: mostra se um ano só, como 2020, decide a comparação)."""
    linhas = []
    for y, prev in prevs.items():
        for ano, g in prev.groupby("ano"):
            linhas.append({"alvo": y, "ano": int(ano), **{f"mae_{k}": float((g[k] - g["real"]).abs().mean()) for k in MODELOS}})
    return pd.DataFrame(linhas)


def erro_por_uf(prevs: dict) -> pd.DataFrame:
    """MAE de cada modelo em cada UF no teste (R-12). Grava no CSV; o relatório resume quantas UFs ganham com o BNDES."""
    linhas = []
    for y, prev in prevs.items():
        for uf, g in prev.groupby("uf"):
            linhas.append({"alvo": y, "uf": uf, **{f"mae_{k}": float((g[k] - g["real"]).abs().mean()) for k in MODELOS}})
    return pd.DataFrame(linhas)


def _pp(x: float, casas: int = 2) -> str:
    return ("+" if x > 0 else "−" if x < 0 else "") + _br(abs(x), casas)


def _clausula_rmse(b_rmse: pd.DataFrame, cb_mae: pd.Series) -> str:
    """Leitura pelo RMSE (pesa mais os erros grandes), separada da do MAE (revisão T-13, R-09)."""
    r = b_rmse.set_index("comparacao").loc["c − b"]
    exclui = r["ic_alto"] < 0 or r["ic_baixo"] > 0
    mae_exclui = cb_mae["ic_alto"] < 0 or cb_mae["ic_baixo"] > 0
    t = (f" Pelo RMSE (que pesa mais os erros grandes), a diferença com e sem o BNDES é {_pp(r['dif'])} p.p. "
         f"(IC 95% [{_pp(r['ic_baixo'])}; {_pp(r['ic_alto'])}]), " + ("distinguível de zero" if exclui else "não distinguível de zero"))
    if exclui != mae_exclui:
        t += ": **a conclusão depende da métrica**" + (" (o BNDES ajuda a evitar alguns erros grandes, mas não o erro típico)" if exclui and r["dif"] < 0 else "")
    return t + "."


def leitura(b: pd.DataFrame, e: pd.DataFrame, b_rmse: pd.DataFrame | None = None) -> str:
    """Resposta em uma frase, a partir dos intervalos e do erro de cada modelo (sem afirmar causalidade)."""
    r = b.set_index("comparacao")
    cb, db = r.loc["c − b"], r.loc["d − b"]
    if cb["ic_alto"] < 0:
        t = (f"pelo MAE (o erro típico), o BNDES no modelo linear **reduz um pouco** o erro ({_pp(cb['dif'])} p.p., IC 95% [{_pp(cb['ic_baixo'])}; {_pp(cb['ic_alto'])}], "
             f"ou {_br(100 * -cb['dif'] / e.loc['b', 'mae'], 0)}% do erro sem ele)")
    elif cb["ic_baixo"] > 0:
        t = f"pelo MAE (o erro típico), o BNDES no modelo linear **aumenta** o erro ({_pp(cb['dif'])} p.p., IC 95% [{_pp(cb['ic_baixo'])}; {_pp(cb['ic_alto'])}])"
    else:
        t = f"pelo MAE (o erro típico), o BNDES no modelo linear **não muda** o erro de forma distinguível de zero ({_pp(cb['dif'])} p.p., IC 95% [{_pp(cb['ic_baixo'])}; {_pp(cb['ic_alto'])}])"
    t += "; o LightGBM com o BNDES " + ("erra **mais** que o linear sem ele" if db["ic_baixo"] > 0 else
                                         "erra menos que o linear sem ele" if db["ic_alto"] < 0 else "não se distingue do linear sem ele")
    melhor = e["mae"].idxmin()
    if melhor == "a":
        t += f". **Nenhum modelo bate o ingênuo** (a média do estado: {_br(e.loc['a', 'mae'], 2)} p.p.)"
    t += "."
    if b_rmse is not None:
        t += _clausula_rmse(b_rmse, cb)
    return t


def relatorio(res: pd.DataFrame, boot: pd.DataFrame, shaps: dict, reps: int, shap_info: dict | None = None,
              por_ano: pd.DataFrame | None = None, por_uf: pd.DataFrame | None = None) -> str:
    hoje = dt.date.today().isoformat()
    L = ["# T-32: o crédito do BNDES melhora a previsão do crescimento por UF?", "",
         f"> Gerado por `src/t32_predicao.py` em {hoje}. **PREDITIVO, não causal.** Pergunta de previsão, exigida pelo edital: "
         "sabendo quanto o BNDES emprestou a um estado, prevemos melhor quanto o emprego e o PIB dele vão crescer? "
         "Um modelo pode prever bem com uma variável que não causa nada; por isso nada aqui é efeito do crédito.", "",
         "## Resumo em uma tela", "",
         f"**Como.** Treinamos cada modelo com {TREINO[0]}–{TREINO[1]} e medimos o erro em {TESTE[0]}–{TESTE[1]}, anos que o modelo nunca viu "
         "(validação **fora do tempo**, como numa previsão de verdade). Quatro modelos, do mais simples ao mais flexível:", ""]
    L += [f"- **{v}**" + {"a": ": repete a média de crescimento do estado no treino. É a régua mínima.",
                          "b": ": efeito fixo de UF + crescimento do emprego e do PIB no ano anterior.",
                          "c": ": o mesmo de (b) + o desembolso do BNDES em % do PIB do estado, do ano e dos 4 anteriores (as variáveis da D-005).",
                          "d": ": árvores de decisão em conjunto (aprende combinações e efeitos não lineares) com as mesmas variáveis de (c). "
                               "Configuração fixa e conservadora, escolhida antes de olhar o teste."}[k] for k, v in MODELOS.items()]
    L += ["", "**Como ler o erro.** MAE = quanto o modelo erra, em média, o crescimento de um estado num ano, em pontos percentuais (p.p.). "
          "Ex.: MAE de 2,0 quer dizer que, se o emprego cresceu 3%, o modelo costuma dizer algo entre 1% e 5%. "
          "RMSE é parecido, mas pesa mais os erros grandes (como 2020).", ""]
    L += ["**Dois exercícios (revisão T-13, R-10).** A versão principal usa o desembolso do BNDES **do próprio ano** que se quer prever. "
          "Esse número só se conhece no fim do ano, então ela mede quanto o crédito ajuda a estimar o ano corrente (*nowcast*), não a prever "
          "com antecedência. A **previsão antecipada** (*ex ante*) é a versão que usa só os desembolsos dos 4 anos anteriores (seção 3). "
          "Nela, a diferença de erro com e sem o BNDES (MAE, c − b) é: "
          + "; ".join(f"{nome}: {_pp(r['dif'])} p.p. [{_pp(r['ic_baixo'])}; {_pp(r['ic_alto'])}]"
                      for y, nome in ALVOS.items()
                      for _, r in boot[(boot["alvo"] == y) & (boot["versao"] == "so_defasadas") & (boot["metrica"] == "mae")
                                       & (boot["comparacao"] == "c − b")].iterrows())
          + ".", ""]
    for y, nome in ALVOS.items():
        e = res[(res["alvo"] == y) & (res["versao"] == "principal")].set_index("modelo")
        b = boot[(boot["alvo"] == y) & (boot["versao"] == "principal") & (boot["metrica"] == "mae")]
        br = boot[(boot["alvo"] == y) & (boot["versao"] == "principal") & (boot["metrica"] == "rmse")]
        L.append(f"- **{nome}:** " + leitura(b, e, br) + f" MAE: (a) {_br(e.loc['a', 'mae'], 2)} p.p.; (b) {_br(e.loc['b', 'mae'], 2)}; (c) {_br(e.loc['c', 'mae'], 2)}; (d) {_br(e.loc['d', 'mae'], 2)}.")
    L += ["", f"**Em uma frase:** no teste de {TESTE[0]}–{TESTE[1]}, saber quanto o BNDES emprestou quase não melhora a previsão do crescimento dos estados. "
          "O ganho, quando existe, é de décimos de ponto percentual, e no PIB a simples média histórica do estado prevê melhor que qualquer modelo com mais variáveis. "
          "O modelo mais flexível (LightGBM) não acha nada que o linear não ache, o que é compatível com sobreajuste num treino tão pequeno. "
          f"A conclusão vale para essa janela; não testamos outras origens de previsão (seção 5).", "",
          "## 1. Erro no teste (2017–2023) por modelo", "",
          "| Resultado | Modelo | MAE (p.p.) | RMSE (p.p.) | N treino | N teste |", "|---|---|---|---|---|---|"]
    for y, nome in ALVOS.items():
        e = res[(res["alvo"] == y) & (res["versao"] == "principal")].set_index("modelo")
        for k, v in MODELOS.items():
            L.append(f"| {nome} | {v} | {_br(e.loc[k, 'mae'], 2)} | {_br(e.loc[k, 'rmse'], 2)} | {e.loc[k, 'n_treino']} | {e.loc[k, 'n_teste']} |")
    L += ["", "## 2. O BNDES melhora a previsão? Diferença de erro com intervalo de 95%", "",
          f"Diferença = erro do primeiro modelo − erro do segundo. **Negativa = o primeiro erra menos.** Intervalo por bootstrap por UF "
          f"({_br(reps)} sorteios de 27 estados com reposição). \"P(menor)\" = em quantos sorteios o primeiro errou menos. "
          "As linhas que respondem à pergunta são **c − b** (o BNDES no modelo linear) e **d − b** (o BNDES num modelo flexível).", "",
          "**O que o intervalo mede (R-12).** Sorteamos os 27 estados com reposição e recalculamos a diferença de erro com as previsões já feitas; "
          "os modelos não são reestimados a cada sorteio. O intervalo capta a incerteza sobre quais estados entraram no teste, mas não os choques comuns "
          "a todos os estados num mesmo ano. Por isso a seção 2b repete a conta sorteando anos.", "",
          "**Principal e exploratório.** A comparação fixada antes de rodar é **c − b pelo MAE**, uma por resultado. As demais (d − b, d − c, b − a, o RMSE e as robustezes) "
          "são exploratórias: os intervalos não são corrigidos para múltiplas comparações e servem para ver se a resposta principal é frágil.", "",
          "| Resultado | Comparação | Métrica | Diferença (p.p.) | IC 95% | P(menor) |", "|---|---|---|---|---|---|"]
    rot = {"c − b": "c − b: linear com BNDES vs sem", "d − b": "d − b: LightGBM com BNDES vs linear sem",
           "d − c": "d − c: LightGBM vs linear, ambos com BNDES", "b − a": "b − a: linear sem BNDES vs ingênuo"}
    for y, nome in ALVOS.items():
        bb = boot[(boot["alvo"] == y) & (boot["versao"] == "principal")]
        for _, r in bb.iterrows():
            L.append(f"| {nome} | {rot[r['comparacao']]} | {r['metrica'].upper()} | {_pp(r['dif'])} | [{_pp(r['ic_baixo'])}; {_pp(r['ic_alto'])}] | {_br(100 * r['prob_menor'], 0)}% |")
    if por_ano is not None:
        L += ["", "## 2b. Choques comuns: erro por ano e intervalo sorteando anos (R-12)", "",
              "MAE de cada modelo em cada ano do teste (p.p.). Mostra se um ano só, como a pandemia, decide a comparação.", "",
              "| Resultado | Ano | (a) | (b) | (c) | (d) | c − b |", "|---|---|---|---|---|---|---|"]
        for y, nome in ALVOS.items():
            for _, r in por_ano[por_ano["alvo"] == y].iterrows():
                L.append(f"| {nome} | {r['ano']} | {_br(r['mae_a'], 2)} | {_br(r['mae_b'], 2)} | {_br(r['mae_c'], 2)} | {_br(r['mae_d'], 2)} | {_pp(r['mae_c'] - r['mae_b'])} |")
        L += ["", "Diferença c − b (MAE) com o intervalo sorteando estados e sorteando os 7 anos do teste:", "",
              "| Resultado | Diferença (p.p.) | IC 95% sorteando estados | IC 95% sorteando anos | Anos em que c erra menos que b | Estados em que c erra menos que b |",
              "|---|---|---|---|---|---|"]
        for y, nome in ALVOS.items():
            pu = boot[(boot["alvo"] == y) & (boot["versao"] == "principal") & (boot["metrica"] == "mae") & (boot["comparacao"] == "c − b")].iloc[0]
            pa = boot[(boot["alvo"] == y) & (boot["versao"] == "principal_sorteio_anos") & (boot["metrica"] == "mae") & (boot["comparacao"] == "c − b")].iloc[0]
            a = por_ano[por_ano["alvo"] == y]
            u = por_uf[por_uf["alvo"] == y] if por_uf is not None else None
            n_u = "—" if u is None else f"{int((u['mae_c'] < u['mae_b']).sum())} de {len(u)}"
            L.append(f"| {nome} | {_pp(pu['dif'])} | [{_pp(pu['ic_baixo'])}; {_pp(pu['ic_alto'])}] | [{_pp(pa['ic_baixo'])}; {_pp(pa['ic_alto'])}] | "
                     f"{int((a['mae_c'] < a['mae_b']).sum())} de {len(a)} | {n_u} |")
        L += ["", "Com só 7 anos, o intervalo sorteando anos é grosseiro; ele serve para mostrar se a incerteza cresce quando os choques comuns entram na conta. "
              "O erro de cada estado está no CSV (`tabela = erro_uf`)."]
    L += ["", "## 3. Robustez (MAE, diferença c − b e d − b)", "",
          "- **Só defasagens 1 a 4 (previsão antecipada):** tira o desembolso do próprio ano e usa só o que se sabe antes de o ano começar.",
          "- **Teste até 2021:** tira 2022–2023, anos de quebra da RAIS (D-013).", "",
          "| Resultado | Versão | MAE (b) | MAE (c) | MAE (d) | c − b [IC 95%] | d − b [IC 95%] |", "|---|---|---|---|---|---|---|"]
    for y, nome in ALVOS.items():
        for ver, vn in [("principal", "Principal"), ("so_defasadas", "Só defasagens 1–4"), ("ate_2021", "Teste até 2021")]:
            e = res[(res["alvo"] == y) & (res["versao"] == ver)].set_index("modelo")
            bb = boot[(boot["alvo"] == y) & (boot["versao"] == ver) & (boot["metrica"] == "mae")].set_index("comparacao")
            f = lambda c: f"{_pp(bb.loc[c, 'dif'])} [{_pp(bb.loc[c, 'ic_baixo'])}; {_pp(bb.loc[c, 'ic_alto'])}]"  # noqa: E731
            L.append(f"| {nome} | {vn} | {_br(e.loc['b', 'mae'], 2)} | {_br(e.loc['c', 'mae'], 2)} | {_br(e.loc['d', 'mae'], 2)} | {f('c − b')} | {f('d − b')} |")
    L += ["", "## 4. SHAP: o que o LightGBM usa para prever (DESCRITIVO)", "",
          "SHAP reparte cada previsão entre as variáveis, como dividir a conta de um jantar pelo que cada um pediu. "
          "**O número da tabela:** para cada linha do teste (estado e ano), o SHAP de uma variável é quanto ela desloca a previsão em relação ao valor-base "
          "(a previsão média do modelo no treino), em p.p. de crescimento anual. A tabela traz a **média do valor absoluto** desses deslocamentos. "
          "**Não é efeito causal**: mostra só em que o modelo se apoia. O LightGBM se apoia bastante nas variáveis do BNDES e, ainda assim, erra mais que o linear sem elas. "
          "Isso é compatível com sobreajuste (o modelo achar no treino padrões que não se repetem no teste), mas não o demonstra.", ""]
    if shap_info:
        L += ["Conferência: " + "; ".join(f"{ALVOS[y]}: valor-base {_br(i['base'], 2)} p.p., {i['n']} linhas, valor-base + soma dos SHAP = previsão "
                                          + ("(diferença de menos de 0,001 p.p.)" if i['dif_max'] < 1e-3 else f"(ATENÇÃO: diferença de {_br(i['dif_max'], 3)} p.p.)") for y, i in shap_info.items()) + ".", ""]
    L += [
          "| Variável | " + " | ".join(ALVOS.values()) + " |", "|---|" + "---|" * len(ALVOS)]
    todas = list(dict.fromkeys(v for s in shaps.values() for v in s.index))
    for v in todas:
        L.append(f"| {NOME_VAR.get(v, v)} | " + " | ".join(_br(shaps[y].get(v, np.nan), 2) for y in ALVOS) + " |")
    L += ["", "## 5. Premissas, falhas e limites", "",
          "1. **PREDITIVO, não causal.** Se o BNDES ajudasse a prever, isso não provaria efeito (o BNDES pode ir para onde já se espera crescimento, H6). "
          "Se não ajuda, isso é coerente com o nulo da H1/H2, mas também não prova ausência de efeito.",
          f"2. **Poucos dados.** Cerca de {res['n_treino'].max()} linhas de treino e 189 de teste (27 UFs × 7 anos). Por isso o LightGBM tem configuração "
          "fixa e rasa (árvores de até 3 níveis), e é exploratório (D-026).",
          "3. **2020.** A pandemia é um choque que nenhum modelo com estas variáveis prevê; ela domina o RMSE. Isso vale para os quatro modelos igualmente.",
          "4. **Sem efeito de ano.** Numa previsão real não se sabe o choque nacional do ano seguinte; por isso os modelos não têm efeito fixo de ano, "
          "ao contrário do modelo da D-005. O erro inclui o ciclo nacional.",
          "5. **Defasagem 0.** O desembolso do próprio ano entra no principal porque é a variável da D-005. Atenção: ele é dividido pelo PIB **do mesmo ano**, "
          "então, nos alvos de PIB, carrega um pedaço do que se quer prever (vazamento mecânico, achado depois de rodar). A versão \"só defasagens 1–4\" não tem esse problema "
          "e dá a mesma conclusão (seção 3).",
          "6. **2022–2023** são quebra da RAIS (D-013); o teste até 2021 mostra se isso pesa.",
          f"7. **Hiperparâmetros do LightGBM** (fixos): {', '.join(f'{k}={v}' for k, v in LGB_PARAMS.items() if k not in ('verbose',))}.",
          f"8. **Uma janela só (R-12).** Treino {TREINO[0]}–{TREINO[1]} e teste {TESTE[0]}–{TESTE[1]}. Não fizemos origem móvel (treinar até 2012 e testar 2013, até 2013 e testar 2014, e assim por diante); "
          "a conclusão vale para essa janela e não garante desempenho em outros períodos. O intervalo por estado não capta choques comuns de ano (seção 2b).", ""]
    return "\n".join(L)


def figura(res: pd.DataFrame, boot: pd.DataFrame) -> None:
    """Uma mensagem: barras do MAE no teste por modelo, um painel por resultado."""
    estilo()
    d = res[res["versao"] == "principal"].copy()
    d["Modelo"] = d["modelo"].map(MODELOS)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=False)
    for ax, (y, nome) in zip(axes, ALVOS.items()):
        x = d[d["alvo"] == y].set_index("modelo").loc[list(MODELOS)]
        ax.bar(range(4), x["mae"], color=[COR[k] for k in MODELOS], width=0.7)
        for i, v in enumerate(x["mae"]):
            ax.text(i, v, _br(v, 2), ha="center", va="bottom", fontsize=9, color=TINTA)
        ax.set_xticks(range(4), ["(a)\ningênuo", "(b) linear\nsem BNDES", "(c) linear\ncom BNDES", "(d) LightGBM\ncom BNDES"], fontsize=8)
        b = boot[(boot["alvo"] == y) & (boot["versao"] == "principal") & (boot["metrica"] == "mae")].set_index("comparacao")
        ax.set_title(f"{nome}\nc − b: {_pp(b.loc['c − b', 'dif'])} p.p. [{_pp(b.loc['c − b', 'ic_baixo'])}; {_pp(b.loc['c − b', 'ic_alto'])}]",
                     loc="left", fontsize=9.5, fontweight="bold")
        ax.set_ylim(0, x["mae"].max() * 1.18)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Erro absoluto médio no teste (p.p. de crescimento)", fontsize=8.5)
    bb = boot[(boot["versao"] == "principal") & (boot["metrica"] == "mae") & (boot["comparacao"] == "c − b")].set_index("alvo")
    eb = d[d["modelo"] == "b"].set_index("alvo")["mae"]
    ganho = float((100 * -bb["dif"] / eb.reindex(bb.index)).max())
    fig.suptitle(f"Com ou sem o crédito do BNDES, o erro de previsão quase não muda (no máximo {_br(max(ganho, 0), 0)}% menor)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.885, f"PREDITIVO, não causal. Treino {TREINO[0]}–{TREINO[1]}, teste {TESTE[0]}–{TESTE[1]} (fora do tempo), 27 UFs. "
             "Barra menor = erra menos. No título de cada painel: diferença de erro (c) − (b) e IC 95% por bootstrap por UF.",
             fontsize=8.2, color=TINTA2)
    fig.subplots_adjust(top=0.74, bottom=0.17, left=0.06, right=0.99, wspace=0.22)
    fig.savefig(FIG / "t32_erro_modelos.png", dpi=200, facecolor=FUNDO)
    plt.close(fig)


def figura_shap(shaps: dict) -> None:
    estilo()
    fig, axes = plt.subplots(3, 1, figsize=(9, 10.5), sharex=True)
    for ax, (y, nome) in zip(axes, ALVOS.items()):
        s = shaps[y].sort_values()
        ax.barh([NOME_VAR.get(v, v) for v in s.index], s.to_numpy(),
                color=["#2a78d6" if v.startswith("desemb") else "#9a9893" for v in s.index])
        ax.set_title(nome, loc="left", fontsize=10, fontweight="bold")
        ax.tick_params(axis="y", labelsize=8)
        ax.set_xlabel("|SHAP| médio no teste (p.p.)" if ax is axes[-1] else "", fontsize=8)
    fig.suptitle("Em que o LightGBM se apoia para prever (SHAP; azul = variáveis do BNDES)", x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.945, "DESCRITIVO do modelo (d): mostra o que move a previsão, não o efeito do crédito.", fontsize=8.2, color=TINTA2)
    fig.subplots_adjust(top=0.9, bottom=0.06, left=0.33, right=0.98, hspace=0.35)
    fig.savefig(FIG / "t32_shap.png", dpi=200, facecolor=FUNDO)
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reps", type=int, default=4999)
    a = ap.parse_args(argv)
    p = carrega()
    res, boot, shaps, prevs, shap_info = roda(p, a.reps)
    por_ano, por_uf = erro_por_ano(prevs), erro_por_uf(prevs)
    out = pd.concat([res.assign(tabela="erro"), boot.assign(tabela="bootstrap"),
                     por_ano.assign(tabela="erro_ano"), por_uf.assign(tabela="erro_uf"),
                     pd.concat([s.rename("shap_medio").rename_axis("variavel").reset_index().assign(alvo=y) for y, s in shaps.items()]).assign(tabela="shap")],
                    ignore_index=True)
    out.to_csv(OUT_CSV, index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(res, boot, shaps, a.reps, shap_info, por_ano, por_uf), encoding="utf-8")
    figura(res, boot)
    figura_shap(shaps)
    print(res[res["versao"] == "principal"].to_string())
    print(boot[(boot["versao"] == "principal") & (boot["metrica"] == "mae")].round(3).to_string().encode("ascii", "replace").decode())
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}, outputs/figures/t32_*.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
