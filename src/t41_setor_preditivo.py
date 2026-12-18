"""T-41: saber o crédito do BNDES ao setor ajuda a prever o crescimento do emprego desse setor? PREDITIVO, exploratório.

Por que existe: a T-32 testou a previsão por estado e o crédito não ajudou no emprego. Talvez a informação esteja
no setor: o crédito à indústria de um estado poderia antecipar o emprego da indústria desse estado. Aqui a mesma
lógica da T-32 roda no painel UF × setor × ano da hipótese de setor (~8.600 linhas).
Analogia: em vez de testar se um sensor de chuva melhora a previsão do tempo do país, testa-se se ele melhora a
previsão de cada bairro.

Rótulo: PREDITIVO, exploratório. Prever bem não é causar.

Desenho e regra de leitura registrados **antes** de rodar no topo de `outputs/tables/t41_setor_preditivo.md`
(commit 2d2762e). Este script mantém aquele bloco sem mudar nada e acrescenta os resultados embaixo.

Uso: python -m src.t41_setor_preditivo [--reps 4999]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json

import lightgbm as lgb
import numpy as np
import pandas as pd

from src.build_panel import OUT_PANEL
from src.hypotheses import NOME_SECAO, painel_setor
from src.profile_data import ROOT, _br
from src.t32_predicao import LGB_PARAMS as LGB_T32, SEED, TESTE, TREINO

TAB = ROOT / "outputs" / "tables"
OUT_MD = TAB / "t41_setor_preditivo.md"
OUT_CSV = TAB / "t41_setor_preditivo.csv"
OUT_SETOR = TAB / "t41_erro_por_setor.csv"
F_RESUMO = ROOT / "outputs" / "apresentacao" / "t41_resumo.json"
MARCA = "## Resultados (gerado depois de rodar)"

Y = "y"
DEFASADAS = ["emp_setor_l1", "emp_uf_l1", "pib_uf_l1"]
BNDES = [f"ds_l{k}" for k in range(5)]
MODELOS = {"a": "(a) Média do setor no estado", "b": "(b) Linear SEM BNDES", "c": "(c) Linear COM BNDES",
           "d": "(d) LightGBM COM BNDES", "d0": "(d₀) LightGBM SEM BNDES (descritivo)"}
PARES = [("c", "b"), ("d", "b"), ("d", "d0")]
LGB_PARAMS = {**LGB_T32, "min_child_samples": 50}   # registrado antes: 50 linhas por folha (a T-32 usava 15 com ~300 linhas)
MINIMO_2005 = 1000


def nome_setor(s: str) -> str:
    return " / ".join(NOME_SECAO[c] for c in s.split("+"))


# ----------------------------------------------------------------------------- dados
def carrega() -> tuple[pd.DataFrame, dict]:
    """Painel UF × setor × ano com o alvo em p.p., as defasagens conhecidas em t−1 e a região."""
    p = pd.read_csv(OUT_PANEL)
    d, info = painel_setor(p)
    d = d.sort_values(["uf", "setor", "ano"]).reset_index(drop=True)
    d[Y] = 100 * d["dlog_emprego_setor"]
    consec = d.groupby(["uf", "setor"])["ano"].diff().eq(1)
    d["emp_setor_l1"] = d.groupby(["uf", "setor"])[Y].shift(1).where(consec)
    u = p[["uf", "ano", "regiao", "dlog_emprego", "dlog_pib_real"]].sort_values(["uf", "ano"]).copy()
    u["emp_uf_l1"] = 100 * u.groupby("uf")["dlog_emprego"].shift(1)
    u["pib_uf_l1"] = 100 * u.groupby("uf")["dlog_pib_real"].shift(1)
    antes = len(d)
    d = d.merge(u[["uf", "ano", "regiao", "emp_uf_l1", "pib_uf_l1"]], on=["uf", "ano"], how="left", validate="many_to_one")
    assert len(d) == antes and d["regiao"].notna().all()
    d = d[d["ano"].between(TREINO[0], TESTE[1])].reset_index(drop=True)
    info["linhas_painel"] = len(d)
    info["linhas_com_alvo"] = int(d[Y].notna().sum())
    return d, info


def divide(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Treino 2006–2016 e teste 2017–2023, nas mesmas linhas para todos os modelos."""
    xs = DEFASADAS + BNDES
    z = d.dropna(subset=[Y] + xs)
    tr = z[z["ano"].between(*TREINO)].copy()
    te = z[z["ano"].between(*TESTE)].copy()
    assert tr["ano"].max() < te["ano"].min()
    nova = ~te["uf_setor"].isin(tr["uf_setor"].unique())
    info = {"treino": len(tr), "teste": int((~nova).sum()), "teste_celula_nova": int(nova.sum()),
            "sem_variavel": int(len(d[d[Y].notna()]) - len(z))}
    return tr, te[~nova].copy(), info


