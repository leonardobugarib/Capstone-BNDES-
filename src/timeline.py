"""T-24 (D-019): linha do tempo das eras do BNDES, 2002 a 2023, para os gráficos e modelos.

Por que existe: as eras dão contexto aos números ("por que o desembolso caiu em 2016?").
O conteúdo vem **sem alteração** da proposta B da pesquisa do Perplexity
(`research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md`): datas, nomes, descrições
e fontes foram transcritos dali. O código só grava o CSV e confere a regra da D-019
(eras contínuas, sem sobreposição, cobrindo 2002 a 2023).

Também guarda as duas listas de anos de recessão da seção C da mesma resposta:
CODACE (algum trimestre em recessão) e queda do PIB anual do IBGE.

Saída: `data/processed/linha_do_tempo.csv` (colunas: inicio, fim, era, descricao, fonte).
Uso: python -m src.timeline
"""

from __future__ import annotations

import pandas as pd

from src.profile_data import ROOT

OUT = ROOT / "data" / "processed" / "linha_do_tempo.csv"
RESPOSTA = "research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md"

ERAS = [  # (inicio, fim, era, descricao, fonte) — seção B da resposta do Perplexity, sem edição
    (2002, 2007, "Antes da crise global",
     "Mudança de gestão em 2003 e prioridades de inclusão, infraestrutura, produção e exportações.",
     "BNDES: https://web.bndes.gov.br/bib/jspui/bitstream/1408/1785/1/BNDES_um_banco_de_historia_e_do_futuro_A_P_BD.pdf.txt"),
    (2008, 2010, "Crise e PSI inicial",
     "Crise global, medidas anticíclicas, novos créditos do Tesouro e início do PSI.",
     "BNDES: https://web.bndes.gov.br/bib/jspui/bitstream/1408/940/3/Coutinho_papel%20dos%20bancos%20de%20desenvolvimento_112011-completo_BD.pdf"),
    (2011, 2014, "Continuidade e mudanças do PSI",
     "Prorrogações do PSI e continuidade de contratos de crédito com o Tesouro; a recessão começa em parte de 2014.",
     "BNDES: https://web.bndes.gov.br/bib/jspui/bitstream/1408/6942/2/RB%2044%20Os%20efeitos%20do%20BNDES%20PSI_P.pdf; "
     "CODACE: https://portalibre.fgv.br/sites/default/files/2023-02/comunicado-do-comite-de-datacao-de-ciclos-economicos-31_01_2023_minuta.pdf"),
    (2015, 2017, "Recessão e reorientação",
     "Fim do prazo geral de contratação do PSI, devoluções, revisão operacional e lei da TLP.",
     "BNDES: https://www.bndes.gov.br/SiteBNDES/bndes/bndes_pt/Hotsites/Relatorio_Anual_2016/index.html; "
     "Lei 13.483: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13483.htm"),
    (2018, 2019, "TLP e parceria privada",
     "Aplicação da TLP às operações abrangidas e, em 2019, diretrizes de parceria privada e desinvestimento.",
     "Lei 13.483: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13483.htm; "
     "BNDES: https://www.bndes.gov.br/SiteBNDES/bndes/bndes_pt/Hotsites/Relatorio_Anual_2019/pdfs/BNDES_RI2019_FINAL_WEB_EN.pdf"),
    (2020, 2022, "Pandemia e garantias",
     "Medidas emergenciais e uso do FGI PEAC, reaberto em 2022.",
     "BNDES: https://www.bndes.gov.br/wps/portal/site/home/financiamento/garantias/PEAC"),
    (2023, 2023, "Nova estratégia",
     "Mudança de gestão e revisão de prioridades para indústria, infraestrutura e economia verde.",
     "BNDES: https://www.bndes.gov.br/hotsites/Relatorio_Anual_2023/BNDES_RA2023.pdf"),
]

# Seção C da resposta: são critérios diferentes (não misturar).
RECESSAO_CODACE = [2003, 2008, 2009, 2014, 2015, 2016, 2020]  # ano com algum trimestre em recessão
QUEDA_PIB_IBGE = [2009, 2015, 2016, 2020]  # queda do PIB anual (série IBGE 2003-2021 consultada); = lista da H8 (D-016)


def eras() -> pd.DataFrame:
    """Tabela das eras, conferida: contínua, sem sobreposição, de 2002 a 2023."""
    d = pd.DataFrame(ERAS, columns=["inicio", "fim", "era", "descricao", "fonte"])
    assert d["inicio"].iloc[0] == 2002 and d["fim"].iloc[-1] == 2023
    assert (d["inicio"].iloc[1:].to_numpy() == d["fim"].iloc[:-1].to_numpy() + 1).all(), "eras com buraco ou sobreposição"
    return d


def carrega() -> pd.DataFrame:
    """Lê o CSV se existir (é o que os gráficos usam); senão, gera."""
    return pd.read_csv(OUT) if OUT.exists() else eras()


def main() -> int:
    d = eras()
    d.to_csv(OUT, index=False, encoding="utf-8")
    print(f"ok: {OUT.relative_to(ROOT)} ({len(d)} eras)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
