"""T-33: painel interativo em um arquivo só (`site/painel.html`): mapa, ranking, simulador de custo e distribuição.

Por que existe: na demonstração (bloco 5 da banca, D-026, D-028) o Leonardo precisa mostrar os
números ao vivo, inclusive no celular, sem depender de servidor nem de internet. O painel responde
a três perguntas DESCRITIVAS:
1. **Para onde foi o crédito?** Mapa e ranking por UF, por habitante, com troca de período e filtro de região.
2. **Quanto custou ao Tesouro?** Simulador: escolha o cenário de juros (DPMFi, Selic ou NTN-B, D-001a)
   e o período, e veja o subsídio total, por região e por habitante.
3. **E se o crédito seguisse a população?** Quanto cada região ganharia ou perderia, em R$ e em %,
   se cada uma recebesse a mesma fatia do crédito que tem da população.

Nada aqui é efeito causal nem simula empregos (D-026: não há efeito em emprego para simular).

Dados (pré-calculados por este script a partir de `src/`):
- crédito = desembolso de crédito elegível por UF (base mensal do BNDES, a mesma do modelo; D-011), R$ de 2024;
- subsídio = soma do subsídio por contrato da T-12/T-12b (empresas, contratos calculados, sem UF `IE`),
  por cenário; ano sem o custo de oportunidade do cenário na maior parte do valor fica **vazio** (não zero);
- população = Projeções do IBGE, revisão 2024 (D-015).
Saída de dados: `outputs/tables/t33_painel_dados.csv` (UF × ano × cenário).

Tecnologia: ver `escolha_tecnologia` no fim do arquivo e o handoff de 12/12. O HTML final é Bokeh
com CustomJS e recursos embutidos (INLINE): todo o cálculo roda no navegador, a partir dos dados
embutidos no próprio arquivo.

Uso: python -m src.t33_painel
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.build_panel import OUT_PANEL
from src.fiscal_cost import CENARIOS, OUT_AGG
from src.mapa_uf import REGIAO_DA_UF, malha_uf
from src.profile_data import ROOT, UFS

OUT_CSV = ROOT / "outputs" / "tables" / "t33_painel_dados.csv"
OUT_HTML = ROOT / "site" / "painel.html"
COBERTURA_MIN = 50.0  # % do valor do ano com o custo de oportunidade do cenário (mesma regra da figura da T-12)


# ----------------------------------------------------------------------------- dados
def subsidio_uf_ano() -> pd.DataFrame:
    """Subsídio por UF × ano × cenário (R$ de 2024). Ano sem cobertura do cenário = NaN."""
    a = pd.read_csv(OUT_AGG)
    a = a[~a["publico"] & a["status"].eq("calculado") & a["uf"].isin(UFS)]
    g = a.groupby(["uf", "ano"]).sum(numeric_only=True)
    nac = a.groupby("ano").sum(numeric_only=True)
    linhas = []
    for c in CENARIOS:
        cob = 100 * nac[f"vb_{c}"] / nac["valor_real"]
        ok = cob[cob >= COBERTURA_MIN].index
        s = g[f"subs_{c}"].rename("subsidio").reset_index()
        s.loc[~s["ano"].isin(ok), "subsidio"] = np.nan
        linhas.append(s.assign(cenario=c))
    return pd.concat(linhas, ignore_index=True)


def dados_painel() -> pd.DataFrame:
    """UF × ano × cenário: crédito (desembolso real), subsídio e população. Confere merges e totais."""
    p = pd.read_csv(OUT_PANEL, usecols=["uf", "regiao", "ano", "desembolso_real", "populacao"])
    s = subsidio_uf_ano()
    grade = p.merge(pd.DataFrame({"cenario": list(CENARIOS)}), how="cross")
    d = grade.merge(s, on=["uf", "ano", "cenario"], how="left", validate="one_to_one")
    assert len(d) == len(p) * len(CENARIOS) == 27 * 22 * 3
    # UF-ano com crédito mas sem nenhum contrato calculado: subsídio 0 se o cenário cobre o ano
    cobre = s.dropna(subset=["subsidio"]).groupby("cenario")["ano"].unique().to_dict()
    sem = d["subsidio"].isna() & d.apply(lambda r: r["ano"] in cobre.get(r["cenario"], []), axis=1)
    d.loc[sem, "subsidio"] = 0.0
    d = d.rename(columns={"desembolso_real": "credito_real"})
    assert (d["regiao"] == d["uf"].map(REGIAO_DA_UF)).all()
    return d[["uf", "regiao", "ano", "cenario", "credito_real", "subsidio", "populacao"]].sort_values(["cenario", "uf", "ano"]).reset_index(drop=True)


def conferencias(d: pd.DataFrame) -> dict:
    """Totais do painel batem com as tabelas de origem (T-12, painel UF × ano)."""
    t12 = pd.read_csv(ROOT / "outputs" / "tables" / "t12_custo_fiscal.csv")
    rk = t12[t12["tabela"] == "ranking_uf"]
    x = d[d["ano"].between(2011, 2023)]
    out = {}
    for c in CENARIOS:
        out[f"subs_{c}_2011_2023_bi"] = float(x.loc[x["cenario"] == c, "subsidio"].sum() / 1e9)
        out[f"t12_{c}_2011_2023_bi"] = float(rk[f"subs_{c}_bi"].sum())
    out["credito_total_bi"] = float(d.loc[d["cenario"] == "dpmfi", "credito_real"].sum() / 1e9)
    for c in CENARIOS:
        assert abs(out[f"subs_{c}_2011_2023_bi"] - out[f"t12_{c}_2011_2023_bi"]) < 0.05, c
    return out


def geometria() -> dict:
    """Contorno de cada UF (IBGE) como uma lista x/y; ilhas e partes separadas por NaN (formato do `patches` do Bokeh)."""
    g = malha_uf()
    out = {}
    for _, r in g.iterrows():
        geoms = getattr(r.geometry, "geoms", [r.geometry])
        xs, ys = [], []
        for pol in geoms:
            x, y = pol.exterior.coords.xy
            if xs:
                xs.append(np.nan)
                ys.append(np.nan)
            xs += [round(v, 3) for v in x]
            ys += [round(v, 3) for v in y]
        rp = r.geometry.representative_point()
        out[r["sigla"]] = {"xs": xs, "ys": ys, "cx": round(rp.x, 3), "cy": round(rp.y, 3), "reg": REGIAO_DA_UF[r["sigla"]]}
    return out



# ----------------------------------------------------------------------------- HTML (Bokeh + CustomJS)
REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
# Paleta de src/estilo.py: barras do ranking numa cor só (a região aparece no rótulo e no filtro)
COR_REGIAO = {r: "#0E6E6B" for r in ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul")}
AZUIS = ["#EEF6F5", "#E3F0EE", "#B4D7D2", "#79B6AE", "#3E8F87", "#0E6E6B", "#0A4F4D"]  # sequencial verde-petróleo (crédito)
DIVERGENTE = ["#0A4F4D", "#3E8F87", "#79B6AE", "#C9E2DE", "#F3F5F7", "#F3DCC8", "#E0A877", "#C0712F", "#8A4C1A"]  # negativo petróleo, positivo âmbar
NOME_CEN = {"dpmfi": "DPMFi (principal)", "selic": "Selic", "ntnb": "NTN-B 5 anos"}
PRESETS = [("2011–2023", 2011, 2023), ("2011–2017 (PSI e TJLP)", 2011, 2017), ("2018–2023 (TLP)", 2018, 2023), ("2002–2023 (tudo)", 2002, 2023)]
CSS_FLEX = ":host { flex-wrap: wrap; gap: 6px 12px; min-width: 0 !important; }"
FONTE = "'Public Sans', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
ESTILO_DIV = f"font-family: {FONTE}; color: #18222F; line-height: 1.45;"

JS = r"""
const D = dados.data;
const REG = %(regioes)s;
const NOME = %(nome_cen)s;
const COR = %(cor_regiao)s;
let a0 = parseInt(de.value), a1 = parseInt(ate.value);
if (a0 > a1) { const t = a0; a0 = a1; a1 = t; }
const cv = cen.value, med = medida.value, rf = regiao.value;
const f = (x, d) => x.toLocaleString('pt-BR', {minimumFractionDigits: d, maximumFractionDigits: d});
const bi = x => (x < 0 ? '−' : '') + 'R$ ' + f(Math.abs(x) / 1e9, 1) + ' bi';
const rs = x => (x < 0 ? '−' : '') + 'R$ ' + f(Math.abs(x), 0);
const pct = x => (x > 0 ? '+' : x < 0 ? '−' : '') + f(Math.abs(100 * x), 0) + '%%';
const ok = v => v !== null && !isNaN(v);

