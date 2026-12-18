"""T-14/T-15: números, tabelas e figuras do site e da apresentação, lidos dos resultados.

Por que existe: o relatório, o site e os slides (Quarto, D-008) citam dezenas de números.
Digitá-los à mão é o jeito mais fácil de errar ou de deixar um número velho depois de
refazer uma análise. Este script lê as tabelas geradas pelo pipeline e escreve:

- `site/_variables.yml`: cada número, já no formato brasileiro, usado no texto como
  `{{< var h1.efeito >}}` (atalho de variáveis do Quarto);
- `site/_gerado/*.md`: tabelas curtas, incluídas nas páginas com `{{< include >}}`;
- `site/figuras/`: cópia das figuras de `outputs/figures/` (o site só publica o que está dentro de `site/`).

Rode de novo sempre que um resultado mudar. Depois: `quarto render site`.

Insumos: `outputs/tables/` (t10, t11, t12, t25, t31, t32, t35, t36, t37, t38, t39, t40, t41) e `data/processed/painel_uf_ano.csv`.
Uso: python -m src.site_numeros
"""

from __future__ import annotations

import datetime as dt
import shutil

import numpy as np
import pandas as pd

from src.profile_data import ROOT, _br

TAB = ROOT / "outputs" / "tables"
FIG = ROOT / "outputs" / "figures"
SITE = ROOT / "site"
GER = SITE / "_gerado"
FIGS_SITE = ("t09_desembolso_pc_uf.png", "t09_desembolso_x_emprego.png", "t10_estudo_evento.png", "t12_subsidio_ano.png",
             "t25_coeficientes.png", "t25_desembolso_eras.png", "t25_evento_psi.png", "t31_mapa_uf.png")


def pct(b: float, dec: int = 2) -> str:
    """Coeficiente em log -> texto em %, com sinal (0,0019 -> '+0,19%')."""
    return ("+" if b >= 0 else "−") + _br(abs(100 * b), dec) + "%"


def p(x: float) -> str:
    return "< 0,001" if x < 0.001 else _br(x, 3)


def bi(x: float, dec: int = 0) -> str:
    return ("−" if x < 0 else "") + "R$ " + _br(abs(x), dec) + " bi"


# ----------------------------------------------------------------------------- leitura
def familia() -> pd.DataFrame:
    t = pd.read_csv(TAB / "t25_coeficientes.csv")
    return t[t["tipo"] == "familia_holm"].set_index("id")


def h6_regioes() -> pd.Series:
    t = pd.read_csv(TAB / "t25_coeficientes.csv")
    h = t[(t["tipo"] == "hipotese") & t["id"].str.startswith("H6:reg_")].set_index("variavel")
    return h["b"]


def custo() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    man = t[t["tabela"] == "manchete_2011_2023"].set_index("grupo")
    per = t[t["tabela"] == "manchete_periodos"].set_index("grupo")
    uf = t[t["tabela"] == "ranking_uf"].set_index("grupo")
    return man, per, uf


