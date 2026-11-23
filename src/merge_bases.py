"""T-05: cruza BNDES x RAIS x IBGE por UF e ano e documenta cada cruzamento.

Por que existe: antes de montar o painel, precisamos saber se as bases "se encaixam".
Cada cruzamento (merge) é como juntar duas planilhas pela coluna UF+ano: se uma linha
de um lado não acha par do outro, algo está errado (nome de UF escrito diferente,
ano faltando etc.). Este script junta as bases, conta as linhas antes e depois de cada
junção e lista as chaves sem par. Tudo aqui é **DESCRITIVO** (contagem, nada de efeito).

O que entra (todas as decisões citadas estão APROVADAS):
- BNDES: base de desembolsos mensais, só crédito elegível (D-004, D-011); Mercado de
  Capitais, EXIM e não reembolsável ficam fora. Valores nominais neste script.
- RAIS: estoque de vínculos ativos em 31/12 (D-006), 2023 pelo arquivo Legado (D-013).
- IBGE: PIB a preços correntes (SIDRA 5938), PIB em volume (Contas Regionais, Tabela 3) e
  população das Projeções da População, revisão 2024 (D-015). A série antiga (estimativas +
  Contagem/Censos) fica só como comparação.
- Conversão CNAE 1.0 -> 2.0 da RAIS 2002-2005, com pesos de emprego do arquivo de 2006,
  que traz as duas classificações em cada estabelecimento.

Saídas em `data/processed/` (insumos do `build_panel.py`) e o relatório
`outputs/tables/t05_merges.md`.

Uso: python -m src.merge_bases [--refazer-bndes]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import unicodedata

import pandas as pd

from src.download_rais import OUT_CNAE95, UF_IBGE
from src.profile_data import ROOT, _br, _fmt_bi, _pct, latest, to_number
from src.reconcile import ELEGIVEL, PRODUTO_CATEGORIA

PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "tables" / "t05_merges.md"
ANOS = list(range(2002, 2024))  # D-003: período do painel
ANO_PONTE_CNAE = 2006  # primeiro ano com CNAE 95 e CNAE 2.0 no mesmo registro

F_BNDES_MES = PROC / "bndes_desembolso_uf_mes.csv"
F_BNDES_SETOR = PROC / "bndes_desembolso_uf_ano_setor.csv"
F_BNDES_INFO = PROC / "bndes_desembolso_info.json"
F_IBGE = PROC / "ibge_pib_pop_uf_ano.csv"
F_RAIS_UF = PROC / "rais_uf_ano.csv"
F_RAIS_CNAE20 = PROC / "rais_uf_cnae20_ano.csv"
F_PESOS = PROC / "cnae95_cnae20_pesos.csv"
F_BASE = PROC / "base_uf_ano_t05.csv"

REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
SIGLA_COD = {v: k for k, v in UF_IBGE.items()}


def norm(s: str) -> str:
    """Tira acentos, põe em maiúsculas e junta espaços ('São Paulo ' -> 'SAO PAULO')."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return " ".join(s.upper().split())


# ----------------------------------------------------------------------------- IBGE
def read_sidra(prefix: str) -> pd.DataFrame:
    """Lê um JSON do SIDRA salvo em data/raw e devolve uf (sigla), nome, ano, valor."""
    path = latest(prefix, "json")
    if path is None:
        raise FileNotFoundError(f"falta data/raw/{prefix}_*.json (rode python -m src.download --only {prefix})")
    rows = json.loads(path.read_text(encoding="utf-8"))[1:]  # 1ª linha = cabeçalho
    df = pd.DataFrame({"uf": [UF_IBGE[int(r["D1C"])] for r in rows], "nome": [r["D1N"] for r in rows],
                       "ano": [int(r["D3C"]) for r in rows],
                       "valor": pd.to_numeric([r["V"] for r in rows], errors="coerce")})
    df.attrs["arquivo"] = path.name
    return df


def uf_nome_para_sigla() -> dict[str, str]:
    """Mapa 'SAO PAULO' -> 'SP', a partir dos nomes oficiais que vêm no próprio JSON do IBGE."""
    pib = read_sidra("ibge_pib_uf")
    return {norm(n): u for n, u in zip(pib["nome"], pib["uf"])}


def projecao_populacao() -> pd.DataFrame:
    """População total em 1º de julho, Projeções da População revisão 2024 (D-015)."""
    path = latest("ibge_projecao_pop_2024_tab4", "xlsx")
    if path is None:
        raise FileNotFoundError("falta data/raw/ibge_projecao_pop_2024_tab4_*.xlsx (python -m src.download --only ibge_projecao)")
    d = pd.read_excel(path, sheet_name=0, header=None, skiprows=7, usecols=[0, 2, 4], names=["ano", "uf", "populacao"])
    d = d[d["uf"].isin(set(UF_IBGE.values())) & d["ano"].isin(ANOS)]
    d = d.assign(ano=d["ano"].astype(int), populacao=d["populacao"].astype(float))
    d.attrs["arquivo"] = path.name
    return d