// 1) soma por cenário × UF no período (crédito igual nos 3 cenários; subsídio só nos anos com cobertura)
const U = {}, cob = {};
for (let i = 0; i < D.uf.length; i++) {
  const a = D.ano[i];
  if (a < a0 || a > a1) continue;
  const k = D.cen[i] + '|' + D.uf[i];
  if (!(k in U)) U[k] = {uf: D.uf[i], reg: D.reg[i], cred: 0, pop: 0, n: 0, subs: 0, popc: 0, nc: 0};
  const o = U[k];
  o.cred += D.cred[i]; o.pop += D.pop[i]; o.n += 1;
  if (ok(D.subs[i])) {
    o.subs += D.subs[i]; o.popc += D.pop[i]; o.nc += 1;
    (cob[D.cen[i]] = cob[D.cen[i]] || new Set()).add(a);
  }
}
const linhas = Object.values(U).filter((o, j) => Object.keys(U)[j].startsWith(cv + '|'));
for (const o of linhas) {
  o.cred_pc = o.cred / (o.pop / o.n);
  o.subs_pc = o.nc > 0 ? o.subs / (o.popc / o.nc) : NaN;
  o.v = med === 'credito' ? o.cred_pc : o.subs_pc;
}
const anos_cob = cob[cv] ? [...cob[cv]].sort() : [];
const faltam = [];
for (let a = a0; a <= a1; a++) if (!anos_cob.includes(a)) faltam.push(a);
const nota_cob = faltam.length === 0 ? '' : (anos_cob.length === 0
  ? '<b>Sem subsídio neste cenário no período</b> (a DPMFi só existe desde 2011; a NTN-B, desde 2005).'
  : 'Subsídio só em ' + anos_cob[0] + '–' + anos_cob[anos_cob.length - 1] + ': o cenário ' + NOME[cv] + ' não cobre ' + faltam[0] + (faltam.length > 1 ? '–' + faltam[faltam.length - 1] : '') + '.');