# ----------------------------------------------------------------------------- variáveis
def variaveis() -> dict:
    f = familia()
    rob = pd.read_csv(TAB / "t11_robustez.csv")
    man, per, uf = custo()
    t12 = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    mud = t12[t12["tabela"] == "mudanca_t12b"].set_index("grupo")
    cal = t12[t12["tabela"] == "calibracao"].set_index("grupo")
    reg = pd.read_csv(TAB / "t31_regioes.csv").set_index("reg")
    painel = pd.read_csv(ROOT / "data" / "processed" / "painel_uf_ano.csv")
    r6 = h6_regioes()
    d06 = painel[painel["ano"] >= 2006]

    def linha(i: str) -> dict:
        r = f.loc[i]
        return {"efeito": pct(r["b"]), "p": p(r["p_boot"]), "holm": p(r["p_holm"]),
                "ic": f"{pct(r['ic_lo'])} a {pct(r['ic_hi'])}"}  # R-01: IC 95% (EP agrupado, t com 26 g.l.)

    rb = rob[rob["id"] != "principal"]
    princ_ys = rb["y"].isin(["dlog_emprego", "dlog_pib_real"])
    mun = rob[rob["id"] == "a1"].set_index("y")
    ops = rob[rob["id"].isin(["b1", "b2"]) & (rob["y"] == "dlog_pib_volume")]
    dp = man.loc["DPMFi (principal)"]
    uf_pc = uf.sort_values("pc_dpmfi", ascending=False)
    t10 = pd.read_csv(TAB / "t10_coeficientes.csv")
    es = t10[(t10["modelo"] == "estudo_evento") & (t10["fim"] == 2023) & (~t10["regiao_ano"].astype(bool))]
    fs = es[es["y"] == "ln_desembolso_real"].iloc[0]
    v = {
        "gerado": dt.date.today().strftime("%d/%m/%Y"),
        "tlp": {"primeiro_estagio": pct(fs["media_pos"], 1), "p": p(fs["media_pos_p"]), "p_pre": p(fs["p_pre_conjunto"])},
        "painel": {"ufs": str(painel["uf"].nunique()), "anos": f"{painel['ano'].min()}–{painel['ano'].max()}", "n": _br(len(painel)),
                   "desembolso_nominal": bi(painel["desembolso_nominal"].sum() / 1e9),
                   "desembolso_real": bi(painel["desembolso_real"].sum() / 1e9),
                   "emprego_2023": _br(painel.loc[painel["ano"] == 2023, "emprego_formal"].sum() / 1e6, 1) + " milhões",
                   "desemb_pib_medio": _br(d06["desemb_pct_pib"].mean(), 1) + "%"},
        "h1": linha("H1-pib"), "h2": linha("H2-pib"), "h2vol": linha("H2-vol"),
        "h4": linha("H4"), "h5": linha("H5-ipca"), "h5sal": linha("H5-sal"), "h7mpme": linha("H7-mpme"), "h7grande": linha("H7-grande"), "h8": linha("H8"),
        "h6": {"p_regiao": p(f.loc["H6:regiao", "p_boot"]), "holm_regiao": p(f.loc["H6:regiao", "p_holm"]),
               "sul": pct(np.exp(r6["reg_Sul"]) - 1, 0), "nordeste": pct(np.exp(r6["reg_Nordeste"]) - 1, 0),
               "norte": pct(np.exp(r6["reg_Norte"]) - 1, 0), "p_cresc_pib": p(f.loc["H6:cresc_pib_3a", "p_boot"]),
               "holm_cresc_pib": p(f.loc["H6:cresc_pib_3a", "p_holm"])},
        "psi": {"desembolso": pct(f.loc["PSI:ln_desembolso_real", "b"], 0), "holm": p(f.loc["PSI:ln_desembolso_real", "p_holm"])},
        "holm": {"testes": str(len(f))},
        "rob": {"testes_principais": str(int(princ_ys.sum())),
                "mudam_principais": str(int(rb[princ_ys]["p_boot"].lt(0.05).sum())),
                "mun_emprego": pct(mun.loc["dlog_emprego", "b"]), "mun_emprego_p": p(mun.loc["dlog_emprego", "p_boot"]),
                "mun_pib": pct(mun.loc["dlog_pib_real", "b"]), "mun_pib_p": p(mun.loc["dlog_pib_real", "p_boot"]),
                "municipios": _br(mun["municipios"].iloc[0]),
                "vol_ops_p": f"{p(ops['p_boot'].min())} a {p(ops['p_boot'].max())}"},
        "custo": {"total": bi(dp["subs_dpmfi_bi"]), "pct": _br(dp["taxa_subs_dpmfi_pct"], 1) + "%",
                  "valor": bi(dp["valor_bi"]), "selic": bi(dp["subs_selic_bi"]), "ntnb": bi(dp["subs_ntnb_bi"]),
                  "ate2017": bi(per.loc["2011-2017", "subs_dpmfi_bi"]), "desde2018": bi(per.loc["2018-2023", "subs_dpmfi_bi"]),
                  "semspread": bi(dp["semspread_dpmfi_bi"]),
                  "taxa_contrato": _br(dp["taxa_contrato_dpmfi_aa"], 1) + "%", "custo_tesouro": _br(dp["bench_dpmfi_aa"], 1) + "%",
                  "uf1": uf_pc.index[0], "uf1_pc": "R$ " + _br(uf_pc["pc_dpmfi"].iloc[0]),
                  "uf2": uf_pc.index[1], "uf2_pc": "R$ " + _br(uf_pc["pc_dpmfi"].iloc[1]),
                  # T-12b (D-027): o que mudou e a calibração contra o Boletim do Tesouro
                  "anterior": bi(mud.loc["2011-2023 DPMFi (principal)", "anterior_bi"]),
                  "efeito_soma": bi(mud.loc["2011-2023 DPMFi (principal)", "efeito_soma_bi"]),
                  "efeito_tj462": bi(mud.loc["2011-2023 DPMFi (principal)", "efeito_tj462_bi"]),
                  "oficial": bi(cal.loc["2011-2023", "oficial_implicito_bi"]),
                  "oficial_ate2017": bi(cal.loc["2011-2017", "oficial_implicito_bi"]),
                  "oficial_desde2018": bi(cal.loc["2018-2023", "oficial_implicito_bi"])},
        "regiao": {r: {"cred_pc": "R$ " + _br(reg.loc[r, "cred_pc"]), "share": _br(reg.loc[r, "share"], 0) + "%",
                       "share_pop": _br(reg.loc[r, "share_pop"], 0) + "%"} for r in reg.index},
    }
    v["regiao"] = {k.lower().replace("-", "_"): x for k, x in v["regiao"].items()}
    return v


