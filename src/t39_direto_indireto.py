"""T-39: qual crédito, e onde, anda junto com emprego? Crédito DIRETO × INDIRETO AUTOMÁTICO por município. ASSOCIAÇÃO.

Por que existe: o painel por estado não acha associação entre o crédito do BNDES e o emprego. A literatura
mais próxima (Ehrl, Pereira e Zanchi, 2022) acha efeito no PIB municipal do crédito **indireto** (o que chega
às empresas pelos bancos) e nada no **direto** (o que o BNDES empresta ele mesmo, sobretudo a grandes).
Aqui separamos o crédito de cada município em dois e colocamos os dois juntos na mesma regressão.
Analogia: em vez de perguntar "a loja vende mais quando gasta com propaganda?", perguntamos "qual canal de
propaganda anda junto com as vendas?", com os dois canais na mesma conta.

Regra de leitura e desenho registrados **antes** de rodar no topo de `outputs/tables/t39_direto_indireto.md`
(commit 0985794). Este script mantém aquele bloco sem mudar nada e acrescenta os resultados embaixo.

Uso: python -m src.t39_direto_indireto [--reps 9999] [--refazer] [--so-relatorio]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json

import numpy as np
import pandas as pd
from scipy import stats

from src.build_panel import LAGS
from src.hypotheses import SEED, holm, partial_out
from src.profile_data import ROOT, _br, latest, to_number
from src.reconcile import ELEGIVEL, PRODUTO_CATEGORIA
from src.robustness import _cluster_se, bndes_municipio, painel_municipio

PROC = ROOT / "data" / "processed"
F_MUN_PROD = PROC / "bndes_desembolso_mun_produto_ano.csv"
OUT_MD = ROOT / "outputs" / "tables" / "t39_direto_indireto.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t39_direto_indireto.csv"
OUT_DEPARA = ROOT / "outputs" / "tables" / "t39_depara_produto.csv"
MARCA = "## Resultados (gerado depois de rodar)"
ANOS = range(2002, 2024)
ANOS_EST = (2006, 2023)


DIRETO, INDIRETO = "direto", "indireto"
TIPOS = (DIRETO, INDIRETO)
NOME_TIPO = {DIRETO: "Direto", INDIRETO: "Indireto automático"}
# De-para registrado antes de rodar: o grupo sai do produto (FINEM e demais diretas × FINAME, Automático, Cartão e demais automáticas).
GRUPO_PRODUTO = {
    "BNDES FINEM": DIRETO, "BNDES MICROCRÉDITO": DIRETO, "BNDES MÁQUINAS E SERVIÇOS": DIRETO,
    "BNDES MÉDIAS EMPRESAS": DIRETO, "BNDES OUTROS PRODUTOS": DIRETO, "BNDES PRESTAÇÃO DE GARANTIA": DIRETO,
    "BNDES FINAME": INDIRETO, "BNDES AUTOMÁTICO": INDIRETO, "CARTÃO BNDES": INDIRETO,
    "BNDES CRÉDITO RURAL": INDIRETO, "BNDES CRÉDITO DIGITAL": INDIRETO,
}
YS = ("dlog_emprego", "dlog_pib_real")
NOME_Y = {"dlog_emprego": "Emprego formal", "dlog_pib_real": "PIB municipal real"}
REGIAO = {1: "Norte", 2: "Nordeste", 3: "Sudeste", 4: "Sul", 5: "Centro-Oeste"}
PORTE = {"pequeno": "Municípios pequenos", "grande": "Municípios grandes"}


# ----------------------------------------------------------------------------- 1. crédito por produto
def bndes_mun_produto(refazer: bool = False) -> pd.DataFrame:
    """Crédito elegível da base mensal por ano × município × produto × forma de apoio (R$ nominais)."""
    if F_MUN_PROD.exists() and not refazer:
        return pd.read_csv(F_MUN_PROD)
    partes = []
    for ch in pd.read_csv(latest("bndes_desembolsos_mensais", "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=1_000_000,
                          keep_default_na=False, usecols=["ano", "forma_de_apoio", "produto", "municipio_codigo", "desembolsos_reais"]):
        ano = pd.to_numeric(ch["ano"], errors="coerce")
        prod = ch["produto"].str.strip()
        m = prod.map(PRODUTO_CATEGORIA).eq(ELEGIVEL) & ano.isin(ANOS)
        partes.append(pd.DataFrame({"ano": ano[m].astype(int), "mun7": pd.to_numeric(ch.loc[m, "municipio_codigo"], errors="coerce"),
                                    "produto": prod[m], "forma": ch.loc[m, "forma_de_apoio"].str.strip(),
                                    "valor": to_number(ch.loc[m, "desembolsos_reais"]).fillna(0)})
                      .groupby(["ano", "mun7", "produto", "forma"], dropna=False)["valor"].sum())
    out = pd.concat(partes).groupby(level=[0, 1, 2, 3], dropna=False).sum().reset_index()
    out.to_csv(F_MUN_PROD, index=False, encoding="utf-8")
    return out


def depara(b: pd.DataFrame) -> pd.DataFrame:
    """Tabela produto → grupo, com o valor de 2002–2023 em cada forma de apoio registrada pelo BNDES."""
    faltam = set(b["produto"]) - set(GRUPO_PRODUTO)
    if faltam:
        raise ValueError(f"produto elegível sem grupo: {faltam}")
    t = b.pivot_table(index="produto", columns="forma", values="valor", aggfunc="sum", fill_value=0)
    t = t.reindex(columns=["DIRETA", "INDIRETA"], fill_value=0)
    t["total"] = t.sum(axis=1)
    t["grupo"] = t.index.map(GRUPO_PRODUTO)
    return t.reset_index().sort_values(["grupo", "total"], ascending=[True, False])


def separa(b: pd.DataFrame) -> pd.DataFrame:
    """Município-ano × {direto, indireto}; confere que a soma bate com o crédito elegível da T-11."""
    b = b.assign(grupo=b["produto"].map(GRUPO_PRODUTO))
    w = b.pivot_table(index=["ano", "mun7"], columns="grupo", values="valor", aggfunc="sum", fill_value=0).reset_index()
    tot = bndes_municipio().rename(columns={"valor": "total"})
    k = w.merge(tot, on=["ano", "mun7"], how="outer", validate="one_to_one", indicator=True)
    if not (k["_merge"] == "both").all():
        raise ValueError(f"chaves sem par entre a separação e o total: {k['_merge'].value_counts().to_dict()}")
    dif = (k[DIRETO] + k[INDIRETO] - k["total"]).abs().max()
    if dif > 1:
        raise ValueError(f"direto + indireto difere do total por município (máx. R$ {dif})")
    return w


# ----------------------------------------------------------------------------- 2. painel
def populacao_2006() -> pd.DataFrame:
    reg = json.loads(latest("ibge_pop_municipios_2006", "json").read_text(encoding="utf-8"))
    d = pd.DataFrame(reg[1:])
    return pd.DataFrame({"mun7": d["D1C"].astype(int), "pop2006": pd.to_numeric(d["V"], errors="coerce")})


def painel(refazer: bool = False) -> tuple[pd.DataFrame, dict]:
    """Painel municipal da T-11 + crédito direto e indireto (em % do PIB, defasagens 0–4) + porte e região."""
    q, info = painel_municipio(refazer)
    b = bndes_mun_produto(refazer)
    w = separa(b)
    ok = w["mun7"].isin(q["mun7"].unique())
    info["fora_por_tipo"] = {t: float(w.loc[~ok, t].sum()) for t in TIPOS}
    info["total_por_tipo"] = {t: float(w[t].sum()) for t in TIPOS}
    antes = len(q)
    q = q.merge(w[ok][["ano", "mun7", DIRETO, INDIRETO]], on=["mun7", "ano"], how="left", validate="one_to_one")
    assert len(q) == antes
    q[list(TIPOS)] = q[list(TIPOS)].fillna(0)
    dif = float((q[DIRETO] + q[INDIRETO] - q["desembolso_nominal"]).abs().max())
    if dif > 1:
        raise ValueError(f"direto + indireto difere do desembolso do painel municipal (máx. R$ {dif})")
    info["dif_soma_painel"] = dif
    q = q.sort_values(["mun7", "ano"]).reset_index(drop=True)
    g = q.groupby("mun7")
    for t in TIPOS:
        x = 100 * q[t] / q["pib_nominal"]
        for k in LAGS:
            ok_k = g["ano"].shift(k).eq(q["ano"] - k)
            q[f"{t}_l{k}"] = x.groupby(q["mun7"]).shift(k).where(ok_k)
    pop = populacao_2006()
    antes = len(q)
    q = q.merge(pop, on="mun7", how="left", validate="many_to_one")
    assert len(q) == antes
    info["pop_mun_sem_valor"] = int(q.loc[q["pop2006"].isna(), "mun7"].nunique())
    mun = q.drop_duplicates("mun7")
    med = float(mun["pop2006"].median())
    info["mediana_pop2006"] = med
    q["porte"] = np.where(q["pop2006"].isna(), None, np.where(q["pop2006"] <= med, "pequeno", "grande"))
    q["regiao"] = (q["uf_cod"] // 10).map(REGIAO)
    q["uf_ano"] = q["uf_cod"] * 10_000 + q["ano"]
    return q, info


# ----------------------------------------------------------------------------- 3. estimação
def wild_bootstrap_rapido(Y: np.ndarray, X: np.ndarray, gid: np.ndarray, R: np.ndarray, reps: int, seed: int = SEED) -> float:
    """Mesmo p de `hypotheses.wild_bootstrap` (WCR, pesos de Webb, mesma sequência de sorteios), em conta por grupo.

    Em vez de refazer a regressão nas ~100 mil linhas a cada sorteio, guarda por UF a soma X'u e a matriz X'X;
    cada sorteio vira uma conta com 27 linhas. O resultado é o mesmo (`tests/test_t39.py` confere).
    """
    R = np.atleast_2d(R)
    G, (N, K) = gid.max() + 1, X.shape
    XtXi = np.linalg.inv(X.T @ X)
    c = G / (G - 1) * (N - 1) / (N - K)
    H = np.zeros((G, K, K))
    np.add.at(H, gid, X[:, :, None] * X[:, None, :])

    def wald(b: np.ndarray, S: np.ndarray) -> np.ndarray:  # b: (r, K); S: (r, G, K)
        V = c * XtXi @ np.einsum("rgk,rgl->rkl", S, S) @ XtXi
        rb = b @ R.T
        RVR = R @ V @ R.T
        return np.einsum("ri,ri->r", rb, np.linalg.solve(RVR, rb[:, :, None])[:, :, 0])

    b = XtXi @ X.T @ Y
    S0 = np.zeros((G, K))
    np.add.at(S0, gid, X * (Y - X @ b)[:, None])
    w0 = wald(b[None], S0[None])[0]
    A = XtXi @ R.T @ np.linalg.inv(R @ XtXi @ R.T)
    b_r = b - A @ (R @ b)
    s = np.zeros((G, K))
    np.add.at(s, gid, X * (Y - X @ b_r)[:, None])
    rng = np.random.default_rng(seed)
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
    W = np.stack([rng.choice(webb, size=G) for _ in range(reps)])  # mesma ordem de sorteios da função original
    ws = np.empty(reps)
    for i in range(0, reps, 2000):
        Wi = W[i:i + 2000]
        D = (Wi @ s) @ XtXi                                   # b* − b_r
        S = Wi[:, :, None] * s[None] - np.einsum("gkl,rl->rgk", H, D)
        ws[i:i + 2000] = wald(b_r[None] + D, S)
    return float((ws >= w0).mean())


def estima(d: pd.DataFrame, y: str, reps: int) -> list[dict]:
    """Os dois tipos juntos; efeitos fixos de município e de UF × ano; EP por município; bootstrap por UF."""
    xs = [f"{t}_l{k}" for t in TIPOS for k in LAGS]
    d = d.dropna(subset=[y] + xs).reset_index(drop=True)
    z = partial_out(d, [y] + xs, ["mun7", "uf_ano"])
    Y, X = z[y].to_numpy(), z[xs].to_numpy()
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ Y
    u = Y - X @ b
    g_uf, g_mun = pd.factorize(d["uf_cod"])[0], pd.factorize(d["mun7"])[0]
    out = []
    for j, t in enumerate(TIPOS):
        R = np.zeros(len(xs))
        R[j * len(LAGS):(j + 1) * len(LAGS)] = 1
        est = float(R @ b)
        se_mun, se_uf = _cluster_se(X, u, XtXi, g_mun, R), _cluster_se(X, u, XtXi, g_uf, R)
        G_uf = int(g_uf.max() + 1)
        x_medio = float(d[[f"{t}_l0"]].mean().iloc[0])
        out.append({"tipo": t, "y": y, "n": len(d), "municipios": int(g_mun.max() + 1), "ufs": G_uf, "b": est,
                    "se_mun": se_mun, "p_mun": 2 * stats.norm.sf(abs(est / se_mun)),
                    "ic_lo": est - 1.96 * se_mun, "ic_hi": est + 1.96 * se_mun,
                    "se_uf": se_uf, "p_uf": 2 * stats.t.sf(abs(est / se_uf), df=G_uf - 1),
                    "p_boot": wild_bootstrap_rapido(Y, X, g_uf, R, reps), "x_medio_pct_pib": x_medio})
    return out


def amostras(q: pd.DataFrame) -> list[tuple[str, str, pd.DataFrame]]:
    """(dimensão, grupo, dados): completa, porte (2) e região (5). São todos os testes da T-39."""
    d = q[q["ano"].between(*ANOS_EST)]
    out = [("completa", "Todos os municípios", d)]
    out += [("porte", PORTE[p], d[d["porte"] == p]) for p in PORTE]
    out += [("regiao", r, d[d["regiao"] == r]) for r in REGIAO.values()]
    return out


def roda(reps: int, refazer: bool) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    q, info = painel(refazer)
    linhas = []
    for dim, grupo, d in amostras(q):
        for y in YS:
            print(f"{grupo} · {y}", flush=True)
            linhas += [{"dimensao": dim, "grupo": grupo, **r} for r in estima(d, y, reps)]
    t = pd.DataFrame(linhas)
    t["p_holm"] = holm(t["p_boot"]).to_numpy()
    return t, depara(bndes_mun_produto()), info


# ----------------------------------------------------------------------------- 4. leitura (regra registrada antes de rodar)
ONDE = {"Todos os municípios": "em todos os municípios", "Municípios pequenos": "nos municípios pequenos",
        "Municípios grandes": "nos municípios grandes", "Norte": "no Norte", "Nordeste": "no Nordeste", "Sudeste": "no Sudeste",
        "Sul": "no Sul", "Centro-Oeste": "no Centro-Oeste"}


def passa(r: pd.Series) -> bool:
    """Passa em Holm a 5% com coeficiente positivo (a regra registrada)."""
    return bool(r["p_holm"] < 0.05 and r["b"] > 0)


def direcao(t: pd.DataFrame, grupo: str = "Todos os municípios") -> dict:
    """Aplica a regra a cada desfecho: há direção se o indireto passa em Holm e o direto não."""
    out = {}
    for y in YS:
        d = t[(t["grupo"] == grupo) & (t["y"] == y)].set_index("tipo")
        out[y] = passa(d.loc[INDIRETO]) and not passa(d.loc[DIRETO])
    return out


def contrarios(t: pd.DataFrame) -> pd.DataFrame:
    return t[(t["p_holm"] < 0.05) & (t["b"] < 0)]


def titulo(t: pd.DataFrame) -> str:
    """A mensagem do resultado, seja ele qual for, escrita a partir da tabela."""
    def frase(y: str) -> str | None:
        ok = t[(t["y"] == y) & t.apply(passa, axis=1)]
        return None if ok.empty else " e ".join(f"o {NOME_TIPO[r['tipo']].lower()} {ONDE[r['grupo']]}" for _, r in ok.iterrows())
    e, p_ = frase("dlog_emprego"), frase("dlog_pib_real")
    dir_ = direcao(t)
    if dir_["dlog_emprego"]:
        a = "O crédito indireto anda junto com o emprego, e o direto não"
    elif e:
        a = f"No emprego, só passa na correção {e}"
    else:
        a = "Nenhum dos dois tipos de crédito anda junto com o emprego depois da correção"
    if dir_["dlog_pib_real"]:
        b = "no PIB, o indireto passa e o direto não"
    elif p_:
        b = f"no PIB, só passa {p_}"
    else:
        b = "no PIB, também nenhum passa"
    return f"{a}; {b}"


# ----------------------------------------------------------------------------- 5. relatório
def _p(x: float) -> str:
    return "< 0,001" if x < 0.001 else _br(x, 3)


def _pct(b: float, casas: int = 2) -> str:
    return ("+" if b >= 0 else "−") + _br(abs(100 * b), casas) + "%"


def _bi(x: float) -> str:
    return "R$ " + _br(x / 1e9, 1) + " bi"


def preregistro() -> str:
    """O bloco escrito antes de rodar (tudo antes da marca de resultados), sem mudar nada."""
    txt = OUT_MD.read_text(encoding="utf-8")
    return txt.split(MARCA)[0].rstrip("\n")


def relatorio(t: pd.DataFrame, dp: pd.DataFrame, info: dict, reps: int) -> str:
    dir_ = direcao(t)
    n_passa = int(t.apply(passa, axis=1).sum())
    tot, fora = info["total_por_tipo"], info["fora_por_tipo"]
    L = [preregistro(), "", MARCA, "",
         f"> Gerado por `src/t39_direto_indireto.py` em {dt.date.today().isoformat()}. **ASSOCIAÇÃO**, exploratório. "
         f"p de decisão = wild cluster bootstrap restrito por UF (Webb, {_br(reps)} repetições); Holm entre os {len(t)} testes.", "",
         "### Em uma frase", "",
         f"**{titulo(t)}.** Pela regra registrada antes de rodar, "
         + ("**há direção** " + " e ".join(f"no {NOME_Y[y].lower()}" for y in YS if dir_[y]) if any(dir_.values())
            else "**não há direção**: na amostra completa, nem o indireto nem o direto passam em Holm, no emprego ou no PIB")
         + f". Dos {len(t)} testes, {n_passa} passa{'m' if n_passa != 1 else ''} em Holm."
         + ("" if contrarios(t).empty else f" {len(contrarios(t))} teste(s) passam com sinal contrário (negativo)."), "",
         "### 1. De-para produto → grupo", "",
         "Valores desembolsados de 2002 a 2023, R$ bilhões nominais, crédito elegível (D-004/D-011). A forma de apoio é a que a base mensal "
         "do BNDES registra; o grupo sai do produto, como registrado antes de rodar.", "",
         "| Produto | Forma direta | Forma indireta | Total | Grupo |", "|---|---|---|---|---|"]
    for _, r in dp.iterrows():
        L.append(f"| {r['produto']} | {_br(r['DIRETA'] / 1e9, 2)} | {_br(r['INDIRETA'] / 1e9, 2)} | {_br(r['total'] / 1e9, 2)} | {NOME_TIPO[r['grupo']]} |")
    g = dp.groupby("grupo")[["DIRETA", "INDIRETA", "total"]].sum()
    for k in TIPOS:
        L.append(f"| **Total {NOME_TIPO[k].lower()}** | {_br(g.loc[k, 'DIRETA'] / 1e9, 2)} | {_br(g.loc[k, 'INDIRETA'] / 1e9, 2)} | "
                 f"**{_br(g.loc[k, 'total'] / 1e9, 2)}** | |")
    fin = dp.set_index("produto")
    L += ["", f"- **Conferência:** direto + indireto = crédito elegível de cada município-ano da T-11 (diferença máxima R$ {_br(info['dif_soma_painel'], 6)}); "
          f"total {_bi(tot[DIRETO] + tot[INDIRETO])} = {_bi(tot[DIRETO])} direto + {_bi(tot[INDIRETO])} indireto.",
          f"- **Duas células fora do padrão do nome do grupo:** FINEM com forma indireta ({_bi(fin.loc['BNDES FINEM', 'INDIRETA'])}, "
          "a indireta não automática: o BNDES analisa o projeto e o banco repassa) fica no direto, porque o produto é FINEM; "
          f"FINAME com forma direta ({_bi(fin.loc['BNDES FINAME', 'DIRETA'])}) fica no indireto automático, porque o produto é FINAME.",
          f"- **Sem município (\"DIVERSOS\", código 9999998), fora da regressão:** {_bi(fora[DIRETO])} do direto "
          f"({_br(100 * fora[DIRETO] / tot[DIRETO], 0)}%) e {_bi(fora[INDIRETO])} do indireto ({_br(100 * fora[INDIRETO] / tot[INDIRETO], 1)}%). "
          "Quase metade do crédito direto não tem lugar no mapa; o indireto, quase todo tem.", "",
          "### 2. Resultado principal: todos os municípios", "",
          "Efeito acumulado = quanto o emprego (ou o PIB) do município muda, em %, no ano e nos quatro seguintes, para um desembolso daquele "
          "tipo igual a 1% do PIB do município num ano, **mantendo o outro tipo fixo**. IC 95% com o erro agrupado por município.", ""]
    L += _tabela(t[t["dimensao"] == "completa"])
    L += ["", "### 3. Heterogeneidade: porte do município e região", "",
          f"Corte de porte: mediana da população estimada de 2006 = {_br(info['mediana_pop2006'], 0)} habitantes "
          f"({info['pop_mun_sem_valor']} municípios sem população em 2006, criados depois, ficam fora deste corte). "
          "Cada subgrupo roda a mesma regressão só com os seus municípios.", ""]
    L += _tabela(t[t["dimensao"] != "completa"])
    L += ["", "### 4. Aplicação da regra", ""]
    for y in YS:
        d = t[(t["grupo"] == "Todos os municípios") & (t["y"] == y)].set_index("tipo")
        L.append(f"- **{NOME_Y[y]}:** indireto {_pct(d.loc[INDIRETO, 'b'])} (Holm {_p(d.loc[INDIRETO, 'p_holm'])}); direto "
                 f"{_pct(d.loc[DIRETO, 'b'])} (Holm {_p(d.loc[DIRETO, 'p_holm'])}). " + ("**Há direção.**" if dir_[y] else "**Sem direção.**"))
    sub = []
    for grupo in t.loc[t["dimensao"] != "completa", "grupo"].unique():
        dg = direcao(t, grupo)
        sub += [f"{NOME_Y[y].lower()} {ONDE[grupo]}" for y in YS if dg[y]]
    L.append("- **Nos subgrupos** (descrição de onde aparece, sem mudar a conclusão): "
             + ("o indireto passa e o direto não em: " + "; ".join(sub) + "." if sub else "em nenhum subgrupo o indireto passa e o direto não."))
    L += ["", "### 5. Comparação com Ehrl, Pereira e Zanchi (2022)", "",
          "O estudo (resumido em `research/literature_review.md`, seção 2b) usa GMM sistêmico em 3.360 municípios, 2007–2016, e acha efeito "
          "significativo do crédito **indireto** do BNDES no PIB per capita, nenhum do **direto**, e efeitos maiores em municípios pequenos.", ""]
    L += comparacao_ehrl(t)
    L += ["", "### 6. Premissas, falhas e limites", "",
          "1. **ASSOCIAÇÃO.** O BNDES e os bancos emprestam mais onde já há projeto; os efeitos fixos tiram o nível de cada município e o choque "
          "de cada UF em cada ano, mas não isso.",
          f"2. **O direto está mal localizado.** {_br(100 * fora[DIRETO] / tot[DIRETO], 0)}% dele não tem município, e o que tem é o município "
          "registrado no desembolso (provavelmente a sede do cliente). Um efeito do direto onde a obra acontece pode não aparecer aqui. "
          "Por isso o nulo do direto pesa menos que o do indireto.",
          "3. **Desenho diferente da robustez municipal da T-11 (a)**, como pedido: efeito fixo de UF × ano (lá era de ano) e erro agrupado "
          "por município (lá o p principal era por UF). O p de decisão continua o bootstrap por UF.",
          "4. **Tratamento muito assimétrico:** o direto chega a mais de 2.000% do PIB num município-ano (uma obra grande num município pequeno). "
          "Não cortamos extremos porque isso seria um teste a mais, fora do registro.",
          "5. **Região:** Sul (3 UFs), Sudeste (4) e Centro-Oeste (4) quase não conseguem passar em Holm com bootstrap por UF (limite registrado antes).",
          "6. **Dois desfechos, 32 testes, Holm entre todos.** A família é só da T-39; não entra na família de 18 testes da D-025.",
          "7. Período 2006–2023 (defasagens desde 2002); PIB municipal pelo IPCA, R$ de 2024; emprego formal da RAIS (quebra em 2022–2023, D-013).", ""]
    return "\n".join(L)


def _tabela(t: pd.DataFrame) -> list[str]:
    L = ["| Grupo | Desfecho | Crédito | N | UFs | Efeito acumulado | IC 95% (EP por município) | p (EP por município) | p (EP por UF) | p (bootstrap por UF) | p (Holm) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in t.iterrows():
        marca = " ✔" if passa(r) else ""
        L.append(f"| {r['grupo']} | {NOME_Y[r['y']]} | {NOME_TIPO[r['tipo']]} | {_br(r['n'])} | {r['ufs']} | {_pct(r['b'])} | "
                 f"{_pct(r['ic_lo'])} a {_pct(r['ic_hi'])} | {_p(r['p_mun'])} | {_p(r['p_uf'])} | {_p(r['p_boot'])} | {_p(r['p_holm'])}{marca} |")
    L.append("")
    L.append("✔ = passa em Holm a 5% com sinal positivo.")
    return L


def comparacao_ehrl(t: pd.DataFrame) -> list[str]:
    a = t[(t["grupo"] == "Todos os municípios") & (t["y"] == "dlog_pib_real")].set_index("tipo")
    pq = t[(t["grupo"] == "Municípios pequenos")].set_index(["y", "tipo"])
    gr = t[(t["grupo"] == "Municípios grandes")].set_index(["y", "tipo"])
    ind_maior = a.loc[INDIRETO, "b"] > a.loc[DIRETO, "b"]
    pq_maior = pq.loc[("dlog_pib_real", INDIRETO), "b"] > gr.loc[("dlog_pib_real", INDIRETO), "b"]
    return [
        f"- **Onde concorda:** no PIB, o coeficiente do indireto ({_pct(a.loc[INDIRETO, 'b'])} por 1% do PIB) é "
        + (f"maior que o do direto ({_pct(a.loc[DIRETO, 'b'])})" if ind_maior else f"menor que o do direto ({_pct(a.loc[DIRETO, 'b'])})")
        + f"; sozinho, o indireto tem p {_p(a.loc[INDIRETO, 'p_boot'])}. "
        + ("A direção dos números é a mesma do estudo." if ind_maior else "A direção dos números não é a do estudo."),
        f"- **Onde não concorda:** com a régua de muitos testes, nenhum dos dois passa na amostra completa (Holm do indireto "
        f"{_p(a.loc[INDIRETO, 'p_holm'])}; do direto {_p(a.loc[DIRETO, 'p_holm'])}). E o indireto no PIB é "
        + ("maior nos municípios pequenos" if pq_maior else "maior nos municípios **grandes**")
        + f" ({_pct(pq.loc[('dlog_pib_real', INDIRETO), 'b'])} nos pequenos × {_pct(gr.loc[('dlog_pib_real', INDIRETO), 'b'])} nos grandes), "
        + ("como no estudo." if pq_maior else "o contrário do que o estudo acha."),
        "- **No emprego**, que o estudo não mede, nenhum dos dois tipos passa em Holm em nenhum grupo."
        if not t[(t["y"] == "dlog_emprego")].apply(passa, axis=1).any() else
        "- **No emprego**, que o estudo não mede, há testes que passam em Holm (ver tabela).",
        "- **Por que podem diferir:** eles usam GMM (que trata o crédito como endógeno com instrumentos internos), nível de PIB per capita e crédito "
        "per capita, 2007–2016; nós usamos efeitos fixos, crescimento e crédito em % do PIB, 2006–2023, e corrigimos para 32 testes. As magnitudes "
        "não são comparáveis diretamente (unidades diferentes); a comparação é de direção e de onde o efeito aparece.",
    ]


# ----------------------------------------------------------------------------- 6. figura
def figura(t: pd.DataFrame, info: dict | None, grupos: list[str] | None = None, nome: str = "slide_direto_indireto.png",
           chave: str = "dirind", pct_sem_mun: str | None = None):
    """Efeito acumulado do direto e do indireto, com IC 95%, por grupo; um painel por desfecho.

    O slide principal mostra só todos, pequenos e grandes (`grupos`); a versão com as regiões vai para o apêndice.
    `pct_sem_mun` substitui `info` quando o painel municipal não está na máquina (o número vem de `t39_resumo.json`).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.estilo import COR, aplica, br, registra_texto, salva
    from src.slides_figuras import OUT
    aplica()
    grupos = grupos or list(ONDE)
    curto = len(grupos) <= 3
    cor = {DIRETO: COR["destaque"], INDIRETO: COR["acento"]}
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.55) if curto else (10.5, 10.5 * 9 / 16), sharey=True)
    fig.subplots_adjust(left=0.17, right=0.98, top=0.82 if curto else 0.88, bottom=0.16 if curto else 0.12, wspace=0.08)
    y0 = np.arange(len(grupos))[::-1].astype(float)
    y0[3:] -= 0.5  # espaço entre porte e região
    y0[1:] -= 0.5  # espaço entre a amostra completa e o porte
    for ax, y in zip(axs, YS):
        d = t[t["y"] == y].set_index(["grupo", "tipo"])
        ax.axvline(0, color=COR["base"], lw=1)
        ax.axhspan(y0[0] - 0.45, y0[0] + 0.45, color=COR["plano"], lw=0, zorder=0)
        for k, tp in enumerate(TIPOS):
            yy = y0 + (0.17 if tp == DIRETO else -0.17)
            r = d.xs(tp, level="tipo").reindex(grupos)
            lw, s0 = (2.6, 70) if curto else (1.6, 34)
            ax.hlines(yy, 100 * r["ic_lo"], 100 * r["ic_hi"], color=cor[tp], lw=lw)
            ok = r.apply(passa, axis=1).to_numpy()
            ax.scatter(100 * r["b"][~ok], yy[~ok], s=s0, facecolor=COR["fundo"], edgecolor=cor[tp], lw=lw, zorder=3)
            if ok.any():
                ax.scatter(100 * r["b"][ok], yy[ok], s=s0 * 1.4, color=cor[tp], zorder=4)
                for xb, yb in zip(100 * r["b"][ok], yy[ok]):
                    ax.annotate("passa em Holm", (xb, yb), xytext=(0, 9), textcoords="offset points", ha="center", va="bottom",
                                fontsize=9, color=cor[tp], fontweight="semibold")
        ax.set_title(NOME_Y[y])
        ax.grid(axis="x")
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.1 if curto else 0.2))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v, 1) + "%"))
        ax.set_ylim(y0.min() - 0.6, y0.max() + 0.6)
    axs[0].set_yticks(y0, grupos, fontsize=12 if curto else 10.5)
    fig.supxlabel("efeito acumulado (no ano e nos quatro seguintes) por desembolso de 1% do PIB do município", x=0.575, y=0.02,
                  fontsize=10.5, color=COR["texto2"])
    from matplotlib.lines import Line2D
    alca = [Line2D([0], [0], color=cor[tp], lw=1.6, marker="o", markersize=6, markerfacecolor=COR["fundo"], markeredgewidth=1.6)
            for tp in TIPOS]
    alca.append(Line2D([0], [0], color=COR["texto2"], lw=0, marker="o", markersize=7))
    fig.legend(alca, [NOME_TIPO[tp] for tp in TIPOS] + ["ponto cheio = passa na correção de Holm"], loc="upper left",
               bbox_to_anchor=(0.17, 0.995), ncol=3, fontsize=10, handletextpad=0.4, columnspacing=1.6)
    if pct_sem_mun is None:
        pct_sem_mun = _br(100 * info["fora_por_tipo"][DIRETO] / info["total_por_tipo"][DIRETO], 0) + "%"
    recorte = ("Todos os municípios e por porte; as regiões estão no apêndice. " if curto else "")
    registra_texto(chave, titulo(t),
                   "Efeito acumulado (no ano e nos quatro seguintes) do crédito direto e do indireto automático, juntos na mesma regressão, "
                   "por município, 2006–2023; linhas = intervalo de 95% com o erro agrupado por município. Ponto cheio = passa na correção de Holm "
                   f"entre os {len(t)} testes (p de bootstrap por estado). " + recorte +
                   f"{pct_sem_mun} do crédito direto não tem município e fica fora. "
                   "Análise de associação, não causa.",
                   "BNDES (desembolsos mensais por produto e município), RAIS, IBGE (PIB dos Municípios, população 2006), IPCA. Cálculo do projeto.")
    return salva(fig, OUT / nome)