// 2) mapa
const por_uf = {}; for (const o of linhas) por_uf[o.uf] = o;
const M = mapa_src.data, val = [], txt = [], alfa = [];
for (const u of M.uf) {
  const o = por_uf[u];
  val.push(ok(o.v) ? o.v : NaN);
  txt.push(ok(o.v) ? rs(o.v) : 'sem dado no cenário');
  alfa.push(rf === 'Todas' || o.reg === rf ? 1.0 : 0.25);
}
mapa_src.data = Object.assign({}, M, {valor: val, txt: txt, alfa: alfa});
const vv = val.filter(ok);
if (med === 'credito') {
  mapper.palette = %(azuis)s; mapper.low = 0; mapper.high = vv.length ? Math.max(...vv) : 1;
} else {
  const m = vv.length ? Math.max(...vv.map(Math.abs)) : 1;
  mapper.palette = %(divergente)s; mapper.low = -m; mapper.high = m;
}
const per = a0 + (a1 > a0 ? '–' + a1 : '');
titulo_mapa.text = '<div style="' + estilo + '"><b style="font-size:1.15em">' + (med === 'credito' ? 'Crédito' : 'Subsídio') + ' por habitante, ' + per + '</b><br>'
  + '<span style="color:#4B5664">' + (med === 'credito' ? 'Desembolso do BNDES no período ÷ população média (R$ de 2024).'
  : 'Subsídio dos contratos no período ÷ população média (R$ de 2024), cenário ' + NOME[cv] + '. Âmbar = custo ao Tesouro; verde-petróleo = contrato acima do custo do Tesouro.')
  + (med === 'subsidio' && nota_cob ? '<br>' + nota_cob : '') + '</span></div>';

// 3) ranking
const rk = linhas.filter(o => (rf === 'Todas' || o.reg === rf) && ok(o.v)).sort((x, y) => y.v - x.v);
rk_src.data = {uf: rk.map(o => o.uf), valor: rk.map(o => o.v), lx: rk.map(o => Math.max(o.v, 0)), txt: rk.map(o => rs(o.v)), cor: rk.map(o => COR[o.reg]), reg: rk.map(o => o.reg)};
yr.factors = rk.map(o => o.uf).reverse();
const faixa = (vals, xr) => { const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), w = (hi - lo) || 1;
  xr.start = lo - 0.04 * w; xr.end = hi + 0.45 * w; };
