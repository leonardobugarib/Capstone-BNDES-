# Onde estamos (atualizado em 2026-12-12)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado). Apresentação: **15/12**.

## Em uma frase
**12/12 (3):** rascunho do site, do relatório e dos slides (T-14/T-15) em `site/` (Quarto). Nenhum número é digitado à mão: `src/site_numeros.py` tira tudo de `outputs/`. Falta renderizar (o Quarto não está instalado nesta máquina) e a sua leitura.

**12/12 (2):** a Perplexity fez a T-28 (CEMPRE) e a T-30 (subsídio oficial), e eu conferi os pontos-chave na fonte. Três achados pedem decisão sua (T-34): a TJ462 é TJLP + 1% a.a. e pode voltar ao custo fiscal; o BNDES define o custo total como **soma** do indexador com os juros (nós compomos); e o salário do CEMPRE só existe com certeza de 2006 em diante.

**12/12 (1):** robustez da H1 e da H2 (T-11) feita. O nulo do emprego e do PIB pelo IPCA se mantém em todos os 14 testes, inclusive com os 5.570 municípios como unidade. O sinal fraco do PIB em volume é frágil: some quando o crédito é medido pela base de operações. A T-26 (H7 e H8) foi reproduzida do zero e commitada.

**03/12 (noite):** H7 porte e H8 crise (T-26) rodadas com o desenho da D-025: as duas são nulas. A região (H6) segue como o único resultado que passa em Holm, agora com 17 testes.

**12/12 (manhã, sessão na nuvem):** o Leonardo liberou os opcionais (D-026, registrada lá como D-025): robustez completa, LightGBM + SHAP e painel interativo com simulador de custo fiscal. O deck de 09–10/12 foi só teste; a versão oficial sai das tabelas finais. Plano dia a dia em `TASKS.md` (AGORA). Mapas por UF feitos em 09/12 (T-31).

**03/12 (tarde):** custo fiscal (T-12) calculado nos três cenários. O subsídio se concentra em 2011–2017 (PSI e TJLP); a partir de 2018, com a TLP, os contratos passam a cobrar mais que o custo do Tesouro. Falta a calibração contra o número oficial (T-30, Perplexity).

**03/12 (manhã):** conferi e refiz do zero a T-24 e a T-25: os números são idênticos aos de 30/11 (o código reproduz tudo em cerca de 1 minuto). Corrigi três pontos de texto e um gráfico (lista no handoff de 03/12). Tudo foi commitado em 03/12, com as decisões D-020 a D-022.

**30/11:** rodamos as hipóteses alternativas (T-25) e a linha do tempo (T-24). Nenhuma delas mostra o crédito do BNDES associado a emprego ou produção. O resultado mais claro é sobre **para onde o dinheiro vai**: o que separa os estados é a região (o Sul recebe muito mais por habitante), não a renda. 

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados e painel UF × ano | 🟢 completos e conferidos | Claude |
| H1 emprego / H2 PIB (T-10) | 🟢 rodados: H1 nula; H2 só um sinal fraco no PIB em volume, que não passa em Holm | Claude |
| H4 a H8 (T-25 e T-26) | 🟢 rodados (H7 porte e H8 crise em 03/12, D-025); 🟡 salário da H5: CEMPRE verificado (T-28); falta decidir período e medida (T-34) e rodar (T-29) | Leonardo; Claude |
| Estudo de evento (TLP e PSI, D-017) | 🔴 nenhum dos dois choques gera primeiro estágio: reportar como nulo | — |
| Linha do tempo (T-24) | 🟢 pesquisa feita com fontes primárias; eras e lista da H8 aprovadas (D-022) | Perplexity; Leonardo |
| Custo fiscal (T-12) | 🟢 calculado nos 3 cenários (D-023); 🟡 série oficial obtida (T-30); falta decidir TJ462 e soma × composição (T-34) e refazer (T-12b) | Leonardo; Claude |
| Robustez da H1/H2 (T-11) | 🟢 feita em 12/12: nada muda na H1 nem na H2 (IPCA); PIB em volume frágil | Claude |
| Revisão independente (T-13) | ⚪ handoff pronto | Perplexity |

## O que os testes mostram (detalhe em `outputs/tables/t25_hipoteses.md`)
Todos são **ASSOCIAÇÃO**. Fizemos 17 testes principais (D-025: uma família só para H1 a H8 e o PSI), por isso usamos a correção de Holm (sobe a régua para não confundir sorte com efeito).