def prescritivo_vars() -> dict:
    """Números da T-35 (D-029) para o site: políticas de alocação e fatias por região."""
    r = pd.read_csv(TAB / "t35_prescritivo.csv")
    pol = {"hoje": "Hoje (observado)", "pop": "Siga a população", "piso_hab": "Menor custo, piso por habitante",
           "piso_reg": "Menor custo, piso por região"}
    sit = r["sit::Menor custo, piso por habitante"].str.startswith("piso acima")
    out = {"vence": lista(r.loc[sit, "uf"].tolist()), "n_vence": str(int(sit.sum()))}  # R-16: onde o piso passa do teto da banda
    sub_hoje = r["subsidio"].sum()
    for k, nome in pol.items():
        sub = (r[f"subsidio::{nome}"]).sum()
        pc = r[f"pc::{nome}"]
        out[k] = {"subsidio": bi(sub / 1e9), "economia": bi((sub_hoje - sub) / 1e9),
                  "razao": _br(pc.max() / pc.min(), 0),
                  "nordeste": _br(r.loc[r["regiao"] == "Nordeste", f"credito::{nome}"].sum() / r[f"credito::{nome}"].sum() * 100, 0) + "%",
                  "sul": _br(r.loc[r["regiao"] == "Sul", f"credito::{nome}"].sum() / r[f"credito::{nome}"].sum() * 100, 0) + "%"}
    return out


def tabela_prescritivo() -> str:
    r = pd.read_csv(TAB / "t35_prescritivo.csv")
    pols = ["Hoje (observado)", "Siga a população", "Menor custo, piso por habitante", "Menor custo, piso por região"]
    L = ["| Região | População | " + " | ".join(pols) + " |", "|---|" + "---:|" * (len(pols) + 1)]
    for reg in ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]:
        m = r["regiao"] == reg
        cel = [f"{_br(r.loc[m, f'credito::{p}'].sum() / r[f'credito::{p}'].sum() * 100, 0)}%" for p in pols]
        L.append(f"| {reg} | {_br(r.loc[m, 'pop'].sum() / r['pop'].sum() * 100, 0)}% | " + " | ".join(cel) + " |")
    # R-14: a banda de absorção e o piso de cada política, na própria tabela
    from src.prescritivo import RESTRICOES
    L.append("| *Banda de absorção* | | " + " | ".join(RESTRICOES[x]["banda"] for x in pols) + " |")
    L.append("| *Piso por habitante* | | " + " | ".join(RESTRICOES[x]["piso_hab"] for x in pols) + " |")
    return ("\n".join(L) + "\n\n: Fatia de cada região no crédito, 2011–2023, em quatro políticas, com as restrições de cada uma. "
            "A alocação estado a estado está em `outputs/tables/t35_prescritivo.md`. Análise prescritiva. {.striped}\n")


def lista(xs: list[str]) -> str:
    """['PE', 'DF', 'ES'] -> 'PE, DF e ES'."""
    xs = list(xs)
    return "nenhum" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " e " + xs[-1]