faixa(rk.map(o => o.v), xr_rk);
titulo_rk.text = '<div style="' + estilo + '"><b style="font-size:1.15em">Ranking: ' + (med === 'credito' ? 'crédito' : 'subsídio') + ' por habitante, ' + per
  + (rf === 'Todas' ? '' : ' (' + rf + ')') + '</b><br><span style="color:#4B5664">Filtre por região no menu acima.</span></div>';

// 4) simulador de custo fiscal
const reg_tot = r => linhas.filter(o => r === 'Brasil' || o.reg === r);
const soma = (arr, k) => arr.reduce((s, o) => s + o[k], 0);
const popm = arr => arr.reduce((s, o) => s + (o.nc ? o.popc / o.nc : 0), 0);
const S = soma(linhas, 'subs'), P = popm(linhas);
let outros = [];
for (const c of Object.keys(NOME)) if (c !== cv) {
  const l = Object.keys(U).filter(k => k.startsWith(c + '|')).map(k => U[k]);
  outros.push(NOME[c] + ': ' + (l.some(o => o.nc) ? bi(soma(l, 'subs')) : 'sem dado'));
}
let tab = '<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%%;font-size:0.95em"><tr style="text-align:right;border-bottom:1px solid #18222F"><th style="text-align:left">Região</th><th>Subsídio</th><th>Por habitante</th><th>Fatia do subsídio</th><th>Fatia da população</th></tr>';
for (const r of REG) {
  const l = reg_tot(r), s = soma(l, 'subs'), p = popm(l);
  tab += '<tr style="text-align:right;border-bottom:1px solid #eee"><td style="text-align:left"><span style="color:' + COR[r] + '">■</span> ' + r + '</td><td>' + bi(s) + '</td><td>' + (p ? rs(s / p) : '—') + '</td><td>' + (S ? f(100 * s / S, 0) + '%%' : '—') + '</td><td>' + (P ? f(100 * p / P, 0) + '%%' : '—') + '</td></tr>';
}
tab += '</table></div>';
sim_div.text = '<div style="' + estilo + '">'
  + (anos_cob.length === 0 ? '<p>' + nota_cob + '</p>' :
    '<div style="display:flex;flex-wrap:wrap;gap:10px 28px;margin:4px 0 10px">'
    + '<div><div style="color:#4B5664">Subsídio total, ' + per + '</div><div style="font-size:1.8em;font-weight:600;color:' + (S >= 0 ? '#C0712F' : '#0E6E6B') + '">' + bi(S) + '</div></div>'
    + '<div><div style="color:#4B5664">Por habitante</div><div style="font-size:1.8em;font-weight:600">' + rs(S / P) + '</div></div></div>'
    + '<div style="color:#4B5664;margin-bottom:8px">Mesmo período nos outros cenários: ' + outros.join(' · ') + (nota_cob ? '<br>' + nota_cob : '') + '</div>' + tab)
  + '<p style="color:#4B5664;font-size:0.9em;margin-top:8px">Positivo = o Tesouro capta mais caro do que o contrato cobra (custo). Negativo = o contrato cobra mais que o custo do Tesouro (a partir de 2018, com a TLP e o spread). DESCRITIVO.</p></div>';

// 5) e se o crédito seguisse a população?
const Ctot = soma(linhas, 'cred');
const popR = {}, credR = {}, subsR = {}, popcR = {};
for (const r of REG) {
  const l = reg_tot(r);
  credR[r] = soma(l, 'cred'); popR[r] = l.reduce((s, o) => s + o.pop / o.n, 0);
  subsR[r] = soma(l, 'subs'); popcR[r] = popm(l);
}
const Ptot = REG.reduce((s, r) => s + popR[r], 0), Pc = REG.reduce((s, r) => s + popcR[r], 0);
const dif = REG.map(r => popR[r] / Ptot * Ctot - credR[r]);
pop_src.data = {reg: REG, dif: dif.map(x => x / 1e9), lx: dif.map(x => Math.max(x, 0) / 1e9), cor: dif.map(x => x >= 0 ? '#0E6E6B' : '#C0712F'),
                txt: REG.map((r, j) => (dif[j] >= 0 ? '+' : '−') + f(Math.abs(dif[j]) / 1e9, 0) + ' bi (' + pct(dif[j] / credR[r]) + ')')};
