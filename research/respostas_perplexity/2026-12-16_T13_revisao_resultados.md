# T13_revisao_resultados — resposta do Perplexity (perplexity_reason via MCP, 2026-12-16)

> Resposta **integral e sem edição** da ferramenta `perplexity_reason` (servidor MCP de `.mcp.json`). Mensagem de sistema = `PERPLEXITY.md` (abaixo da linha). JSON bruto: `research/respostas_perplexity/2026-12-16_T13_revisao_resultados_bruto.json`. Pergunta enviada: ver o fim deste arquivo (`research/perguntas_perplexity/2026-12-16_T13_revisao_resultados.txt`). Chamada feita pelo Claude com `src/perplexity_mcp.py`.

---

## Síntese da revisão

A auditoria abaixo verifica a coerência **entre os quatro relatórios fornecidos**, não reproduz as estimativas: não recebi código, dados, tabelas de resultados intermediárias nem os arquivos de decisão. Assim, os números do código-fonte e os detalhes da implementação ficam **NÃO VERIFICADOS**. Quando um valor parece reconciliável por uma diferença de cobertura ou arredondamento, indico isso como hipótese, não como fato.

Os rótulos gerais estão adequados: T-25 se apresenta como **ASSOCIAÇÃO**; T-12, como **DESCRITIVO**; T-32, como **PREDITIVO**; e T-35, como **PRESCRITIVO**. Os problemas mais importantes são: a leitura de não significância como evidência de ausência de efeito; a caracterização da estimativa de subsídio da T-12 como “teto” apesar do cenário Selic; e a falta de reconciliação entre os R$ 69,7 bi da T-12 e os R$ 64,9 bi da T-35.

## Registro de problemas

| ID | arquivo | trecho ou número | problema | gravidade | correção exigida | teste de aceitação |
|---|---|---|---|---|---|---|
| R-01 | `outputs/tables/t25_hipoteses.md` | Resumo: “Todos os testes sobre emprego e produção são nulos”; H1/H2/H4/H5/H7/H8 com leitura “nulo”; H6(1): “o BNDES não empresta mais [...] aos estados mais ricos, nem aos mais pobres” | Não rejeitar a hipótese nula não demonstra que o efeito seja zero ou que não haja relação. O próprio relatório apresenta estimativas e erros-padrão; sem intervalos de confiança, a leitura “nulo” pode esconder imprecisão. Isso também enfraquece “achar zero [...] reforça que [...] não aparece no emprego”. | **M** | Trocar “nulo” por “não há evidência estatística suficiente para distinguir a estimativa de zero”; evitar inferir ausência de relação ou usar o resultado de H6 como confirmação de ausência de efeito em H1. Manter as estimativas e, se disponíveis, apresentar intervalos de confiança. | Claude apresenta ICs das estimativas principais e revisa título, resumo e interpretação para não equiparar não rejeição a efeito zero. |
| R-02 | `outputs/tables/t25_hipoteses.md` | H5: título “produtividade”; “o crédito pode financiar máquinas que aumentam a produção sem contratar mais gente” | PIB estadual dividido por emprego formal estadual não mede diretamente a produtividade das empresas financiadas: o numerador cobre a produção estadual, o denominador só emprego formal, e o quociente não identifica os clientes do BNDES. A limitação do denominador aparece depois, mas não corrige a interpretação do indicador como produtividade do crédito. | **M** | Chamá-lo de “PIB estadual por trabalhador formal”, explicando desde a pergunta que é um indicador agregado aproximado, não produtividade das empresas financiadas. | Conferir título, pergunta, tabela e conclusão; nenhum trecho deve atribuir esse quociente diretamente às empresas ou aos projetos financiados. |
| R-03 | `outputs/tables/t25_hipoteses.md` | PSI: “o fim do PSI”; exposição de taxa fixa; “76,9% [...] veio de recursos do Tesouro”; reconhece que taxa fixa não é sinônimo de PSI | O texto reconhece a limitação, mas usa “fim do PSI” como se a exposição identificasse o programa. A proxy mistura taxa fixa do PSI com taxa fixa fora dele; portanto, o evento avalia associação com exposição a taxa fixa, não necessariamente exposição ao PSI. O relatório declara que não há conclusão causal, o que é apropriado. | **M** | Nomear o exercício como estudo de evento por exposição prévia a contratos de taxa fixa, usando “proxy do PSI” no título e na leitura. Não mudar a decisão aprovada; explicitar o limite da proxy. | Conferência textual: nenhum resultado atribui diferenças ao PSI como mecanismo identificado; a proxy e seus limites aparecem no resumo da seção, na tabela e na conclusão. |
| R-04 | `outputs/tables/t12_custo_fiscal.md` | Seção 3: TLP, cenário NTN-B: subsídio **−R$ 29,8 bi**, ou **−14,3%** do valor; frase: “o subsídio da TLP fica perto de zero” | A frase não bate com o valor reportado: −R$ 29,8 bi e −14,3% não são, sem explicação, “perto de zero”. A interpretação sugere que o cenário NTN-B confirma a previsão de subsídio próximo de zero, mas a tabela mostra uma diferença material. | **A** | Corrigir a frase para descrever o valor observado e explicar por que a TLP fica negativa nesse cenário, ou corrigir a tabela se o número estiver errado. Não manter “perto de zero” sem critério explícito. | Recalcular a linha TLP a partir dos dados e reproduzir o valor e a porcentagem; revisar todas as menções a “perto de zero” para que concordem com a tabela. |
| R-05 | `outputs/tables/t12_custo_fiscal.md` | Seção 5: “Teto: saldo cheio até o fim”; cenário Selic: principal **R$ 8,5 bi**, “teto” **R$ 7,9 bi**; no período 2018–2023: −R$ 67,7 bi versus −R$ 28,1 bi | O cenário chamado “teto” não é um teto para o subsídio líquido da Selic: seu valor total é menor que o principal. Há fluxos negativos e a mudança da trajetória do saldo pode reduzir ou elevar o valor líquido; a própria tabela mostra que não vale como limite superior geral. | **M** | Renomear para “contrafactual com saldo cheio” ou equivalente. Dizer que não é limite superior garantido para o subsídio líquido, sobretudo quando há valores negativos. | Teste de texto e números: em cada cenário, exibir principal e contrafactual lado a lado; nenhuma legenda o chama de limite superior geral sem demonstrar isso. |
| R-06 | `outputs/tables/t12_custo_fiscal.md` | Resumo: “quanto o Tesouro deixou de ganhar”; “geraram um subsídio de R$ 70 bi”; seção de calibração esclarece que a conta própria mede taxa cobrada da empresa | O texto distingue corretamente a conta do Tesouro à instituição e a conta própria empresa a empresa. Ainda assim, a manchete pode ser lida como custo orçamentário observado do Tesouro. A estimativa é um subsídio implícito calculado sob benchmarks, cobertura e premissas, não uma medida direta do desembolso fiscal efetivamente realizado. | **M** | Na manchete, usar “estimativa de subsídio implícito sob o cenário DPMFi” e manter a distinção entre custo estimado, despesa orçamentária e custo do financiamento da União ao BNDES. | Um leitor consegue identificar, sem precisar chegar à seção de calibração, que os R$ 69,7 bi são uma estimativa contrafactual de subsídio implícito e não o gasto fiscal observado. |
| R-07 | `outputs/tables/t12_custo_fiscal.md` | Seção 0: “valor presente na data da contratação”; seções 1 e 6 não especificam no texto do resultado a taxa usada para descontar os fluxos | A definição do valor presente não informa, no relatório, a taxa de desconto nem como ela varia por cenário e mês. Sem isso, não é possível conferir a fórmula descrita nem interpretar o valor presente. | **M** | Declarar explicitamente taxa de desconto, convenção temporal e fórmula aplicada a cada cenário, ou apontar para uma fórmula documentada e verificável. | Claude reproduz um contrato de exemplo mês a mês e demonstra que a taxa, o saldo, a inflação e o valor presente reproduzem a linha do resultado. |
| R-08 | `outputs/tables/t12_custo_fiscal.md` e `outputs/tables/t35_prescritivo.md` | T-12: subsídio DPMFi 2011–2023 = **R$ 69,7 bi**; T-35: política “Hoje (observado)” = **R$ 64,9 bi** | Mesmo período e benchmark, mas os totais diferem em R$ 4,8 bi. Uma explicação provável é a exclusão, na T-35, da UF `IE`: a T-12 reporta R$ 4,7 bi de subsídio para `IE`. Isso quase reconcilia os valores, mas a T-35 não documenta essa ponte e a diferença remanescente não está explicada. | **A** | Acrescentar uma reconciliação explícita entre o total de T-12 e a amostra otimizada de T-35: `IE`, cobertura, empresas/setor público, universo, arredondamento e qualquer outra exclusão. Não assumir que `IE` explica tudo sem refazer a soma. | Com valores não arredondados, Claude mostra que o total observado da T-35 é reproduzido a partir das UFs incluídas e quantifica cada exclusão; a soma fecha com diferença explicada. |
| R-09 | `outputs/tables/t32_desempenho.md` | Resumo: emprego, “não muda o erro de forma distinguível de zero”, com base na diferença de MAE −0,10 [−0,24; +0,07]; tabela 2: diferença de RMSE **−0,25 [−0,37; −0,09]** | A leitura geral sobre emprego omite que o RMSE melhora com intervalo que não inclui zero. A conclusão depende da métrica: a diferença de MAE não é distinguível de zero, mas a de RMSE é, segundo os intervalos reportados. | **A** | Separar a conclusão por métrica: MAE não mostra ganho claro; RMSE mostra redução reportada. Evitar resumir ambas como “não muda o erro”. | Recalcular as diferenças e ICs de MAE e RMSE a partir dos erros por estado-ano; o resumo deve reproduzir ambas as conclusões e identificar a métrica de cada uma. |
| R-10 | `outputs/tables/t32_desempenho.md` | Seção 5: variável “BNDES, % do PIB” do ano do resultado; reconhece que o PIB do mesmo ano “carrega um pedaço do que se quer prever” | A variável contemporânea não está disponível antes do ano que se pretende prever, e o denominador contém parte do próprio resultado. A versão com defasagens 1–4 reduz esse problema e dá conclusão semelhante, mas o resumo principal ainda apresenta os resultados como previsão fora do tempo sem distinguir previsão ex ante de previsão com informação contemporânea. | **M** | Identificar claramente a especificação principal como avaliação com variável contemporânea/nowcast, não previsão ex ante; fazer da versão com defasagens 1–4 a referência para a afirmação de previsão antecipada, sem alterar a decisão aprovada de reportar o caso principal. | Demonstrar a disponibilidade temporal de cada variável no corte de previsão; reproduzir os resultados usando apenas informação disponível antes do início do ano-alvo e rotular separadamente os dois exercícios. |
| R-11 | `outputs/tables/t32_desempenho.md` | Seção 4: “sinal clássico de sobreajuste” porque SHAP atribui peso ao BNDES e o LightGBM erra mais | O padrão é compatível com sobreajuste, mas não o demonstra. A atribuição SHAP, por si só, descreve a contribuição do modelo para as previsões; o relatório também não especifica se os valores apresentados são absolutos, médios ou assinados. | **M** | Trocar “sinal clássico” por “compatível com sobreajuste” e documentar exatamente o agregado SHAP e sua unidade. | Recalcular a tabela SHAP a partir dos valores individuais, registrar se usa média de valores absolutos e mostrar que a soma das contribuições mais o valor-base reconcilia previsões, respeitada a convenção descrita. |
| R-12 | `outputs/tables/t32_desempenho.md` | Treino 2006–2016; teste 2017–2023; bootstrap por UF em 27 estados; várias comparações entre modelos, métricas e resultados | Uma única janela temporal permite avaliar esse período de teste, não a estabilidade em outras origens de previsão. Além disso, intervalos reamostrando UFs podem não capturar plenamente choques comuns a todos os estados em um mesmo ano. O relatório compara múltiplos modelos, resultados e métricas, mas não explica como essa multiplicidade afeta a leitura dos ICs. | **M** | Delimitar a conclusão ao teste 2017–2023 e documentar exatamente o bootstrap, incluindo a unidade reamostrada, reestimação dos modelos e tratamento da dependência temporal/comum. Distinguir resultados exploratórios das comparações confirmatórias; não apresentar os ICs como garantia de desempenho geral. | Claude reproduz os ICs com o procedimento descrito e mostra erro por ano e por UF; a conclusão não generaliza para períodos futuros além da janela testada. |
| R-13 | `outputs/tables/t35_prescritivo.md` | “O painel (T-25) não encontrou associação [...]. Por isso o modelo não otimiza empregos”; T-35 é apresentado como “para onde o crédito deveria ir?” | A decisão aprovada D-029 define a otimização como cobertura contra custo, não emprego. O texto, porém, liga a escolha do objetivo ao resultado não significativo de T-25, o que pode sugerir que a falta de associação observada demonstra que emprego não importa ou não responderia à realocação. | **M** | Atribuir a escolha do objetivo ao escopo normativo aprovado em D-029. Descrever T-25 apenas como contexto; dizer que a otimização não estima efeitos em emprego ou PIB. | Revisar a abertura e a conclusão: fica claro que o modelo é um cenário de alocação por custo/cobertura e não uma recomendação baseada em prova de efeito nulo sobre emprego. |
| R-14 | `outputs/tables/t35_prescritivo.md` | Premissas: absorção entre 50% e 150%; resultado “Menor custo, piso por região” = R$ 58,1 bi; seção “Como ler”: esse piso usa banda de ±100%; sensibilidade mostra inviabilidade com ±50% | O relatório apresenta lado a lado uma banda geral de ±50% e um resultado por região que usa ±100%. A nota explica a diferença, mas a tabela principal não identifica diretamente qual banda foi usada em cada política. | **M** | Registrar a banda de absorção em cada linha da tabela de resultados e definir formalmente o piso por região e a precedência das restrições. | Reexecutar cada linha da tabela com as restrições impressas junto à política; Claude comprova viabilidade e reproduz o custo informado para a banda correspondente. |
| R-15 | `outputs/tables/t35_prescritivo.md` | “Economia vs. hoje”: R$ 64,9 bi − R$ 58,1 bi = R$ 6,8 bi pelos valores arredondados, mas tabela informa **R$ 6,9 bi**; população: R$ 64,9 bi − R$ 66,2 bi = −R$ 1,3 bi, mas tabela informa **−R$ 1,2 bi** | As divergências podem resultar de arredondamento dos valores subjacentes, mas o relatório não informa isso. Com os números impressos, as subtrações não fecham exatamente. | **B** | Manter valores não arredondados para calcular economias e acrescentar nota de que diferenças podem não fechar devido ao arredondamento; alternativamente, ajustar os valores exibidos. | Refazer as diferenças com valores não arredondados; após arredondar a apresentação, cada discrepância deve ser explicada pela regra de arredondamento. |
| R-16 | `outputs/tables/t35_prescritivo.md` | Quatro políticas e resultados agregados; não há, no trecho, total de crédito por cenário nem alocação por UF | Sem o total de crédito redistribuído e a alocação resultante por UF, o leitor não consegue conferir visualmente a restrição de mesmo volume, a banda de absorção, o piso ou a solução que produz a economia. | **M** | Acrescentar apêndice/tabela com crédito observado e otimizado por UF, população usada e taxa fixa de subsídio aplicada; informar o valor exato do total mantido constante. | Claude prova que a soma do crédito otimizado iguala o total observado da amostra; cada UF satisfaz as restrições impressas, salvo exceções identificadas e justificadas. |

