"""Tabela de conciliação do BNDES (resposta à revisão de 2026-11-12).

Por que existe: a revisão externa de método pediu, antes de qualquer modelo, uma
tabela que mostre, ano a ano, quanto do dinheiro do BNDES entra no escopo da
D-004 e quanto fica fora (exportação, não reembolsável, Mercado de Capitais),
e quanto do valor contratado não tem UF atribuível ("IE"). Nada aqui mede
efeito; é só contagem (DESCRITIVO).

Saída: `outputs/tables/conciliacao_bndes.md` e CSVs em `outputs/tables/perfil/`.

Uso: python -m src.reconcile
"""

from __future__ import annotations

import pandas as pd

from src.profile_data import PERFIL, UFS, _fmt_bi, _pct, latest, to_number

OUT = PERFIL.parent / "conciliacao_bndes.md"

# Classificação dos produtos da base mensal segundo a D-004 (crédito com taxa que vira
# investimento local = "crédito elegível"). Mercado de Capitais segue a revisão de 12/11:
# fora do principal, mas visível na conciliação.
ELEGIVEL = "crédito elegível"
PRODUTO_CATEGORIA = {
    "BNDES FINEM": ELEGIVEL, "BNDES FINAME": ELEGIVEL, "BNDES AUTOMÁTICO": ELEGIVEL,
    "CARTÃO BNDES": ELEGIVEL, "BNDES CRÉDITO RURAL": ELEGIVEL, "BNDES MÁQUINAS E SERVIÇOS": ELEGIVEL,
    "BNDES MICROCRÉDITO": ELEGIVEL, "BNDES CRÉDITO DIGITAL": ELEGIVEL, "BNDES MÉDIAS EMPRESAS": ELEGIVEL,
    "BNDES OUTROS PRODUTOS": ELEGIVEL, "BNDES PRESTAÇÃO DE GARANTIA": ELEGIVEL,
    "BNDES-EXIM": "exportação (fora)",
    "BNDES NÃO REEMBOLSÁVEL": "não reembolsável (fora)",
    "BNDES MERCADO DE CAPITAIS": "mercado de capitais (fora do principal)",
}


def desembolsos_por_categoria() -> pd.DataFrame:
    """Desembolsos mensais: valor por ano x categoria da D-004 (R$ nominais)."""
    path = latest("bndes_desembolsos_mensais", "csv")
    parts = []
    for chunk in pd.read_csv(path, sep=";", encoding="latin-1", dtype=str,
                             chunksize=1_000_000, keep_default_na=False):
        prod = chunk["produto"].str.strip()
        df = pd.DataFrame({
            "ano": chunk["ano"].astype(int),
            "categoria": prod.map(PRODUTO_CATEGORIA).fillna("não classificado: " + prod),
            "valor": to_number(chunk["desembolsos_reais"]).fillna(0),
        })
        parts.append(df.groupby(["ano", "categoria"])["valor"].sum())
    return pd.concat(parts).groupby(level=[0, 1]).sum().unstack(fill_value=0)


def contratos_por_escopo() -> pd.DataFrame:
    """Bases de operações: valor contratado por ano, por escopo da D-004 e por UF atribuível."""
    parts = []
    for prefix, vcol in [("bndes_operacoes_nao_automaticas", "valor_contratado_reais"),
                         ("bndes_operacoes_indiretas_automaticas", "valor_da_operacao_em_reais")]:
        path = latest(prefix, "csv")
        if path is None:
            continue
        for chunk in pd.read_csv(path, sep=";", encoding="latin-1", dtype=str,
                                 chunksize=400_000, keep_default_na=False):
            ano = pd.to_datetime(chunk["data_da_contratacao"], errors="coerce").dt.year
            valor = to_number(chunk[vcol]).fillna(0)
            reemb = chunk["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL")
            nat = chunk["natureza_do_cliente"].str.strip().str.upper()
            publico = nat.str.contains("PÚBLICA|PUBLICA", na=False)
            uf_ok = chunk["uf"].str.strip().str.upper().isin(UFS)
            df = pd.DataFrame({
                "ano": ano,
                "contratado": valor,
                "principal": valor.where(reemb & ~publico, 0),
                "setor_publico": valor.where(reemb & publico, 0),
                "nao_reembolsavel": valor.where(~reemb, 0),
                "sem_uf": valor.where(~uf_ok, 0),
            })
            parts.append(df.dropna(subset=["ano"]).groupby("ano").sum())
    return pd.concat(parts).groupby(level=0).sum()


