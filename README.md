# O crédito do BNDES, o emprego e o custo fiscal

Capstone da Pós-Graduação em Data Science e Decisão do Insper · Leonardo Bugarib · orientação: Prof. Michel Fornaciali · dezembro de 2026

**Site do projeto (relatório, apresentação e painel interativo):** https://leonardobugarib.github.io/capstone-bndes-/

## A pergunta

O BNDES empresta abaixo do custo de captação do Tesouro, e a justificativa é gerar emprego e crescimento. O projeto pergunta: o crédito do BNDES anda junto com mais emprego, PIB e salário nos estados e municípios? Quanto ele custou? Para onde foi? E como alocar melhor o subsídio?

## O que encontramos

| Pergunta | Resposta | Tipo de análise |
|---|---|---|
| O crédito anda junto com emprego e PIB nos estados? | Não. Nenhuma das 9 medidas passa na correção para 18 testes; 14 testes de robustez, inclusive com 5.570 municípios, não mudam a conclusão | Associação |
| Saber o crédito ajuda a prever o crescimento? | Quase nada: no máximo 5% menos erro no PIB e nada no emprego | Preditiva |
| Quanto custou? | Subsídio estimado de R$ 113 bi em 2011–2017 (R$ de 2024); depois da TLP, os contratos passaram a cobrar mais que o custo do Tesouro | Descritiva |
| Para quem foi? | 44% do subsídio de 2011–2017 foi para grandes empresas em operação direta; o crédito por habitante segue a região (Sul e Centro-Oeste), não a renda | Descritiva |
| Qual crédito rende mais? | Por R$ 1 de subsídio, o crédito indireto automático anda junto com R$ 1,40 de PIB municipal; o direto, com R$ 0,25 | Associação |
| Como alocar? | Uma divisão entre crédito direto e indireto escolhida sob incerteza ganha da atual em mais de 99% dos cenários; um piso de crédito por habitante custaria R$ 6 bi a menos em subsídio | Prescritiva |

Nenhum resultado sobre emprego ou PIB é lido como causa. Os detalhes, as limitações e as fontes estão no [relatório](https://leonardobugarib.github.io/capstone-bndes-/relatorio.html).

## Dados

Todos públicos: BNDES (dados abertos de desembolsos e operações contratadas), Ministério do Trabalho (RAIS), IBGE (PIB estadual e municipal, população, CEMPRE, IPCA), Banco Central (Selic, TJLP, TLP) e Tesouro Nacional (custo de emissão da dívida, Boletim de Subsídios). Registro completo, com links e datas de download, em `research/source_register.csv` e `outputs/tables/download_manifest.csv`.

## Estrutura

```
├── PROJECT_BRIEF.md     pergunta, hipóteses e escopo
├── DECISIONS.md         todas as escolhas de método, registradas antes de rodar
├── STATUS.md, TASKS.md  andamento
├── src/                 todo o código, um script por etapa (ordem em src/README.md)
├── tests/               testes automáticos (pytest)
├── notebooks/           00_reproduzir_tudo.ipynb: roda tudo no Google Colab
├── outputs/             tabelas e figuras geradas pelo código
├── research/            literatura, contexto, registro de fontes, revisões externas
├── site/                site em Quarto (relatório, apresentação, painel, glossário)
├── handoffs/, docs/     registro do fluxo de trabalho
└── data/                raw (intocado), interim, processed (fora do Git)
```

## Como reproduzir

1. Abra `notebooks/00_reproduzir_tudo.ipynb` no Google Colab, ou, num computador com Python 3.11+:
   ```
   pip install -r requirements.txt
   python -m src.download        # baixa as bases públicas para data/raw/
   ```
   e siga a ordem de `src/README.md`.
2. Testes: `python -m pytest -q tests`.
3. Site: instale o [Quarto](https://quarto.org) e rode `quarto render site`.

Os números do site são lidos de `site/_variables.yml`, gerado por `python -m src.site_numeros`: nenhum número é digitado à mão.

## Ferramentas

Python (pandas, statsmodels, linearmodels, LightGBM, SciPy/HiGHS), Quarto e HoloViz/Panel. Assistentes de IA foram usados para escrever código, pesquisar fontes e revisar o texto; as perguntas, as decisões de método e a validação dos resultados são do autor e estão registradas em `DECISIONS.md`.
