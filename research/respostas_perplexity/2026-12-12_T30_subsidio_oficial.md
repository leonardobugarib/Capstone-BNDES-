# T30_subsidio_oficial — resposta do Perplexity (perplexity_research via MCP, 2026-12-12)

> Resposta **integral e sem edição** da ferramenta `perplexity_research` (servidor MCP de `.mcp.json`). Mensagem de sistema = `PERPLEXITY.md` (abaixo da linha). JSON bruto: `research/respostas_perplexity/2026-12-12_T30_subsidio_oficial_bruto.json`. Pergunta enviada: ver o fim deste arquivo (`research/perguntas_perplexity/2026-12-12_T30_subsidio_oficial.txt`). Chamada feita pelo Claude com `src/perplexity_mcp.py`.

---

# T-30 — calibração do subsídio

**O principal resultado é que a série oficial serve como referência de ordem de grandeza, mas não valida diretamente os R$ 61 bilhões do projeto.** O Tesouro mede o diferencial sobre o que o **BNDES deve à União**, ano a ano. O projeto mede o diferencial entre o custo do Tesouro e a **taxa cobrada da empresa**, trazendo os fluxos futuros a valor presente na contratação. São duas contas em elos diferentes da cadeia.

Duas dúvidas operacionais foram resolvidas:

- **TJ462 é TJLP acrescida de 1% ao ano**, não um redutor de 4,62 pontos nem uma taxa fixa de 4,62%.
- Quando `custo_financeiro = TAXA FIXA`, o BNDES informa que `juros` é o **custo total do tomador**.

Os arquivos do projeto não estavam disponíveis. Usei o contexto fornecido para T-30 e para as decisões aprovadas; não alterei a metodologia aprovada nem atribuí IDs `S-xxx`.

## 1. Série anual oficial

**Fato.** O boletim mais recente localizado é o do **5º bimestre de 2026**, publicado em 27/11/2026. A última linha é parcial: cobre janeiro a outubro de 2026. A tabela abaixo usa suas tabelas I e II. Valores em **R$ milhões correntes**, arredondados a três casas. [Tesouro Nacional, Boletim, 5º bimestre de 2026, PDF, pp. 4 e 6; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf). [web:1]

- **Explícito**: equalização do PSI apurada no ano — isto é, a parcela atribuída ao período de competência, não necessariamente paga nele.
- **Implícito**: benefício creditício apurado nos empréstimos da União ao BNDES.
- **Total corrente**: soma calculada para esta resposta. O total publicado pelo boletim está atualizado pelo IPCA até outubro de 2026.
- **Caixa**: pagamento efetivo de equalização ao BNDES **mais FINEP**. O boletim não separa as duas instituições nessa tabela.
- `—` reproduz a ausência de valor na fonte; não significa automaticamente zero.

| Ano | Explícito BNDES — competência | Explícito FINEP — competência | Implícito União–BNDES — apuração | Total corrente calculado | Explícito BNDES + FINEP — caixa |
|---|---:|---:|---:|---:|---:|
| 2008 | — | — | 17,776 | 17,776* | — |
| 2009 | 228,976 | — | 4.576,871 | 4.805,847* | — |
| 2010 | 2.885,445 | — | 8.469,246 | 11.354,690* | — |
| 2011 | 5.191,047 | 2,577 | 10.538,243 | 15.731,867 | 428,976 |
| 2012 | 4.577,573 | 28,432 | 12.343,318 | 16.949,323 | 751,661 |
| 2013 | 5.991,884 | 62,428 | 10.629,385 | 16.683,698 | 121,859 |
| 2014 | 7.872,588 | 134,378 | 21.272,338 | 29.279,304 | 110,745 |
| 2015 | 9.571,532 | 259,108 | 18.969,019 | 28.799,660 | 30.283,656 |
| 2016 | 9.134,308 | 346,948 | 29.146,451 | 38.627,707 | 10.215,700 |
| 2017 | 6.046,229 | 329,156 | 15.661,666 | 22.037,051 | 7.908,381 |
| 2018 | 3.718,656 | 269,665 | 5.029,011 | 9.017,332 | 5.009,503 |
| 2019 | 2.241,715 | 191,659 | 2.202,167 | 4.635,541 | 3.261,635 |
| 2020 | 1.056,887 | 93,010 | 1.503,889 | 2.653,786 | 1.648,830 |
| 2021 | 630,500 | 49,958 | 1.995,542 | 2.676,000 | 835,404 |
| 2022 | 579,781 | 41,158 | 3.511,931 | 4.132,870 | 667,723 |
| 2023 | 319,611 | 15,745 | 2.003,642 | 2.338,998 | 487,900 |
| 2024 | 181,925 | 2,074 | 1.045,551 | 1.229,550 | 227,910 |
| 2025 | 207,512 | 0,213 | 1.361,926 | 1.569,650 | 193,634 |
| 2026, até outubro | 106,399 | — | 989,806 | 1.096,205* | 215,558 |