- **H4 setor:** o emprego do setor que recebeu o dinheiro também não acompanha o crédito (+0,58% por 1 p.p. do PIB; p 0,58).
- **H5 produtividade:** o PIB por trabalhador também não (+0,09% pelo IPCA; +0,19% em volume; nenhum passa). O **salário** não foi rodado: nenhuma base baixada tem salário.
- **H6 focalização:** o dinheiro **não** segue a renda do estado. Segue a **região** (único teste na direção prevista que passa em Holm; o Sul recebe +79% por habitante que o Sudeste, com tudo o mais igual). Há um sinal, que não passa em Holm, de que o crédito vai para onde o PIB já vinha crescendo.
- **Estudo de evento do PSI (D-017):** os estados que mais dependiam da taxa fixa **não** perderam mais crédito quando o PSI acabou (31/12/2015). Ganharam até mais, sobretudo em 2020–2023. Esse primeiro estágio "ao contrário" também passa em Holm, no limite (0,0496), mas isso derruba o desenho em vez de apoiá-lo. Sem primeiro estágio, não há leitura causal, como na TLP.
- **H7 porte (T-26):** nem o crédito a MPME (−1,12%, p 0,28) nem o crédito a grandes (+0,05%, p 0,69) acompanham o emprego. O nulo da H1 não vem de uma parte que puxa para cima e outra para baixo. O pequeno sinal do PIB em volume (H2) vem do crédito a grandes (robustez, fora de Holm).
- **H8 crise (T-26):** no ano de queda do PIB, o crédito dos 5 anos anteriores não segura o emprego (−0,46%, p 0,16; o sinal é até o oposto de um amortecedor).
- **Holm com 17 testes:** a região continua passando (0,039), e é o único resultado na direção prevista.
- **Como contar na banca:** "Procuramos o efeito em seis lugares, com regras registradas antes de rodar: emprego total, setor financiado, produtividade, porte da empresa, anos de crise e o fim do PSI. Não está em nenhum deles. O que os dados mostram com clareza é a geografia do crédito."

## Robustez (T-11, detalhe em `outputs/tables/t11_robustez.md`)
ASSOCIAÇÃO. Mudamos uma escolha de cada vez e vimos se a conclusão se mantém (regra fixada antes de rodar).
- **(a) Município como unidade:** 5.570 municípios em vez de 27 UFs. Emprego −0,01% (p 0,648), PIB +0,03% (p 0,086). Nulo. Ficam fora 22% do crédito, marcado como "DIVERSOS" (projetos em vários municípios).
- **(b) Setor público:** a base mensal não separa o setor público, então comparamos na base de operações. Com e sem estados e municípios, o número quase não muda.
- **(c) Com Mercado de Capitais, (d) sem SP, RJ e DF, (e) até 2021:** nada muda.
- **PIB em volume:** o sinal fraco (+0,19%, p 0,029) se mantém em (c), (d) e (e), mas cai para p 0,065–0,076 na base de operações. Tamanho parecido, evidência frágil.

## Custo fiscal (T-12, detalhe em `outputs/tables/t12_custo_fiscal.md`)
DESCRITIVO. Subsídio = quanto o Tesouro deixa de ganhar ao emprestar mais barato que o próprio custo de captação, contrato a contrato, trazido para a data da contratação (D-001, D-023).
- **Regra de apresentação (D-024):** principal com spread (D-001), sempre ao lado da versão sem spread e separado em 2011–2017 e 2018–2023.
- **2011–2023, empresas, cenário DPMFi:** R$ 61 bi líquidos (R$ de 2024), 4,7% do valor emprestado. Selic: R$ 2 bi; NTN-B: R$ 63 bi.
- **O líquido esconde dois períodos opostos:** +R$ 107 bi em 2011–2017 (PSI e TJLP abaixo do custo do Tesouro) e −R$ 46 bi em 2018–2023 (com a TLP, o contrato mais o spread passa a cobrar **acima** do custo do Tesouro).
- **Sem o spread** (só o indexador contra o custo do Tesouro, robustez): R$ 156 bi em 2011–2023. No cenário NTN-B, a TLP dá subsídio quase zero (−R$ 1 bi), como a D-001a previa: a checagem confirma que a conta está certa.
- **Por UF:** SP lidera em valor (R$ 9,7 bi); por habitante, PA (R$ 1.109), MS (R$ 792) e AP (R$ 625).
- **Série oficial (T-30, Boletim do Tesouro):** o implícito oficial de 2011–2023 soma cerca de R$ 224 bi (R$ 204 bi até 2017; R$ 20 bi depois), mais a equalização do PSI à parte. Não é um gabarito: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa.
- **Cobertura:** 88% do valor. Ficam fora TJ462 (6%, quase todo de 2009–2012, a fase mais subsidiada), moeda estrangeira (5%) e outros.