def num(x: float, casas: int = 2) -> str:
    """Número com sinal explícito (+0,13; −0,50)."""
    return ("−" if x < 0 else "+") + _br(abs(x), casas)


def previsao_vars() -> dict:
    """T-32 (PREDITIVO): ganho de erro com o BNDES (c − b), por MAE e por RMSE, com IC 95% (revisão T-13, R-09)."""
    t = pd.read_csv(TAB / "t32_desempenho.csv")
    b = t[(t["tabela"] == "bootstrap") & (t["versao"] == "principal") & (t["comparacao"] == "c − b")]
    e = t[(t["tabela"] == "erro") & (t["versao"] == "principal")].set_index(["alvo", "modelo"])
    out = {}
    for alvo, k in (("dlog_emprego", "emp"), ("dlog_pib_real", "pib"), ("dlog_pib_volume", "vol")):
        for m in ("mae", "rmse"):
            r = b[(b["alvo"] == alvo) & (b["metrica"] == m)].iloc[0]
            out[f"{k}_{m}"] = num(r["dif"]) + " p.p."
            out[f"{k}_{m}_ic"] = f"{num(r['ic_baixo'])} a {num(r['ic_alto'])}"
        x = t[(t["tabela"] == "bootstrap") & (t["versao"] == "so_defasadas") & (t["comparacao"] == "c − b")
              & (t["alvo"] == alvo) & (t["metrica"] == "mae")].iloc[0]
        out[f"{k}_exante"] = num(x["dif"]) + " p.p."
        out[f"{k}_exante_ic"] = f"{num(x['ic_baixo'])} a {num(x['ic_alto'])}"
        z = t[(t["tabela"] == "bootstrap") & (t["versao"] == "principal_sorteio_anos") & (t["comparacao"] == "c − b")
              & (t["alvo"] == alvo) & (t["metrica"] == "mae")].iloc[0]
        out[f"{k}_mae_ic_anos"] = f"{num(z['ic_baixo'])} a {num(z['ic_alto'])}"  # R-12: sorteando os anos do teste
        r = b[(b["alvo"] == alvo) & (b["metrica"] == "mae")].iloc[0]
        out[f"{k}_mae_pct"] = _br(100 * -r["dif"] / e.loc[(alvo, "b"), "mae"], 0) + "%"
    return out


def figuras_textos() -> dict:
    """Título, legenda e fonte de cada figura, gravados por src/estilo.registra_texto (o título fica fora da imagem)."""
    import json
    arq = ROOT / "outputs" / "apresentacao" / "figuras_textos.json"
    d = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    return {k: {c: str(x).replace('"', "'") for c, x in v.items()} for k, v in d.items()}

def ciclo_vars() -> dict:
    """Números da T-36 (fronteira de eficiência) e da T-37 (função de reação), para o site e o deck."""
    from src.t36_fronteira import resumo as resumo36
    f = pd.read_csv(TAB / "t36_fronteira.csv").set_index("uf")
    r36 = resumo36(f)
    t = pd.read_csv(TAB / "t37_anticiclico.csv")
    nac = pd.read_csv(TAB / "t37_nacional.csv").set_index("ano")

    def coef(e: str, k: str) -> dict:
        r = t[(t["espec"] == e) & (t["teste"] == k)].iloc[0]
        return {"b": num(r["b"]), "p": p(r["p_boot"]), "ic": f"{num(r['ic_inf'])} a {num(r['ic_sup'])}"}

    v = {"fronteira": {"ambos": lista(r36["ambos"]), "n_ambos": str(len(r36["ambos"])), "firmes": lista(r36["firmes"]),
                       "sai": lista(sorted(set(r36["ambos"]) - set(r36["firmes"]))),
                       "mediana_sub": "R$ " + _br(r36["mediana_sub"], 0), "mediana_emp": _br(r36["mediana_emp"], 1) + "%",
                       "mediana_pib": _br(r36["mediana_pib"], 1) + "%", "rho_emp": _br(r36["rho_emprego"], 2),
                       "rho_pib": _br(r36["rho_pib"], 2), "uf_max": f.index[0], "sub_max": "R$ " + _br(f["sub_mil"].iloc[0], 0)},
         "reacao": {"pib": coef("t1", "pib_l1"), "emp": coef("t1", "emp_l1"), "pib12": coef("t12", "pib_l1+l2"),
                    "emp12": coef("t12", "emp_l1+l2"), "sem_ano": coef("sem_ano", "pib_l1")}}
    for a in (2009, 2015, 2016, 2020):
        v[f"a{a}"] = {"desembolso": num(nac.loc[a, "var_desembolso"], 0) + "%", "pib": num(nac.loc[a, "var_pib_volume"], 1) + "%"}
    return v