def resumo(t: pd.DataFrame, info: dict) -> dict:
    """Números para o bloco `dirind` do site (lidos por `src/site_numeros.py`)."""
    a = t[t["grupo"] == "Todos os municípios"].set_index(["y", "tipo"])
    out = {"testes": str(len(t)), "passam": str(int(t.apply(passa, axis=1).sum())),
           "direcao": "sim" if any(direcao(t).values()) else "não",
           "titulo": titulo(t),
           "direto_sem_mun_pct": _br(100 * info["fora_por_tipo"][DIRETO] / info["total_por_tipo"][DIRETO], 0) + "%",
           "indireto_sem_mun_pct": _br(100 * info["fora_por_tipo"][INDIRETO] / info["total_por_tipo"][INDIRETO], 0) + "%",
           "mediana_pop": _br(info["mediana_pop2006"], 0)}
    for y, ky in (("dlog_emprego", "emp"), ("dlog_pib_real", "pib")):
        for tp in TIPOS:
            r = a.loc[(y, tp)]
            out[f"{ky}_{tp}"] = {"efeito": _pct(r["b"]), "ic": f"{_pct(r['ic_lo'])} a {_pct(r['ic_hi'])}", "p": _p(r["p_boot"]),
                                 "holm": _p(r["p_holm"])}
    ok = t[t.apply(passa, axis=1)]
    out["lista_passam"] = "nenhum" if ok.empty else "; ".join(
        f"{NOME_TIPO[r['tipo']].lower()} no {NOME_Y[r['y']].replace('Emprego', 'emprego')} {ONDE[r['grupo']]} ({_pct(r['b'])}, Holm {_p(r['p_holm'])})"
        for _, r in ok.iterrows())
    gr = t[t["grupo"] == "Municípios grandes"].set_index(["y", "tipo"])
    pq = t[t["grupo"] == "Municípios pequenos"].set_index(["y", "tipo"])
    for nome, d in (("grandes", gr), ("pequenos", pq)):
        for y, ky in (("dlog_emprego", "emp"), ("dlog_pib_real", "pib")):
            for tp in TIPOS:
                r = d.loc[(y, tp)]
                out[f"{nome}_{ky}_{tp}"] = {"efeito": _pct(r["b"]), "p": _p(r["p_boot"]), "holm": _p(r["p_holm"])}
    return out