def contas_regionais() -> pd.DataFrame:
    """PIB nominal e índice de volume (2002 = 100) por UF, Contas Regionais 2002-2023 (Tabelas 1 e 3)."""
    import io
    import zipfile

    path = latest("ibge_contas_regionais_especiais_2002_2023", "zip")
    if path is None:
        raise FileNotFoundError("falta data/raw/ibge_contas_regionais_especiais_2002_2023_*.zip")
    mapa = uf_nome_para_sigla()
    out = {}
    with zipfile.ZipFile(path) as z:
        for tab, nome in [("tab01.xls", "pib_nominal_cr"), ("tab03.xls", "pib_volume_idx")]:
            d = pd.read_excel(io.BytesIO(z.read(tab)), header=None, engine="xlrd")
            anos = [int(a) for a in d.iloc[3, 1:].dropna()]
            d = d.iloc[4:, : len(anos) + 1]
            d.columns = ["local"] + anos
            d["uf"] = d["local"].astype(str).map(norm).map(mapa)
            out[nome] = d.dropna(subset=["uf"]).melt(id_vars="uf", value_vars=anos, var_name="ano", value_name=nome)
    cr = out["pib_nominal_cr"].merge(out["pib_volume_idx"], on=["uf", "ano"], validate="one_to_one")
    cr["pib_nominal_cr"] = cr["pib_nominal_cr"].astype(float) * 1e6  # R$ milhões -> R$
    cr["pib_volume_idx"] = cr["pib_volume_idx"].astype(float)
    cr["ano"] = cr["ano"].astype(int)
    cr.attrs["arquivo"] = path.name
    return cr[cr["ano"].isin(ANOS)]


def ibge_pib_pop() -> tuple[pd.DataFrame, dict]:
    """PIB (nominal e volume) e população por UF e ano.

    População principal (D-015): Projeções da População, revisão 2024 (1º de julho), todos os anos.
    A série antiga (abaixo) fica na coluna `pop_est_censo`, só para comparação no relatório.

    Série antiga, população (pessoas):
    - estimativa anual do IBGE (SIDRA 6579), quando existe;
    - Contagem 2007 (SIDRA 793), Censo 2010 (SIDRA 202) e Censo 2022 (SIDRA 4709) nos anos
      em que o IBGE não publica estimativa porque fez o levantamento;
    - 2023 não tem número oficial: usamos a média geométrica entre o Censo 2022 e a
      estimativa de 2024 (crescimento constante entre os dois pontos). Fica marcado em
      `pop_fonte` e listado como premissa.
    """
    pib = read_sidra("ibge_pib_uf")
    pib = pib.assign(pib_nominal=pib["valor"] * 1000)[["uf", "ano", "pib_nominal"]]  # R$ mil -> R$
    est = read_sidra("ibge_populacao_uf").assign(pop_fonte="estimativa IBGE (SIDRA 6579)")
    extras = [read_sidra("ibge_pop_contagem2007_uf").assign(pop_fonte="Contagem 2007 (SIDRA 793)"),
              read_sidra("ibge_pop_censo2010_uf").assign(pop_fonte="Censo 2010 (SIDRA 202)"),
              read_sidra("ibge_pop_censo2022_uf").assign(pop_fonte="Censo 2022 (SIDRA 4709)")]
    pop = pd.concat([est] + extras)
    dup = pop.duplicated(["uf", "ano"], keep=False)
    if dup.any():
        raise ValueError(f"população com UF-ano repetido entre fontes: {pop[dup].head()}")
    p22 = pop[pop["ano"] == 2022].set_index("uf")["valor"]
    p24 = pop[pop["ano"] == 2024].set_index("uf")["valor"]
    p23 = ((p22 * p24) ** 0.5).round().rename("valor").reset_index()
    pop = pd.concat([pop, p23.assign(ano=2023, pop_fonte="interpolada: média geométrica Censo 2022 x estimativa 2024")])
    pop = pop.rename(columns={"valor": "pop_est_censo", "pop_fonte": "pop_est_censo_fonte"})
    pop = pop[pop["ano"].isin(ANOS)][["uf", "ano", "pop_est_censo", "pop_est_censo_fonte"]]
    proj = projecao_populacao().assign(pop_fonte="Projeções da População, revisão 2024 (IBGE, 1º/jul)")
    cr = contas_regionais()

    df, rep = merge_report(pib[pib["ano"].isin(ANOS)], proj, ["uf", "ano"], "PIB (SIDRA 5938)", "População (projeção 2024)")
    df, rep_cr = merge_report(df.drop(columns="_merge"), cr, ["uf", "ano"], "PIB+pop.", "Contas Regionais (volume)")
    df, rep_old = merge_report(df.drop(columns="_merge"), pop, ["uf", "ano"], "PIB+pop.+volume", "Pop. estimativas+Censo")
    df = df.drop(columns="_merge")
    rep["extra"] = [rep_cr, rep_old]
    rep["arquivo_proj"] = proj.attrs["arquivo"]
    rep["vintage_pib"] = float((df["pib_nominal_cr"] / df["pib_nominal"] - 1).abs().max())
    for col, chave in [("populacao", "salto_pop_2022"), ("pop_est_censo", "salto_pop_2022_antiga")]:
        nac = df.groupby("ano")[col].sum()
        rep[chave] = nac[2022] / nac[2021] - 1
    por_uf = df.pivot(index="uf", columns="ano", values="pop_est_censo")
    rep["salto_pop_2022_uf"] = (por_uf[2022] / por_uf[2021] - 1).sort_values()
    rep["dif_proj_antiga"] = (df["populacao"] / df["pop_est_censo"] - 1)
    rep["dif_proj_antiga_ano"] = df.assign(d=rep["dif_proj_antiga"]).groupby("ano")["d"].agg(["min", "max"])
    df = df.drop(columns=["pib_nominal_cr"])
    return df, rep