def porte_vars() -> dict:
    """T-38 (DESCRITIVO): para quem foi o subsídio, por porte e forma de apoio (cenário DPMFi, empresas)."""
    from src.t38_subsidio_porte import OUT_CSV
    t = pd.read_csv(OUT_CSV)

    def g(per: str, nivel: str, porte: str, forma: str) -> pd.Series:
        return t[(t["periodo"] == per) & (t["nivel"] == nivel) & (t["porte"] == porte) & (t["forma"] == forma)].iloc[0]

    def classe(per: str, c: str) -> pd.Series:
        return t[(t["periodo"] == per) & (t["nivel"] == "grupo") & (t["literatura"] == c)][["credito_pct", "subsidio_pct", "subsidio_bi"]].sum()

    pc = lambda x: _br(x, 0) + "%"  # noqa: E731
    gd, gd2 = g("2011-2017", "grupo", "grande", "direta"), g("2018-2023", "grupo", "grande", "direta")
    ma = g("2011-2017", "grupo", "mpme", "indireta automática")
    pos, nul = classe("2011-2017", "positivo"), classe("2011-2017", "nulo")
    gr = g("2011-2017", "porte", "grande", "todas")
    return {"gd_sub_pct": pc(gd["subsidio_pct"]), "gd_sub_bi": bi(gd["subsidio_bi"]), "gd_cred_pct": pc(gd["credito_pct"]),
            "gd_por_mil": "R$ " + _br(gd["por_mil"], 0), "gd_excedente_2018": pc(gd2["subsidio_pct"]),
            "mpme_auto_por_mil": "R$ " + _br(ma["por_mil"], 0), "mpme_auto_sub_pct": pc(ma["subsidio_pct"]),
            "pos_sub_pct": pc(pos["subsidio_pct"]), "pos_sub_bi": bi(pos["subsidio_bi"]), "pos_cred_pct": pc(pos["credito_pct"]),
            "nulo_sub_pct": pc(nul["subsidio_pct"]), "nulo_sub_bi": bi(nul["subsidio_bi"]),
            "grandes_sub_pct": pc(gr["subsidio_pct"]), "grandes_cred_pct": pc(gr["credito_pct"])}


def dirind_vars() -> dict:
    """T-39 (ASSOCIAÇÃO, exploratório): crédito direto × indireto automático por município (gerado por `src/t39_direto_indireto.py`)."""
    import json
    return json.loads((ROOT / "outputs" / "apresentacao" / "t39_resumo.json").read_text(encoding="utf-8"))


def tabela_direto_indireto() -> str:
    from src.t39_direto_indireto import OUT_CSV, tabela_site
    return tabela_site(pd.read_csv(OUT_CSV))


def retorno_vars() -> dict:
    """T-40 (PRESCRITIVO sob incerteza, sobre ASSOCIAÇÃO): retorno por R$ 1 de subsídio e divisão CVaR (gerado por `src/t40_retorno.py`)."""
    import json
    return json.loads((ROOT / "outputs" / "apresentacao" / "t40_resumo.json").read_text(encoding="utf-8"))


def tabela_retorno() -> str:
    from src.t40_retorno import F_AVAL, tabela_site
    a = pd.read_csv(F_AVAL)
    return tabela_site({"aval": a[a["erro"] == "vm"]})


def setor_prev_vars() -> dict:
    """T-41 (PREDITIVO, exploratório): o crédito ao setor na previsão do emprego do setor (gerado por `src/t41_setor_preditivo.py`)."""
    import json
    return json.loads((ROOT / "outputs" / "apresentacao" / "t41_resumo.json").read_text(encoding="utf-8"))


def mil(x: float) -> str:
    """−161 -> '−R$ 161' (sinal antes do R$)."""
    return ("−" if round(x) < 0 else "") + "R$ " + _br(abs(x), 0)