def tabela_site(t: pd.DataFrame) -> str:
    """Tabela curta para o relatório do site: todos os grupos, efeito e Holm, emprego e PIB, direto e indireto."""
    L = ["| Grupo de municípios | Emprego: direto | Emprego: indireto | PIB: direto | PIB: indireto |", "|---|---|---|---|---|"]
    for g in ONDE:
        d = t[t["grupo"] == g].set_index(["y", "tipo"])
        cel = []
        for y in YS:
            for tp in TIPOS:
                r = d.loc[(y, tp)]
                cel.append(f"{'**' if passa(r) else ''}{_pct(r['b'])}{'**' if passa(r) else ''} (Holm {_p(r['p_holm'])})")
        L.append(f"| {g} | " + " | ".join(cel) + " |")
    return ("\n".join(L) + "\n\n: Efeito acumulado por desembolso de 1% do PIB do município, com os dois tipos de crédito na mesma regressão, "
            f"2006–2023. Entre parênteses, o p corrigido por Holm entre os {len(t)} testes; em negrito, o que passa. "
            "Análise de associação, não causa. {.striped}\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reps", type=int, default=9999)
    ap.add_argument("--refazer", action="store_true", help="relê a base mensal do BNDES por produto e município")
    ap.add_argument("--so-relatorio", action="store_true", help="não reestima; reescreve a partir de t39_direto_indireto.csv")
    a = ap.parse_args(argv)
    if a.so_relatorio:
        t, dp = pd.read_csv(OUT_CSV), pd.read_csv(OUT_DEPARA)
        info = painel(False)[1]
    else:
        t, dp, info = roda(a.reps, a.refazer)
        t.to_csv(OUT_CSV, index=False, encoding="utf-8")
        dp.to_csv(OUT_DEPARA, index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(t, dp, info, a.reps), encoding="utf-8")
    (ROOT / "outputs" / "apresentacao" / "t39_resumo.json").write_text(json.dumps(resumo(t, info), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    print("figura:", figura(t, info, grupos=list(ONDE)[:3]))
    print("figura:", figura(t, info, nome="slide_direto_indireto_regioes.png", chave="dirind_reg"))
    print("título:", titulo(t))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