def main() -> None:
    PERFIL.mkdir(parents=True, exist_ok=True)
    d = desembolsos_por_categoria()
    c = contratos_por_escopo()
    d.to_csv(PERFIL / "conciliacao_desembolsos_por_categoria.csv")
    c.to_csv(PERFIL / "conciliacao_contratos_por_escopo.csv")
    anos = list(range(2002, 2024))
    d, c = d.reindex(anos, fill_value=0), c.reindex(anos, fill_value=0)
    cats = list(d.columns)

    L = ["# Conciliação do BNDES: o que entra e o que fica fora (D-004)", "",
         "> Gerado por `src/reconcile.py`. **DESCRITIVO.** Valores nominais em R$ bilhões. "
         "Responde à revisão externa de método de 2026-11-12.", "",
         "## 1. Desembolsos mensais, por categoria da D-004", "",
         "Desembolso é o dinheiro que efetivamente saiu. A base mensal não tem natureza do cliente, "
         "então o setor público **não** pode ser separado aqui; a separação é só por produto.", "",
         "| Ano | Total | " + " | ".join(cats) + " | % elegível |",
         "|---|---|" + "---|" * len(cats) + "---|"]
    for a in anos:
        tot = d.loc[a].sum()
        L.append(f"| {a} | {_fmt_bi(tot)} | " + " | ".join(_fmt_bi(d.loc[a, k]) for k in cats)
                 + f" | {_pct(d.loc[a].get(ELEGIVEL, 0), tot)} |")
    tot = d.sum()
    L.append(f"| **2002–2023** | **{_fmt_bi(tot.sum())}** | " + " | ".join(f"**{_fmt_bi(tot[k])}**" for k in cats)
             + f" | **{_pct(tot.get(ELEGIVEL, 0), tot.sum())}** |")

    L += ["", "## 2. Operações contratadas, por escopo da D-004 e por UF atribuível", "",
          "Valor contratado é a promessa no contrato (pode ser liberado ao longo de vários anos). Aqui dá para "
          "separar o setor público. A coluna **sem UF atribuível** é o valor com `uf = IE`, que fica fora de "
          "qualquer estado até o BNDES definir o que a sigla significa.", "",
          "| Ano | Contratado | Principal (empresas) | Robustez (setor público) | Não reembolsável | Sem UF atribuível (IE) | % IE |",
          "|---|---|---|---|---|---|---|"]
    for a in anos:
        r = c.loc[a]
        L.append(f"| {a} | {_fmt_bi(r['contratado'])} | {_fmt_bi(r['principal'])} | {_fmt_bi(r['setor_publico'])} | "
                 f"{_fmt_bi(r['nao_reembolsavel'])} | {_fmt_bi(r['sem_uf'])} | {_pct(r['sem_uf'], r['contratado'])} |")
    r = c.sum()
    L.append(f"| **2002–2023** | **{_fmt_bi(r['contratado'])}** | **{_fmt_bi(r['principal'])}** | **{_fmt_bi(r['setor_publico'])}** | "
             f"**{_fmt_bi(r['nao_reembolsavel'])}** | **{_fmt_bi(r['sem_uf'])}** | **{_pct(r['sem_uf'], r['contratado'])}** |")

    L += ["", "## 3. Desembolsado x contratado, ano a ano", "",
          "As duas bases medem coisas diferentes (liberação x contrato), então não precisam bater. "
          "A tabela mostra o tamanho da diferença, que é o que a revisão pediu.", "",
          "| Ano | Desembolsado total | Desembolsado elegível | Contratado (operações) | Contratado / Desemb. elegível |", "|---|---|---|---|---|"]
    for a in anos:
        eleg = d.loc[a].get(ELEGIVEL, 0)
        L.append(f"| {a} | {_fmt_bi(d.loc[a].sum())} | {_fmt_bi(eleg)} | {_fmt_bi(c.loc[a, 'contratado'])} | {_pct(c.loc[a, 'contratado'], eleg)} |")
    L.append(f"| **2002–2023** | **{_fmt_bi(d.sum().sum())}** | **{_fmt_bi(d.sum().get(ELEGIVEL, 0))}** | **{_fmt_bi(c['contratado'].sum())}** | **{_pct(c['contratado'].sum(), d.sum().get(ELEGIVEL, 0))}** |")
    L += ["", "**Leitura:** as bases de operações cobrem só o crédito contratado (FINEM, FINAME, Automático etc.). "
          "Ficam de fora delas o Cartão BNDES, a exportação (EXIM) e o Mercado de Capitais, que aparecem apenas na base mensal. "
          "Por isso a comparação certa é com o desembolso **elegível**, e aí as duas bases ficam próximas no acumulado. "
          "As diferenças ano a ano vêm do descasamento temporal (o contrato é assinado num ano e o dinheiro sai nos seguintes) e do Cartão BNDES. "
          "Isso confirma que o subsídio calculado sobre contratos e a exposição medida por desembolsos precisam ser alinhados por uma decisão (D-011, proposta).", ""]
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"salvo em {OUT}")


if __name__ == "__main__":
    main()