def tabela_porte() -> str:
    """Tabela da T-38 para o site: os 6 grupos nos dois períodos, com o que a literatura acha."""
    from src.t38_subsidio_porte import NOME_FORMA, NOME_PORTE
    t = pd.read_csv(TAB / "t38_subsidio_porte.csv")
    lit = {"positivo": "efeito positivo", "nulo": "efeito nulo", "misto": "misto ou sem estudo"}
    L = ["| Grupo | Crédito 2011–2017 | Subsídio 2011–2017 | Por R$ 1 mil | Crédito 2018–2023 | Subsídio 2018–2023 | Por R$ 1 mil | A literatura acha |",
         "|---|---:|---:|---:|---:|---:|---:|---|"]
    a, b = (t[(t["periodo"] == x) & (t["nivel"] == "grupo")].set_index(["porte", "forma"]) for x in ("2011-2017", "2018-2023"))
    for k in a.sort_values("subsidio_bi", ascending=False).index:
        x, y = a.loc[k], b.loc[k]
        L.append(f"| {NOME_PORTE[k[0]]} · {NOME_FORMA[k[1]]} | {bi(x['credito_bi'])} ({_br(x['credito_pct'], 0)}%) | "
                 f"{bi(x['subsidio_bi'], 1)} ({_br(x['subsidio_pct'], 0)}%) | {mil(x['por_mil'])} | "
                 f"{bi(y['credito_bi'])} ({_br(y['credito_pct'], 0)}%) | {bi(y['subsidio_bi'], 1)} ({_br(y['subsidio_pct'], 0)}%) | "
                 f"{mil(y['por_mil'])} | {lit[x['literatura']]} |")
    ta, tb = (t[(t["periodo"] == x) & (t["nivel"] == "total")].iloc[0] for x in ("2011-2017", "2018-2023"))
    L.append(f"| **Total** | {bi(ta['credito_bi'])} | {bi(ta['subsidio_bi'], 1)} | {mil(ta['por_mil'])} | {bi(tb['credito_bi'])} | "
             f"{bi(tb['subsidio_bi'], 1)} | {mil(tb['por_mil'])} | |")
    return ("\n".join(L) + "\n\n: Crédito e subsídio estimado (cenário DPMFi, empresas, R$ de 2024) por porte e forma de apoio; entre parênteses, a "
            "parte do período. Subsídio negativo: o contrato cobrou acima do custo do Tesouro. A última coluna resume outros estudos (efeito positivo "
            "em MPME e no crédito indireto; nulo em grandes e no direto), não uma estimativa deste projeto. Análise descritiva. {.striped}\n")


def tabela_fronteira() -> str:
    from src.t36_fronteira import QUADRANTES
    f = pd.read_csv(TAB / "t36_fronteira.csv")
    L = ["| Quadrante | Emprego formal | PIB real (IPCA) |", "|---|---|---|"]
    for q in QUADRANTES:
        L.append(f"| {q} | {', '.join(f.loc[f['quad_emprego'] == q, 'uf']) or '—'} | {', '.join(f.loc[f['quad_pib'] == q, 'uf']) or '—'} |")
    return "\n".join(L) + ("\n\n: Estados em cada quadrante, 2011–2023 (ordem decrescente de subsídio por R$ 1 mil). "
                           "Régua = mediana das 27 UFs. Análise descritiva. {.striped}\n")


def tabela_anticiclico() -> str:
    t = pd.read_csv(TAB / "t37_anticiclico.csv")
    nomes = {"pib_l1": "PIB real do estado, t−1", "emp_l1": "Emprego do estado, t−1", "pib_l1+l2": "PIB real, t−1 + t−2",
             "emp_l1+l2": "Emprego, t−1 + t−2", "vol_l1": "PIB em volume, t−1"}
    L = ["| Especificação | Coeficiente | Estimativa | p (bootstrap) | IC 95% |", "|---|---|---|---|---|"]
    for _, r in t.iterrows():
        L.append(f"| {r['descricao']} | {nomes.get(r['teste'], r['teste'])} | {num(r['b'])} | {p(r['p_boot'])} | {num(r['ic_inf'])} a {num(r['ic_sup'])} |")
    return "\n".join(L) + ("\n\n: Variação do desembolso real do estado contra a economia do estado no(s) ano(s) anterior(es). Negativo = seguro "
                           "(anticíclico); positivo = acompanha o ciclo. Efeitos fixos de UF e de ano, salvo onde indicado. Análise descritiva. {.striped}\n")