let t2 = '<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%%;font-size:0.95em"><tr style="text-align:right;border-bottom:1px solid #18222F"><th style="text-align:left">Região</th><th>Crédito recebido</th><th>Se seguisse a população</th><th>Ganharia / perderia</th><th>Subsídio: ganharia / perderia</th></tr>';
REG.forEach((r, j) => {
  const ds = Pc ? popcR[r] / Pc * S - subsR[r] : NaN;
  t2 += '<tr style="text-align:right;border-bottom:1px solid #eee"><td style="text-align:left"><span style="color:' + COR[r] + '">■</span> ' + r + '</td><td>' + bi(credR[r]) + '</td><td>' + bi(credR[r] + dif[j]) + '</td>'
     + '<td style="color:' + (dif[j] >= 0 ? '#0E6E6B' : '#9A5520') + ';font-weight:600">' + (dif[j] >= 0 ? '+' : '−') + bi(Math.abs(dif[j])) + ' (' + pct(dif[j] / credR[r]) + ')</td>'
     + '<td>' + (ok(ds) && anos_cob.length ? (ds >= 0 ? '+' : '−') + bi(Math.abs(ds)) : '—') + '</td></tr>';
});
t2 += '</table></div>';
pop_div.text = '<div style="' + estilo + '"><b style="font-size:1.15em">E se o crédito seguisse a população? (' + per + ')</b><br>'
  + '<span style="color:#4B5664">Cada região receberia a mesma fatia do crédito que tem da população do Brasil. Total igual ao que o BNDES emprestou: ' + bi(Ctot)
  + '. Na última coluna, a mesma conta para o subsídio do cenário ' + NOME[cv] + '. É uma conta de distribuição, não uma recomendação.</span>' + t2 + '</div>';
faixa(dif.map(x => x / 1e9), xr_pop);
pop_box.visible = pop_btn.active;
pop_btn.label = pop_btn.active ? 'Esconder: e se o crédito seguisse a população?' : 'E se o crédito seguisse a população?';

// estado para conferência automática (tests/test_t33.py)
document.body.setAttribute('data-estado', JSON.stringify({cen: cv, a0: a0, a1: a1, med: med, reg: rf, subs_total: S, cred_total: Ctot,
  top: rk.slice(0, 3).map(o => o.uf), dif_pop: Object.fromEntries(REG.map((r, j) => [r, dif[j]])), anos_cob: anos_cob}));