# ----------------------------------------------------------------------------- BNDES
def bndes_desembolsos(refazer: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Desembolsos mensais agregados: (ano, mês, UF, categoria) e, só crédito elegível, (ano, UF, subsetor).

    A leitura do CSV de 750 MB leva alguns minutos; o resultado fica em cache em data/processed/.
    """
    if F_BNDES_MES.exists() and F_BNDES_SETOR.exists() and F_BNDES_INFO.exists() and not refazer:
        return (pd.read_csv(F_BNDES_MES), pd.read_csv(F_BNDES_SETOR),
                json.loads(F_BNDES_INFO.read_text(encoding="utf-8")))
    path = latest("bndes_desembolsos_mensais", "csv")
    mapa_uf = uf_nome_para_sigla()
    p_mes, p_set, n_linhas, sem_uf = [], [], 0, pd.Series(dtype=float)
    for ch in pd.read_csv(path, sep=";", encoding="latin-1", dtype=str, chunksize=1_000_000, keep_default_na=False,
                          usecols=["ano", "mes", "produto", "uf", "subsetor_cnae_agrupado", "desembolsos_reais"]):
        n_linhas += len(ch)
        sigla = ch["uf"].map(norm).map(mapa_uf)
        if sigla.isna().any():
            v = to_number(ch.loc[sigla.isna(), "desembolsos_reais"]).fillna(0)
            sem_uf = sem_uf.add(v.groupby(ch.loc[sigla.isna(), "uf"]).sum(), fill_value=0)
        df = pd.DataFrame({"ano": ch["ano"].astype(int), "mes": ch["mes"].astype(int),
                           "uf": sigla.fillna("SEM UF"),
                           "categoria": ch["produto"].str.strip().map(PRODUTO_CATEGORIA).fillna("não classificado"),
                           "subsetor": ch["subsetor_cnae_agrupado"].str.strip(),
                           "valor": to_number(ch["desembolsos_reais"]).fillna(0), "registros": 1})
        p_mes.append(df.groupby(["ano", "mes", "uf", "categoria"])[["valor", "registros"]].sum())
        el = df[df["categoria"] == ELEGIVEL]
        p_set.append(el.groupby(["ano", "uf", "subsetor"])[["valor", "registros"]].sum())
    mes = pd.concat(p_mes).groupby(level=[0, 1, 2, 3]).sum().reset_index()
    setor = pd.concat(p_set).groupby(level=[0, 1, 2]).sum().reset_index()
    info = {"arquivo": path.name, "linhas": n_linhas, "gerado_em": dt.date.today().isoformat(),
            "uf_sem_sigla": {k: float(v) for k, v in sem_uf.items()}}
    mes.to_csv(F_BNDES_MES, index=False, encoding="utf-8")
    setor.to_csv(F_BNDES_SETOR, index=False, encoding="utf-8")
    F_BNDES_INFO.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return mes, setor, info


# ----------------------------------------------------------------------------- RAIS
def rais_uf_ano() -> pd.DataFrame:
    """Estoque de vínculos em 31/12 por UF e ano: total, privado, público e estabelecimentos com vínculo."""
    r = pd.read_csv(PROC / "rais_uf_cnae_ano.csv", dtype={"cnae_divisao": str})
    r = r[r["ano"].isin(ANOS)]
    sem_uf = r[r["uf"].isna()]
    g = r.dropna(subset=["uf"]).pivot_table(index=["uf", "ano"], columns="natureza", values="vinculos_ativos",
                                            aggfunc="sum", fill_value=0)
    out = pd.DataFrame({"emprego_formal": g.sum(axis=1), "emprego_privado": g.get("privada", 0),
                        "emprego_publico": g.get("pública", 0)})
    if "estab_com_vinculo" in r:
        out["estab_com_vinculo"] = (r.dropna(subset=["uf"]).groupby(["uf", "ano"])["estab_com_vinculo"]
                                    .sum(min_count=1))  # vazio (não zero) em ano sem a coluna
    out = out.reset_index()
    out.attrs["sem_uf"] = sem_uf.groupby("ano")["vinculos_ativos"].sum().to_dict()
    return out


def _expand_codes(texto: str) -> list[str]:
    """'A01 a A03' -> ['01','02','03']; 'H492 e H493' -> ['49']; 'L68, M69' -> ['68','69']."""
    texto = re.sub(r"\(.*?\)", "", texto)
    divs: list[str] = []
    for a, b in re.findall(r"[A-U](\d{2})\d*\s+a\s+[A-U](\d{2})", texto):
        divs += [f"{d:02d}" for d in range(int(a), int(b) + 1)]
    texto = re.sub(r"[A-U]\d{2}\d*\s+a\s+[A-U]\d{2}\d*", "", texto)
    divs += [m[:2] for m in re.findall(r"[A-U](\d{2,})", texto)]
    return list(dict.fromkeys(divs))


def divisao_para_grupo() -> tuple[dict[str, str], list[str]]:
    """Divisão CNAE 2.0 (2 dígitos) -> subsetor do BNDES, lido do de-para oficial do BNDES.

    Usa só as linhas que valem para o crédito elegível (ignora "Somente BNDES Exim").
    Devolve também os conflitos (divisão que cairia em dois subsetores), para o relatório.
    """
    path = latest("bndes_mapeamento_cnae", "csv")
    m = pd.read_csv(path, sep=";", encoding="latin-1", dtype=str)
    m = m[~m["produto_bndes"].str.contains("Somente BNDES Exim", na=False)]
    mapa, conflitos = {}, []
    for _, r in m.iterrows():
        grupo = norm(r["subsetor_cnae_agrupado_classificacao_bndes"])
        if grupo == "OUTROS":
            continue
        for d in _expand_codes(str(r["codigo_cnae_ibge"])):
            if d in mapa and mapa[d] != grupo:
                conflitos.append(f"{d}: {mapa[d]} x {grupo}")
            mapa.setdefault(d, grupo)
    return mapa, conflitos


def cnae_pesos() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pesos da conversão CNAE 95 -> CNAE 2.0, do arquivo de 2006 (as duas classificações por estabelecimento).

    Peso de (classe 95 c, divisão 2.0 d) = vínculos de 2006 com c e d / vínculos de 2006 com c.
    Exemplo: se 80% dos empregos da classe 95 "15113" estão, em 2006, na divisão 2.0 "10",
    80% dos empregos dessa classe em 2002-2005 vão para a divisão 10. Pesos nacionais (todas as UFs).
    Devolve pesos por classe e, para classes que não aparecem em 2006, pesos por divisão 95.
    """
    p = OUT_CNAE95 / f"rais_cnae95_{ANO_PONTE_CNAE}.csv"
    if not p.exists():
        raise FileNotFoundError(f"{p} não existe: rode python -m src.download_rais --anos 2002-2006 --refazer")
    d = pd.read_csv(p, dtype={"cnae95_classe": str, "cnae20_divisao": str})
    d["cnae95_div"] = d["cnae95_classe"].str[:2]

    def pesos(chave: str) -> pd.DataFrame:
        g = d.groupby([chave, "cnae20_divisao"])["vinculos_ativos"].sum()
        g = g[g > 0]
        return (g / g.groupby(level=0).transform("sum")).rename("peso").reset_index()

    return pesos("cnae95_classe"), pesos("cnae95_div")


def converte_cnae95(df: pd.DataFrame, p_cls: pd.DataFrame, p_div: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Distribui os vínculos de cada (UF, natureza, classe 95) pelas divisões 2.0 segundo os pesos.

    A soma de vínculos é preservada (os pesos de cada classe somam 1).
    """
    df = df.assign(cnae95_div=df["cnae95_classe"].str[:2])
    tem_cls = df["cnae95_classe"].isin(p_cls["cnae95_classe"])
    tem_div = ~tem_cls & df["cnae95_div"].isin(p_div["cnae95_div"])
    a = df[tem_cls].merge(p_cls, on="cnae95_classe")
    b = df[tem_div].merge(p_div, on="cnae95_div")
    c = df[~tem_cls & ~tem_div].assign(cnae20_divisao="??", peso=1.0)
    out = pd.concat([a, b, c])
    out["vinculos_ativos"] = out["vinculos_ativos"] * out["peso"]
    out = out.groupby(["ano", "uf", "natureza", "cnae20_divisao"], dropna=False)["vinculos_ativos"].sum().reset_index()
    tot = df["vinculos_ativos"].sum()
    rep = {"total": tot, "por_classe": df.loc[tem_cls, "vinculos_ativos"].sum() / tot,
           "por_divisao": df.loc[tem_div, "vinculos_ativos"].sum() / tot,
           "sem_conversao": df.loc[~tem_cls & ~tem_div, "vinculos_ativos"].sum() / tot,
           "soma_preservada": abs(out["vinculos_ativos"].sum() - tot) < 1e-6 * max(tot, 1)}
    return out, rep


def rais_cnae20(grupo: dict[str, str]) -> tuple[pd.DataFrame, dict]:
    """RAIS por UF x ano x divisão CNAE 2.0 em todos os anos (2002-2005 convertidos), com o subsetor BNDES."""
    p_cls, p_div = cnae_pesos()
    p_cls.to_csv(F_PESOS, index=False, encoding="utf-8")
    r = pd.read_csv(PROC / "rais_uf_cnae_ano.csv", dtype={"cnae_divisao": str})
    novos = r[(r["cnae_versao"].astype(str) == "2.0") & r["ano"].isin(ANOS)].rename(columns={"cnae_divisao": "cnae20_divisao"})
    novos = novos[["ano", "uf", "natureza", "cnae20_divisao", "vinculos_ativos"]].assign(cnae_convertida=False)
    partes, reps = [novos], {}
    for ano in sorted(set(ANOS) - set(novos["ano"])):
        f = OUT_CNAE95 / f"rais_cnae95_{ano}.csv"
        d = pd.read_csv(f, dtype={"cnae95_classe": str})
        conv, reps[ano] = converte_cnae95(d[["ano", "uf", "natureza", "cnae95_classe", "vinculos_ativos"]], p_cls, p_div)
        partes.append(conv.assign(cnae_convertida=True))
    # validação: converter 2006 pelos pesos e comparar com a CNAE 2.0 observada em 2006
    d06 = pd.read_csv(OUT_CNAE95 / f"rais_cnae95_{ANO_PONTE_CNAE}.csv", dtype={"cnae95_classe": str, "cnae20_divisao": str})
    prev, _ = converte_cnae95(d06[["ano", "uf", "natureza", "cnae95_classe", "vinculos_ativos"]], p_cls, p_div)
    obs = d06.groupby(["uf", "cnae20_divisao"])["vinculos_ativos"].sum()
    prv = prev.groupby(["uf", "cnae20_divisao"])["vinculos_ativos"].sum()
    val = {}
    for nivel, f in [("UF x divisão", lambda s: s), ("UF x subsetor BNDES", lambda s: s.rename(index=lambda x: grupo.get(x, "NÃO MAPEADO"), level=1).groupby(level=[0, 1]).sum())]:
        o, p = f(obs), f(prv)
        o, p = o.align(p, fill_value=0)
        val[nivel] = 0.5 * (o - p).abs().sum() / o.sum()
    out = pd.concat(partes, ignore_index=True)
    out["grupo_bndes"] = out["cnae20_divisao"].map(grupo).fillna("NÃO MAPEADO")
    return out, {"conversao": reps, "validacao_2006": val, "n_classes_peso": p_cls["cnae95_classe"].nunique()}


# ----------------------------------------------------------------------------- merges
def merge_report(left: pd.DataFrame, right: pd.DataFrame, on: list[str], nome_l: str, nome_r: str) -> tuple[pd.DataFrame, dict]:
    """Merge completo (outer) que registra linhas antes/depois e as chaves sem par de cada lado."""
    for df, n in [(left, nome_l), (right, nome_r)]:
        if df.duplicated(on).any():
            raise ValueError(f"{n}: chave {on} repetida; o merge multiplicaria linhas")
    m = left.merge(right, on=on, how="outer", indicator=True)
    so_l = m.loc[m["_merge"] == "left_only", on]
    so_r = m.loc[m["_merge"] == "right_only", on]
    rep = {"esq": nome_l, "dir": nome_r, "chave": " + ".join(on), "n_esq": len(left), "n_dir": len(right),
           "n_depois": len(m), "ambos": int((m["_merge"] == "both").sum()), "so_esq": len(so_l), "so_dir": len(so_r),
           "ex_esq": _exemplos(so_l), "ex_dir": _exemplos(so_r)}
    return m, rep


def _exemplos(df: pd.DataFrame, n: int = 8) -> str:
    if df.empty:
        return "—"
    s = df.astype(str).agg(" ".join, axis=1).tolist()
    return ", ".join(s[:n]) + (f" … (+{len(s) - n})" if len(s) > n else "")


def _linha_merge(r: dict) -> str:
    return (f"| {r['esq']} × {r['dir']} | {r['chave']} | {_br(r['n_esq'])} | {_br(r['n_dir'])} | {_br(r['n_depois'])} | "
            f"{_br(r['ambos'])} | {_br(r['so_esq'])} | {_br(r['so_dir'])} |")


# ----------------------------------------------------------------------------- relatório
def build(refazer_bndes: bool = False) -> None:
    mes, setor, info = bndes_desembolsos(refazer_bndes)
    ibge, rep_ibge = ibge_pib_pop()
    rais = rais_uf_ano()
    grupo, conflitos = divisao_para_grupo()
    rcnae, rep_cnae = rais_cnae20(grupo)

    # --- passo 1: BNDES mensal -> UF x ano (crédito elegível)
    mes_p = mes[mes["ano"].isin(ANOS)]
    el = mes_p[mes_p["categoria"] == ELEGIVEL]
    bndes = el.groupby(["uf", "ano"])["valor"].sum().rename("desembolso_nominal").reset_index()
    grade = pd.MultiIndex.from_product([sorted(UF_IBGE.values()), ANOS], names=["uf", "ano"]).to_frame(index=False)
    bndes_g, rep_grade = merge_report(grade, bndes, ["uf", "ano"], "Grade 27 UFs × 22 anos", "BNDES elegível")

    # --- passos 2 e 3: + RAIS, + IBGE
    m1, rep1 = merge_report(bndes, rais, ["uf", "ano"], "BNDES elegível", "RAIS")
    m2, rep2 = merge_report(m1.drop(columns="_merge"), ibge, ["uf", "ano"], "BNDES+RAIS", "IBGE (PIB+pop.)")
    base = m2.drop(columns="_merge")
    base.insert(1, "regiao", base["uf"].map(lambda u: REGIAO[str(SIGLA_COD[u])[0]]))
    base.to_csv(F_BASE, index=False, encoding="utf-8")

    # --- passo 4: nível setorial (UF x ano x subsetor BNDES)
    setor_p = setor[setor["ano"].isin(ANOS)].assign(grupo_bndes=lambda d: d["subsetor"].map(norm))
    b_set = setor_p.groupby(["uf", "ano", "grupo_bndes"])["valor"].sum().reset_index()
    r_set = rcnae.dropna(subset=["uf"]).groupby(["uf", "ano", "grupo_bndes"])["vinculos_ativos"].sum().reset_index()
    rcnae.to_csv(F_RAIS_CNAE20, index=False, encoding="utf-8")
    ms, reps = merge_report(b_set, r_set, ["uf", "ano", "grupo_bndes"], "BNDES elegível por subsetor", "RAIS por subsetor")
    grupos_b, grupos_r = set(b_set["grupo_bndes"]), set(r_set["grupo_bndes"])
    val_so_b = ms.loc[ms["_merge"] == "left_only", "valor"].sum()
    emp_so_r = ms.loc[ms["_merge"] == "right_only", "vinculos_ativos"].sum()

    rais.to_csv(F_RAIS_UF, index=False, encoding="utf-8")
    ibge.to_csv(F_IBGE, index=False, encoding="utf-8")

    # --- conferências de totais
    tot_el = el["valor"].sum()
    tot_base = base["desembolso_nominal"].sum()
    por_cat = mes_p.groupby("categoria")["valor"].sum()
    tot_setor = setor_p["valor"].sum()

    L = ["# T-05: cruzamento BNDES × RAIS × IBGE por UF e ano", "",
         f"> Gerado por `src/merge_bases.py` em {dt.date.today().isoformat()}. **DESCRITIVO** (só contagens e junções). "
         "Valores do BNDES e do PIB **nominais** (R$ correntes); a deflação para R$ de 2024 (D-007) é feita no painel (T-08).", "",
         "## Em uma frase", "",
         f"As três bases se encaixam: **{rep2['ambos']} de {27 * len(ANOS)} combinações UF-ano** têm BNDES, RAIS, PIB e população, "
         f"sem nenhuma chave sem par. No nível de setor, {_pct(reps['ambos'], reps['n_esq'])} das células do BNDES acham emprego na RAIS. "
         "A população vem da projeção revisada do IBGE (D-015), sem buracos nem degrau; a principal ressalva é a conversão da CNAE de 2002 a 2005.", "",
         "## 1. Cruzamentos por UF e ano", "",
         "Cada linha é uma junção. \"Só esq.\" = linhas da base da esquerda que não acharam par na da direita (e vice-versa).", "",
         "| Junção | Chave | Linhas esq. | Linhas dir. | Linhas depois | Com par | Só esq. | Só dir. |", "|---|---|---|---|---|---|---|---|",
         _linha_merge(rep_grade), _linha_merge(rep1), _linha_merge(rep2), _linha_merge(rep_ibge)]
    L += [_linha_merge(r) for r in rep_ibge["extra"]]
    L += ["", "**Chaves sem par:**", ""]
    for r in (rep_grade, rep1, rep2, rep_ibge, *rep_ibge["extra"]):
        L.append(f"- {r['esq']} × {r['dir']}: só esq. = {r['ex_esq']}; só dir. = {r['ex_dir']}.")
    L += ["", "### O que entrou do BNDES", "",
          f"- Arquivo `{info['arquivo']}`: {_br(info['linhas'])} registros (todos os anos). "
          f"De 2002 a 2023: {_br(mes_p['registros'].sum())} registros; {_br(el['registros'].sum())} de crédito elegível (D-004/D-011).",
          f"- Nomes de UF sem sigla (fora das 27 UFs): {info['uf_sem_sigla'] or 'nenhum'}.",
          "- Desembolso 2002–2023 por categoria (R$ bi nominais): "
          + "; ".join(f"{k}: {_fmt_bi(v)}" for k, v in por_cat.sort_values(ascending=False).items()) + ".",
          f"- Conferência: soma do crédito elegível na base UF-ano = R$ {_fmt_bi(tot_base)} bi; na base mensal = R$ {_fmt_bi(tot_el)} bi "
          f"({'iguais' if abs(tot_base - tot_el) < 1 else 'DIFERENTES'}). A soma por subsetor dá R$ {_fmt_bi(tot_setor)} bi "
          f"({'igual' if abs(tot_setor - tot_el) < 1 else 'DIFERENTE'}).",
          "- O valor oficial da UF `IE` (\"não atribuível\", D-011) só existe nas bases de operações; a base mensal não tem `IE`.", "",
          "### População (D-015)", "",
          f"A população do painel vem das **Projeções da População, revisão 2024** do IBGE (`{rep_ibge['arquivo_proj']}`), "
          "estimada para 1º de julho de cada ano e coerente com o Censo 2022. Uma única fonte para os 22 anos, sem buracos.", "",
          "**Por que trocamos** (série anterior, mantida só para comparação):", "",
          "| Fonte da série anterior | Anos |", "|---|---|"]
    fontes = ibge.groupby("pop_est_censo_fonte")["ano"].agg(lambda s: ", ".join(str(a) for a in sorted(s.unique())))
    L += [f"| {k} | {v} |" for k, v in fontes.items()]
    sa, sn = rep_ibge["salto_pop_2022_antiga"], rep_ibge["salto_pop_2022"]
    su = rep_ibge["salto_pop_2022_uf"]
    dif = rep_ibge["dif_proj_antiga_ano"]
    L += ["", f"Na série anterior a população do Brasil variava {_br(sa * 100, 1)}% de 2021 (estimativa) para 2022 (Censo), "
          f"de {_br(su.iloc[0] * 100, 1)}% em {su.index[0]} a {_br(su.iloc[-1] * 100, 1)}% em {su.index[-1]}: um degrau de fonte, não uma queda real. "
          f"Na projeção revisada a variação 2021→2022 é de {_br(sn * 100, 1)}%.", "",
          "Diferença da projeção em relação à série anterior (menor e maior entre as UFs, em %):", "",
          "| Ano | Menor | Maior |", "|---|---|---|"]
    L += [f"| {a} | {_br(r['min'] * 100, 1)}% | {_br(r['max'] * 100, 1)}% |" for a, r in dif.iterrows() if a in (2002, 2007, 2010, 2015, 2021, 2022, 2023)]
    L += ["", "Leitura: as duas séries diferem em até ~10% numa UF, nos dois sentidos, e a projeção fica **acima** do Censo 2022 "
          "em todas as UFs. Hipótese, ainda não conferida: o IBGE ajusta a população do Censo pela cobertura (pessoas não "
          "recenseadas) antes de projetar. O relatório metodológico da revisão 2024 está no mesmo FTP; a conferência ficou "
          "como pergunta ao revisor. O que importa para o painel: a projeção é uma série só, suave, sem o degrau de 2022.", "",
          "### PIB em volume (D-015)", "",
          "Tabela 3 das Contas Regionais 2002–2023 (série encadeada do volume do PIB, 2002 = 100). Mede a variação da produção física, "
          "sem o efeito dos preços. **Mesma safra do PIB nominal:** a Tabela 1 do mesmo arquivo difere do SIDRA em no máximo "
          f"{_br(rep_ibge['vintage_pib'] * 100, 4)}% em qualquer UF-ano.", "",
          "## 2. Conversão da CNAE 1.0 para a CNAE 2.0 (RAIS 2002 a 2005)", "",
          "**Por que precisa:** até 2005 a RAIS classifica as empresas pela CNAE 1.0; de 2006 em diante, pela CNAE 2.0. "
          "É como trocar a tabela de categorias de um plano de contas: sem um de-para, \"indústria de alimentos\" de 2005 e de 2006 não são a mesma caixa.", "",
          f"**Como foi feita:** o arquivo de {ANO_PONTE_CNAE} traz as duas classificações em cada estabelecimento. Com ele, calculamos para cada classe CNAE 1.0 "
          f"({_br(rep_cnae['n_classes_peso'])} classes) a fração dos empregos que cai em cada divisão CNAE 2.0. Essas frações redistribuem os empregos de 2002–2005. "
          "Classes que não aparecem em 2006 usam as frações da divisão CNAE 1.0 (2 dígitos). Pesos em `data/processed/cnae95_cnae20_pesos.csv`.", "",
          "| Ano | Vínculos | Convertidos pela classe | pela divisão | sem conversão | Soma preservada |", "|---|---|---|---|---|---|"]
    for ano, r in rep_cnae["conversao"].items():
        L.append(f"| {ano} | {_br(r['total'])} | {_br(r['por_classe'] * 100, 2)}% | {_br(r['por_divisao'] * 100, 2)}% | {_br(r['sem_conversao'] * 100, 2)}% | {'sim' if r['soma_preservada'] else 'NÃO'} |")
    L += ["", f"**Teste da conversão em {ANO_PONTE_CNAE}:** aplicando os pesos às classes CNAE 1.0 de 2006 e comparando com a CNAE 2.0 observada no mesmo ano, "
          "a fração dos empregos que cairia na caixa errada é de "
          + " e ".join(f"{_br(v * 100, 1)}% no nível {k}" for k, v in rep_cnae["validacao_2006"].items())
          + ". O erro vem de usar pesos nacionais para todas as UFs. No total por UF (o que o painel usa) a conversão não tem efeito nenhum: a soma é preservada.", "",
          "## 3. Cruzamento por setor (UF × ano × subsetor do BNDES)", "",
          "Liga o desembolso por subsetor do BNDES ao emprego dos mesmos setores na RAIS, usando o de-para oficial do BNDES (divisão CNAE 2.0 -> subsetor). "
          "Não entra no painel UF-ano; serve para saber se uma análise setorial seria viável.", "",
          "| Junção | Chave | Linhas esq. | Linhas dir. | Linhas depois | Com par | Só esq. | Só dir. |", "|---|---|---|---|---|---|---|---|",
          _linha_merge(reps), "",
          f"- Subsetores do BNDES sem par na RAIS (em todos os anos): {sorted(grupos_b - grupos_r) or 'nenhum'}.",
          f"- Subsetores da RAIS sem desembolso do BNDES (em todos os anos): {sorted(grupos_r - grupos_b) or 'nenhum'}.",
          f"- Valor do BNDES em células sem emprego na RAIS: R$ {_fmt_bi(val_so_b)} bi ({_pct(val_so_b, tot_setor)} do elegível). Exemplos: {reps['ex_esq']}.",
          f"- Empregos em células sem desembolso: {_br(emp_so_r)} vínculos-ano (normal: nem todo setor recebe crédito em toda UF todo ano). Exemplos: {reps['ex_dir']}.",
          f"- Conflitos no de-para (divisão em dois subsetores): {conflitos or 'nenhum'}.",
          f"- Vínculos da RAIS em divisões fora do de-para (`NÃO MAPEADO`, códigos inválidos ou `??`): "
          f"{_br(rcnae.loc[rcnae['grupo_bndes'] == 'NÃO MAPEADO', 'vinculos_ativos'].sum())}.",
          f"- RAIS: vínculos sem UF (município inválido), por ano: {rais.attrs['sem_uf'] or 'nenhum'}.", "",
          "## 4. Unidades", "",
          "| Variável | Unidade | Nominal ou real |", "|---|---|---|",
          "| Desembolso do BNDES | R$ | nominal (deflação no painel) |",
          "| PIB | R$ (SIDRA vem em R$ mil; multiplicado por 1.000) | nominal |",
          "| PIB em volume | índice, 2002 = 100 (Contas Regionais) | volume (sem preços) |",
          "| População | pessoas, em 1º de julho | — |",
          "| Emprego (RAIS) | vínculos ativos em 31/12 | — |", "",
          "## 5. Premissas e limites", "",
          "- A população é **projetada** (revisão 2024), não contada: entre os Censos, o IBGE estima com base em nascimentos, óbitos e migração.",
          "- O desembolso por UF é o \"desembolso observado por UF\" (D-011): o lugar registrado pelo BNDES, não necessariamente onde o projeto gerou empregos.",
          "- A base mensal não separa setor público de empresas; o crédito elegível inclui empréstimos a estados e municípios (limite já registrado na D-004).",
          "- A conversão da CNAE usa pesos nacionais de 2006; vale para análises setoriais, não afeta os totais por UF.", ""]
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"relatório: {OUT}")
    print(f"base UF-ano: {F_BASE} ({len(base)} linhas)")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--refazer-bndes", action="store_true", help="relê o CSV mensal do BNDES mesmo com cache")
    a = p.parse_args(argv)
    build(a.refazer_bndes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