def atualiza_bloco_yaml(chave: str, bloco: dict) -> None:
    """Substitui (ou acrescenta) um bloco de primeiro nível em _variables.yml sem refazer o resto.

    Serve para rodar só uma parte (ex.: o prescritivo) numa máquina sem data/processed.
    """
    import re
    arq = SITE / "_variables.yml"
    txt = arq.read_text(encoding="utf-8") if arq.exists() else ""
    txt = re.sub(rf"^{chave}:\n(?:[ \t]+.*\n?)*", "", txt, flags=re.M)
    arq.write_text(txt.rstrip("\n") + "\n" + "\n".join(para_yaml({chave: bloco})) + "\n", encoding="utf-8")


def para_yaml(d: dict, nivel: int = 0) -> list[str]:
    """YAML simples (só dicionários e textos), sem depender de pyyaml."""
    L = []
    for k, x in d.items():
        if isinstance(x, dict):
            L.append("  " * nivel + f"{k}:")
            L += para_yaml(x, nivel + 1)
        else:
            L.append("  " * nivel + f'{k}: "{x}"')
    return L


# ----------------------------------------------------------------------------- tabelas
def tabela_hipoteses() -> str:
    f = familia()
    # O site mostra o nome do resultado, não o código interno da hipótese (os códigos ficam em outputs/tables/t25_hipoteses.md)
    nomes = [("H1-pib", "Emprego formal", "Emprego formal do estado"), ("H2-pib", "PIB real", "PIB real do estado (IPCA)"),
             ("H2-vol", "PIB real", "PIB em volume (robustez)"), ("H4", "Setor financiado", "Emprego do setor que recebeu o crédito"),
             ("H5-ipca", "Produtividade", "PIB estadual por trabalhador formal (indicador agregado)"),
             ("H5-sal", "Salário", "Salário médio mensal real (CEMPRE, 2007–2023)"),
             ("H7-mpme", "Porte da empresa", "Emprego: crédito a micro, pequenas e médias"),
             ("H7-grande", "Porte da empresa", "Emprego: crédito a grandes"), ("H8", "Anos de crise", "Emprego no ano de crise (a mais)"),
             ("PSI:ln_emprego", "Fim do PSI", "Emprego após o fim do PSI, pela exposição à taxa fixa (proxy)")]
    L = ["| Resultado | Onde procuramos o efeito | Efeito acumulado | Intervalo de 95% | p (bootstrap) | p (Holm) |", "|---|---|---|---|---|---|"]
    for i, h, nome in nomes:
        r = f.loc[i]
        L.append(f"| {h} | {nome} | {pct(r['b'])} | {pct(r['ic_lo'])} a {pct(r['ic_hi'])} | {p(r['p_boot'])} | {p(r['p_holm'])} |")
    return ("\n".join(L) + "\n\n: Efeito acumulado = variação no mesmo ano e nos quatro seguintes para um desembolso de 1% do PIB do estado num ano "
            "(PSI: por +10 p.p. de exposição à taxa fixa). Um intervalo que inclui o zero quer dizer que o resultado não se distingue de zero, "
            "e não que o efeito seja zero. Todos são associação, não causa. {.striped}\n")


def tabela_robustez() -> str:
    t = pd.read_csv(TAB / "t11_robustez.csv")
    nomes = {"principal": "Modelo principal (27 UFs)", "a1": "Municípios como unidade", "b1": "Base de operações, só empresas",
             "b2": "Base de operações, com setor público", "c": "Com Mercado de Capitais", "d": "Sem SP, RJ e DF", "e": "Até 2021"}
    L = ["| Versão | Emprego formal | PIB real (IPCA) | PIB em volume |", "|---|---|---|---|"]
    for i, nome in nomes.items():
        d = t[t["id"] == i].set_index("y")
        cel = []
        for y in ("dlog_emprego", "dlog_pib_real", "dlog_pib_volume"):
            cel.append(f"{pct(d.loc[y, 'b'])} (p {p(d.loc[y, 'p_boot'])})" if y in d.index else "—")
        L.append(f"| {nome} | " + " | ".join(cel) + " |")
    return "\n".join(L) + "\n\n: Efeito acumulado e p de bootstrap por UF. \"—\": não existe PIB em volume por município. {.striped}\n"