\* Soma dos valores informados, tratando o traço como ausência de parcela na soma, **não como zero verificado**. O arredondamento independente pode produzir diferença de R$ 0,001 milhão entre a soma das células exibidas e o total calculado a partir dos reais originais.

**Alcance da série:** o explícito desta tabela é a equalização **do PSI**, não uma lista de todos os pagamentos da União em outros programas. O implícito é o dos empréstimos abrangidos pelo boletim. Não se deve apresentar qualquer das colunas como o conjunto de todos os subsídios federais ao BNDES. [Boletim de 2026, pp. 3–4; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf).

### Conferência pelo Orçamento de Subsídios da União

**Fato.** O anexo estatístico do OSU apresenta a linha **“Empréstimos da União ao BNDES”** como implícita e a linha **“Programa de Sustentação do Investimento – PSI”** como explícita. A linha PSI acompanha pagamentos, portanto deve ser conferida com a coluna **caixa**, não com a competência. Por exemplo, para 2025 o OSU registra aproximadamente **R$ 193,634 milhões** de PSI e **R$ 1.361,926 milhões** de empréstimos da União ao BNDES. Esses valores coincidem, no arredondamento apresentado, com o boletim. [MPO, OSU 2026, anexo estatístico, tabela 1; acesso em 12/12/2026](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/orcamento-de-subsidios-da-uniao/osu_2026-anexos-publicacao_enviado.xlsx/@@download/file).

**Interpretação.** É uma conferência de transcrição e classificação, **não uma auditoria independente**: o OSU usa demonstrativos oficiais e o manual identifica a STN como fonte dos empréstimos União–BNDES. Há pequenas diferenças de arredondamento entre publicações. [MPO, Manual Técnico dos Benefícios Financeiros e Creditícios, janeiro de 2026, pp. 53–54; acesso em 12/12/2026](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/subsidios/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-1/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-versao-janeiro-2026.pdf).

**Relevância para nós.** Em 2015, por exemplo, a equalização apurada foi de **R$ 9,831 bilhões**, enquanto o pago foi **R$ 30,284 bilhões**. Isso ilustra por que misturar competência com caixa pode produzir uma comparação enganosa. [Boletim de 2026, p. 6; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf).

### Apuração anual versus valor presente

**Fato.** A tabela I registra valores por **período de apuração**. A tabela III projeta os subsídios de contratos já existentes para anos futuros e desconta esses fluxos para uma data de referência — isto é, calcula seu *valor presente*. Na edição de 2026 consultada, a tabela III republica projeções com posição em **31/12/2025**. [Boletim de 2026, pp. 4 e 7; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf).

**Interpretação.** Uma foto do custo incorrido em 2023 não é a mesma coisa que uma estimativa, feita em 2023, de custos até o vencimento de contratos. A segunda pode incluir muitos anos posteriores.

## 2. Como o Tesouro calcula o implícito

**Fato.** O **Custo TN** é o custo médio das emissões em oferta pública da Dívida Pública Mobiliária Federal interna — DPMFi — nos **últimos 12 meses**. O manual diz que o indicador considera a taxa de retorno dos títulos e a variação média dos indexadores, nas colocações em oferta pública. Não é simplesmente o custo médio do estoque da dívida. [MPO, Manual Técnico, p. 12; acesso em 12/12/2026](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/subsidios/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-1/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-versao-janeiro-2026.pdf).

Para cada contrato da União com o BNDES, a lógica anual é:

> **Subsídio creditício = saldo que resultaria da atualização pelo Custo TN, ajustado pelos pagamentos e aportes do período − saldo efetivo devido pelo BNDES no fim do ano.**

No início de cada ano, os saldos de partida são igualados ao saldo devido pelo BNDES em dezembro do ano anterior. Novos contratos e ampliações de saldo recebem tratamento próprio. A fórmula completa considera os fluxos de amortização e juros e sua atualização; portanto, **saldo × diferença de taxas** é uma intuição, não reprodução exata da conta oficial. [MPO, Manual Técnico, pp. 53–54; acesso em 12/12/2026](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/subsidios/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-1/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-versao-janeiro-2026.pdf).