# ----------------------------------------------------------------------------- modelos
def prev_media(tr: pd.DataFrame, te: pd.DataFrame) -> np.ndarray:
    return te["uf_setor"].map(tr.groupby("uf_setor")[Y].mean()).to_numpy()


def prev_linear(tr: pd.DataFrame, te: pd.DataFrame, xs: list[str]) -> np.ndarray:
    """MQO com efeito fixo de UF × setor (tirando a média de cada célula do treino) e as variáveis `xs`."""
    g = tr.groupby("uf_setor")
    my, mx = g[Y].transform("mean"), g[xs].transform("mean")
    b = np.linalg.lstsq((tr[xs] - mx).to_numpy(float), (tr[Y] - my).to_numpy(float), rcond=None)[0]
    alfa = tr.groupby("uf_setor")[Y].mean() - tr.groupby("uf_setor")[xs].mean().to_numpy() @ b
    return te["uf_setor"].map(alfa).to_numpy() + te[xs].to_numpy(float) @ b


def feats_lgb(tr: pd.DataFrame, d: pd.DataFrame, xs: list[str]) -> pd.DataFrame:
    f = d[xs].copy()
    f["media_celula_treino"] = d["uf_setor"].map(tr.groupby("uf_setor")[Y].mean())
    f["setor"] = pd.Categorical(d["setor"], categories=sorted(tr["setor"].unique()))
    f["regiao"] = pd.Categorical(d["regiao"], categories=sorted(tr["regiao"].unique()))
    return f


def ajusta_lgb(tr: pd.DataFrame, xs: list[str]) -> lgb.LGBMRegressor:
    m = lgb.LGBMRegressor(**LGB_PARAMS)
    m.fit(feats_lgb(tr, tr, xs), tr[Y])
    return m


def previsoes(tr: pd.DataFrame, te: pd.DataFrame) -> tuple[pd.DataFrame, lgb.LGBMRegressor]:
    m = ajusta_lgb(tr, DEFASADAS + BNDES)
    m0 = ajusta_lgb(tr, DEFASADAS)
    out = te[["uf", "setor", "regiao", "ano", "emprego_2005", Y]].rename(columns={Y: "real"}).copy()
    out["a"] = prev_media(tr, te)
    out["b"] = prev_linear(tr, te, DEFASADAS)
    out["c"] = prev_linear(tr, te, DEFASADAS + BNDES)
    out["d"] = m.predict(feats_lgb(tr, te, DEFASADAS + BNDES))
    out["d0"] = m0.predict(feats_lgb(tr, te, DEFASADAS))
    return out.reset_index(drop=True), m