def tabela_custo() -> str:
    _, per, _ = custo()
    L = ["| Período | Desembolsado | Subsídio (DPMFi) | Selic | NTN-B | Sem spread (DPMFi) |", "|---|---|---|---|---|---|"]
    for g in ("2011-2017", "2018-2023", "2011-2023"):
        r = per.loc[g]
        L.append(f"| {g.replace('-', '–')} | {bi(r['valor_bi'])} | {bi(r['subs_dpmfi_bi'])} | {bi(r['subs_selic_bi'])} | "
                 f"{bi(r['subs_ntnb_bi'])} | {bi(r['semspread_dpmfi_bi'])} |")
    return "\n".join(L) + "\n\n: R$ bilhões de 2024, crédito reembolsável a empresas. Análise descritiva. {.striped}\n"


def tabela_regioes() -> str:
    r = pd.read_csv(TAB / "t31_regioes.csv").set_index("reg").sort_values("cred_pc", ascending=False)
    L = ["| Região | Crédito por habitante | Subsídio por habitante | Fatia do crédito | Fatia da população |", "|---|---|---|---|---|"]
    for g, x in r.iterrows():
        L.append(f"| {g} | R$ {_br(x['cred_pc'])} | R$ {_br(x['subs_pc'])} | {_br(x['share'], 0)}% | {_br(x['share_pop'], 0)}% |")
    return "\n".join(L) + "\n\n: 2011–2023, R$ de 2024, cenário DPMFi. Análise descritiva. {.striped}\n"


def main() -> int:
    import sys
    GER.mkdir(parents=True, exist_ok=True)
    if "--so-figuras" in sys.argv:  # só títulos, legendas e fontes das figuras (máquina sem data/processed)
        atualiza_bloco_yaml("fig", figuras_textos())
        print("ok: bloco fig")
        return 0
    if "--so-prescritivo" in sys.argv:
        atualiza_bloco_yaml("presc", prescritivo_vars())
        (GER / "tabela_prescritivo.md").write_text(tabela_prescritivo(), encoding="utf-8")
        print("ok: bloco presc e tabela_prescritivo.md")
        return 0
    (SITE / "figuras").mkdir(parents=True, exist_ok=True)
    v = variaveis()
    v["presc"] = prescritivo_vars()
    v["ciclo"] = ciclo_vars()
    v["prev"] = previsao_vars()
    v["porte"] = porte_vars()
    v["dirind"] = dirind_vars()
    v["retorno"] = retorno_vars()
    v["setor_prev"] = setor_prev_vars()
    from src.slide_contexto import valores as contexto_vars
    v["contexto"] = contexto_vars()  # 2024–2026, fora dos dados: research/contexto_2024_2026.csv
    v["fig"] = figuras_textos()
    cab = ["# Gerado por src/site_numeros.py. Não edite à mão: rode o script de novo.", ""]
    (SITE / "_variables.yml").write_text("\n".join(cab + para_yaml(v)) + "\n", encoding="utf-8")
    for nome, txt in (("tabela_hipoteses.md", tabela_hipoteses()), ("tabela_robustez.md", tabela_robustez()),
                      ("tabela_custo.md", tabela_custo()), ("tabela_regioes.md", tabela_regioes()),
                      ("tabela_prescritivo.md", tabela_prescritivo()), ("tabela_fronteira.md", tabela_fronteira()),
                      ("tabela_anticiclico.md", tabela_anticiclico()), ("tabela_porte.md", tabela_porte()),
                      ("tabela_direto_indireto.md", tabela_direto_indireto()),
                      ("tabela_retorno.md", tabela_retorno())):
        (GER / nome).write_text(txt, encoding="utf-8")
    for fig in FIGS_SITE:
        shutil.copy2(FIG / fig, SITE / "figuras" / fig)
    print(f"ok: {SITE / '_variables.yml'}, {len(list(GER.glob('*.md')))} tabelas, {len(FIGS_SITE)} figuras")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