## Ameaças metodológicas e referências

- **Inferência com 27 clusters:** o bootstrap wild é uma escolha pertinente para poucos grupos, mas não torna automaticamente os p-valores exatos; a distribuição desigual dos clusters e o número efetivo de grupos podem importar. Cameron, Gelbach e Miller discutem que testes assintóticos podem sobre-rejeitar com poucos clusters e avaliam melhorias por bootstrap. O artigo foi aberto e verificado em **16/12/2026**. [web:18]
- **Teste de tendências prévias do PSI:** a não rejeição de pré-tendências não prova que a hipótese de tendências paralelas seja verdadeira. Roth destaca que esses testes podem ter baixo poder e que condicionar a conclusão ao resultado do pré-teste pode distorcer inferência. A T-25 já evita alegação causal, mas convém manter esse limite explícito. Artigo aberto e verificado em **16/12/2026**. [web:31]
- **Validação de previsão:** o corte temporal treino/teste é melhor que embaralhar anos, mas uma única janela não mostra estabilidade entre origens de previsão. A avaliação por origem móvel usa, em cada previsão, somente observações anteriores ao período previsto. A referência consultada descreve esse princípio; foi aberta e verificada em **16/12/2026**. [web:2]

## Veredito curto por arquivo

| Arquivo | Veredito |
|---|---|
| `t25_hipoteses.md` | A família de Holm e o rótulo de associação são coerentes no relatório. Corrigir a linguagem que transforma não significância em efeito zero, caracterizar melhor o indicador de PIB por trabalhador e manter a proxy de taxa fixa separada do PSI propriamente dito. |
| `t12_custo_fiscal.md` | A apresentação é detalhada e identifica limitações importantes, mas a descrição da TLP como próxima de zero contradiz a tabela. “Teto” também não descreve um limite superior geral para valores líquidos. |
| `t32_desempenho.md` | O rótulo preditivo é correto e o vazamento contemporâneo está reconhecido. A manchete de emprego, porém, omite a melhora reportada no RMSE; esclarecer também o caráter retrospectivo da especificação com desembolso contemporâneo. |
| `t35_prescritivo.md` | O rótulo prescritivo é correto e a T-35 reconhece que o cenário não estima efeitos em emprego ou PIB. Antes de interpretar a economia, reconciliar a amostra com T-12 e documentar as bandas/restrições usadas em cada política. |

## As 3 correções mais importantes

1. **T-12 e T-35:** reconciliar os R$ 69,7 bi com os R$ 64,9 bi usando valores não arredondados e explicitando a cobertura de `IE` e demais exclusões.
2. **T-12:** corrigir a frase “subsídio da TLP fica perto de zero” diante de −R$ 29,8 bi e −14,3% no cenário NTN-B; retirar também “teto” como descrição de limite superior geral.
3. **T-32:** revisar a manchete de emprego para separar MAE de RMSE: o primeiro intervalo inclui zero; o segundo, como reportado, não.

## Perguntas para o aluno

- A diferença entre os totais de T-12 e T-35 é inteiramente explicada pela exclusão da UF `IE`, ou há outras diferenças de cobertura? **NÃO VERIFICADO** sem a soma por UF e sem os valores não arredondados.
- A banca deve tratar a especificação preditiva com desembolso contemporâneo como nowcast, reservando o termo “previsão ex ante” para a versão com defasagens 1–4?
- O exercício do PSI deve ser descrito, em todo o relatório, como exposição a taxa fixa — uma proxy imperfeita — em vez de exposição identificada ao programa?

**Passagem do trabalho:** feito o registro independente dos problemas nos quatro resultados. Atualizar `research/methodology_review.md` com a tabela acima e o veredito por arquivo; esta revisão não verifica nem altera as decisões aprovadas. Próxima tarefa: **NÃO VERIFICADO** — o ID da próxima tarefa não consta no material fornecido.

Citations:
[16] https://onlinelibrary.wiley.com/doi/10.1002/jae.2508
[17] https://onlinelibrary.wiley.com/doi/abs/10.1111/ectj.12107
[18] https://www.nber.org/papers/t0344
[19] https://onlinelibrary.wiley.com/doi/suppl/10.1002/jae.2508
[20] https://onlinelibrary.wiley.com/doi/full/10.1111/ectj.12107
[21] https://gregoryeady.com/ResearchMethodsCourse/assets/readings/Cameron,%20A.%20Colin%20et%20al.%20-%202008%20-%20Bootstrap-Based%20Improvement%20for%20Inference%20with%20Clustered%20Errors.pdf
[22] https://pubsonline.informs.org/servlet/linkout?dbid=16&doi=10.1287/mnsc.2023.4979&key=10.1162/rest.90.3.414&suffix=B6
[23] https://www.semanticscholar.org/paper/Bootstrap-Based-Improvements-for-Inference-with-Cameron-Gelbach/f74ab0504b5f9618dadc68f40c2a796febefe74c
[24] https://www.econ.queensu.ca/sites/econ.queensu.ca/files/qed_wp_1314.pdf
[25] https://ideas.repec.org/a/wly/japmet/v32y2017i2p233-254.html
[26] https://ideas.repec.org/p/ags/quedwp/274690.html
[27] http://econ.queensu.ca/faculty/mackinnon/working-papers/qed_wp_1364.pdf
[28] http://econ.queensu.ca/jae/datasets/mackinnon005/mackinnon-webb-appendix.pdf
[29] https://econpapers.repec.org/paper/boccsug17/06.htm
[30] https://www.econstor.eu/bitstream/10419/31404/1/514886757.pdf
[31] https://doi.org/10.1257/aeri.20210236
[32] https://www.aeaweb.org/content/file?id=15847
[33] https://www.semanticscholar.org/paper/Pretest-with-Caution:-Event-Study-Estimates-after-Roth/e997ce06ce3226f7377de5dc8d9cdd6989d501d0
[34] https://arxiv.org/pdf/1804.01208v1
[35] https://arxiv.org/html/2107.02637
[36] https://arxiv.org/html/1804.05785v2
[37] https://www.jstor.org/stable/e48522900
[38] https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research/publication/working-paper/2023/09/07/11-modeling-event-studies-with-heterogeneous-treatment-effects/full-text.pdf
[39] https://www.aeaweb.org/issues/693
[40] https://psantanna.com/files/CGBS_AEAPP.pdf
[41] https://authors.repec.org/pro/pro1247/
[42] https://www.icpsr.umich.edu/sites/view/studies/151982
[43] https://citec.repec.org/s/2023/aeaaerins.html
[44] https://www.nber.org/system/files/working_papers/w29873/revisions/w29873.rev0.pdf
[45] https://scholar.google.com/citations?user=q34WXkMAAAAJ&hl=en
[1] https://arxiv.org/html/2606.00060
[2] https://otexts.robjhyndman.com/fpp2/toolbox.html
[3] https://era.robjhyndman.com/hyndsight/tscv/
[4] https://robjhyndman.com/files/1-ForecastEvaluation.pdf
[5] https://robjhyndman.com/papers/forecast-accuracy.pdf
[6] https://pkg.robjhyndman.com/forecast/reference/tsCV.html
[7] https://talks.robjhyndman.com/hyndsight/tscvexample/
[8] https://otext.robjhyndman.com/uwafiles/5-Cross-validation.pdf
[9] https://talks.robjhyndman.com/nyc2018/1-3-ForecastEvaluation.pdf
[10] https://talks.robjhyndman.com/uwa2017/3-1-Cross-validation.pdf
[11] https://robjhyndman.com/medascin/4-forecast-evaluation.pdf
[12] https://www.nature.com/articles/s41598-024-80018-9
[13] https://www.nature.com/articles/s41598-026-49373-7
[14] https://arxiv.org/html/2512.06932v1
[15] https://arxiv.org/html/2205.09703v1


---

## Pergunta enviada