"""

JS_INICIO = r"""
const h = new URLSearchParams(window.location.hash.slice(1));
if (h.get('cenario')) cen.value = h.get('cenario');
if (h.get('medida')) medida.value = h.get('medida');
if (h.get('de')) de.value = h.get('de');
if (h.get('ate')) ate.value = h.get('ate');
if (h.get('regiao')) regiao.value = h.get('regiao');
if (h.get('populacao') === '1') pop_btn.active = true;
"""


def monta_html(d: pd.DataFrame, geo: dict, gerado: str) -> str:
    """Monta o painel (layout Bokeh + CustomJS) e devolve o HTML com tudo embutido."""
    from bokeh.core.properties import value
    from bokeh.document import Document
    from bokeh.embed import file_html
    from bokeh.models import (ColorBar, CustomJSTickFormatter, ColumnDataSource, CustomJS, Div, FactorRange, HoverTool, InlineStyleSheet,
                              LinearColorMapper, RadioButtonGroup, Range1d, Select, Toggle)
    from bokeh.layouts import column, row
    from bokeh.plotting import figure
    from bokeh.resources import INLINE

    anos = [str(a) for a in range(int(d["ano"].min()), int(d["ano"].max()) + 1)]
    dados = ColumnDataSource({"uf": d["uf"].tolist(), "reg": d["regiao"].tolist(), "ano": d["ano"].astype(int).to_numpy(),
                              "cen": d["cenario"].tolist(), "cred": d["credito_real"].to_numpy(float),
                              "subs": d["subsidio"].to_numpy(float), "pop": d["populacao"].to_numpy(float)})
    ufs = sorted(geo)
    mapa_src = ColumnDataSource({"uf": ufs, "reg": [geo[u]["reg"] for u in ufs], "xs": [geo[u]["xs"] for u in ufs],
                                 "ys": [geo[u]["ys"] for u in ufs], "valor": [np.nan] * 27, "txt": [""] * 27, "alfa": [1.0] * 27})
    rot_src = ColumnDataSource({"x": [geo[u]["cx"] for u in ufs], "y": [geo[u]["cy"] for u in ufs], "uf": ufs})

    estilo_w = {"font-size": "15px", "font-family": "'Public Sans', sans-serif"}
    medida = Select(title="Mostrar", value="credito", options=[("credito", "Crédito por habitante"), ("subsidio", "Subsídio por habitante")], width=175, styles=estilo_w)
    cen = Select(title="Cenário de juros", value="dpmfi", options=list(NOME_CEN.items()), width=175, styles=estilo_w)
    de = Select(title="De", value="2011", options=anos, width=82, styles=estilo_w)
    ate = Select(title="Até", value="2023", options=anos, width=82, styles=estilo_w)
    regiao = Select(title="Região", value="Todas", options=["Todas"] + REGIOES, width=175, styles=estilo_w)
    presets = RadioButtonGroup(labels=[p[0] for p in PRESETS], active=0, styles={"font-size": "14px"},
                               stylesheets=[InlineStyleSheet(css=".bk-btn-group { flex-wrap: wrap; gap: 4px; } .bk-btn { flex: 0 1 auto !important; border-radius: 4px !important; font-family: 'Public Sans', sans-serif; } .bk-btn.bk-active { background: #0E6E6B !important; color: #fff !important; border-color: #0E6E6B !important; }")])
    pop_btn = Toggle(label="E se o crédito seguisse a população?", active=False, button_type="default", sizing_mode="stretch_width", styles={"font-size": "15px", "max-width": "420px"},
                     stylesheets=[InlineStyleSheet(css=".bk-btn { font-family: 'Public Sans', sans-serif; border: 1px solid #0E6E6B; color: #0E6E6B; background: #fff; border-radius: 4px; } .bk-btn.bk-active { background: #0E6E6B; color: #fff; }")])

    mapper = LinearColorMapper(palette=AZUIS, low=0, high=1, nan_color="#E3E7EB")
    fm = figure(height=430, sizing_mode="stretch_width", match_aspect=True, toolbar_location=None, tools="",
                x_axis_location=None, y_axis_location=None, min_border=0, outline_line_color=None)
    fm.grid.visible = False
    pm = fm.patches("xs", "ys", source=mapa_src, fill_color={"field": "valor", "transform": mapper}, fill_alpha="alfa",
                    line_color="white", line_width=0.8)
    fm.text("x", "y", text="uf", source=rot_src, text_align="center", text_baseline="middle", text_font_size="9px",
            text_color="#18222F", text_font=value("'Public Sans', sans-serif"), text_font_style="bold")
    fm.add_tools(HoverTool(renderers=[pm], tooltips=[("UF", "@uf (@reg)"), ("Valor", "@txt")]))
    fmt_br = CustomJSTickFormatter(code="return tick.toLocaleString('pt-BR', {maximumFractionDigits: 0});")
    fm.add_layout(ColorBar(color_mapper=mapper, orientation="horizontal", height=10, title="R$ por habitante", formatter=fmt_br,
                           major_label_text_font_size="10px", title_text_font_size="10px", major_label_text_font="'Public Sans', sans-serif",
                           title_text_font="'Public Sans', sans-serif", title_text_font_style="normal", title_text_color="#4B5664"), "below")

    rk_src = ColumnDataSource({"uf": [], "valor": [], "lx": [], "txt": [], "cor": [], "reg": []})
    yr = FactorRange(factors=ufs)
    xr_rk, xr_pop = Range1d(0, 1), Range1d(-1, 1)
    fr = figure(y_range=yr, x_range=xr_rk, height=620, sizing_mode="stretch_width", toolbar_location=None, tools="", min_border_left=10)
    fr.hbar(y="uf", right="valor", height=0.72, color="cor", source=rk_src)
    fr.text(x="lx", y="uf", text="txt", source=rk_src, x_offset=4, text_baseline="middle", text_font_size="10px", text_color="#18222F", text_font=value("'Public Sans', sans-serif"))
    fr.add_tools(HoverTool(tooltips=[("UF", "@uf (@reg)"), ("Por habitante", "@txt")]))
    fr.xaxis.visible = False
    fr.xgrid.visible = False
    fr.ygrid.visible = False
    fr.yaxis.major_label_text_font_size = "11px"
    fr.outline_line_color = None

    pop_src = ColumnDataSource({"reg": [], "dif": [], "lx": [], "cor": [], "txt": []})
    fp = figure(y_range=FactorRange(factors=REGIOES[::-1]), x_range=xr_pop, height=230, sizing_mode="stretch_width", toolbar_location=None, tools="")
    fp.hbar(y="reg", right="dif", height=0.6, color="cor", source=pop_src)
    fp.text(x="lx", y="reg", text="txt", source=pop_src, x_offset=4, text_baseline="middle", text_font_size="10px", text_color="#18222F", text_font=value("'Public Sans', sans-serif"))
    fp.xaxis.axis_label = "R$ bi de 2024 a mais (+) ou a menos (−)"
    fp.xaxis.formatter = fmt_br
    fp.xgrid.visible = False
    fp.ygrid.visible = False
    fp.outline_line_color = None
    for ax in (fr.yaxis, fp.yaxis, fp.xaxis):
        ax.major_label_text_font = "'Public Sans', sans-serif"
        ax.axis_label_text_font = "'Public Sans', sans-serif"
        ax.axis_label_text_font_style = "normal"
        ax.major_label_text_color = "#4B5664"

    titulo_mapa, titulo_rk = Div(sizing_mode="stretch_width"), Div(sizing_mode="stretch_width")
    sim_div, pop_div = Div(sizing_mode="stretch_width"), Div(sizing_mode="stretch_width")
    pop_box = column(pop_div, fp, sizing_mode="stretch_width", visible=False)

    def secao(txt: str) -> Div:
        return Div(text=f'<h2 style="{ESTILO_DIV} font-size:1.15em; font-weight:600; margin:30px 0 4px">{txt}</h2>',
                   sizing_mode="stretch_width")

    cab = Div(sizing_mode="stretch_width", text=f"""<div style="{ESTILO_DIV}">