# ----------------------------------------------------------------------------- erro e bootstrap por UF
def erros(prev: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([{"modelo": k, "mae": float((prev[k] - prev["real"]).abs().mean()),
                          "rmse": float(np.sqrt(((prev[k] - prev["real"]) ** 2).mean()))} for k in MODELOS]).set_index("modelo")


def bootstrap_uf(prev: pd.DataFrame, reps: int, seed: int = SEED) -> pd.DataFrame:
    """Diferença de erro entre modelos com IC de 95%, sorteando estados inteiros (todas as células e anos) com reposição."""
    ufs = prev["uf"].unique()
    ae = {k: (prev[k] - prev["real"]).abs().groupby(prev["uf"]).sum().reindex(ufs).to_numpy() for k in MODELOS}
    se = {k: ((prev[k] - prev["real"]) ** 2).groupby(prev["uf"]).sum().reindex(ufs).to_numpy() for k in MODELOS}
    n = prev.groupby("uf").size().reindex(ufs).to_numpy()
    idx = np.random.default_rng(seed).integers(0, len(ufs), size=(reps, len(ufs)))
    N = n[idx].sum(1)
    e = erros(prev)
    linhas = []
    for m1, m2 in PARES:
        dists = {"mae": (ae[m1][idx].sum(1) - ae[m2][idx].sum(1)) / N,
                 "rmse": np.sqrt(se[m1][idx].sum(1) / N) - np.sqrt(se[m2][idx].sum(1) / N)}
        for met, dist in dists.items():
            linhas.append({"comparacao": f"{m1} − {m2}", "metrica": met, "dif": float(e.loc[m1, met] - e.loc[m2, met]),
                           "ic_baixo": float(np.quantile(dist, 0.025)), "ic_alto": float(np.quantile(dist, 0.975)),
                           "prob_menor": float((dist < 0).mean())})
    return pd.DataFrame(linhas)


def passa(boot: pd.DataFrame, comp: str, metrica: str = "mae") -> bool:
    """Regra: o modelo com BNDES erra menos que (b), com o intervalo inteiro abaixo de zero."""
    r = boot[(boot["comparacao"] == comp) & (boot["metrica"] == metrica)].iloc[0]
    return bool(r["dif"] < 0 and r["ic_alto"] < 0)


def ajuda(boot: pd.DataFrame, metrica: str = "mae") -> bool:
    return passa(boot, "c − b", metrica) or passa(boot, "d − b", metrica)


def credito_no_lgb(boot: pd.DataFrame, metrica: str = "mae") -> bool:
    """Descritivo (registrado): o crédito reduz o erro dentro do próprio LightGBM? (d) − (d₀) com intervalo abaixo de zero."""
    return passa(boot, "d − d0", metrica)


def por_setor(prev: pd.DataFrame, reps: int) -> pd.DataFrame:
    """MAE de (b), (c) e (d) em cada setor, com a diferença e o IC do bootstrap por UF. Exploratório, sem Holm."""
    linhas = []
    for s, g in prev.groupby("setor"):
        e = erros(g)
        b = bootstrap_uf(g, reps).set_index(["comparacao", "metrica"])
        linhas.append({"setor": s, "nome": nome_setor(s), "n": len(g), "ufs": g["uf"].nunique(),
                       "emprego_2005_mil": float(g.drop_duplicates(["uf"])["emprego_2005"].sum() / 1e3),
                       **{f"mae_{k}": e.loc[k, "mae"] for k in ("b", "c", "d")},
                       "mae_d0": e.loc["d0", "mae"],
                       **{f"{m}_{q}": b.loc[(comp, "mae"), col] for m, comp in (("c_b", "c − b"), ("d_b", "d − b"), ("d_d0", "d − d0"))
                          for q, col in (("dif", "dif"), ("lo", "ic_baixo"), ("hi", "ic_alto"))}})
    return pd.DataFrame(linhas).sort_values("d_b_dif").reset_index(drop=True)


def shap_tabelas(m: lgb.LGBMRegressor, tr: pd.DataFrame, te: pd.DataFrame) -> tuple[pd.Series, pd.Series, dict]:
    """Média de |SHAP| por variável no teste e soma das variáveis do BNDES por setor. DESCRITIVO."""
    import shap
    X = feats_lgb(tr, te, DEFASADAS + BNDES)
    ex = shap.TreeExplainer(m)
    v = ex.shap_values(X)
    base = float(np.ravel(ex.expected_value)[0])
    info = {"dif_max": float(np.abs(base + v.sum(1) - m.predict(X)).max()), "base": base}
    media = pd.Series(np.abs(v).mean(0), index=X.columns).sort_values(ascending=False)
    jb = [X.columns.get_loc(c) for c in BNDES]
    bndes_setor = pd.Series(np.abs(v[:, jb]).sum(1), index=te.index).groupby(te["setor"].to_numpy()).mean().sort_values(ascending=False)
    info["bndes_total"] = float(media[BNDES].sum())
    info["bndes_pct"] = float(100 * media[BNDES].sum() / media.sum())
    return media, bndes_setor, info


NOME_VAR = {"emp_setor_l1": "Emprego do setor no ano anterior", "emp_uf_l1": "Emprego do estado no ano anterior",
            "pib_uf_l1": "PIB do estado no ano anterior", "media_celula_treino": "Média do setor no estado (treino)",
            "setor": "Setor", "regiao": "Região", **{f"ds_l{k}": f"BNDES ao setor, % do PIB (t−{k})" for k in range(5)}}


# ----------------------------------------------------------------------------- texto
def preregistro() -> str:
    return OUT_MD.read_text(encoding="utf-8").split(MARCA)[0].rstrip("\n")


def _n(x: float, casas: int = 2, sinal: bool = False) -> str:
    s = _br(abs(x), casas)
    if round(abs(x), casas) == 0:
        return s
    return ("−" if x < 0 else "+" if sinal else "") + s


def _pp(x: float, casas: int = 2) -> str:
    return _n(x, casas, sinal=True) + " p.p."


def _ic(r: pd.Series) -> str:
    return f"{_n(r['ic_baixo'], 2, True)} a {_n(r['ic_alto'], 2, True)}"


def titulo(boots: dict, errs: dict) -> str:
    b = boots["todas"]
    e = errs["todas"]
    cb = b[(b.comparacao == "c − b") & (b.metrica == "mae")].iloc[0]
    if passa(b, "c − b"):
        return f"Saber o crédito do BNDES ao setor ajuda a prever o emprego do setor: o linear com o crédito erra {_pp(cb['dif'])} a menos"
    if ajuda(b):
        db = b[(b.comparacao == "d − b") & (b.metrica == "mae")].iloc[0]
        if credito_no_lgb(b):
            return f"O LightGBM com o crédito ao setor erra menos que o linear sem ele ({_pp(db['dif'])}), e parte do ganho vem do crédito"
        return (f"Pela regra, o LightGBM com o crédito ao setor erra menos que o linear sem ele ({_pp(db['dif'])}), mas o ganho é do modelo: "
                "sem o crédito, ele erra o mesmo")
    return (f"Saber o crédito do BNDES ao setor não ajuda a prever o emprego do setor: com ou sem ele, o erro típico fica em "
            f"{_n(e.loc['b', 'mae'], 1)} p.p. (diferença de {_pp(cb['dif'])})")


def tabela_boot(b: pd.DataFrame) -> list[str]:
    L = ["| Comparação | MAE: diferença | IC 95% (UF) | RMSE: diferença | IC 95% (UF) |", "|---|---|---|---|---|"]
    nomes = {"c − b": "(c) − (b): o crédito no linear", "d − b": "(d) − (b): LightGBM com crédito × linear sem",
             "d − d0": "(d) − (d₀): o crédito dentro do LightGBM (descritivo)"}
    for comp, nome in nomes.items():
        m = b[(b.comparacao == comp) & (b.metrica == "mae")].iloc[0]
        r = b[(b.comparacao == comp) & (b.metrica == "rmse")].iloc[0]
        L.append(f"| {nome} | {_pp(m['dif'])} | {_ic(m)} | {_pp(r['dif'])} | {_ic(r)} |")
    return L


def relatorio(info, div, errs, boots, setor, shap_m, shap_s, shap_info, reps) -> str:
    hoje = dt.date.today().isoformat()
    L = [preregistro(), "", MARCA, "",
         f"> Gerado por `src/t41_setor_preditivo.py` em {hoje}. **PREDITIVO, exploratório.** Treino 2006–2016, teste 2017–2023; "
         f"bootstrap por UF com {_br(reps, 0)} sorteios.", ""]
    b = boots["todas"]
    L += ["### Em uma frase", "", f"**{titulo(boots, errs)}.**", ""]
    lido = {k: ajuda(boots[k], met) for k in boots for met in ("mae",)}
    L += [f"Pela regra registrada antes de rodar (MAE, todas as células): **{('passa, pelo LightGBM' if not passa(b, 'c − b') else 'passa') if lido['todas'] else 'não passa'}**{'; o linear com o crédito não passa' if lido['todas'] and not passa(b, 'c − b') else ''}. "
          f"Conferências: RMSE com todas as células, {'ajuda' if ajuda(b, 'rmse') else 'não ajuda'}; MAE nas células com pelo menos "
          f"{_br(MINIMO_2005, 0)} empregos em 2005, {'ajuda' if lido['grandes'] else 'não ajuda'}; RMSE nessas células, "
          f"{'ajuda' if ajuda(boots['grandes'], 'rmse') else 'não ajuda'}.", ""]
    if ajuda(b) and not passa(b, "c − b"):
        dd = b[(b.comparacao == "d − d0") & (b.metrica == "mae")].iloc[0]
        e = errs["todas"]
        L += [f"**De onde vem o ganho (leitura registrada para o caso de só o (d) passar):** o mesmo LightGBM **sem** o crédito erra "
              f"{_n(e.loc['d0', 'mae'])} p.p., contra {_n(e.loc['d', 'mae'])} p.p. com ele ((d) − (d₀) = {_pp(dd['dif'])}, {_ic(dd)}). "
              f"{'O crédito reduz o erro dentro do modelo.' if credito_no_lgb(b) else 'O ganho vem do modelo (não linear, com setor, região e a média da célula), e não do crédito.'} "
              f"No linear, o crédito não muda o erro ((c) − (b) = {_pp(b[(b.comparacao == 'c − b') & (b.metrica == 'mae')].iloc[0]['dif'])}). "
              f"E a simples média do setor no estado ({_n(e.loc['a', 'mae'])} p.p.) erra menos que todos os modelos.", ""]
    L += ["### 0. Dados", "",
          f"- Painel: {_br(info['linhas_painel'], 0)} linhas UF × setor × ano em 2006–2023, {len(info['setores'])} setores; "
          f"{_br(info['linhas_com_alvo'], 0)} com crescimento do emprego definido (célula sem emprego num ano não tem crescimento).",
          f"- Treino: {_br(div['treino'], 0)} linhas; teste: {_br(div['teste'], 0)} linhas. Fora: {_br(div['sem_variavel'], 0)} linhas sem alguma "
          f"variável (sobretudo o primeiro ano de cada célula) e {_br(div['teste_celula_nova'], 0)} linhas do teste de células que não existem no treino.",
          f"- Células com pelo menos {_br(MINIMO_2005, 0)} empregos em 2005: {_br(div['grandes'], 0)} linhas do teste "
          f"({_br(100 * div['grandes'] / div['teste'], 0)}%).", ""]
    for k, nome in (("todas", "todas as células"), ("grandes", f"células com pelo menos {_br(MINIMO_2005, 0)} empregos em 2005")):
        e = errs[k]
        L += [f"### {'1' if k == 'todas' else '2'}. Erro no teste: {nome}", "", "| Modelo | MAE (p.p.) | RMSE (p.p.) |", "|---|---|---|"]
        L += [f"| {MODELOS[m]} | {_n(e.loc[m, 'mae'])} | {_n(e.loc[m, 'rmse'])} |" for m in MODELOS]
        L += ["", *tabela_boot(boots[k]), ""]
    L += ["Diferença negativa = o primeiro modelo erra menos. O intervalo sorteia estados inteiros (todas as células e anos), "
          "sem reestimar os modelos, como na T-32.", ""]
    # SHAP
    L += ["### 3. SHAP do (d), só para descrever", "", "| Variável | Média de \\|SHAP\\| (p.p.) |", "|---|---|"]
    L += [f"| {NOME_VAR.get(v, v)} | {_n(x, 3)} |" for v, x in shap_m.items()]
    L += ["", f"As cinco variáveis do BNDES somam {_n(shap_info['bndes_total'], 3)} p.p., {_br(shap_info['bndes_pct'], 0)}% do total. "
          f"Conferência: valor-base + soma dos SHAP = previsão (diferença máxima {shap_info['dif_max']:.1e}).", "",
          "Peso das variáveis do BNDES por setor (média de |SHAP| somada nas 5 defasagens, p.p.): " +
          "; ".join(f"{nome_setor(s)} {_n(x, 3)}" for s, x in shap_s.items()) + ".", ""]
    # por setor
    L += ["### 4. Erro por setor (exploratório, sem correção de Holm)", "",
          "| Setor | Linhas no teste | MAE (b) | MAE (c) | MAE (d) | (c) − (b) [IC 95%] | (d) − (b) [IC 95%] | (d) − (d₀) [IC 95%] |", "|---|---|---|---|---|---|---|---|"]
    for _, r in setor.iterrows():
        cb = f"{_pp(r['c_b_dif'])} [{_n(r['c_b_lo'], 2, True)} a {_n(r['c_b_hi'], 2, True)}]"
        db = f"{_pp(r['d_b_dif'])} [{_n(r['d_b_lo'], 2, True)} a {_n(r['d_b_hi'], 2, True)}]"
        d0 = f"{_pp(r['d_d0_dif'])} [{_n(r['d_d0_lo'], 2, True)} a {_n(r['d_d0_hi'], 2, True)}]"
        L.append(f"| {r['nome']} | {int(r['n'])} | {_n(r['mae_b'])} | {_n(r['mae_c'])} | {_n(r['mae_d'])} | {cb}{' **↓**' if r['c_b_hi'] < 0 else ''} | "
                 f"{db}{' **↓**' if r['d_b_hi'] < 0 else ''} | {d0}{' **↓**' if r['d_d0_hi'] < 0 else ''} |")
    n_c, n_d, n_0 = int((setor["c_b_hi"] < 0).sum()), int((setor["d_b_hi"] < 0).sum()), int((setor["d_d0_hi"] < 0).sum())
    L += ["", f"**↓** = intervalo inteiro abaixo de zero: (c) − (b) em {n_c}, (d) − (b) em {n_d} e (d) − (d₀) em {n_0} de {len(setor)} setores. "
          f"**Sem correção de Holm:** com {len(setor)} setores, é de esperar cerca de {_br(0.025 * len(setor), 1)} intervalo abaixo de zero por "
          "comparação só por acaso. Onde (d) ganha de (b) mas não de (d₀), o ganho é do modelo, e não do crédito. A tabela descreve onde olhar, e não decide.", ""]
    L += ["### 5. Leitura pela regra registrada", ""]
    for k, nome in (("todas", "Todas as células (principal)"), ("grandes", f"Células com pelo menos {_br(MINIMO_2005, 0)} empregos em 2005 (conferência)")):
        bb = boots[k]
        for comp in ("c − b", "d − b"):
            r = bb[(bb.comparacao == comp) & (bb.metrica == "mae")].iloc[0]
            L.append(f"- {nome}, ({comp[0]}) − (b), MAE: {_pp(r['dif'])} ({_ic(r)}) → **{'passa' if passa(bb, comp) else 'não passa'}**.")
    dd = b[(b.comparacao == "d − d0") & (b.metrica == "mae")].iloc[0]
    L += ["", f"Descritivo: o crédito dentro do LightGBM ((d) − (d₀)) muda o MAE em {_pp(dd['dif'])} ({_ic(dd)}).", "",
          "### 6. Limites", "",
          "- Preditivo, não causal: um modelo pode prever bem com uma variável que não causa nada, e o contrário.",
          "- A RAIS muda de fonte em 2022–2023 (eSocial), dentro do teste.",
          "- O setor do crédito vem do subsetor do BNDES; o do emprego, da CNAE do estabelecimento. O estado pode ser o da sede do cliente.",
          "- Um só período de teste (2017–2023); o intervalo mede a incerteza sobre os estados, não sobre o ajuste do modelo.",
          "- A tabela por setor é exploratória e sem Holm.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------- figura e números do site
def figura(boots: dict, errs: dict, setor: pd.DataFrame):
    """16:9. Esquerda: diferença de MAE com e sem o BNDES (IC 95%), todas as células e só as grandes. Direita: (d) − (b) por setor."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.estilo import COR, aplica, br, registra_texto, salva
    from src.slides_figuras import OUT
    aplica()
    fig = plt.figure(figsize=(10.5, 10.5 * 9 / 16))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.15], left=0.21, right=0.98, top=0.9, bottom=0.13, wspace=0.75)
    ax = fig.add_subplot(gs[0])
    linhas = [(k, comp, rot) for k in ("todas", "grandes") for comp, rot in
              (("c − b", "Linear: com − sem crédito"), ("d − b", "LightGBM com − linear sem"), ("d − d0", "LightGBM: com − sem crédito"))]
    ys = np.array([5.6, 4.8, 4.0, 2.0, 1.2, 0.4])
    cor = {"c − b": COR["acento"], "d − b": COR["neutro"], "d − d0": COR["destaque"]}
    for yy, (k, comp, rot) in zip(ys, linhas):
        r = boots[k][(boots[k].comparacao == comp) & (boots[k].metrica == "mae")].iloc[0]
        ax.hlines(yy, r["ic_baixo"], r["ic_alto"], color=cor[comp], lw=2.2)
        ax.scatter(r["dif"], yy, s=55, color=cor[comp], zorder=3)
    ax.axvline(0, color=COR["base"], lw=1)
    ax.set_yticks(ys, [z[2] for z in linhas], fontsize=9.5)
    ax.text(-0.03, 6.25, "Todas as células", transform=ax.get_yaxis_transform(), ha="right", fontsize=10.5, fontweight="semibold", color=COR["tinta"])
    ax.text(-0.03, 2.65, f"Com {br(MINIMO_2005, 0)}+ empregos", transform=ax.get_yaxis_transform(), ha="right", fontsize=10.5,
            fontweight="semibold", color=COR["tinta"])
    ax.set_ylim(-0.1, 6.6)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 1)))
    ax.set_xlabel("diferença de erro médio (p.p.); < 0 = erra menos", color=COR["texto2"])
    ax.set_title("Diferença de erro, intervalo de 95%", loc="left")
    ax2 = fig.add_subplot(gs[1])
    s = setor.sort_values("d_d0_dif", ascending=False).reset_index(drop=True)
    yy = np.arange(len(s))
    ax2.hlines(yy, s["d_d0_lo"].clip(lower=-3), s["d_d0_hi"].clip(upper=3), color=COR["destaque_claro"], lw=3)
    ax2.scatter(s["d_b_dif"].clip(-3, 3), yy, s=26, color=COR["neutro"], zorder=3, label="LightGBM com − linear sem (modelo + crédito)")
    ax2.scatter(s["d_d0_dif"].clip(-3, 3), yy, s=34, color=COR["destaque"], zorder=4, label="LightGBM com − sem crédito (só o crédito)")
    ax2.axvline(0, color=COR["base"], lw=1)
    ax2.set_xlim(-3.2, 3.2)
    ax2.set_ylim(-2.7, len(s) - 0.4)   # espaço embaixo para a legenda
    ax2.set_yticks(yy, s["nome"].str.replace(" / ", "/").str.replace("Imobiliário/Profissionais/Administrativas", "Imobiliário/Profissionais/Adm."), fontsize=8.5)
    ax2.tick_params(axis="y", length=0)
    ax2.grid(axis="x")
    ax2.set_axisbelow(True)
    ax2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 0)))
    ax2.set_xlabel("diferença de erro médio por setor (p.p.)", color=COR["texto2"])
    ax2.set_title("Por setor (exploratório, sem Holm)", loc="left")
    from matplotlib.lines import Line2D
    alca = [Line2D([0], [0], lw=0, marker="o", markersize=6, color=COR["neutro"]),
            Line2D([0], [0], lw=3, marker="o", markersize=7, color=COR["destaque"], markeredgecolor=COR["destaque"])]
    alca[1].set_color(COR["destaque_claro"]); alca[1].set_markerfacecolor(COR["destaque"])
    ax2.legend(alca, ["modelo + crédito: LightGBM com − linear sem", "só o crédito: LightGBM com − sem"], loc="lower left",
               fontsize=8.5, frameon=True, framealpha=0.95, edgecolor="none", handletextpad=0.4)
    registra_texto("setor_prev", titulo(boots, errs),
                   "Diferença de erro médio absoluto (MAE) no teste de 2017–2023 entre modelos com e sem o crédito do BNDES ao setor, "
                   "por estado e setor (treino em 2006–2016). Esquerda: intervalo de 95% sorteando estados. Direita: em cinza, LightGBM com o crédito menos "
                   "o linear sem ele (muda o modelo e o crédito); em laranja, o mesmo LightGBM com e sem o crédito (só o crédito), com o intervalo; "
                   "sem correção para comparações múltiplas; valores cortados em ±3 p.p. Análise preditiva, não causal.",
                   "BNDES (desembolsos por subsetor e UF), RAIS (emprego por CNAE e UF), IBGE (PIB dos estados). Cálculo do projeto.")
    return salva(fig, OUT / "slide_setor_preditivo.png")


def resumo(info, div, errs, boots, setor, shap_m, shap_info) -> dict:
    out = {"titulo": titulo(boots, errs), "ajuda": "sim" if ajuda(boots["todas"]) else "não",
           "ajuda_grandes": "sim" if ajuda(boots["grandes"]) else "não", "linhas": _br(info["linhas_com_alvo"], 0),
           "setores": str(len(setor)), "teste": _br(div["teste"], 0), "minimo": _br(MINIMO_2005, 0),
           "shap_bndes_pct": _br(shap_info["bndes_pct"], 0) + "%", "shap_top": NOME_VAR.get(shap_m.index[0], shap_m.index[0]).lower()}
    for k in ("todas", "grandes"):
        e, b = errs[k], boots[k]
        o = {"mae_b": _n(e.loc["b", "mae"]) + " p.p.", "mae_c": _n(e.loc["c", "mae"]) + " p.p.", "mae_d": _n(e.loc["d", "mae"]) + " p.p.",
             "mae_a": _n(e.loc["a", "mae"]) + " p.p."}
        for comp, ch in (("c − b", "cb"), ("d − b", "db"), ("d − d0", "dd0")):
            r = b[(b.comparacao == comp) & (b.metrica == "mae")].iloc[0]
            o[ch] = _pp(r["dif"])
            o[ch + "_ic"] = _ic(r) + " p.p."
            rr = b[(b.comparacao == comp) & (b.metrica == "rmse")].iloc[0]
            o[ch + "_rmse"] = _pp(rr["dif"])
            o[ch + "_rmse_ic"] = _ic(rr) + " p.p."
        out[k] = o
    for ch, col in (("credito", "d_d0_hi"), ("linear", "c_b_hi"), ("modelo", "d_b_hi")):
        ab = setor[setor[col] < 0]
        out[f"setores_{ch}"] = "nenhum" if ab.empty else ", ".join(ab["nome"].str.lower())
        out[f"n_setores_{ch}"] = str(len(ab))
    out["acaso"] = _br(0.025 * len(setor), 1)
    out["credito_no_lgb"] = "sim" if credito_no_lgb(boots["todas"]) else "não"
    out["mae_d0"] = _n(errs["todas"].loc["d0", "mae"]) + " p.p."
    return out


def tabela_site(errs: dict, boots: dict) -> str:
    L = ["| Células | Erro médio sem o crédito (b) | Com o crédito, linear (c) − (b) | Faixa (95%) | Com o crédito, LightGBM (d) − (b) | Faixa (95%) |",
         "|---|---|---|---|---|---|"]
    for k, nome in (("todas", "Todas"), ("grandes", f"Com {_br(MINIMO_2005, 0)}+ empregos em 2005")):
        b = boots[k]
        cb = b[(b.comparacao == "c − b") & (b.metrica == "mae")].iloc[0]
        db = b[(b.comparacao == "d − b") & (b.metrica == "mae")].iloc[0]
        L.append(f"| {nome} | {_n(errs[k].loc['b', 'mae'])} p.p. | {_pp(cb['dif'])} | {_ic(cb)} | {_pp(db['dif'])} | {_ic(db)} |")
    return ("\n".join(L) + "\n\n: Erro médio absoluto (MAE) no crescimento do emprego de cada setor em cada estado, teste em 2017–2023. "
            "Número negativo = o crédito reduz o erro; faixa sorteando estados. Análise preditiva, não causal. {.striped}\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reps", type=int, default=4999)
    a = ap.parse_args(argv)
    d, info = carrega()
    tr, te, div = divide(d)
    prev, m = previsoes(tr, te)
    grandes = prev[prev["emprego_2005"] >= MINIMO_2005]
    div["grandes"] = len(grandes)
    errs = {"todas": erros(prev), "grandes": erros(grandes)}
    boots = {"todas": bootstrap_uf(prev, a.reps), "grandes": bootstrap_uf(grandes, a.reps)}
    setor = por_setor(prev, a.reps)
    shap_m, shap_s, shap_info = shap_tabelas(m, tr, te)
    pd.concat([errs[k].reset_index().assign(amostra=k, tabela="erro") for k in errs]
              + [boots[k].assign(amostra=k, tabela="bootstrap") for k in boots]
              + [shap_m.rename("shap_medio").rename_axis("variavel").reset_index().assign(tabela="shap")], ignore_index=True
              ).to_csv(OUT_CSV, index=False, encoding="utf-8")
    setor.to_csv(OUT_SETOR, index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(info, div, errs, boots, setor, shap_m, shap_s, shap_info, a.reps), encoding="utf-8")
    F_RESUMO.write_text(json.dumps(resumo(info, div, errs, boots, setor, shap_m, shap_info), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}, {OUT_SETOR.relative_to(ROOT)}")
    print("figura:", figura(boots, errs, setor))
    print("título:", titulo(boots, errs).encode("ascii", "replace").decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