```
Tarefa T-13 (Responsável = Perplexity): REVISÃO INDEPENDENTE dos resultados do Capstone "BNDES: emprego, PIB e custo fiscal, 2002-2023". Rodada de 16/12/2026.

Contexto (você não tem o repositório; os quatro arquivos de resultado vão na íntegra abaixo, gerados pelo código):
- Painel UF × ano, 27 UFs, 2002–2023. Tratamento = desembolso do BNDES (base mensal, crédito elegível) em % do PIB da UF, defasagens 0 a 4. Resultados: emprego formal (RAIS, estoque em 31/12), PIB real deflacionado pelo IPCA (principal) e PIB em volume (robustez). Efeitos fixos de UF e de ano; erros agrupados por UF; p-valor principal = wild cluster bootstrap restrito por UF (pesos de Webb). Família de Holm com 18 testes (H1 a H8, salário da H5 e PSI). Tudo rotulado como ASSOCIAÇÃO.
- Custo fiscal (DESCRITIVO): subsídio implícito contrato a contrato (bases de operações do BNDES), valor presente na contratação da diferença entre o custo de oportunidade do Tesouro e a taxa do contrato (indexador + juros somados, definição do BNDES), saldo cheio na carência e amortização constante; três cenários (DPMFi principal desde dez/2010, Selic, NTN-B); R$ de 2024; TJ462 = TJLP + 1%. Calibração lado a lado com o implícito oficial do Boletim de Subsídios do Tesouro, como ordem de grandeza.
- Previsão (PREDITIVO): treino 2006–2016, teste 2017–2023, quatro modelos (média do estado, painel sem BNDES, painel com BNDES, LightGBM), bootstrap por UF; SHAP só descritivo.
- Prescritivo (PRESCRITIVO): programação linear que redistribui o mesmo volume de crédito de 2011–2023 entre as UFs ao menor subsídio, com piso por habitante e banda de absorção; taxa de subsídio de cada UF fixa.
- Decisões aprovadas relevantes: D-001/D-001a (definição e cenários do custo), D-005 (painel = associação), D-007 (IPCA, R$ de 2024), D-011 (desembolso da base mensal como tratamento; subsídio da base de operações em análise separada; UF "IE" não atribuível), D-013 (quebra da RAIS 2022–2023), D-014 (DPMFi só desde dez/2010), D-015 (população projetada; PIB em volume como robustez), D-016/D-025 (hipóteses registradas antes de rodar), D-023/D-027 (fórmula do subsídio, TJ462, soma), D-024 (sempre mostrar sem spread e separar 2011–2017 de 2018–2023), D-029 (prescritivo otimiza cobertura contra custo, não emprego).

O que preciso (siga a seção "Revisando o trabalho do Claude" da mensagem de sistema):
1) Para cada um dos quatro arquivos, critique os RESULTADOS e a INTERPRETAÇÃO: os números batem entre si e entre arquivos? as unidades e a deflação estão coerentes? a especificação sustenta a conclusão? algum texto usa linguagem causal sem justificativa, ou diz mais do que o número sustenta? os rótulos (DESCRITIVO, ASSOCIAÇÃO, PREDITIVO, PRESCRITIVO) estão certos? há ameaça metodológica relevante não mencionada (com referência da literatura, se houver)?
2) Registre cada problema numa tabela: ID | arquivo | trecho ou número | problema | gravidade (A = muda uma conclusão ou um número de manchete, ou é erro factual; M = importante para a banca, mas não muda a conclusão; B = redação ou detalhe) | correção exigida | teste de aceitação (como o Claude prova que corrigiu).
3) Seja específico: cite o trecho ou o número exato do arquivo. Não invente números; se precisar de um número externo, dê URL e data de acesso; se não conseguir verificar, escreva NÃO VERIFICADO. Não proponha mudar decisões APROVADAS; se achar que uma decisão é um problema, diga isso como pergunta para o aluno.
4) Termine com: (a) veredito curto por arquivo; (b) as 3 correções mais importantes; (c) perguntas para o aluno.



========== INÍCIO DO ARQUIVO outputs/tables/t25_hipoteses.md ==========

# T-25 e T-26: hipóteses alternativas H4 a H8 (D-016, D-025) e estudo de evento do PSI (D-017)

> Gerado por `src/hypotheses.py` em 2026-12-12. **Tudo é ASSOCIAÇÃO**, menos o estudo de evento, que só poderia ser lido como causal se passasse nos testes, e **não passa** (seção 4). Erros agrupados por UF; p-valor principal = wild cluster bootstrap por UF (9.999 repetições), como na T-10.

## Resumo em uma tela

Cada linha é o teste principal de uma hipótese. Duas colunas de p-valor:

- **p (bootstrap):** chance de ver um número tão grande quanto o nosso se o efeito verdadeiro fosse zero. Abaixo de 0,05 costuma-se dizer "estatisticamente diferente de zero".
- **p (Holm):** o mesmo p-valor corrigido porque fizemos **18 testes** ao mesmo tempo (as hipóteses deste relatório mais H1 e H2 da T-10). Analogia: quem compra muitos bilhetes de rifa tem muito mais chance de ganhar algum por puro acaso. Holm sobe a régua de cada teste para compensar. Só chamamos de associação o que passa nesta régua.

| Hipótese (resultado) | O que o número diz | p (bootstrap) | p (Holm) | Leitura |
|---|---|---|---|---|
| H1 emprego formal (T-10) | +0,00% por 1 p.p. do PIB, 5 anos | 0,984 | 1,000 | nulo |
| H2 PIB real, IPCA (T-10) | +0,09% por 1 p.p. do PIB, 5 anos | 0,402 | 1,000 | nulo |
| H2 PIB em volume (T-10) | +0,19% por 1 p.p. do PIB, 5 anos | 0,029 | 0,431 | sinal fraco (só sem correção) |
| H4 emprego do setor financiado | +0,58% por 1 p.p. do PIB, 5 anos | 0,578 | 1,000 | nulo |
| H5 PIB (IPCA) por trabalhador | +0,09% por 1 p.p. do PIB, 5 anos | 0,721 | 1,000 | nulo |
| H5 PIB em volume por trabalhador | +0,19% por 1 p.p. do PIB, 5 anos | 0,360 | 1,000 | nulo |
| H5 salário médio mensal real (CEMPRE) | +0,01% por 1 p.p. do PIB, 5 anos | 0,932 | 1,000 | nulo |
| H6 PIB por habitante (ano anterior) | -0,039 (elasticidade: +1% de PIB por habitante no ano anterior) | 0,933 | 1,000 | nulo |
| H6 crescimento passado do emprego | -0,007 (+1 p.p. de crescimento médio do emprego nos 3 anos anteriores) | 0,963 | 1,000 | nulo |
| H6 crescimento passado do PIB | 0,068 (+1 p.p. de crescimento médio do PIB real nos 3 anos anteriores) | 0,007 | 0,112 | sinal fraco (só sem correção) |
| H6 região (4 regiões vs Sudeste) | teste conjunto | 0,002 | 0,041 | **associação** (sobrevive a Holm) |
| H7 emprego: crédito a MPME | −1,12% por 1 p.p. do PIB, 5 anos | 0,275 | 1,000 | nulo |
| H7 emprego: crédito a grandes | +0,05% por 1 p.p. do PIB, 5 anos | 0,692 | 1,000 | nulo |
| H8 emprego: diferença no ano de crise | −0,46% no ano de crise vs anos normais, por 1 p.p. do PIB, 5 anos | 0,165 | 1,000 | nulo |
| D-017 PSI: desembolso (1º estágio) | +13,35% após 2015 por +10 p.p. de exposição | 0,003 | 0,053 | sinal **contrário** ao que o desenho precisa (ver seção 4) |
| D-017 PSI: emprego | +0,45% após 2015 por +10 p.p. de exposição | 0,245 | 1,000 | nulo |
| D-017 PSI: PIB (IPCA) | −0,08% após 2015 por +10 p.p. de exposição | 0,893 | 1,000 | nulo |
| D-017 PSI: PIB em volume | +0,51% após 2015 por +10 p.p. de exposição | 0,203 | 1,000 | nulo |

**Em uma frase:** na direção que a hipótese previa, sobrevive à correção de Holm só: H6 região (4 regiões vs Sudeste). Todos os testes sobre emprego e produção são nulos, e o primeiro estágio do PSI tem o sinal contrário ao que o desenho precisa.

**Como contar na banca:** "Testamos, com regras registradas antes de rodar, vários lugares onde o efeito do BNDES poderia estar escondido (setor, produtividade, salário, porte da empresa, anos de crise e o fim do PSI). O que encontramos de mais claro não é sobre emprego, e sim sobre **para onde o dinheiro vai**." Ver a seção 3.

## 1. H4: setor (o emprego do setor financiado cresce?)

**Pergunta.** Talvez o BNDES não mexa no emprego total do estado, mas mexa no emprego **do setor que recebeu o dinheiro**. Analogia: avaliar uma campanha de marketing pelas vendas do produto anunciado, e não pelo faturamento da empresa inteira.

**Como.** Painel UF × setor × ano. Desembolso do setor no estado (em % do PIB do estado, defasagens 0 a 4) contra o crescimento do emprego formal do mesmo setor. Efeito fixo de UF × setor (cada setor de cada estado comparado com ele mesmo) e de setor × ano (tira o ciclo nacional de cada setor, por exemplo o boom da construção).

**Setores.** As seções da CNAE (a classificação oficial de atividades do IBGE, com letras de A a U). O BNDES usa 44 subsetores próprios; o de-para oficial do BNDES liga cada um a códigos CNAE. Quando um subsetor do BNDES cobre mais de uma seção, as seções foram fundidas nos dois lados, para que o dinheiro e o emprego falem do mesmo setor. Fusões: L+M+N (por: ATIV IMOBIL, PROFISSIONAL E ADM); S+T (por: OUTRAS ATIV SERVICOS). Resultado: 18 setores: A (Agropecuária), B (Extrativa), C (Transformação), D (Eletricidade e gás), E (Água e esgoto), F (Construção), G (Comércio), H (Transporte), I (Alojamento e alimentação), J (Informação e comunicação), K (Finanças), L+M+N (Imobiliário/Profissionais/Administrativas), O (Administração pública), P (Educação), Q (Saúde), R (Artes), S+T (Outros serviços/Serviços domésticos), U (Organismos internacionais).

**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB do estado desembolsado num setor está associado a um emprego **+0,58%** nesse setor (p bootstrap = 0,578). Não dá para distinguir de zero: mesmo olhando o setor que recebeu o dinheiro, o emprego não acompanha o crédito.

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| Principal: UF×setor e setor×ano, 2006–2023 | 8.625 | +0,58% | 0,50 | 0,252 | 0,578 |
| Até 2021 (sem a quebra da RAIS) | 7.678 | +0,34% | 0,56 | 0,548 | 0,763 |
| Sem administração pública (seção O) | 8.139 | +0,67% | 0,51 | 0,204 | 0,570 |
| Só células com ≥ 1.000 empregos em 2005 | 7.614 | +0,92% | 0,33 | 0,010 | 0,184 |
| Com efeito fixo extra de UF×ano (tira choques do estado) | 8.625 | +0,33% | 0,45 | 0,462 | 0,596 |

Coeficientes por defasagem (principal): t−0: +0,56%; t−1: −0,45%; t−2: −0,14%; t−3: +0,09%; t−4: +0,53%.

**Checagens.**
- Grade completa: 10.692 células (27 UFs × 18 setores × 22 anos); 486 pares UF × setor na amostra principal; N = 8.625.
- Desembolso por setor somado = desembolso do painel UF × ano? sim (R$ 1.766,0 bi nos setores; R$ 0,0 bi sem setor no de-para: nenhum).
- Empregos da RAIS sem setor (divisão sem seção): 2.250 vínculos-ano.
- Células com emprego zero (sem crescimento calculável, ficam fora): 131.
- O estimador por projeções alternadas (usado no bootstrap) reproduz o PanelOLS: diferença máxima de 1.2e-17 nos coeficientes.

**Limites.** (1) O desembolso é registrado pelo setor do cliente; uma fábrica pode comprar caminhões, e o emprego gerado pode estar em outro setor. (2) Setores pequenos em estados pequenos oscilam muito de um ano para outro; a linha "≥ 1.000 empregos" mostra se isso pesa. (3) A RAIS de 2002 a 2005 usa a CNAE antiga, convertida com pesos de 2006 (T-05); a amostra começa em 2006.

## 2. H5: produtividade (o crédito aumenta a produção por trabalhador?)

**Pergunta.** O crédito pode financiar máquinas que aumentam a produção **sem** contratar mais gente. Se for isso, o emprego não muda, mas o PIB por trabalhador sobe.

**Como.** Mesmo modelo da D-005 (efeitos fixos de UF e de ano, defasagens 0 a 4, desembolso em % do PIB), trocando o resultado por **PIB por trabalhador formal**. Pela D-017, sempre com as duas medidas de PIB lado a lado: deflacionado pelo IPCA (principal) e em volume (produção física).

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| PIB real (IPCA) por trabalhador formal, 2006–2023 | 486 | +0,09% | 0,24 | 0,713 | 0,721 |
| PIB em volume por trabalhador formal, 2006–2023 | 486 | +0,19% | 0,21 | 0,367 | 0,360 |
| PIB real (IPCA) por trabalhador, até 2021 | 432 | −0,04% | 0,16 | 0,797 | 0,820 |
| PIB em volume por trabalhador, até 2021 | 432 | +0,08% | 0,20 | 0,703 | 0,700 |

**Resultado (ASSOCIAÇÃO).** IPCA: +0,09% (p bootstrap 0,721). Volume: +0,19% (p bootstrap 0,360). Como o emprego (H1) deu zero, o PIB por trabalhador praticamente repete o PIB (H2): o pequeno sinal no PIB em volume reaparece aqui, e nada no IPCA.

### 2b. H5 salário (T-29, D-027)

**Pergunta.** Se o crédito deixa as empresas mais produtivas, parte disso pode aparecer no **salário**, mesmo sem mais vagas.

**Medida.** O **salário médio mensal** publicado pelo IBGE no CEMPRE (Cadastro Central de Empresas; variável 10143; tabela 1685 para 2006–2021 e 9509 para 2022–2023), levado a R$ de 2024 pelo IPCA médio do ano (D-007). O IBGE calcula essa média dividindo a massa salarial do ano pelo número médio de assalariados e por 13 (inclui o 13º). A D-027 trocou a razão anual da D-020 por esta medida porque é a que qualquer leitor confere no SIDRA. Mesmo modelo da D-005. O CEMPRE inclui administração pública e entidades sem fins lucrativos, como a RAIS.

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| Salário médio mensal real (CEMPRE), 2007–2023 | 459 | +0,01% | 0,09 | 0,935 | 0,932 |
| Salário médio mensal real, até 2021 (sem a quebra do CEMPRE) | 405 | +0,03% | 0,09 | 0,701 | 0,696 |

**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB desembolsado está associado a um salário médio real **+0,01%** (p bootstrap 0,932). Não dá para distinguir de zero: o crédito também não aparece no salário. Até 2021, sem a quebra: +0,03% (p bootstrap 0,696).

**Checagens.**
- 27 UFs × 18 anos (2006–2023) do CEMPRE, sem célula em sigilo; 0 UF-ano do painel sem salário em 2006–2023.
- A fórmula do IBGE (salários ÷ assalariado médio ÷ 13) reproduz a variável 10143: diferença máxima de 0,0006% (só arredondamento).
- Exemplo: RO, 2023: salário médio mensal do IBGE R$ 3.277,32; a razão antiga da D-020 dividida por 12 daria R$ 3.526,15. As variações anuais das duas medidas têm correlação de 0,61.
- Mediana entre as UFs do salário real: R$ 2.699 em 2006 e R$ 3.420 em 2023 (R$ de 2024).

**Quebra de 2022.** O CEMPRE mudou de metodologia em 2022 (nova tabela, 9509) e, em 2023, o setor público passou a declarar pelo eSocial. O degrau atinge todos os estados no mesmo ano, e o efeito fixo de ano o absorve; o que sobra (o degrau ser diferente entre estados) é o que a versão até 2021 testa. 2002–2005 não foram reconstruídos (D-027).

## 3. H6: focalização (para onde vai o dinheiro?)

**Pergunta.** O BNDES empresta mais para estados mais pobres (papel de desenvolvimento regional) ou para os que já são ricos e crescem (onde há mais projetos)? Isso importa para ler a H1: se o crédito segue o crescimento, a associação com emprego fica contaminada; se não segue, um nulo é mais informativo.

**Como.** Uma regressão do desembolso real por habitante (em log) de cada estado em cada ano contra: PIB por habitante do ano anterior (em log), crescimento médio do emprego e do PIB nos 3 anos anteriores, e a região (Sudeste como referência). Efeito fixo de ano (tira o "tamanho do BNDES" em cada ano). Uma segunda versão compara cada estado com ele mesmo (efeito fixo de UF; aí a região sai, porque não muda no tempo).

| Versão | Variável | Unidade | Coeficiente | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| ln desembolso por habitante; efeito de ano + região | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | -0,039 | 0,296 | 0,896 | 0,933 |
| ln desembolso por habitante; efeito de ano + região | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | -0,007 | 0,041 | 0,858 | 0,963 |
| ln desembolso por habitante; efeito de ano + região | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | 0,068 | 0,019 | 0,001 | 0,007 |
| ln desembolso por habitante; efeito de ano + região | reg_Norte | Norte vs Sudeste | -0,724 | 0,318 | 0,031 | 0,097 |
| ln desembolso por habitante; efeito de ano + região | reg_Nordeste | Nordeste vs Sudeste | -0,985 | 0,323 | 0,005 | 0,087 |
| ln desembolso por habitante; efeito de ano + região | reg_Sul | Sul vs Sudeste | 0,581 | 0,053 | < 0,001 | < 0,001 |
| ln desembolso por habitante; efeito de ano + região | reg_Centro_Oeste | Centro-Oeste vs Sudeste | 0,299 | 0,206 | 0,158 | 0,249 |
| ln desembolso por habitante; efeito de ano + região | região (conjunto) | teste conjunto das 4 regiões vs Sudeste | — | — | < 0,001 | 0,002 |
| Desembolso em % do PIB; efeito de ano + região | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | -1,313 | 0,625 | 0,046 | 0,179 |
| Desembolso em % do PIB; efeito de ano + região | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | -0,019 | 0,117 | 0,873 | 0,948 |
| Desembolso em % do PIB; efeito de ano + região | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | 0,092 | 0,035 | 0,016 | 0,035 |
| Desembolso em % do PIB; efeito de ano + região | reg_Norte | Norte vs Sudeste | 0,165 | 0,761 | 0,830 | 0,856 |
| Desembolso em % do PIB; efeito de ano + região | reg_Nordeste | Nordeste vs Sudeste | -1,007 | 0,583 | 0,096 | 0,175 |
| Desembolso em % do PIB; efeito de ano + região | reg_Sul | Sul vs Sudeste | 0,905 | 0,144 | < 0,001 | 0,002 |
| Desembolso em % do PIB; efeito de ano + região | reg_Centro_Oeste | Centro-Oeste vs Sudeste | 0,991 | 0,381 | 0,015 | 0,026 |
| Dentro do estado: efeitos de UF e de ano (sem região) | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | 2,444 | 0,775 | 0,004 | 0,004 |
| Dentro do estado: efeitos de UF e de ano (sem região) | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | 0,034 | 0,030 | 0,263 | 0,196 |
| Dentro do estado: efeitos de UF e de ano (sem região) | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | -0,020 | 0,025 | 0,437 | 0,450 |

**Como ler.** Na versão principal o resultado está em log: um coeficiente de 0,5 na região significa cerca de e^0,5 − 1 ≈ 65% a mais de desembolso por habitante do que o Sudeste, com o mesmo PIB por habitante e o mesmo crescimento passado. No PIB por habitante, o coeficiente é uma elasticidade: 1,0 = um estado 10% mais rico recebe 10% a mais por habitante.

R² da versão principal: 0,41. Desembolso médio: R$ 810 por habitante por ano (R$ de 2024).

**Leitura (ASSOCIAÇÃO).**

(1) **Renda:** entre estados, o desembolso por habitante não acompanha o PIB por habitante (elasticidade -0,04, p 0,933): o BNDES não empresta mais, por pessoa, aos estados mais ricos, nem aos mais pobres.

(2) **Região:** o que separa os estados é a região (teste conjunto: p 0,002). Diferença de desembolso por habitante em relação ao Sudeste, com renda e crescimento iguais: Norte −52% (p 0,097); Nordeste −63% (p 0,087); Sul +79% (p < 0,001); Centro-Oeste +35% (p 0,249). O Sul é o caso mais nítido.

(3) **Crescimento passado:** estados cujo PIB cresceu mais nos 3 anos anteriores recebem mais (+6,8% de desembolso por habitante para cada 1 p.p. de crescimento médio, p 0,007); o emprego passado não pesa (p 0,963). Esse sinal não passa na correção de Holm, mas aponta na direção que preocupa: o crédito tende a ir para onde a economia já estava acelerando.

(4) **Dentro do mesmo estado:** em anos em que o estado está mais rico do que o normal para ele, recebe mais crédito por habitante (elasticidade 2,44, p 0,004). É coerente com o item 3: o crédito acompanha o ciclo do estado (associação; a direção não é testada). Isso **não** entra na família de Holm (é robustez).

**Por que importa para a H1:** se o crédito vai para onde a economia já ia bem, uma associação positiva com emprego seria suspeita; achar zero mesmo assim reforça que o crédito do BNDES não aparece no emprego estadual.

## 4. D-017: estudo de evento com exposição ao PSI

**Pergunta.** O desenho causal da D-005 (troca TJLP→TLP em 2018) não teve primeiro estágio: o crédito não caiu mais onde a TJLP pesava mais (T-10). A D-017 manda testar outro choque: o **fim do PSI** (Programa de Sustentação do Investimento), que emprestava a **taxa fixa** subsidiada e encolheu a partir de 2015. Estados que dependiam mais da taxa fixa em 2012–2014 deveriam ter perdido mais crédito depois.

**Exposição.** % do valor contratado em 2012–2014 com custo financeiro TAXA FIXA (reembolsável, clientes não públicos, como na dependência de TJLP). Varia de 12,1% (PA) a 85,6% (TO); mediana 59,2%. Valor contratado no período: R$ 388,9 bi, dos quais R$ 37,2 bi com UF `IE` (fora, D-011). Checagem do rótulo "PSI": 76,9% do valor em taxa fixa veio de recursos do Tesouro, que é como o PSI era financiado. A taxa fixa **não é sinônimo** de PSI (há taxa fixa fora do programa), mas é a melhor marca disponível nas bases públicas.

**Como.** ln(resultado) = Σ θ_ano · (exposição/10) · 1[ano] + efeitos fixos de UF e de ano; base = 2015 (último ano em que o PSI podia contratar: o prazo geral acabou em 31/12/2015, pela Lei 12.096; ver T-24); janela 2010–2023. Cada θ diz quanto um estado com +10 p.p. de exposição se afastou, naquele ano, do que era no ano-base, em relação aos menos expostos. **Primeiro estágio** = o crédito cair mais nos estados mais expostos depois de 2015. Sem isso, não há canal para levar o choque ao emprego.

| Ano-base | Resultado | Média dos θ depois do ano-base (+10 p.p. de exposição) | p (EP agrupado) | p (bootstrap) | Tendência antes do ano-base: p (Wald) | p (bootstrap) |
|---|---|---|---|---|---|---|
| 2015 (principal) | Desembolso real (primeiro estágio) | +13,35% | 0,002 | 0,003 | 0,002 | 0,079 |
| 2015 (principal) | Emprego formal | +0,45% | 0,262 | 0,245 | 0,237 | 0,462 |
| 2015 (principal) | PIB real (IPCA) | −0,08% | 0,903 | 0,893 | 0,877 | 0,920 |
| 2015 (principal) | PIB em volume | +0,51% | 0,224 | 0,203 | 0,607 | 0,699 |
| 2014 (robustez) | Desembolso real (primeiro estágio) | +4,74% | 0,386 | 0,389 | 0,133 | 0,331 |
| 2014 (robustez) | Emprego formal | +0,90% | 0,045 | 0,038 | 0,945 | 0,962 |
| 2014 (robustez) | PIB real (IPCA) | −0,12% | 0,890 | 0,882 | 0,774 | 0,832 |
| 2014 (robustez) | PIB em volume | +0,58% | 0,192 | 0,167 | 0,907 | 0,916 |

**Não há primeiro estágio na direção esperada.** O desenho precisa que os estados mais expostos à taxa fixa percam **mais** crédito quando o PSI acaba. Aconteceu o contrário ou nada: a média depois de 2015 é +13,4% (p bootstrap 0,003). Ano a ano, a diferença entre os grupos é pequena e imprecisa de 2016 a 2019 (média +6,9%), e os mais expostos só se descolam **para cima** em 2020–2023 (média +19,8%), na era da pandemia, que não tem a ver com o PSI. Com ano-base 2015 o número fica maior porque 2015 já foi um ano de queda para os mais expostos (o PSI encolheu antes de acabar): comparar com um ano ruim faz todo o resto parecer melhor. Por isso mostramos também o ano-base 2014. Conclusão: como na TJLP→TLP, a queda do crédito do BNDES depois de 2015 foi geral e fica no efeito de ano. **Nenhum resultado desta seção pode ser lido como causal.** Reportamos o nulo (D-017).

Gráfico: `outputs/figures/t25_evento_psi.png` (com as eras da linha do tempo ao fundo).

## 5. H7: porte (o crédito a micro, pequenas e médias empresas pesa diferente?)

**Pergunta.** Talvez o crédito a empresas menores, que dependem mais de financiamento, apareça no emprego, e o crédito a grandes, não. Analogia: R$ 1 milhão para uma padaria que quer abrir outra loja tende a virar contratação; para uma siderúrgica, pode virar só uma máquina nova.

**Como (D-025).** O mesmo modelo da H1 (efeitos fixos de UF e de ano, defasagens de 0 a 4), mas com o desembolso separado em dois: MPME (micro, pequena e média) e grandes, cada um em % do PIB do estado, no mesmo modelo. Base mensal (a mesma da H1): MPME + grandes = exatamente o desembolso da H1 (diferença de menos de R$ 0,01 por UF-ano). As MPMEs ficam com 38,2% do valor de 2002 a 2023.

**Resultado (ASSOCIAÇÃO).** Crédito a MPME: −1,12% de emprego por 1 p.p. do PIB, somando 5 anos (p bootstrap 0,275; não dá para distinguir de zero); crédito a grandes: +0,05% de emprego por 1 p.p. do PIB, somando 5 anos (p bootstrap 0,692; não dá para distinguir de zero). Diferença entre os dois: −1,17% (p bootstrap 0,272).

| Especificação | Parte | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| Emprego formal, 2006–2023 (base mensal) | MPME | 486 | −1,12% | 0,98 | 0,262 | 0,275 |
| Emprego formal, 2006–2023 (base mensal) | grandes | 486 | +0,05% | 0,17 | 0,765 | 0,692 |
| Emprego formal, 2006–2023 (base mensal) | diferença MPME − grandes | 486 | −1,17% | 1,01 | 0,258 | 0,272 |
| PIB real (IPCA), 2006–2023 | MPME | 486 | +0,62% | 0,94 | 0,518 | 0,544 |
| PIB real (IPCA), 2006–2023 | grandes | 486 | +0,08% | 0,11 | 0,448 | 0,375 |
| PIB real (IPCA), 2006–2023 | diferença MPME − grandes | 486 | +0,53% | 0,95 | 0,581 | 0,608 |
| PIB em volume, 2006–2023 | MPME | 486 | +0,12% | 0,67 | 0,860 | 0,861 |
| PIB em volume, 2006–2023 | grandes | 486 | +0,17% | 0,06 | 0,010 | 0,030 |
| PIB em volume, 2006–2023 | diferença MPME − grandes | 486 | −0,06% | 0,69 | 0,936 | 0,939 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | MPME | 432 | −0,49% | 1,21 | 0,685 | 0,696 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | grandes | 432 | +0,15% | 0,14 | 0,278 | 0,522 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | diferença MPME − grandes | 432 | −0,65% | 1,26 | 0,611 | 0,623 |
| Emprego formal, base de operações sem setor público | MPME | 486 | −2,22% | 1,32 | 0,104 | 0,112 |
| Emprego formal, base de operações sem setor público | grandes | 486 | +0,07% | 0,14 | 0,639 | 0,722 |
| Emprego formal, base de operações sem setor público | diferença MPME − grandes | 486 | −2,29% | 1,33 | 0,097 | 0,101 |

Na base de operações sem o setor público (robustez), as MPMEs ficam com 32,0% do valor; o valor fica no ano do contrato, não no da liberação.

**Leitura.** Nenhum dos dois tipos de crédito acompanha o emprego do estado, e a diferença entre eles também não se distingue de zero. Ou seja, o nulo da H1 não vem de uma parte que puxa para cima e outra que puxa para baixo. O resultado vale também até 2021 e na base de operações sem o setor público. Nas robustezes, o pequeno sinal do PIB em volume que já aparecia na H2 vem do crédito a grandes (+0,17%, p bootstrap 0,030); é robustez, fora da família de Holm.

## 6. H8: amortecedor de crise (o crédito segura o emprego nos anos ruins?)

**Pergunta.** Talvez o crédito do BNDES não mude o emprego em anos normais, mas ajude a segurar empregos quando a economia cai. Analogia: um seguro que não faz diferença no dia a dia, só no acidente.

**Como (D-025).** O modelo da H1 mais a interação de cada defasagem do desembolso com o ano de queda do PIB anual (2009, 2015, 2016, 2020; D-022). O efeito fixo de ano já tira a queda geral daquele ano; a interação pergunta se, **dentro** do ano de crise, os estados que tinham recebido mais crédito perderam menos emprego. O teste é a soma das 5 interações.

**Resultado (ASSOCIAÇÃO).** No ano de crise, a associação entre o crédito dos 5 anos anteriores e o emprego muda em −0,46% por 1 p.p. do PIB, em relação a anos normais (p bootstrap 0,165). O sinal é negativo, o oposto de um amortecedor (um amortecedor daria um número positivo: mais crédito, menos emprego perdido). Não dá para distinguir de zero: não há sinal de amortecedor. Em anos normais, a associação é +0,02% (p bootstrap 0,903).

| Especificação | Parte | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| Emprego formal, 2006–2023 | a mais no ano de crise (interação) | 486 | −0,46% | 0,33 | 0,176 | 0,165 |
| Emprego formal, 2006–2023 | anos normais | 486 | +0,02% | 0,15 | 0,909 | 0,903 |
| PIB real (IPCA), 2006–2023 | a mais no ano de crise (interação) | 486 | +0,63% | 0,40 | 0,126 | 0,137 |
| PIB real (IPCA), 2006–2023 | anos normais | 486 | −0,02% | 0,12 | 0,880 | 0,880 |
| PIB em volume, 2006–2023 | a mais no ano de crise (interação) | 486 | −0,37% | 0,20 | 0,079 | 0,080 |
| PIB em volume, 2006–2023 | anos normais | 486 | +0,21% | 0,10 | 0,039 | 0,026 |
| Emprego formal, sem 2020 (pandemia) | a mais no ano de crise (interação) | 459 | −0,31% | 0,35 | 0,382 | 0,489 |
| Emprego formal, sem 2020 (pandemia) | anos normais | 459 | +0,01% | 0,17 | 0,971 | 0,972 |
| Emprego formal, até 2021 | a mais no ano de crise (interação) | 432 | −0,42% | 0,33 | 0,212 | 0,210 |
| Emprego formal, até 2021 | anos normais | 432 | +0,14% | 0,12 | 0,259 | 0,447 |

A linha "anos normais" é o efeito acumulado fora da crise no mesmo modelo; a linha "interação" é o que muda no ano de crise.

## 7. A família de testes e a correção de Holm

Família = o teste principal de cada pergunta: H1 e H2 (T-10, p do bootstrap de lá), H4, H5 (PIB por trabalhador nas duas medidas e salário, T-29), H6 (três variáveis contínuas e a região em conjunto), H7 (MPME e grandes), H8 (interação com a crise; fase 2, D-025) e D-017 (primeiro estágio, emprego e as duas medidas de PIB). Total: 18 testes. As especificações de robustez **não** entram na família: elas servem para ver se o teste principal é frágil, não para dar mais chances de achar algo.

Holm, em uma frase: ordena os p-valores do menor para o maior e multiplica o 1º pelo número de testes (18), o 2º por 17, e assim por diante, sem deixar a ordem inverter.

## 8. Premissas, falhas e limites

1. **ASSOCIAÇÃO em tudo.** O BNDES escolhe onde emprestar; nenhum desses coeficientes diz "o crédito causou".
2. **H4:** o setor do crédito é o do cliente, não o do emprego gerado; fusões de seções para casar as duas classificações (listadas acima).
3. **H5:** o salário (T-29) é o salário médio mensal do CEMPRE, que mede outra população que a RAIS (unidades locais do cadastro do IBGE) e começa em 2006; 2022–2023 são quebra. O PIB por trabalhador usa o emprego **formal** no denominador; mudanças na formalização mexem no indicador. As versões até 2021 evitam a quebra da RAIS (D-013).
4. **H6:** crescimento passado medido como média de 3 anos (t−1 a t−3) para não depender de um ano atípico. Escolha nossa; o PIB por habitante usa a população projetada (D-015).
5. **D-017:** taxa fixa como marca do PSI; ano-base 2015 (robustez: 2014). O fim do PSI coincide com a recessão de 2015–2016 e com a TLP em 2018, então o pós-choque mistura eventos. A linha do tempo (T-24) mostra esses marcos.
6. **H7:** na base mensal, o setor público entra como "grande" (na base de operações, cerca de 18% do porte grande é setor público); a robustez com a base de operações sem setor público mostra o tamanho disso. O porte é o informado pelo BNDES na liberação.
7. **H8:** só 4 anos de crise (2009, 2015, 2016, 2020; D-022) e 27 UFs: pouca informação para separar o efeito da crise. A pandemia (2020) é uma crise de outra natureza; a versão sem 2020 mostra se ela domina o resultado.
8. **Bootstrap:** 27 grupos; o teste conjunto (Wald) com poucos grupos tende a rejeitar demais, por isso o bootstrap é o p de referência.

## 9. Decisões já tomadas e pendências

- **Ano-base do PSI (D-021):** 2015 como principal e 2014 como robustez.
- **Salário da H5 (D-020, D-027):** salário médio mensal do CEMPRE (variável 10143), 2006–2023, com versão até 2021; rodado na T-29.
- **Desenho da fase 2 (D-025):** H7 pela base mensal, H8 como interação com o ano de crise, uma família de Holm só.

========== FIM DO ARQUIVO outputs/tables/t25_hipoteses.md ==========


========== INÍCIO DO ARQUIVO outputs/tables/t12_custo_fiscal.md ==========

# T-12: custo fiscal (subsídio implícito) dos contratos do BNDES, 2002 a 2023

> Gerado por `src/fiscal_cost.py` em 2026-12-12. **DESCRITIVO**: uma estimativa contábil de quanto o crédito do BNDES custou ao Tesouro, não um efeito causal. Regras: D-001, D-001a (três cenários sempre juntos), D-004, D-007, D-011, D-014 e D-023. Análise separada do modelo de emprego (D-011): aqui não há razão custo por emprego. **Atualizado na T-12b (D-027):** TJ462 entra como TJLP + 1% a.a. e o custo do contrato é o indexador **somado** aos juros; a seção 0 mostra o que mudou.

## Resumo em uma tela

**A pergunta.** Quanto o Tesouro deixou de ganhar ao emprestar, via BNDES, mais barato do que o próprio custo de captação? Analogia: um pai que pega dinheiro no banco a 12% ao ano e empresta ao filho a 7%. O custo para o pai é a diferença, 5% ao ano sobre o saldo, enquanto o filho estiver devendo.

**Como.** Para cada contrato: (custo de oportunidade do Tesouro − taxa do contrato) × saldo devedor, mês a mês, trazido a valor presente na data da contratação. O custo de oportunidade tem três versões (D-001a): **DPMFi** (o custo médio a que o Tesouro emitiu dívida nos 12 meses anteriores; é a régua oficial do Tesouro e a principal), **Selic** (juro de curto prazo; costuma ser o teto) e **NTN-B de 5 anos** (juro real de longo prazo mais a inflação esperada).

**Manchete (2011 a 2023, empresas, cenário DPMFi).** Contratos com R$ 1.370 bi desembolsados (R$ de 2024) geraram um subsídio de **R$ 70 bi**, ou **5,1% do valor emprestado**. Nos outros cenários: Selic R$ 9 bi (0,6%); NTN-B R$ 70 bi (5,1%).

**Por que esse tamanho.** Em média, o contrato cobrava 8,6% ao ano, enquanto o Tesouro captava a 10,5% (DPMFi). O prazo médio foi de 9,4 anos, mas o saldo cai durante a amortização.

| Cenário | Subsídio 2011–2023 (R$ bi de 2024) | % do valor | Teto: saldo cheio até o fim (R$ bi) | Taxa média do contrato (% a.a.) | Custo de oportunidade médio (% a.a.) |
|---|---|---|---|---|---|
| DPMFi (principal) | 69,7 | 5,1 | 101,5 | 8,62 | 10,46 |
| Selic | 8,5 | 0,6 | 7,9 | 8,62 | 9,47 |
| NTN-B 5 anos | 70,5 | 5,1 | 103,0 | 8,62 | 10,47 |

**Atenção: o total líquido esconde dois períodos opostos.** Até 2017 os contratos (PSI, TJLP) cobravam menos que o custo do Tesouro. A partir de 2018, com a TLP, a taxa do contrato passa a ficar **acima** do custo do Tesouro, porque inclui o spread: a margem que o BNDES e o banco repassador cobram pelo risco de calote e pelo trabalho. Esse spread não é lucro do Tesouro; é o preço do risco. Por isso mostramos também a versão **sem spread** (só o indexador contra o custo do Tesouro), que isola a parte que é política de juros.

| Período | Desembolsado (R$ bi) | DPMFi | Selic | NTN-B | DPMFi sem spread | Selic sem spread | NTN-B sem spread |
|---|---|---|---|---|---|---|---|
| 2011–2017 | 1.026 | 113,0 | 76,2 | 108,0 | 171,6 | 137,6 | 167,6 |
| 2018–2023 | 344 | -43,3 | -67,7 | -37,5 | -6,3 | -28,1 | -1,1 |
| 2011–2023 | 1.370 | 69,7 | 8,5 | 70,5 | 165,3 | 109,5 | 166,5 |

Valores em R$ bi de 2024, empresas. "Sem spread" é robustez: a D-001 manda usar a taxa do contrato, que é a versão principal.

Período inteiro (2002–2023, só Selic e NTN-B têm cobertura antes de dez/2010): Selic R$ 96 bi; NTN-B R$ 150 bi (este só desde dez/2004).

## 0. O que mudou desde 03/12 (T-12b, D-027)

Duas mudanças, aprovadas pelo o aluno em 12/12, ambas para seguir a definição do próprio BNDES em vez de uma escolha nossa:

1. **Soma em vez de composição.** O dicionário de dados do BNDES (p. 1) define o custo total do cliente como a **soma** do custo financeiro (o indexador) com os juros. Até 03/12 nós **compúnhamos** as duas taxas, como se faz com juros sobre juros. Exemplo: TJLP de 6% e juros de 2% dão 8,00% na soma e 8,12% na composição. A soma cobra um pouco **menos** do cliente, então o subsídio sobe um pouco.
2. **TJ462 volta para a conta** como TJLP + 1% a.a. (Circular BNDES nº 52/2009). Ela era 6% do valor e ficava fora por falta de definição verificada. Quase toda é de 2009 a 2012, a fase mais subsidiada.

**Conferência pedida pela D-027: o 1% já estava dentro de `juros`?** Não, pelo que os dados mostram. Comparamos contratos TJ462 e TJLP do mesmo canal (mesma base, produto, instrumento e ano; 20 células com pelo menos 20 contratos de cada, 33% do valor TJ462). Se o 1% estivesse embutido, o `juros` da TJ462 ficaria cerca de 1 p.p. acima. A diferença mediana é de **0,12 p.p.** (ponderada pelo valor: 0,34 p.p.; metade das células entre 0,00 e 0,43 p.p.). Ou seja, o spread é o mesmo, e o 1% está no indexador. Somá-lo não conta nada duas vezes. Detalhe: `data/processed/t12b_tj462_juros.csv`.

**Cobertura.** Passa de 88,2% para **94,0%** do valor reembolsável das empresas (2002–2023).

| Período | Cenário | Até 03/12 (composição, sem TJ462) | Efeito da soma | Efeito da TJ462 | Agora (T-12b) | Sem spread até 03/12 | Sem spread agora |
|---|---|---|---|---|---|---|---|
| 2011–2017 | DPMFi (principal) | 106,8 | 3,2 | 2,9 | **113,0** | 162,1 | 171,6 |
| 2011–2017 | Selic | 73,0 | 3,4 | -0,1 | **76,2** | 130,9 | 137,6 |
| 2011–2017 | NTN-B 5 anos | 103,0 | 3,3 | 1,7 | **108,0** | 159,2 | 167,6 |
| 2018–2023 | DPMFi (principal) | -46,2 | 2,9 | 0,0 | **-43,3** | -6,3 | -6,3 |
| 2018–2023 | Selic | -70,7 | 3,0 | 0,0 | **-67,7** | -28,1 | -28,1 |
| 2018–2023 | NTN-B 5 anos | -40,3 | 2,8 | 0,0 | **-37,5** | -1,1 | -1,1 |
| 2011–2023 | DPMFi (principal) | 60,6 | 6,1 | 2,9 | **69,7** | 155,8 | 165,3 |
| 2011–2023 | Selic | 2,2 | 6,4 | -0,1 | **8,5** | 102,9 | 109,5 |
| 2011–2023 | NTN-B 5 anos | 62,7 | 6,1 | 1,7 | **70,5** | 158,1 | 166,5 |

**Em linguagem simples.** No cenário principal (DPMFi, 2011–2023), o subsídio líquido passa de R$ 61 bi para R$ 70 bi. A troca da composição pela soma acrescenta R$ 6 bi: em cada contrato a diferença é de décimos de ponto percentual, mas ela se repete por anos em centenas de bilhões de reais. A TJ462 acrescenta R$ 3 bi (no cenário DPMFi, que só começa em 2011, fica de fora a TJ462 de 2009 e 2010). Os números de 03/12 continuam no histórico do repositório; a partir daqui, valem os desta versão.

## Calibração: o nosso número ao lado do oficial (D-001, D-027)

> **Ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa.** Não é um teste de acerto: as duas contas medem elos diferentes da mesma corrente.

**O que é cada coluna.** O **implícito oficial** é o que o Tesouro publica no Boletim de Subsídios (Tabela I, "Empréstimo da União ao BNDES"): quanto a União deixou de ganhar, **no ano**, por ter emprestado ao BNDES a uma taxa abaixo do próprio custo de captação. O **nosso** é, para os contratos **assinados** naquele ano, o valor presente de toda a diferença entre o custo do Tesouro e a taxa cobrada da **empresa**. Analogia: o oficial é a conta de luz de cada mês; o nosso é o custo de todos os aparelhos comprados naquele mês, pela vida útil deles. A **equalização** (subsídio explícito do PSI) é paga à parte pelo Tesouro e não entra no implícito.

| Ano | Nosso, DPMFi (com spread) | Nosso, DPMFi sem spread | Implícito oficial (União → BNDES) | Equalização do PSI ao BNDES (explícito) |
|---|---|---|---|---|
| 2011 | 21,4 | 32,2 | 22,1 | 10,9 |
| 2012 | 33,4 | 49,3 | 24,5 | 9,1 |
| 2013 | 23,9 | 32,0 | 19,9 | 11,2 |
| 2014 | 22,8 | 29,1 | 37,4 | 13,8 |
| 2015 | 6,7 | 12,7 | 30,6 | 15,4 |
| 2016 | 3,8 | 8,3 | 43,2 | 13,5 |
| 2017 | 0,9 | 8,1 | 22,5 | 8,7 |
| 2018 | -9,6 | -1,1 | 7,0 | 5,1 |
| 2019 | -5,9 | 0,5 | 2,9 | 3,0 |
| 2020 | -12,3 | -2,4 | 1,9 | 1,4 |
| 2021 | -9,4 | -3,3 | 2,4 | 0,8 |
| 2022 | -4,4 | -0,5 | 3,8 | 0,6 |
| 2023 | -1,8 | 0,5 | 2,1 | 0,3 |
| **2011–2017** | **113** | **172** | **200** | **83** |
| **2018–2023** | **-43** | **-6** | **20** | **11** |
| **2011–2023** | **70** | **165** | **220** | **94** |

R$ bi de 2024 (o oficial, em R$ correntes no Boletim, foi levado a 2024 pelo IPCA médio do ano, a mesma régua do nosso). Fonte oficial: Boletim de Subsídios do Tesouro Nacional ao BNDES e à FINEP, 5º bimestre de 2026, Tabela I, p. 4 (`data/raw/`).

**Leitura.** Em 2011–2023, o implícito oficial soma R$ 220 bi; o nosso, R$ 70 bi com spread e R$ 165 bi sem spread. De 2011 a 2014 as duas séries ficam na mesma faixa (R$ 20 a 37 bi por ano). De 2015 a 2017 o nosso cai (R$ 1 a 7 bi), porque olha só os contratos **novos**, que ficaram menores e mais caros, enquanto o oficial continua alto (R$ 22 a 43 bi), porque cobra juros sobre o **estoque** que a União já tinha emprestado ao BNDES. De 2018 em diante o oficial cai para poucos bilhões e o nosso fica negativo. Três motivos para não baterem: (1) o oficial é o fluxo de cada ano sobre o **estoque** emprestado ao BNDES (inclusive contratos antigos); o nosso põe todo o custo futuro no ano da assinatura; (2) o oficial cobre só o dinheiro que o Tesouro emprestou ao BNDES, e não o FAT nem os recursos próprios do banco; (3) depois de 2018 o nosso fica negativo porque o spread cobrado da empresa passa o custo do Tesouro, enquanto o oficial continua medindo o elo União → BNDES.

## 1. O que entrou na conta (cobertura)

Reembolsável de 2002 a 2023: R$ 2.979 bi desembolsados (R$ de 2024), dos quais R$ 433 bi com o setor público (fora do principal pela D-004; entra na robustez, seção 5). Para empresas: R$ 2.546 bi.

| Situação | R$ bi de 2024 | % |
|---|---|---|
| calculado | 2.393,1 | 94,0 |
| fora: indexador sem fórmula | 153,3 | 6,0 |
| fora: taxa do indexador ausente no mês | 0,1 | 0,0 |

Indexadores fora da conta (D-023: sem fórmula verificada; nenhum valor inventado):

| Indexador | R$ bi de 2024 | % do valor das empresas |
|---|---|---|
| US$ / CESTA | 135,3 | 5,32 |
| CDI | 10,4 | 0,41 |
| 104,5% DO CDI | 2,9 | 0,11 |
| TJ453 | 2,6 | 0,10 |
| TAXA REFERENCIAL (TR) | 0,8 | 0,03 |
| TJ6 | 0,6 | 0,02 |
| 75% DA SELIC | 0,5 | 0,02 |
| OUTROS | 0,1 | 0,00 |
| TJ3 | 0,1 | 0,00 |
| 90% DA SELIC | 0,0 | 0,00 |
| TAXA REFERENCIAL (TR | 0,0 | 0,00 |
| FAN | 0,0 | 0,00 |

As bases de operações não têm exportação (EXIM) nem Mercado de Capitais: esses itens só existem na base mensal de desembolsos (D-004, D-011).

## 2. Por ano de contratação

O subsídio fica no ano em que o contrato foi assinado, mesmo que o custo se espalhe pelos anos seguintes (visão na contratação, D-023). Antes de 2011 não há DPMFi (D-014) e antes de 2005 não há NTN-B: aparece "—".

| Ano | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B |
|---|---|---|---|---|---|---|---|
| 2002 | 61,8 | — | 12,0 | — | — | 19,4 | — |
| 2003 | 46,2 | — | 6,8 | — | — | 14,7 | — |
| 2004 | 59,1 | — | 3,4 | — | — | 5,7 | — |
| 2005 | 72,5 | — | 8,1 | 2,7 | — | 11,2 | 3,7 |
| 2006 | 93,2 | — | 8,2 | 7,4 | — | 8,8 | 7,9 |
| 2007 | 151,4 | — | 10,7 | 9,3 | — | 7,1 | 6,1 |
| 2008 | 142,4 | — | 14,8 | 19,0 | — | 10,4 | 13,3 |
| 2009 | 207,1 | — | 10,0 | 19,3 | — | 4,8 | 9,3 |
| 2010 | 188,8 | — | 13,9 | 21,7 | — | 7,3 | 11,5 |
| 2011 | 191,6 | 21,4 | 18,8 | 19,4 | 11,2 | 9,8 | 10,1 |
| 2012 | 257,4 | 33,4 | 4,8 | 18,6 | 13,0 | 1,8 | 7,2 |
| 2013 | 207,0 | 23,9 | 20,1 | 34,1 | 11,5 | 9,7 | 16,5 |
| 2014 | 179,6 | 22,8 | 22,6 | 29,1 | 12,7 | 12,6 | 16,2 |
| 2015 | 81,8 | 6,7 | 8,4 | 8,4 | 8,2 | 10,3 | 10,3 |
| 2016 | 47,5 | 3,8 | 3,9 | 1,3 | 8,0 | 8,3 | 2,7 |
| 2017 | 61,6 | 0,9 | -2,4 | -3,0 | 1,5 | -3,9 | -4,9 |
| 2018 | 74,8 | -9,6 | -16,2 | -7,6 | -12,8 | -21,6 | -10,1 |
| 2019 | 48,9 | -5,9 | -12,3 | -7,7 | -12,2 | -25,2 | -15,8 |
| 2020 | 61,4 | -12,3 | -25,3 | -9,1 | -19,9 | -41,2 | -14,8 |
| 2021 | 49,8 | -9,4 | -11,6 | -3,8 | -18,9 | -23,3 | -7,6 |
| 2022 | 58,7 | -4,4 | -1,3 | -4,7 | -7,5 | -2,2 | -7,9 |
| 2023 | 50,4 | -1,8 | -1,0 | -4,6 | -3,5 | -2,0 | -9,2 |

Leitura: o subsídio se concentra em 2009 a 2015 (PSI, taxa fixa baixa, e TJLP bem abaixo do custo do Tesouro). Depois de 2018 a TLP aproxima a taxa do contrato do custo de mercado, e o subsídio cai perto de zero ou fica negativo. Ver o gráfico `outputs/figures/t12_subsidio_ano.png`.

## 3. Por indexador (2011–2023)

Onde está o subsídio. Taxa fixa (PSI) e TJLP eram bem mais baratas que o custo do Tesouro; a TLP foi desenhada para acompanhar o custo de mercado (por isso, no cenário NTN-B, o subsídio da TLP fica perto de zero, como a D-001a previa).

| Indexador | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B | Taxa média do contrato (% a.a.) |
|---|---|---|---|---|---|---|---|---|
| TAXA FIXA | 504,7 | 66,9 | 55,6 | 70,7 | 13,3 | 11,0 | 14,0 | 6,05 |
| TJLP | 481,0 | 42,2 | 17,1 | 33,9 | 8,8 | 3,6 | 7,0 | 8,98 |
| TJ462 | 79,8 | 2,9 | -0,1 | 1,7 | 3,7 | -0,1 | 2,1 | 10,21 |
| IPCA | 6,6 | 0,3 | 0,1 | 0,3 | 5,0 | 1,9 | 4,9 | 9,13 |
| SELIC | 90,0 | -7,5 | -8,6 | -6,3 | -8,4 | -9,6 | -7,0 | 13,39 |
| TLP | 208,3 | -35,2 | -55,6 | -29,8 | -16,9 | -26,7 | -14,3 | 11,32 |

## 4. Ranking por UF (2011–2023, empresas)

UF = a informada no contrato (não necessariamente onde o projeto acontece). Contratos com UF `IE` (não atribuível, D-011) ficam fora do ranking: R$ 4,7 bi de subsídio DPMFi sobre R$ 130 bi. Por habitante = subsídio total do período dividido pela população média do período (D-015).

| UF | Posição | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio DPMFi por habitante (R$) | % do valor, DPMFi | Selic (R$ bi) | NTN-B (R$ bi) |
|---|---|---|---|---|---|---|---|
| SP | 1 | 305,5 | 11,6 | 260 | 3,8 | 3,0 | 15,7 |
| PA | 2 | 67,6 | 9,6 | 1.160 | 14,1 | 0,2 | 5,6 |
| PR | 3 | 120,8 | 7,3 | 646 | 6,0 | 3,1 | 7,8 |
| MG | 4 | 119,1 | 5,2 | 250 | 4,3 | 0,1 | 5,4 |
| RS | 5 | 94,7 | 5,1 | 461 | 5,4 | 1,0 | 4,5 |
| SC | 6 | 78,1 | 4,0 | 564 | 5,2 | 2,0 | 4,1 |
| PE | 7 | 30,0 | 3,0 | 327 | 10,1 | 1,6 | 3,1 |
| BA | 8 | 70,7 | 2,6 | 181 | 3,7 | -0,8 | 2,0 |
| MS | 9 | 25,4 | 2,3 | 835 | 8,9 | 1,6 | 1,9 |
| CE | 10 | 22,8 | 2,2 | 248 | 9,7 | 1,8 | 2,2 |
| RJ | 11 | 97,4 | 1,9 | 114 | 2,0 | -2,6 | 3,1 |
| MT | 12 | 38,6 | 1,8 | 536 | 4,8 | 0,9 | 1,7 |
| GO | 13 | 29,9 | 1,6 | 239 | 5,4 | 0,8 | 1,6 |
| MA | 14 | 22,8 | 1,5 | 215 | 6,5 | 0,8 | 1,7 |
| ES | 15 | 16,9 | 1,0 | 249 | 5,7 | 0,4 | 1,0 |
| RO | 16 | 13,0 | 0,9 | 548 | 7,1 | -0,3 | 1,2 |
| RN | 17 | 28,5 | 0,9 | 260 | 3,1 | -1,0 | 1,2 |
| AP | 18 | 3,0 | 0,5 | 643 | 16,4 | 0,2 | 0,4 |
| DF | 19 | 8,2 | 0,5 | 170 | 5,9 | 0,3 | 0,7 |
| TO | 20 | 8,5 | 0,4 | 262 | 4,6 | 0,2 | 0,5 |
| AM | 21 | 6,8 | 0,4 | 91 | 5,3 | 0,2 | 0,4 |
| PI | 22 | 15,3 | 0,3 | 99 | 2,1 | -0,8 | 0,5 |
| SE | 23 | 3,1 | 0,1 | 65 | 4,6 | 0,1 | 0,2 |
| AL | 24 | 4,6 | 0,1 | 40 | 2,7 | -0,2 | 0,1 |
| PB | 25 | 6,9 | 0,0 | 9 | 0,5 | -0,6 | -0,1 |
| RR | 26 | 0,5 | 0,0 | 42 | 4,5 | 0,0 | 0,0 |
| AC | 27 | 1,4 | -0,0 | -25 | -1,5 | -0,1 | 0,0 |

## 5. Robustez (2011–2023)

O teto mostra quanto a premissa do saldo pesa: se ninguém amortizasse antes do fim, o subsídio seria maior. O setor público (estados e municípios) entra só como teste (D-004).

| Versão | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) |
|---|---|---|---|---|
| Principal (empresas; saldo cai na amortização) | 1.370,4 | 69,7 | 8,5 | 70,5 |
| Teto: saldo cheio até o fim ("valor × prazo") | 1.370,4 | 101,5 | 7,9 | 103,0 |
| Sem spread (só o indexador contra o custo do Tesouro) | 1.370,4 | 165,3 | 109,5 | 166,5 |
| Com o setor público (D-004, robustez) | 1.588,5 | 108,4 | 29,3 | 105,9 |
| Só o setor público | 218,0 | 38,8 | 20,8 | 35,4 |

## 6. Premissas, falhas e limites

1. **DESCRITIVO.** É uma estimativa do custo para o Tesouro, não o efeito do crédito na economia. Não há razão custo por emprego (D-011).
2. **Visão na contratação (D-023).** As taxas do mês da contratação valem pela vida inteira do contrato. Se depois a Selic caiu, o custo realizado foi menor; se subiu, maior. É o padrão de "subsídio na concessão".
3. **Saldo (D-023).** Liberação inteira no mês da contratação, carência só com juros e amortização constante. A base não traz o cronograma real de liberações e pagamentos. O teto (seção 5) mostra o tamanho dessa premissa.
4. **Taxa do contrato (D-027).** Indexador + juros, somados, como define o dicionário do BNDES (p. 1). Na TAXA FIXA, `juros` é a taxa cheia (confirmado no mesmo dicionário, p. 1, na T-30). TJ462 = TJLP + 1% a.a. O spread (`juros`) inclui a margem de risco do BNDES e, nas indiretas, a remuneração do banco repassador. Ele paga risco e trabalho, não é ganho do Tesouro, e por isso faz o subsídio parecer **menor** (e negativo na era da TLP). A versão sem spread (resumo e seção 5) mostra o tamanho disso.
5. **Custo de oportunidade.** A DPMFi mede bem o custo do dinheiro que o Tesouro emprestou ao BNDES. Para recursos do FAT ou próprios do banco, é uma premissa (D-001a). A troca de metodologia da DPMFi em jan/2021 está marcada na tabela de juros.
6. **Inflação esperada (D-023).** Focus do BCB, IPCA 12 meses à frente, usado para TLP, IPCA e NTN-B, mesmo em contratos longos.
7. **Cobertura (D-023, D-027).** Com a TJ462, a conta cobre 94,0% do valor. Moeda estrangeira e outros códigos continuam fora (seção 1). A conferência de que o 1% da TJ462 não está em `juros` usa só as células com contratos dos dois indexadores; nas demais, é premissa.
8. **Risco de crédito não entra.** Calote e perdas esperadas não estão na conta; o spread cobrado em parte cobre esse risco.
9. **UF do contrato.** Pode ser a sede do cliente, não o local do investimento (D-011).
10. **Calibração (D-027).** Feita como ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa (seção logo depois da 0). Ela mostra se a ordem de grandeza e o desenho no tempo fazem sentido; não prova que o nosso número está certo.

========== FIM DO ARQUIVO outputs/tables/t12_custo_fiscal.md ==========


========== INÍCIO DO ARQUIVO outputs/tables/t32_desempenho.md ==========

# T-32: o crédito do BNDES melhora a previsão do crescimento por UF?

> Gerado por `src/t32_predicao.py` em 2026-12-12. **PREDITIVO, não causal.** Pergunta de previsão, exigida pelo edital: sabendo quanto o BNDES emprestou a um estado, prevemos melhor quanto o emprego e o PIB dele vão crescer? Um modelo pode prever bem com uma variável que não causa nada; por isso nada aqui é efeito do crédito.

## Resumo em uma tela

**Como.** Treinamos cada modelo com 2006–2016 e medimos o erro em 2017–2023, anos que o modelo nunca viu (validação **fora do tempo**, como numa previsão de verdade). Quatro modelos, do mais simples ao mais flexível:

- **(a) Ingênuo: média do estado**: repete a média de crescimento do estado no treino. É a régua mínima.
- **(b) Painel linear SEM BNDES**: efeito fixo de UF + crescimento do emprego e do PIB no ano anterior.
- **(c) Painel linear COM BNDES**: o mesmo de (b) + o desembolso do BNDES em % do PIB do estado, do ano e dos 4 anteriores (as variáveis da D-005).
- **(d) LightGBM COM BNDES**: árvores de decisão em conjunto (aprende combinações e efeitos não lineares) com as mesmas variáveis de (c). Configuração fixa e conservadora, escolhida antes de olhar o teste.

**Como ler o erro.** MAE = quanto o modelo erra, em média, o crescimento de um estado num ano, em pontos percentuais (p.p.). Ex.: MAE de 2,0 quer dizer que, se o emprego cresceu 3%, o modelo costuma dizer algo entre 1% e 5%. RMSE é parecido, mas pesa mais os erros grandes (como 2020).

- **Emprego formal:** o BNDES no modelo linear **não muda** o erro de forma distinguível de zero (−0,10 p.p., IC 95% [−0,24; +0,07]); o LightGBM com o BNDES erra **mais** que o linear sem ele. MAE: (a) 4,28 p.p.; (b) 3,97; (c) 3,86; (d) 4,25.
- **PIB real (IPCA):** o BNDES no modelo linear **reduz um pouco** o erro (−0,23 p.p., IC 95% [−0,36; −0,12], ou 5% do erro sem ele); o LightGBM com o BNDES não se distingue do linear sem ele. **Nenhum modelo bate o ingênuo** (a média do estado: 3,79 p.p.). MAE: (a) 3,79 p.p.; (b) 5,10; (c) 4,87; (d) 5,28.
- **PIB em volume:** o BNDES no modelo linear **reduz um pouco** o erro (−0,05 p.p., IC 95% [−0,10; −0,00], ou 2% do erro sem ele); o LightGBM com o BNDES não se distingue do linear sem ele. **Nenhum modelo bate o ingênuo** (a média do estado: 2,46 p.p.). MAE: (a) 2,46 p.p.; (b) 3,16; (c) 3,11; (d) 3,39.

**Em uma frase:** saber quanto o BNDES emprestou quase não melhora a previsão do crescimento dos estados. O ganho, quando existe, é de décimos de ponto percentual, e no PIB a simples média histórica do estado prevê melhor que qualquer modelo com mais variáveis. O modelo mais flexível (LightGBM) não acha nada que o linear não ache: com tão poucos dados, ele mais decora do que aprende.

## 1. Erro no teste (2017–2023) por modelo

| Resultado | Modelo | MAE (p.p.) | RMSE (p.p.) | N treino | N teste |
|---|---|---|---|---|---|
| Emprego formal | (a) Ingênuo: média do estado | 4,28 | 5,37 | 297 | 189 |
| Emprego formal | (b) Painel linear SEM BNDES | 3,97 | 5,59 | 297 | 189 |
| Emprego formal | (c) Painel linear COM BNDES | 3,86 | 5,35 | 297 | 189 |
| Emprego formal | (d) LightGBM COM BNDES | 4,25 | 5,80 | 297 | 189 |
| PIB real (IPCA) | (a) Ingênuo: média do estado | 3,79 | 5,32 | 297 | 189 |
| PIB real (IPCA) | (b) Painel linear SEM BNDES | 5,10 | 6,90 | 297 | 189 |
| PIB real (IPCA) | (c) Painel linear COM BNDES | 4,87 | 6,63 | 297 | 189 |
| PIB real (IPCA) | (d) LightGBM COM BNDES | 5,28 | 6,98 | 297 | 189 |
| PIB em volume | (a) Ingênuo: média do estado | 2,46 | 3,35 | 297 | 189 |
| PIB em volume | (b) Painel linear SEM BNDES | 3,16 | 4,07 | 297 | 189 |
| PIB em volume | (c) Painel linear COM BNDES | 3,11 | 3,98 | 297 | 189 |
| PIB em volume | (d) LightGBM COM BNDES | 3,39 | 4,12 | 297 | 189 |

## 2. O BNDES melhora a previsão? Diferença de erro com intervalo de 95%

Diferença = erro do primeiro modelo − erro do segundo. **Negativa = o primeiro erra menos.** Intervalo por bootstrap por UF (4.999 sorteios de 27 estados com reposição). "P(menor)" = em quantos sorteios o primeiro errou menos. As linhas que respondem à pergunta são **c − b** (o BNDES no modelo linear) e **d − b** (o BNDES num modelo flexível).

| Resultado | Comparação | Métrica | Diferença (p.p.) | IC 95% | P(menor) |
|---|---|---|---|---|---|
| Emprego formal | c − b: linear com BNDES vs sem | MAE | −0,10 | [−0,24; +0,07] | 90% |
| Emprego formal | c − b: linear com BNDES vs sem | RMSE | −0,25 | [−0,37; −0,09] | 100% |
| Emprego formal | d − b: LightGBM com BNDES vs linear sem | MAE | +0,29 | [+0,00; +0,58] | 2% |
| Emprego formal | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,21 | [−0,13; +0,61] | 13% |
| Emprego formal | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,39 | [+0,06; +0,70] | 1% |
| Emprego formal | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,46 | [+0,01; +0,91] | 2% |
| Emprego formal | b − a: linear sem BNDES vs ingênuo | MAE | −0,31 | [−0,55; −0,06] | 99% |
| Emprego formal | b − a: linear sem BNDES vs ingênuo | RMSE | +0,23 | [−0,25; +0,67] | 20% |
| PIB real (IPCA) | c − b: linear com BNDES vs sem | MAE | −0,23 | [−0,36; −0,12] | 100% |
| PIB real (IPCA) | c − b: linear com BNDES vs sem | RMSE | −0,27 | [−0,41; −0,14] | 100% |
| PIB real (IPCA) | d − b: LightGBM com BNDES vs linear sem | MAE | +0,18 | [−0,51; +0,70] | 27% |
| PIB real (IPCA) | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,09 | [−0,71; +0,64] | 36% |
| PIB real (IPCA) | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,41 | [−0,19; +0,86] | 7% |
| PIB real (IPCA) | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,36 | [−0,33; +0,85] | 14% |
| PIB real (IPCA) | b − a: linear sem BNDES vs ingênuo | MAE | +1,31 | [+0,70; +2,04] | 0% |
| PIB real (IPCA) | b − a: linear sem BNDES vs ingênuo | RMSE | +1,57 | [+0,96; +2,35] | 0% |
| PIB em volume | c − b: linear com BNDES vs sem | MAE | −0,05 | [−0,10; −0,00] | 98% |
| PIB em volume | c − b: linear com BNDES vs sem | RMSE | −0,08 | [−0,15; −0,02] | 100% |
| PIB em volume | d − b: LightGBM com BNDES vs linear sem | MAE | +0,23 | [−0,09; +0,48] | 7% |
| PIB em volume | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,05 | [−0,40; +0,42] | 38% |
| PIB em volume | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,28 | [−0,00; +0,51] | 3% |
| PIB em volume | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,14 | [−0,27; +0,47] | 22% |
| PIB em volume | b − a: linear sem BNDES vs ingênuo | MAE | +0,70 | [+0,31; +1,15] | 0% |
| PIB em volume | b − a: linear sem BNDES vs ingênuo | RMSE | +0,72 | [+0,27; +1,25] | 0% |

## 3. Robustez (MAE, diferença c − b e d − b)

- **Só defasagens 1 a 4:** tira o desembolso do próprio ano. É a previsão mais honesta (só usa o que se sabe antes do ano começar).
- **Teste até 2021:** tira 2022–2023, anos de quebra da RAIS (D-013).

| Resultado | Versão | MAE (b) | MAE (c) | MAE (d) | c − b [IC 95%] | d − b [IC 95%] |
|---|---|---|---|---|---|---|
| Emprego formal | Principal | 3,97 | 3,86 | 4,25 | −0,10 [−0,24; +0,07] | +0,29 [+0,00; +0,58] |
| Emprego formal | Só defasagens 1–4 | 3,97 | 3,89 | 4,37 | −0,08 [−0,23; +0,13] | +0,40 [+0,12; +0,69] |
| Emprego formal | Teste até 2021 | 3,48 | 3,58 | 4,14 | +0,10 [−0,10; +0,36] | +0,66 [+0,34; +0,98] |
| PIB real (IPCA) | Principal | 5,10 | 4,87 | 5,28 | −0,23 [−0,36; −0,12] | +0,18 [−0,51; +0,70] |
| PIB real (IPCA) | Só defasagens 1–4 | 5,10 | 4,89 | 5,46 | −0,21 [−0,37; −0,07] | +0,37 [−0,35; +0,90] |
| PIB real (IPCA) | Teste até 2021 | 4,75 | 4,38 | 5,06 | −0,37 [−0,52; −0,24] | +0,31 [−0,41; +0,89] |
| PIB em volume | Principal | 3,16 | 3,11 | 3,39 | −0,05 [−0,10; −0,00] | +0,23 [−0,09; +0,48] |
| PIB em volume | Só defasagens 1–4 | 3,16 | 3,10 | 3,33 | −0,06 [−0,12; −0,00] | +0,17 [−0,15; +0,42] |
| PIB em volume | Teste até 2021 | 3,35 | 3,30 | 3,80 | −0,05 [−0,10; +0,01] | +0,45 [+0,17; +0,70] |

## 4. SHAP: o que o LightGBM usa para prever (DESCRITIVO)

SHAP reparte cada previsão entre as variáveis, como dividir a conta de um jantar pelo que cada um pediu. A tabela mostra, em média no teste, quanto cada variável move a previsão (em p.p.). **Não é efeito causal**: mostra só em que o modelo se apoia. Repare: o LightGBM se apoia bastante nas variáveis do BNDES e, ainda assim, erra mais que o linear sem elas. É o sinal clássico de sobreajuste: com poucos dados, o modelo acha padrões no treino que não se repetem no teste.

| Variável | Emprego formal | PIB real (IPCA) | PIB em volume |
|---|---|---|---|
| Crescimento do emprego no ano anterior | 2,68 | 3,92 | 2,82 |
| BNDES, % do PIB (t−0) | 1,80 | 1,82 | 0,86 |
| BNDES, % do PIB (t−3) | 0,84 | 0,85 | 0,14 |
| BNDES, % do PIB (t−2) | 0,84 | 0,80 | 0,35 |
| BNDES, % do PIB (t−1) | 0,74 | 0,22 | 0,23 |
| Média do estado no treino | 0,54 | 0,71 | 0,36 |
| Crescimento do PIB no ano anterior | 0,38 | 0,86 | 0,25 |
| BNDES, % do PIB (t−4) | 0,34 | 0,55 | 0,56 |

## 5. Premissas, falhas e limites

1. **PREDITIVO, não causal.** Se o BNDES ajudasse a prever, isso não provaria efeito (o BNDES pode ir para onde já se espera crescimento, H6). Se não ajuda, isso é coerente com o nulo da H1/H2, mas também não prova ausência de efeito.
2. **Poucos dados.** Cerca de 297 linhas de treino e 189 de teste (27 UFs × 7 anos). Por isso o LightGBM tem configuração fixa e rasa (árvores de até 3 níveis), e é exploratório (D-026).
3. **2020.** A pandemia é um choque que nenhum modelo com estas variáveis prevê; ela domina o RMSE. Isso vale para os quatro modelos igualmente.
4. **Sem efeito de ano.** Numa previsão real não se sabe o choque nacional do ano seguinte; por isso os modelos não têm efeito fixo de ano, ao contrário do modelo da D-005. O erro inclui o ciclo nacional.
5. **Defasagem 0.** O desembolso do próprio ano entra no principal porque é a variável da D-005. Atenção: ele é dividido pelo PIB **do mesmo ano**, então, nos alvos de PIB, carrega um pedaço do que se quer prever (vazamento mecânico, achado depois de rodar). A versão "só defasagens 1–4" não tem esse problema e dá a mesma conclusão (seção 3).
6. **2022–2023** são quebra da RAIS (D-013); o teste até 2021 mostra se isso pesa.
7. **Hiperparâmetros do LightGBM** (fixos): n_estimators=300, learning_rate=0.03, num_leaves=7, max_depth=3, min_child_samples=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0, random_state=20261212.

========== FIM DO ARQUIVO outputs/tables/t32_desempenho.md ==========


========== INÍCIO DO ARQUIVO outputs/tables/t35_prescritivo.md ==========

# T-35: para onde o crédito deveria ir? Um modelo PRESCRITIVO de alocação (D-029)

> Rótulo: **PRESCRITIVO**. Período 2011–2023, cenário DPMFi, R$ de 2024. Gerado por `src/prescritivo.py` a partir de `t33_painel_dados.csv`.

## A pergunta e por que ela é esta
O painel (T-25) não encontrou associação entre o crédito e o emprego ou o PIB dos estados. Por isso o modelo **não** otimiza empregos: seria otimizar um número que os dados não mostram. Ele otimiza o que a política diz querer (cobertura regional) contra o que ela custa (subsídio).

Analogia: é a conta de um distribuidor que precisa atender todas as regiões com o mesmo caminhão, gastando o mínimo de combustível. Ninguém fica sem entrega, mas a rota muda.

## Premissas

1. A taxa de subsídio de cada UF (subsídio ÷ crédito) fica fixa: é a mistura histórica de contratos do estado.
2. Absorção: cada UF recebe entre 50% e 150% do que tomou de fato.
3. Piso: cada UF recebe pelo menos 70% da média nacional por habitante. Quando o piso passa da banda de absorção, o piso vence (o estado é levado até lá).
4. Mesmo volume total: só redistribui.

## Resultado

| Política | Subsídio (R$ bi) | Economia vs. hoje (R$ bi) | Mín. por hab. | Máx. por hab. | Máx ÷ mín |
|---|---:|---:|---:|---:|---:|
| Hoje (observado) | 64,9 | 0,0 | R$ 2.298 | R$ 26.070 | 11,3 |
| Siga a população | 66,2 | -1,2 | R$ 10.002 | R$ 10.002 | 1,0 |
| Menor custo, piso por habitante | 58,8 | 6,1 | R$ 7.001 | R$ 39.106 | 5,6 |
| Menor custo, piso por região | 58,1 | 6,9 | R$ 7.001 | R$ 24.352 | 3,5 |

## Fatia de cada região (%)

| Região | População | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região |
|---|---:|---:|---:|---:|---:|
| Norte | 9 | 7 | 9 | 7 | 9 |
| Nordeste | 27 | 15 | 27 | 19 | 27 |
| Centro-Oeste | 8 | 12 | 8 | 16 | 8 |
| Sudeste | 42 | 41 | 42 | 46 | 42 |
| Sul | 14 | 24 | 14 | 12 | 14 |

## Sensibilidade (política com piso por região)

| Piso por hab. (alfa) | Banda de absorção (delta) | Viável | Subsídio (R$ bi) | Economia (R$ bi) |
|---:|---:|---|---:|---:|
| 50% | ±25% | não | — | — |
| 50% | ±50% | não | — | — |
| 50% | ±100% | sim | 56,2 | 8,8 |
| 70% | ±25% | não | — | — |
| 70% | ±50% | não | — | — |
| 70% | ±100% | sim | 58,1 | 6,9 |
| 90% | ±25% | não | — | — |
| 90% | ±50% | não | — | — |
| 90% | ±100% | sim | 63,3 | 1,6 |

## Como ler

- Hoje o estado que mais recebe por habitante recebe 11 vezes o que recebe o que menos recebe.
- O piso por região (cada região com pelo menos a sua fatia da população) é **inviável** com a banda de ±50%: o Nordeste teria de tomar cerca de 80% mais crédito do que tomou. A restrição não é dinheiro, é demanda (projetos elegíveis). A política 'piso por região' da tabela usa banda de ±100%.
- A economia de subsídio vem de mover crédito de estados com contratos caros (muito PSI e TJLP, prazo longo) para estados com contratos baratos. Isso **não** é um juízo sobre as empresas do estado.
- Limites: taxas fixas (a mistura de contratos mudaria com a realocação); sem efeito em emprego ou PIB (coerente com a T-25); período já passado (o exercício é 'e se', não previsão).

========== FIM DO ARQUIVO outputs/tables/t35_prescritivo.md ==========
```
