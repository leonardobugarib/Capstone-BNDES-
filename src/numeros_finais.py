"""Números finais da apresentação, cada um com o arquivo de origem (D-028).

Por que existe: o deck oficial será refeito à parte. Para que nenhum número do slide seja
digitado de memória ou fique velho, este script junta num lugar só todos os números que podem
ir para um slide, já no formato brasileiro, com o arquivo (e a linha) de onde cada um saiu.
Se uma análise mudar, basta rodar de novo.

Saída: `outputs/apresentacao/numeros_finais.md`. Uso: python -m src.numeros_finais
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from src.profile_data import ROOT, _br

TAB = ROOT / "outputs" / "tables"
OUT = ROOT / "outputs" / "apresentacao" / "numeros_finais.md"
F25, F11, F12, F32, F33 = "outputs/tables/t25_coeficientes.csv", "outputs/tables/t11_robustez.csv", "outputs/tables/t12_custo_fiscal.csv", \
    "outputs/tables/t32_desempenho.csv", "outputs/tables/t33_painel_dados.csv"
FPAINEL = "data/processed/painel_uf_ano.csv"


def pct(b: float, casas: int = 2) -> str:
    return ("+" if b >= 0 else "−") + _br(abs(100 * b), casas) + "%"


def p_(x: float) -> str:
    return "< 0,001" if x < 0.001 else _br(x, 3)


def bi(x: float, casas: int = 0) -> str:
    return ("−" if x < 0 else "") + "R$ " + _br(abs(x), casas) + " bi"


def rs(x: float) -> str:
    return ("−" if x < 0 else "") + "R$ " + _br(abs(x), 0)


class Lista:
    """Acumula (seção, número, valor, rótulo, origem) e escreve a tabela."""

    def __init__(self) -> None:
        self.linhas: list[tuple[str, str, str, str, str]] = []

    def add(self, secao: str, nome: str, valor: str, rotulo: str, origem: str) -> None:
        self.linhas.append((secao, nome, valor, rotulo, origem))


def bloco_dados(L: Lista) -> None:
    p = pd.read_csv(ROOT / FPAINEL)
    s = "Dados"
    L.add(s, "UFs × anos no painel", f"{p['uf'].nunique()} × {p['ano'].nunique()} = {_br(len(p))} linhas ({p['ano'].min()}–{p['ano'].max()})", "—", FPAINEL)
    L.add(s, "Crédito do BNDES no painel, 2002–2023", bi(p["desembolso_real"].sum() / 1e9) + " de 2024", "DESCRITIVO", FPAINEL + " (soma de `desembolso_real`)")
    L.add(s, "Emprego formal em 2023", _br(p.loc[p["ano"] == 2023, "emprego_formal"].sum() / 1e6, 1) + " milhões de vínculos", "DESCRITIVO", FPAINEL + " (`emprego_formal`, 2023)")
    a = p.groupby("ano")["desembolso_real"].sum() / 1e9
    L.add(s, "Crédito por ano: média 2002–2006", bi(a.loc[2002:2006].mean()), "DESCRITIVO", FPAINEL + " (slide_eras)")
    L.add(s, f"Crédito por ano: pico ({int(a.idxmax())})", bi(a.max()), "DESCRITIVO", FPAINEL + " (slide_eras)")
    L.add(s, "Crédito por ano: média 2017–2023", bi(a.loc[2017:2023].mean()), "DESCRITIVO", FPAINEL + " (slide_eras)")


def bloco_hipoteses(L: Lista) -> None:
    t = pd.read_csv(TAB / "t25_coeficientes.csv")
    f = t[t["tipo"] == "familia_holm"].set_index("id")
    s = "Hipóteses (efeito de 1 p.p. do PIB desembolsado, 5 anos)"
    L.add(s, "Testes na família de Holm", str(len(f)), "—", F25 + " (`tipo = familia_holm`)")
    for i, nome in [("H1-pib", "H1 emprego formal"), ("H2-pib", "H2 PIB real (IPCA)"), ("H2-vol", "H2 PIB em volume"), ("H4", "H4 emprego do setor financiado"),
                    ("H5-ipca", "H5 PIB por trabalhador (IPCA)"), ("H5-vol", "H5 PIB por trabalhador (volume)"), ("H5-sal", "H5 salário médio mensal real (CEMPRE)"),
                    ("H7-mpme", "H7 emprego: crédito a MPME"), ("H7-grande", "H7 emprego: crédito a grandes"), ("H8", "H8 emprego no ano de crise (diferença)")]:
        r = f.loc[i]
        L.add(s, nome, f"{pct(r['b'])} (p {p_(r['p_boot'])}; Holm {p_(r['p_holm'])})", "ASSOCIAÇÃO", f"{F25} (`id = {i}`)")
    r = f.loc["H6:regiao"]
    L.add(s, "H6 região (teste conjunto)", f"p {p_(r['p_boot'])}; Holm {p_(r['p_holm'])} (o único que passa)", "ASSOCIAÇÃO", f"{F25} (`id = H6:regiao`)")
    h = t[(t["tipo"] == "hipotese") & t["id"].str.startswith("H6:reg_", na=False)].set_index("id")
    for reg in ["Sul", "Centro_Oeste", "Norte", "Nordeste"]:
        b = h.loc[f"H6:reg_{reg}", "b"]
        L.add(s, f"H6: desembolso por habitante, {reg.replace('_', '-')} vs Sudeste (tudo o mais igual)", pct(np.exp(b) - 1, 0), "ASSOCIAÇÃO", f"{F25} (`id = H6:reg_{reg}`, exp(b) − 1)")
    r = f.loc["H6:cresc_pib_3a"]
    L.add(s, "H6 crescimento passado do PIB", f"p {p_(r['p_boot'])}; Holm {p_(r['p_holm'])}", "ASSOCIAÇÃO", f"{F25} (`id = H6:cresc_pib_3a`)")
    r = f.loc["PSI:ln_desembolso_real"]
    L.add(s, "PSI: 1º estágio (desembolso após 2015, +10 p.p. de exposição)", f"{pct(r['b'], 0)} (p {p_(r['p_boot'])}; Holm {p_(r['p_holm'])}); sinal contrário ao do desenho",
          "ASSOCIAÇÃO", f"{F25} (`id = PSI:ln_desembolso_real`)")
    r = f.loc["PSI:ln_emprego"]
    L.add(s, "PSI: emprego após 2015", f"{pct(r['b'])} (p {p_(r['p_boot'])})", "ASSOCIAÇÃO", f"{F25} (`id = PSI:ln_emprego`)")


def bloco_robustez(L: Lista) -> None:
    r = pd.read_csv(TAB / "t11_robustez.csv")
    s = "Robustez (T-11)"
    mun = r[r["id"] == "a1"].set_index("y")
    L.add(s, "Municípios na robustez (a)", _br(mun["municipios"].iloc[0]), "—", F11 + " (`id = a1`)")
    for y, nome in [("dlog_emprego", "emprego"), ("dlog_pib_real", "PIB (IPCA)")]:
        L.add(s, f"Município como unidade: {nome}", f"{pct(mun.loc[y, 'b'])} (p {p_(mun.loc[y, 'p_boot'])})", "ASSOCIAÇÃO", f"{F11} (`id = a1`, `y = {y}`)")
    rb = r[(r["id"] != "principal") & r["y"].isin(["dlog_emprego", "dlog_pib_real"])]
    L.add(s, "Testes de H1/H2 (IPCA) em que algo muda (p < 0,05)", f"{int(rb['p_boot'].lt(0.05).sum())} de {len(rb)}", "ASSOCIAÇÃO", F11)
    ops = r[r["id"].isin(["b1", "b2"]) & (r["y"] == "dlog_pib_volume")]
    L.add(s, "PIB em volume na base de operações (p)", f"{p_(ops['p_boot'].min())} a {p_(ops['p_boot'].max())}", "ASSOCIAÇÃO", f"{F11} (`id = b1, b2`)")


def bloco_custo(L: Lista) -> None:
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    s = "Custo fiscal (T-12, T-12b; R$ de 2024, empresas)"
    man = t[t["tabela"] == "manchete_2011_2023"].set_index("grupo")
    per = t[t["tabela"] == "manchete_periodos"].set_index("grupo")
    mud = t[t["tabela"] == "mudanca_t12b"].set_index("grupo")
    cal = t[t["tabela"] == "calibracao"].set_index("grupo")
    rk = t[t["tabela"] == "ranking_uf"].set_index("grupo")
    dp = man.loc["DPMFi (principal)"]
    L.add(s, "Subsídio 2011–2023, DPMFi (principal)", f"{bi(dp['subs_dpmfi_bi'])} ({_br(dp['taxa_subs_dpmfi_pct'], 1)}% de {bi(dp['valor_bi'])} emprestados)", "DESCRITIVO",
          F12 + " (`tabela = manchete_2011_2023`)")
    L.add(s, "Subsídio 2011–2023, Selic / NTN-B", f"{bi(dp['subs_selic_bi'])} / {bi(dp['subs_ntnb_bi'])}", "DESCRITIVO", F12 + " (`tabela = manchete_2011_2023`)")
    L.add(s, "Taxa média do contrato × custo do Tesouro (DPMFi)", f"{_br(dp['taxa_contrato_dpmfi_aa'], 1)}% × {_br(dp['bench_dpmfi_aa'], 1)}% ao ano", "DESCRITIVO",
          F12 + " (`tabela = manchete_2011_2023`)")
    for g in ("2011-2017", "2018-2023"):
        L.add(s, f"Subsídio {g.replace('-', '–')} (com spread / sem spread)", f"{bi(per.loc[g, 'subs_dpmfi_bi'])} / {bi(per.loc[g, 'semspread_dpmfi_bi'])}", "DESCRITIVO",
              f"{F12} (`tabela = manchete_periodos`, `grupo = {g}`)")
    L.add(s, "Subsídio 2011–2023 sem spread", bi(per.loc["2011-2023", "semspread_dpmfi_bi"]), "DESCRITIVO", F12 + " (`tabela = manchete_periodos`)")
    m = mud.loc["2011-2023 DPMFi (principal)"]
    L.add(s, "Número anterior (03/12) e efeitos da T-12b", f"{bi(m['anterior_bi'])} → {bi(m['novo_bi'])} (soma {bi(m['efeito_soma_bi'])}; TJ462 {bi(m['efeito_tj462_bi'])})",
          "DESCRITIVO", F12 + " (`tabela = mudanca_t12b`)")
    L.add(s, "Implícito oficial do Tesouro, 2011–2023 (ordem de grandeza)", f"{bi(cal.loc['2011-2023', 'oficial_implicito_bi'])} ({bi(cal.loc['2011-2017', 'oficial_implicito_bi'])} até 2017)",
          "DESCRITIVO", F12 + " (`tabela = calibracao`); fonte: Boletim do Tesouro, 5º bim. 2026, Tabela I")
    top = rk.sort_values("pc_dpmfi", ascending=False)
    L.add(s, "Maior subsídio por habitante (UF)", ", ".join(f"{u} {rs(v)}" for u, v in top["pc_dpmfi"].head(3).items()), "DESCRITIVO", F12 + " (`tabela = ranking_uf`)")
    L.add(s, "Maior subsídio em valor (UF)", f"{rk['subs_dpmfi_bi'].idxmax()} {bi(rk['subs_dpmfi_bi'].max(), 1)}", "DESCRITIVO", F12 + " (`tabela = ranking_uf`)")
    md = (ROOT / "outputs" / "tables" / "t12_custo_fiscal.md").read_text(encoding="utf-8")
    import re
    cob = re.search(r"Passa de ([\d,]+)% para \*\*([\d,]+)%\*\*", md)
    if cob:
        L.add(s, "Cobertura do cálculo", f"{cob.group(1)}% → {cob.group(2)}% do valor", "—", "outputs/tables/t12_custo_fiscal.md (seção 0)")


def bloco_previsao(L: Lista) -> None:
    t = pd.read_csv(TAB / "t32_desempenho.csv")
    e = t[(t["tabela"] == "erro") & (t["versao"] == "principal")].pivot(index="alvo", columns="modelo", values="mae")
    b = t[(t["tabela"] == "bootstrap") & (t["versao"] == "principal") & (t["metrica"] == "mae")].set_index(["alvo", "comparacao"])
    s = "Previsão (T-32; MAE no teste 2017–2023, p.p.)"
    for a, nome in [("dlog_emprego", "Emprego"), ("dlog_pib_real", "PIB (IPCA)"), ("dlog_pib_volume", "PIB em volume")]:
        L.add(s, f"{nome}: MAE (a) média do estado / (b) sem BNDES / (c) com BNDES / (d) LightGBM",
              " / ".join(_br(e.loc[a, k], 2) for k in "abcd"), "PREDITIVO", f"{F32} (`tabela = erro`, `alvo = {a}`)")
        rr = t[(t["tabela"] == "bootstrap") & (t["versao"] == "principal") & (t["metrica"] == "rmse") & (t["alvo"] == a)
               & (t["comparacao"] == "c − b")].iloc[0]
        L.add(s, f"{nome}: diferença (c) − (b) no RMSE [IC 95%] (revisão T-13, R-09)",
              f"{_br(rr['dif'], 2)} [{_br(rr['ic_baixo'], 2)}; {_br(rr['ic_alto'], 2)}]".replace("-", "−"), "PREDITIVO",
              f"{F32} (`tabela = bootstrap`, `metrica = rmse`, `alvo = {a}`, `comparacao = c − b`)")
        r = b.loc[(a, "c − b")]
        L.add(s, f"{nome}: diferença (c) − (b) no MAE [IC 95%]", f"{_br(r['dif'], 2)} [{_br(r['ic_baixo'], 2)}; {_br(r['ic_alto'], 2)}]".replace("-", "−"), "PREDITIVO",
              f"{F32} (`tabela = bootstrap`, `alvo = {a}`, `comparacao = c − b`)")


def bloco_distribuicao(L: Lista) -> None:
    p = pd.read_csv(ROOT / FPAINEL)
    x = p[p["ano"].between(2011, 2023)]
    r = x.groupby("regiao").agg(cred=("desembolso_real", "sum"))
    r["pop"] = x.groupby(["regiao", "ano"])["populacao"].sum().groupby("regiao").mean()
    s = "Distribuição por região (2011–2023, crédito = base mensal)"
    for reg, v in r.iterrows():
        L.add(s, f"{reg}: crédito por habitante; fatia do crédito × fatia da população",
              f"{rs(v['cred'] / v['pop'])}; {_br(100 * v['cred'] / r['cred'].sum(), 0)}% × {_br(100 * v['pop'] / r['pop'].sum(), 0)}%", "DESCRITIVO",
              FPAINEL + " (slide_regioes, slide_mapa, painel)")
        cf = v["pop"] / r["pop"].sum() * r["cred"].sum() - v["cred"]
        L.add(s, f"{reg}: se o crédito seguisse a população", f"{'+' if cf >= 0 else '−'}{bi(abs(cf) / 1e9)} ({pct(cf / v['cred'], 0)})", "DESCRITIVO",
              F33 + " / painel (botão \"E se o crédito seguisse a população?\")")


def bloco_ciclo(L: Lista) -> None:
    """T-37 (função de reação) e T-36 (fronteira de eficiência), DESCRITIVO."""
    from src.site_numeros import lista, num
    from src.t36_fronteira import resumo as resumo36
    t = pd.read_csv(TAB / "t37_anticiclico.csv")
    nac = pd.read_csv(TAB / "t37_nacional.csv").set_index("ano")
    s = "Quando o BNDES empresta? (T-37, slide_anticiclico)"
    for a in (2009, 2015, 2016, 2020):
        L.add(s, f"{a}: variação do desembolso real × do PIB em volume (Brasil)",
              f"{num(nac.loc[a, 'var_desembolso'], 0)}% × {num(nac.loc[a, 'var_pib_volume'], 1)}%", "DESCRITIVO", "outputs/tables/t37_nacional.csv")
    for e, k, nome in [("t1", "pib_l1", "Reação ao PIB do estado em t−1"), ("t1", "emp_l1", "Reação ao emprego do estado em t−1"),
                       ("t12", "pib_l1+l2", "Reação ao PIB, t−1 + t−2"), ("sem_ano", "pib_l1", "Reação ao PIB em t−1, sem efeito de ano")]:
        r = t[(t["espec"] == e) & (t["teste"] == k)].iloc[0]
        L.add(s, f"{nome} [IC 95%] (p)", f"{num(r['b'])} [{num(r['ic_inf'])}; {num(r['ic_sup'])}] (p {p_(r['p_boot'])})", "DESCRITIVO",
              f"outputs/tables/t37_anticiclico.csv (`espec = {e}`, `teste = {k}`)")
    f = pd.read_csv(TAB / "t36_fronteira.csv").set_index("uf")
    r = resumo36(f)
    s = "Fronteira de eficiência (T-36, slide_fronteira; 2011–2023, DPMFi)"
    L.add(s, "Medianas: subsídio por R$ 1 mil; crescimento do emprego; do PIB real",
          f"R$ {_br(r['mediana_sub'], 1)}; {_br(r['mediana_emp'], 2)}%; {_br(r['mediana_pib'], 2)}%", "DESCRITIVO", "outputs/tables/t36_fronteira.csv")
    L.add(s, "Caros e crescem pouco no emprego e no PIB", lista(r["ambos"]), "DESCRITIVO", "outputs/tables/t36_fronteira.csv")
    L.add(s, "Dos quais resistem a emprego até 2021 e PIB em volume", lista(r["firmes"]), "DESCRITIVO", "outputs/tables/t36_fronteira.csv")
    L.add(s, "Correlação de postos subsídio × crescimento (emprego; PIB)", f"{_br(r['rho_emprego'], 2)}; {_br(r['rho_pib'], 2)}", "DESCRITIVO",
          "outputs/tables/t36_fronteira.csv")


def bloco_porte(L: Lista) -> None:
    """T-38 (DESCRITIVO): subsídio por porte e forma de apoio, cenário DPMFi, empresas."""
    t = pd.read_csv(TAB / "t38_subsidio_porte.csv")
    s = "Para quem foi o subsídio? (T-38, slide_subsidio_porte; DPMFi, empresas)"
    for per in ("2011-2017", "2018-2023"):
        g = t[(t["periodo"] == per) & (t["nivel"] == "grupo")].sort_values("subsidio_bi", ascending=False)
        for _, z in g.iterrows():
            L.add(s, f"{per.replace('-', '–')}, {z['porte'].upper() if z['porte'] == 'mpme' else 'grandes'} · {z['forma']}: "
                  "% do crédito; subsídio (% do período); por R$ 1 mil",
                  f"{_br(z['credito_pct'], 0)}%; {bi(z['subsidio_bi'], 1)} ({_br(z['subsidio_pct'], 0)}%); "
                  f"{'−' if z['por_mil'] < 0 else ''}R$ {_br(abs(z['por_mil']), 0)}", "DESCRITIVO",
                  f"outputs/tables/t38_subsidio_porte.csv (literatura: {z['literatura']})")
    c = t[(t["periodo"] == "2011-2017") & (t["nivel"] == "grupo")].groupby("literatura")["subsidio_pct"].sum()
    L.add(s, "2011–2017: subsídio onde a literatura acha efeito positivo; nulo; misto",
          f"{_br(c['positivo'], 0)}%; {_br(c['nulo'], 0)}%; {_br(c['misto'], 0)}%", "DESCRITIVO",
          "outputs/tables/t38_subsidio_porte.csv (leitura da literatura: research/literature_review.md)")


def bloco_dirind(L: Lista) -> None:
    """T-39 (ASSOCIAÇÃO, exploratório): crédito direto × indireto automático por município, Holm entre 32 testes."""
    from src.t39_direto_indireto import NOME_TIPO, NOME_Y, OUT_CSV, passa
    t = pd.read_csv(OUT_CSV)
    s = "Qual crédito anda junto com emprego? (T-39, slide_direto_indireto; municípios, 2006–2023)"
    a = t[t["grupo"] == "Todos os municípios"]
    for _, z in a.iterrows():
        L.add(s, f"Todos os municípios · {NOME_Y[z['y']]} · {NOME_TIPO[z['tipo']]}: efeito acumulado (1% do PIB)",
              f"{pct(z['b'])} (p {p_(z['p_boot'])}; Holm {p_(z['p_holm'])})", "ASSOCIAÇÃO", "outputs/tables/t39_direto_indireto.csv")
    ok = t[t.apply(passa, axis=1)]
    L.add(s, f"Testes que passam em Holm (de {len(t)})",
          "; ".join(f"{z['grupo']} · {NOME_Y[z['y']]} · {NOME_TIPO[z['tipo']]} ({pct(z['b'])}, Holm {p_(z['p_holm'])})" for _, z in ok.iterrows())
          or "nenhum", "ASSOCIAÇÃO", "outputs/tables/t39_direto_indireto.csv")


def bloco_retorno(L: Lista) -> None:
    """T-40: PRESCRITIVO sob incerteza, sobre coeficientes de ASSOCIAÇÃO (T-39)."""
    from src.site_numeros import retorno_vars
    v = retorno_vars()
    s = "Onde cada real de subsídio rende mais (T-40, slide_retorno; crédito de 2011–2017 com município, R$ de 2024)"
    f = "outputs/tables/t40_retorno.md"
    for t, nome in (("direto", "Direto"), ("indireto", "Indireto automático")):
        x = v[t]
        L.add(s, f"{nome}: PIB por R$ 1 de subsídio (faixa 95%); empregos por R$ 1 milhão de subsídio (faixa); custo por emprego",
              f"{x['pib']} ({x['pib_faixa']}); {x['emp']} ({x['emp_faixa']}); {x['custo_emprego']}", "PRESCRITIVO sobre ASSOCIAÇÃO", f)
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        x = v[ky]
        L.add(s, f"Objetivo {nome}, divisão CVaR 10%: ganho esperado; P(ganho > 0); CVaR 10%; VSS; passa na regra",
              f"{x['ganho']}; {x['p_ganho']}; {x['cvar']}; {x['vss']}; {x['passa']}", "PRESCRITIVO sobre ASSOCIAÇÃO", f)
        L.add(s, f"Objetivo {nome}: ponto de equilíbrio do direto (estimado; chance de render tanto quanto o indireto)",
              f"{x['eq_alvo']} ({x['eq_direto']}; {x['eq_chance']})", "PRESCRITIVO sobre ASSOCIAÇÃO", f)


def bloco_setor_prev(L: Lista) -> None:
    """T-41: PREDITIVO, exploratório, UF × setor × ano."""
    from src.site_numeros import setor_prev_vars
    v = setor_prev_vars()
    s = "O crédito ao setor ajuda a prever o emprego do setor? (T-41, slide_setor_preditivo; teste 2017–2023)"
    f = "outputs/tables/t41_setor_preditivo.md"
    for k, nome in (("todas", "Todas as células"), ("grandes", f"Células com {v['minimo']}+ empregos em 2005")):
        x = v[k]
        L.add(s, f"{nome}: MAE (b); (c) − (b) [IC]; (d) − (b) [IC]; (d) − (d₀) [IC]",
              f"{x['mae_b']}; {x['cb']} [{x['cb_ic']}]; {x['db']} [{x['db_ic']}]; {x['dd0']} [{x['dd0_ic']}]", "PREDITIVO", f)
    L.add(s, "Setores em que o crédito reduz o erro dentro do LightGBM (exploratório, sem Holm)",
          f"{v['n_setores_credito']} de {v['setores']}: {v['setores_credito']}", "PREDITIVO", f)


def bloco_prescritivo(L: Lista) -> None:
    """T-35 (D-029), PRESCRITIVO."""
    from src.site_numeros import prescritivo_vars
    v = prescritivo_vars()
    s = "Para onde o crédito deveria ir? (T-35, slide_prescritivo; 2011–2023, DPMFi)"
    nomes = {"hoje": "Hoje (observado)", "pop": "Siga a população", "piso_hab": "Menor custo, piso por habitante",
             "piso_reg": "Menor custo, piso por região (absorção ±100%)"}
    for k, nome in nomes.items():
        x = v[k]
        L.add(s, f"{nome}: subsídio; economia vs. hoje; máx ÷ mín por habitante; fatia do Nordeste",
              f"{x['subsidio']}; {x['economia']}; {x['razao']}; {x['nordeste']}", "PRESCRITIVO", "outputs/tables/t35_prescritivo.csv")


def main() -> int:
    L = Lista()
    for f in (bloco_dados, bloco_hipoteses, bloco_robustez, bloco_custo, bloco_previsao, bloco_distribuicao, bloco_ciclo,
              bloco_porte, bloco_dirind, bloco_retorno, bloco_prescritivo, bloco_setor_prev):
        f(L)
    hoje = dt.date.today().strftime("%d/%m/%Y")
    T = ["# Números finais da apresentação", "",
         f"> Gerado por `src/numeros_finais.py` em {hoje}. **Não edite à mão**: rode o script depois de qualquer análise. "
         "Cada número traz o rótulo (DESCRITIVO, ASSOCIAÇÃO, PREDITIVO ou PRESCRITIVO) e o arquivo de onde saiu. "
         "p = p-valor do bootstrap por UF; Holm = p corrigido pelo número de testes. Valores em R$ de 2024.", ""]
    secao = None
    for sec, nome, valor, rot, origem in L.linhas:
        if sec != secao:
            T += ["", f"## {sec}", "", "| Número | Valor | Rótulo | Origem |", "|---|---|---|---|"]
            secao = sec
        T.append(f"| {nome} | {valor} | {rot} | `{origem}` |" if "`" not in origem else f"| {nome} | {valor} | {rot} | {origem} |")
    T += ["", "## Figuras de slide (D-028)", "", "Em `site/figuras/`, geradas por `src/slides_figuras.py`: `slide_mapa.png`, `slide_eras.png`, "
          "`slide_coeficientes.png`, `slide_custo_fases.png`, `slide_desempenho.png`, `slide_regioes.png`; `slide_prescritivo.png` "
          "(`src/prescritivo.py`), `slide_fronteira.png` (`src/t36_fronteira.py`), `slide_anticiclico.png` (`src/t37_anticiclico.py`), `slide_subsidio_porte.png` (`src/t38_subsidio_porte.py`), `slide_direto_indireto.png` (`src/t39_direto_indireto.py`), `slide_retorno.png` (`src/t40_retorno.py`), `slide_setor_preditivo.png` (`src/t41_setor_preditivo.py`). Painel: `site/painel.html` (`src/t33_painel.py`).", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(T), encoding="utf-8")
    print(f"ok: {OUT.name} ({len(L.linhas)} números)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