<p style="margin:12px 0 2px;font-size:0.72em;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;color:#0E6E6B">Painel interativo · Capstone BNDES</p>
<h1 style="font-size:1.55em;font-weight:600;letter-spacing:-0.01em;margin:4px 0 8px">Para onde foi o crédito do BNDES e quanto custou ao Tesouro</h1>
<p style="margin:2px 0">Crédito reembolsável a empresas, 2002–2023, por estado, em R$ de 2024. Escolha o período, o cenário de juros e a região, e os números se refazem na hora.</p>
<p style="margin:2px 0;color:#4B5664">Descritivo. O painel mostra distribuição e custo. Ele não mostra efeito do crédito sobre emprego ou PIB, que o projeto não encontrou.</p></div>""")
    rodape = Div(sizing_mode="stretch_width", text=f"""<div style="{ESTILO_DIV} font-size:0.82em;color:#4B5664;margin-top:24px;border-top:1px solid #E3E7EB;padding-top:10px">
<b>Fontes e regras.</b> Crédito = desembolso de crédito elegível por UF, base mensal do BNDES (o mesmo do modelo; D-011). Subsídio = valor presente, na contratação,
de (custo do Tesouro − taxa do contrato) × saldo devedor, contrato a contrato (D-001, D-023, D-027; TJLP, TJ462, taxa fixa, TLP, Selic e IPCA; 94% do valor);
contratos sem UF ("IE") ficam fora. Cenários (D-001a): DPMFi = custo médio de emissão da dívida (principal, desde 2011, D-014); Selic; NTN-B 5 anos (desde 2005).
Crédito e subsídio vêm de bases diferentes do BNDES: não divida um pelo outro (D-011). População: Projeções do IBGE, revisão 2024. Malha: IBGE.
Capstone BNDES · gerado por <code>src/t33_painel.py</code> em {gerado} · funciona sem internet.</div>""")

    controles = row(medida, cen, de, ate, regiao, sizing_mode="stretch_width", stylesheets=[InlineStyleSheet(css=CSS_FLEX)])
    layout = column(cab, controles, presets, secao("1. Mapa por estado"), titulo_mapa, fm,
                    secao("2. Ranking"), titulo_rk, fr,
                    secao("3. Simulador do custo fiscal"), sim_div,
                    secao("4. E se o crédito seguisse a população?"), pop_btn, pop_box, rodape,
                    sizing_mode="stretch_width", styles={"max-width": "980px", "margin": "0 auto", "padding": "0 8px", "box-sizing": "border-box"})

    args = dict(dados=dados, mapa_src=mapa_src, mapper=mapper, rk_src=rk_src, yr=yr, sim_div=sim_div, pop_div=pop_div, pop_src=pop_src,
                pop_box=pop_box, pop_btn=pop_btn, xr_rk=xr_rk, xr_pop=xr_pop, titulo_mapa=titulo_mapa, titulo_rk=titulo_rk,
                medida=medida, cen=cen, de=de, ate=ate, regiao=regiao, estilo=ESTILO_DIV)
    js = JS % {"regioes": json.dumps(REGIOES), "nome_cen": json.dumps(NOME_CEN, ensure_ascii=False), "cor_regiao": json.dumps(COR_REGIAO),
               "azuis": json.dumps(AZUIS), "divergente": json.dumps(DIVERGENTE)}
    cb = CustomJS(args=args, code=js)
    for w in (medida, cen, de, ate, regiao):
        w.js_on_change("value", cb)
    pop_btn.js_on_change("active", cb)
    presets.js_on_change("active", CustomJS(args=dict(de=de, ate=ate, P=[[p[1], p[2]] for p in PRESETS]),
                                            code="const p = P[cb_obj.active]; de.value = String(p[0]); ate.value = String(p[1]);"))
    doc = Document()
    doc.add_root(layout)
    doc.js_on_event("document_ready", CustomJS(args=dict(args, pop_btn=pop_btn), code=JS_INICIO + js))
    html = file_html(doc, INLINE, title="Crédito e subsídio do BNDES por estado (painel)")
    return html.replace("<head>", '<head>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + estilo_pagina(), 1)


def estilo_pagina() -> str:
    """Fonte Public Sans embutida (base64, funciona sem internet), fundo e botões na paleta do projeto."""
    import base64
    faces = []
    for peso in (400, 600):
        f = ROOT / "site" / "tema" / "fontes" / f"public-sans-latin-{peso}-normal.woff2"
        b64 = base64.b64encode(f.read_bytes()).decode()
        faces.append(f'@font-face{{font-family:"Public Sans";font-weight:{peso};font-style:normal;'
                     f'src:url(data:font/woff2;base64,{b64}) format("woff2");}}')
    return ("<style>" + "".join(faces) + f"body{{margin:0;background:#FFFFFF;font-family:{FONTE};color:#18222F;}}</style>")


def escolha_tecnologia() -> str:
    """Por que Bokeh + CustomJS e não Panel + embed (registro para o handoff; teste de 12/12)."""
    return ("Panel 1.11 com embed=True: um protótipo mínimo (mapa + 4 controles com 144 combinações de opções fixas, sem simulador "
            "nem botão da população) gerou 14,9 MB e levou 36 s; o painel pedido (período livre de/até, 3 cenários, 2 medidas, 6 regiões, "
            "botão) passaria de milhares de combinações pré-calculadas. O HTML do Panel ainda chama CSS, ícones e módulos de CDN "
            "(cdn.holoviz.org, cdn.jsdelivr.net), e os controles não quebram linha no celular. Bokeh com CustomJS calcula tudo no navegador "
            "a partir dos dados embutidos: um arquivo pequeno, sem servidor nem internet.")


def main() -> int:
    import datetime as dt
    d = dados_painel()
    d.to_csv(OUT_CSV, index=False, encoding="utf-8")
    conf = conferencias(d)
    html = monta_html(d, geometria(), dt.date.today().strftime("%d/%m/%Y"))
    OUT_HTML.write_text(html, encoding="utf-8")
    mb = OUT_HTML.stat().st_size / 1e6
    assert mb < 15, f"painel com {mb:.1f} MB"
    print(json.dumps(conf, indent=1))
    print(f"ok: {OUT_CSV.relative_to(ROOT)}, {OUT_HTML.relative_to(ROOT)} ({mb:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