A remuneração depende do contrato. O boletim informa que a **TJLP** remunera a maior parte dos saldos relevantes e apresenta contratos com combinações de **TJLP, Selic, TLP e moeda estrangeira**. Nem todo haver da União listado na tabela V constitui subsídio implícito na conta. [Boletim de 2026, pp. 5 e 10; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf).

**Interpretação.** Pense em dois empréstimos encadeados: a União empresta ao BNDES; depois o BNDES, diretamente ou por um agente, financia a empresa. O Tesouro olha para o primeiro empréstimo. O projeto olha para a taxa do segundo, que pode incluir remuneração e risco dos intermediários. Além disso, nem toda operação do BNDES é comprovadamente financiada por empréstimo da União.

**Relevância para nós.** Uma diferença entre os dois números pode resultar de **universo, fonte de recursos, taxas, saldos, datas e horizontes distintos**. Ela não é, por si só, erro de cálculo nem medida de lucro dos bancos.

## 3. TJ462

**Fato.** A página histórica de custos do BNDES define **TJ-462 = TJLP acrescida de 1,0% ao ano**. A Circular BNDES nº 52/2009 registra a substituição da TJ-453 pela TJ-462 em produtos FINAME e dá a mesma definição. Portanto, **462 identifica a medida provisória**, não um percentual de 4,62%. [BNDES, Custos — Composição, acesso em 12/12/2026](http://inter.bndes.gov.br/produtos/custos/default.asp); [BNDES, Circular nº 52/2009, cópia disponibilizada pela ABEL, PDF, p. 1; acesso em 12/12/2026](https://www.leasingabel.com.br/wp-content/uploads/2017/05/BNDES-Circular-no-052-2009.pdf).

**Interpretação.** Não é, por definição, uma “taxa fixa de 4,62%” nem “TJLP menos 4,62 pontos”. Também não é sinônimo de PSI: a circular citada trata de produtos FINAME.

**Relevância para nós.** Há fundamento para propor a reinclusão das observações hoje excluídas. Mas a **convenção exata de composição/capitalização** da parcela de 1% e a possibilidade de ela já aparecer também em `juros` precisam ser verificadas antes de alterar o cálculo. Recomendo apresentar ao Leonardo a proposta e testar a ausência de dupla contagem; **não alterar automaticamente a metodologia aprovada**.

## 4. `juros` quando o custo financeiro é `TAXA FIXA`

**Fato.** Os dicionários de dados tanto das operações indiretas automáticas quanto das não automáticas dizem expressamente: quando `custo_financeiro` é **“TAXA FIXA”**, o campo `juros` representa o **custo total para o tomador**. A descrição da taxa final inclui as remunerações pertinentes ao BNDES e, nas operações indiretas, ao agente financeiro. [BNDES, dicionário das indiretas automáticas](https://dadosabertos.bndes.gov.br/dataset/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/e713bb2d-427c-43a3-b2a9-9e29ea6e57bf/download/dicionario-de-dados-operacoes-contratadas-na-forma-indireta-automatica.pdf); [BNDES, dicionário das não automáticas](https://dadosabertos.bndes.gov.br/dataset/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/9dcdee83-de84-4547-946b-bff5335428db/download/dicionario-de-dados-operacoes-contratadas-na-forma-indireta-direta-nao-automatica.pdf). Ambos acessados em 12/12/2026; **páginas exatas: NÃO VERIFICADO**.

**Interpretação.** Para `TAXA FIXA`, a premissa de usar `juros` como taxa cheia agora tem apoio direto no dicionário; não depende apenas da mediana observada.

**Relevância para nós.** Não acrescentar outro indexador ou outra remuneração a esse campo apenas porque a operação tem taxa fixa. A regra geral de composição para **outros** custos financeiros e produtos deve continuar sendo verificada nas condições aplicáveis; o texto descritivo do dicionário, sozinho, não resolve toda convenção de capitalização.

## 5. Calibração recomendada

**Fato.** Na edição do 6º bimestre de 2024, os valores creditícios anuais já estavam atualizados pelo IPCA para **31/12/2024**. Somando as linhas de 2011 a 2023 dessa edição, obtém-se aproximadamente **R$ 223,96 bilhões**: **R$ 203,81 bilhões** em 2011–2017 e **R$ 20,15 bilhões** em 2018–2023. São somas calculadas a partir da tabela, não subtotais publicados. [Tesouro Nacional, Boletim, 6º bimestre de 2024, PDF, tabela I, p. 4; acesso em 12/12/2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/51265_2379102/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%206%C2%BA%20Bimestre%202024.pdf).

**Interpretação.** Esses valores são uma referência útil ao lado dos resultados preliminares informados para o projeto — **R$ 61 bilhões líquidos**, com **R$ 107 bilhões** e **–R$ 46 bilhões** nos dois subperíodos. Mas **não são uma razão de acerto**: o oficial soma apurações anuais de uma carteira; o projeto soma valores presentes atribuídos a coortes de contratação. A base de preços também precisa ser compatibilizada: dezembro de 2024 não é necessariamente o mesmo que média de 2024.

**Recomendação para decisão do Leonardo:**

1. **Referência contextual imediata:** mostrar a série oficial implícita de 2011–2023 separadamente do resultado do projeto, identificando as duas bases de preços e os dois universos. Mostrar a equalização PSI separada, sem somá-la automaticamente ao resultado do projeto.
2. **Comparação mais próxima, se autorizada:** propor uma visão adicional do projeto por **ano de ocorrência do fluxo**, não por ano de contratação, e confrontá-la com a apuração anual oficial no mesmo período e em reais da mesma data. Antes, documentar o que é observado e o que depende de hipóteses sobre saldos, desembolsos e pagamentos.
3. **Recorte de financiamento:** tentar identificar operações ligadas aos recursos da União, mas não presumir que o campo de fonte do desembolso faça uma ligação única entre as duas carteiras. Se a ligação não for demonstrável, manter a comparação como contextual.
4. **Ressalvas no relatório:** não chamar o diferencial negativo automaticamente de economia de caixa; não interpretar o spread como custo fiscal; não expurgar resultados negativos; não somar equalização ao diferencial empresa–Tesouro sem demonstrar ausência de dupla contagem; e não tratar o exercício como efeito causal.

## Arquivos para o repositório e passagem

**Feito:** série anual, conferência com o OSU, metodologia oficial, definição de TJ462 e verificação de `TAXA FIXA`. O texto desta resposta, das seções 1 a 5, pode ser acrescentado a `research/methodology_review.md`, preservando as URLs e datas de acesso.

Para as fontes e o handoff, preparei arquivos completos:

- [Fontes candidatas para `research/source_register.csv`](sandbox:/home/user/workspace/research/T-30_fontes_candidatas.csv) — inclui instituição, variáveis, cobertura, acesso, chaves, licença e ressalvas. **Adaptar ao esquema existente e atribuir IDs após verificar o registro**, pois ele não estava disponível.
- [Texto completo para `handoffs/research_to_analysis.md`](sandbox:/home/user/workspace/handoffs/T-30_research_to_analysis.md) — inserir a entrada no topo, ajustando ao modelo do repositório.

### Handoff curto para o Claude

**Dados a buscar:** tabelas I e II do boletim de 2026; tabela I do boletim de 2024 para a base de preços; linhas PSI e empréstimos União–BNDES do anexo do OSU. As URLs e páginas estão nos arquivos acima.

**Definições e fórmulas:** preservar a distinção entre saldo devido à União e taxa da empresa. TJ462 é TJLP acrescida de 1% ao ano; em `TAXA FIXA`, `juros` é custo total.

**Armadilhas:** competência não é caixa; fluxo anual não é valor presente por coorte; fontes e universos podem diferir; somar equalização pode contar o mesmo benefício duas vezes.

**O que o Claude NÃO deve presumir:** que o valor do projeto deva igualar o oficial, que toda operação use recursos do Tesouro ou que a parcela adicional da TJ462 esteja ausente de `juros`.

**Perguntas para Leonardo:** autoriza uma visão adicional por ano de ocorrência? Autoriza investigar e testar a reinclusão de TJ462 antes de alterar o cálculo? Aceita manter a comparação apenas contextual quando não houver vínculo comprovado com recursos do Tesouro?

**Próxima tarefa:** **NÃO VERIFICADO** — consultar `TASKS.md` antes de atribuir um ID.

---

## Pergunta enviada

```
Tarefa T-30 (Responsável = Perplexity) do Capstone "BNDES: emprego, PIB e custo fiscal, 2002-2023".

Contexto do projeto (você não tem os arquivos; este resumo é fiel a eles):
- O Claude calculou o subsídio implícito contrato a contrato (T-12, D-001 e D-023, APROVADAS) com as bases de operações contratadas do BNDES (dados abertos: operações não automáticas e indiretas automáticas). Subsídio = valor presente, na data da contratação, da diferença entre o custo de oportunidade do Tesouro e a taxa do contrato, aplicada ao saldo. Custo de oportunidade principal = custo médio de emissão da DPMFi (é o "Custo TN" do Boletim de Subsídios do Tesouro ao BNDES e à FINEP, D-001a); cenários Selic e NTN-B como sensibilidade.
- Resultado preliminar (2011-2023, empresas, cenário DPMFi, R$ de 2024): R$ 61 bi líquidos; +R$ 107 bi em 2011-2017 e -R$ 46 bi em 2018-2023; sem o spread do contrato, R$ 156 bi. Precisamos de uma CALIBRAÇÃO: comparar a ordem de grandeza com a série oficial.
- Taxa do contrato = (1 + indexador) x (1 + juros) - 1, onde `custo_financeiro` é o indexador (TJLP, TLP, SELIC, IPCA, TAXA FIXA, TJ462, cesta de moedas etc.) e `juros` é o campo de juros/spread da base. Na TAXA FIXA, tratamos `juros` como a taxa cheia (premissa; a mediana bate com as taxas do PSI, ex. 3% a.a. em 2013). TJ462 ficou FORA do cálculo (6% do valor, quase todo contratado em 2009-2012) porque não temos definição verificada.

O que preciso (abra as páginas e PDFs que citar; trecho de busca não é fonte; para cada número, URL do PDF + número da página + data de acesso):
1) Série ANUAL oficial do subsídio do Tesouro ao BNDES, de 2008 (ou do primeiro ano disponível) até o último ano publicado, a partir dos Boletins de Subsídios do Tesouro Nacional ao BNDES e à FINEP (Tesouro Transparente / cdn.tesouro.gov.br) e, como conferência, do Orçamento de Subsídios da União (OSU, Ministério da Fazenda/SPE ou Ministério do Planejamento). Separe:
   a) subsídio EXPLÍCITO (equalização de juros do PSI e de outros programas; o que é pago em dinheiro pelo Orçamento);
   b) subsídio IMPLÍCITO (creditício) dos empréstimos do Tesouro ao BNDES (diferença entre o Custo TN e a remuneração paga pelo BNDES ao Tesouro);
   c) o total, se o boletim publicar.
   Para cada ano: valor, unidade (R$ milhões/bilhões; nominal ou em R$ de algum ano), se é regime de competência ou de caixa, e a fonte (URL + página/tabela). Se a série for apresentada por "visão" (ex.: valor presente dos fluxos futuros x apuração anual), explique a diferença.
2) Metodologia do implícito no Boletim: a fórmula, o que é o "Custo TN" (custo médio de emissão da DPMFi em 12 meses?), qual saldo é usado (saldo devedor do BNDES com o Tesouro) e qual a remuneração do BNDES ao Tesouro (TJLP, TLP, taxa fixa etc.). Diga explicitamente por que esse número NÃO é diretamente comparável ao nosso (nosso cálculo é contrato a contrato, com a taxa cobrada da empresa, não a taxa paga pelo BNDES ao Tesouro), e qual comparação seria honesta.
3) O que é o custo financeiro "TJ462" nas bases de operações contratadas do BNDES (dados abertos). Procure no dicionário de dados do BNDES, nas circulares/resoluções do BNDES (ex.: Circular SUP/ADIG), no portal "Custo financeiro" do BNDES e em normas da época (a Lei 12.096/2009 e portarias do Ministério da Fazenda sobre equalização do PSI). Ex.: seria "TJLP com redutor de 4,62 pontos", "taxa de juros de 4,62%", ou uma taxa da linha PSI? Dê a fórmula se houver.
4) O que é o campo "juros" nas operações com custo_financeiro = "TAXA FIXA": é a taxa total cobrada do cliente (ex.: PSI a 3% a.a., que já inclui a remuneração do BNDES e do agente financeiro), ou é um spread a ser somado a outra taxa? Cite o dicionário de dados do BNDES (URL + página) e/ou a circular do PSI.
5) Recomendação: como o Claude deve fazer a calibração (qual série oficial comparar com qual recorte nosso, em que unidade e período) e quais ressalvas escrever no relatório.

Formato: siga as regras da mensagem de sistema (Fato / Interpretação / Relevância para nós; NÃO VERIFICADO quando não conseguir confirmar; nunca invente número, URL ou página). Apresente a série anual numa tabela. Termine com um handoff curto para o Claude no modelo "Dados a buscar / Definições e fórmulas / Armadilhas / O que o Claude NÃO deve presumir / Perguntas para o Leonardo".
```