## Linha do tempo (T-24, D-019)
Sete eras, de "Antes da crise global" (2002–2007) a "Nova estratégia" (2023), cada uma com fonte primária. Elas aparecem como faixas de fundo em `outputs/figures/t25_desembolso_eras.png`. Resumo em `research/contexto_macro.md`. Achado útil: a lista de recessão da H8 (2009, 2015, 2016, 2020) é a de **queda do PIB anual**; o CODACE também conta 2003, 2008 e 2014.

## Decisões de 03/12 (T-27, feita)
Você aprovou as três recomendações: **D-020** (salário da H5 pelo CEMPRE do IBGE), **D-021** (ano-base do PSI 2015, com 2014 como robustez) e **D-022** (as 7 eras nos gráficos; H8 com 2009, 2015, 2016 e 2020, rotulados como "anos de queda do PIB anual").

## O que só você pode fazer
1. Pendência antiga: T-03 (reunião de 19/11 no PROJECT_BRIEF).
2. **T-34 (decisões, detalhe em `handoffs/research_to_analysis.md`, entradas de 12/12):** (a) H5 salário: 2006–2023 ou tentar 2002–2005; razão anual da D-020 ou salário médio mensal do IBGE. (b) Custo fiscal: incluir TJ462 como TJLP + 1%? Somar ou compor indexador e juros? (c) Como mostrar a calibração.
3. Pedir ao Perplexity a T-13 (revisão), com os handoffs de 03/12 e de 12/12 (T-11).
4. **Monday** (o conector não está autorizado para o Claude):
   - `T-24 | Linha do tempo 2002-2023 (Perplexity) | Feito 30/11 | Perplexity | research/contexto_macro.md`
   - `T-25 | Hipóteses H4-H6 + estudo de evento PSI | Feito 30/11, conferido 03/12 | Claude | outputs/tables/t25_hipoteses.md`
   - `T-27 | Decidir salário H5, ano-base PSI, eras/H8 | Feito 03/12 (D-020 a D-022) | Leonardo | DECISIONS.md`
   - `T-28 | Verificar o CEMPRE para o salário da H5 | Feito 12/12 | Perplexity | research/respostas_perplexity/2026-12-12_T28_cempre.md`
   - `T-29 | H5 salário médio real (CEMPRE) | A fazer | Claude | outputs/tables/t25_hipoteses.md`
   - `T-12 | Custo fiscal nos 3 cenários | Feito 03/12 | Claude | outputs/tables/t12_custo_fiscal.md`
   - `T-30 | Série oficial do subsídio, TJ462, juros na taxa fixa | Feito 12/12 | Perplexity | research/respostas_perplexity/2026-12-12_T30_subsidio_oficial.md`
   - `T-34 | Decidir H5 salário, TJ462, soma x composição, calibração | A fazer | Leonardo | handoffs/research_to_analysis.md`
   - `T-26 | H7 porte e H8 crise | Feito 03/12, commitado 12/12 | Claude | outputs/tables/t25_hipoteses.md`
   - `T-11 | Robustez H1/H2 (município, setor público, MC, sem SP/RJ/DF, até 2021) | Feito 12/12 | Claude | outputs/tables/t11_robustez.md`

## Próximos passos do Claude
Ver `TASKS.md` (AGORA). Agora: T-14/T-15 (relatório, site Quarto e apresentação oficial em 7 blocos). Depois: T-32 (LightGBM + SHAP) e T-33 (painel). T-29 e T-12b esperam a T-34.

## Onde encontrar
| O que | Onde |
|---|---|
| Hipóteses H4 a H6 e PSI | `outputs/tables/t25_hipoteses.md`, `outputs/figures/t25_coeficientes.png`, `t25_evento_psi.png` |
| Desembolso por era | `outputs/figures/t25_desembolso_eras.png` |
| Custo fiscal | `outputs/tables/t12_custo_fiscal.md`, `outputs/figures/t12_subsidio_ano.png` |
| Linha do tempo | `research/contexto_macro.md` (resumo), `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md` (integral; JSON bruto ao lado), `data/processed/linha_do_tempo.csv` |
| Robustez H1/H2 | `outputs/tables/t11_robustez.md` |
| Modelos H1/H2 e TLP | `outputs/tables/t10_modelos.md`, `outputs/figures/t10_estudo_evento.png` |
| Painel analítico e dicionário | `data/processed/painel_uf_ano.csv`, `outputs/tables/dicionario_painel.md` |
| Código | `src/README.md` (ordem de execução) |
| O que cada agente passou para o outro | `handoffs/` (revisão T-13: entradas de 03/12 e 30/11 em `analysis_to_review.md`) |
