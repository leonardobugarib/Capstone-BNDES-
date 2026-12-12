# Handoff: Pesquisa → Análise (Perplexity → Claude)
> Handoff mais recente no topo. Copie o modelo para cada novo handoff.

## 2026-12-12 · T-30: série oficial do subsídio ao BNDES, TJ462 e `juros` na TAXA FIXA

> Gerado pelo Perplexity (`perplexity_research` via MCP) em 2026-12-12. Resposta integral e sem edição: `research/respostas_perplexity/2026-12-12_T30_subsidio_oficial.md` (JSON bruto ao lado; a 1ª tentativa estourou o tempo do servidor e está guardada como `_tentativa1_erro_timeout.json`). Abaixo, o handoff dela copiado sem mudança, seguido da conferência do Claude. **Atenção:** a resposta cita dois arquivos "completos" num `sandbox:` da Perplexity (fontes candidatas e handoff longo); eles não vieram na resposta e não existem no repositório.

> **Dados a buscar:** tabelas I e II do boletim de 2026; tabela I do boletim de 2024 para a base de preços; linhas PSI e empréstimos União–BNDES do anexo do OSU. As URLs e páginas estão nos arquivos acima.
>
> **Definições e fórmulas:** preservar a distinção entre saldo devido à União e taxa da empresa. TJ462 é TJLP acrescida de 1% ao ano; em `TAXA FIXA`, `juros` é custo total.
>
> **Armadilhas:** competência não é caixa; fluxo anual não é valor presente por coorte; fontes e universos podem diferir; somar equalização pode contar o mesmo benefício duas vezes.
>
> **O que o Claude NÃO deve presumir:** que o valor do projeto deva igualar o oficial, que toda operação use recursos do Tesouro ou que a parcela adicional da TJ462 esteja ausente de `juros`.

**Conferência do Claude na fonte (12/12):**
- **Boletim do 5º bimestre de 2026** (baixado do CDN do Tesouro): Tabela I, p. 4, e Tabela II, p. 6, conferidas para 2015 e 2023. Ex.: 2015, equalização ao BNDES R$ 9.571.532.242, implícito R$ 18.969.018.983 (correntes), caixa R$ 30.283.656.172. Confere com a tabela da resposta. A mesma Tabela I traz uma coluna já atualizada pelo IPCA até 31/10/2026.
- **TJ462:** a Circular BNDES nº 52/2009, de 28/05/2009 (p. 1), diz: "TJ-462, correspondente à TJLP acrescida de 1% a.a.", em substituição à TJ-453 (TJLP + 2,5% a.a.) nos produtos FINAME. Confere. A página `inter.bndes.gov.br/produtos/custos` não respondeu daqui.
- **`juros` na TAXA FIXA:** os dois dicionários do BNDES já em `data/raw/` (`bndes_dicionario_indiretas_automaticas_2026-11-07.pdf` e `bndes_dicionario_nao_automaticas_2026-11-07.pdf`), **p. 1**: "Nas operações em que o CUSTO FINANCEIRO aparece com o valor 'TAXA FIXA', o campo JUROS representam o CUSTO TOTAL para o tomador do crédito." Confere: a premissa da T-12 está certa.
- **Achado extra no mesmo trecho:** o dicionário diz que "o CUSTO TOTAL do cliente é a **soma** do CUSTO FINANCEIRO com os JUROS". A T-12 (D-023) **compõe** as duas taxas: (1 + indexador) × (1 + juros) − 1. Com TJLP de 6% e juros de 2%, a soma dá 8,00% e a composição, 8,12%. É pequeno, mas é uma diferença de definição, e mudar exige decisão.

**O que isso muda na T-12 (nada foi alterado; precisa de decisão do Leonardo):**
1. **TJ462 pode voltar ao cálculo** como TJLP + 1% a.a. (6% do valor, quase todo de 2009–2012, a fase mais subsidiada). A D-023 a deixou fora por falta de definição verificada; agora há. Falta checar se o 1% já não está dentro de `juros` (a resposta alerta para isso).
2. **Soma × composição** do indexador com os juros (achado acima).
3. **Ordem de grandeza da calibração** (somas da Perplexity a partir do boletim do 6º bim. 2024, R$ de 31/12/2024; não conferidas pelo Claude): implícito oficial 2011–2023 ≈ R$ 224 bi (R$ 204 bi em 2011–2017; R$ 20 bi em 2018–2023). Nosso cálculo (R$ de 2024): R$ 61 bi com spread (+107 e −46) e R$ 156 bi sem spread. As duas contas medem elos diferentes (União→BNDES × BNDES→empresa), então isso é contexto, não um teste de acerto.

---

## 2026-12-12 · T-28: verificação do CEMPRE para o salário da H5 (D-020)

> Gerado pelo Perplexity (`perplexity_research` via MCP) em 2026-12-12. Resposta integral e sem edição: `research/respostas_perplexity/2026-12-12_T28_cempre.md` (JSON bruto ao lado). Abaixo, o handoff dela copiado sem mudança, seguido da conferência do Claude.

> **T-28 — verificação do CEMPRE — 12/12/2026**
>
> **Dados a buscar:** após a decisão de Leonardo sobre os pontos abaixo, consultar a tabela SIDRA **1685** para 2006–2021 e **9509** para 2022–2023, por código IBGE da UF e ano. Variáveis: `708`, `662`, `5944` e `10143`. Investigar, separadamente, os arquivos históricos de unidades locais de 2002–2005 listados nos diretórios do IBGE indicados na revisão.
>
> **Definições e fórmulas:** preservar a D-020: `1.000 × variável 662 / variável 708 × fator IPCA para R$ de 2024`. Rotular como **razão anual de remunerações pelo estoque de assalariados em 31/12**. O indicador mensal do IBGE usa `662 / 5944 / 13`, com conversão de mil reais para reais; `10143` é a comparação publicada.
>
> **Armadilhas:** quebra oficial em 2022; migração do grupo público ao eSocial em 2023; possível rateio dos valores de empresas entre unidades locais; administração pública e entidades sem fins lucrativos incluídas; símbolos do SIDRA distintos de zero. Registrar data de extração, unidades, faltantes e contagem por UF × ano.
>
> **O que o Claude NÃO deve presumir:** que as consultas históricas já fornecem totais de 2002–2005; que `709` e `662` são equivalentes sem conferência; que a D-020 reproduz `10143`; que efeitos fixos corrigem integralmente a quebra; ou que remuneração média identifica produtividade ou causalidade.
>
> **Perguntas para Leonardo:** aprova investigar os arquivos históricos antes de fixar o período da H5? Mantém a razão anual da D-020 com esse rótulo? Qual tratamento da quebra de 2022–2023 deve ser submetido à revisão?

**Conferência do Claude na fonte (12/12, API do IBGE):**
- Anos: tabela 1685 = 2006 a 2021; 9509 = 2022 a 2024; 1733 = 1996 a 2006. Confere.
- Exemplo de RO, 2023 (9509): 387.377 assalariados, R$ 16.391.384 mil, salário médio mensal R$ 3.277,32. Confere.
- 2002 a 2005: a célula "Total × Total" da 1733 vem `..` (também no Brasil inteiro), mas as partes têm valor (ex.: SP 2002, faixa de 0 a 4 pessoas: 399.849 assalariados e R$ 4.041.823 mil em "Salários" (709); seção A: 109.353). Então o total por UF de 2002 a 2005 **talvez** possa ser reconstruído somando as faixas de pessoal, se nenhuma faixa vier em sigilo (`X`). Não testei as 27 UFs.
- Linha S-014 acrescentada em `research/source_register.csv` com status `a_verificar`.
- **Diferença em relação à D-020 que o Leonardo precisa ver:** a D-020 diz "salário médio real = salários / pessoal assalariado". O Perplexity mostra que isso dá uma razão **anual** sobre o estoque de 31/12 (RO 2023: R$ 3.526 por mês se dividir por 12), diferente do salário médio mensal do IBGE (R$ 3.277, que divide pela média do ano e por 13). Numa regressão em variação de log com efeitos fixos, as duas medidas tendem a andar juntas, mas a escolha precisa ser explícita.

---

## 2026-11-12 · Revisão do T-04 parcial: geografia e escopo do BNDES

**IDs das tarefas:** T-01, revisão do handoff de T-04  
**Status:** revisão crítica concluída; há decisões metodológicas pendentes do Leonardo  
**Fontes verificadas:** S-001 e S-002, Portal de Dados Abertos do BNDES — Estatísticas de Desembolsos e dicionário público de desembolsos.  
**Data de acesso:** 2026-11-12.

### O que foi confirmado

- O portal separa consultas, aprovações e desembolsos. Desembolso é a parcela efetivamente liberada durante a execução do projeto; não é equivalente ao valor contratado.[S-001]
- A base de desembolsos mensais contém UF, município, setor, porte e produto; a base “por UF” publica totais mensais para as 27 UFs desde 1995.[S-001][S-002]
- A documentação pública localizada não define `IE` como uma UF brasileira nem confirma que a sigla signifique “interestadual”. Essa interpretação permanece NÃO VERIFICADA.[S-001][S-002]
- O portal possui uma base separada de Carteira de Renda Variável da BNDESPAR, com participações e debêntures. Mercado de Capitais não deve ser tratado automaticamente como crédito reembolsável.[S-003]

### Correções exigidas

1. Tratar `IE` como “UF não atribuível” até obter definição oficial do BNDES.
2. Não afirmar que a base mensal distribui contratos `IE` entre UFs. A conciliação entre a base mensal e a tabela oficial por UF prova apenas consistência entre bases de desembolso, não o vínculo com contratos.
3. Excluir Mercado de Capitais do tratamento principal de crédito e do subsídio implícito da D-001, mas mantê-lo na tabela de conciliação e em análise descritiva separada.
4. Rotular a exposição mensal como “desembolso observado por UF”. Não chamá-la de exposição contratual nem afirmar que representa necessariamente a UF do projeto.
5. Alinhar o custo fiscal à mesma unidade financeira da exposição: contratação, desembolso ou saldo. Se não for possível, apresentar a análise fiscal separadamente e não interpretar a razão como custo causal por emprego.
6. Para o teste com setor público, informar a cobertura por UF-ano e por natureza do cliente. Fazer sensibilidade excluindo `IE`.

### Problemas e testes de aceitação

| Gravidade | Problema | Correção exigida | Teste de aceitação |
|---|---|---|---|
| A | `IE` pode ser indevidamente atribuído a uma UF | Manter categoria não atribuível até confirmação oficial | Nenhum `IE` entra em UF estadual sem regra documentada |
| A | Contratação, desembolso e subsídio podem estar desalinhados | Definir a unidade financeira do custo fiscal | Tabela UF-ano com desembolso, contratação, saldo e cobertura |
| A | Base mensal não separa todas as categorias da D-004 | Excluir categorias com regra explícita ou redefinir o estimando | Reconciliação por categoria e UF-ano |
| M | Mercado de Capitais pode alterar composição estadual | Manter fora do principal, mas reportar separadamente | Tabelas com e sem Mercado de Capitais |
| M | Teste com setor público pode sofrer seleção geográfica | Reportar cobertura e sensibilidade com/sem `IE` | Comparação das amostras e das estimativas |
| M | Regra geográfica da base mensal não está documentada | Obter definição de UF/município no BNDES | Documento de definição e teste de localização |

### Instruções para a análise

- Não rodar especificação causal enquanto a unidade do tratamento não estiver definida.
- Produzir uma tabela de cobertura por ano, UF e categoria de produto.
- Produzir uma tabela de conciliação entre:
  - desembolsos mensais;
  - desembolsos oficiais por UF;
  - operações contratadas;
  - categorias incluídas na D-004.
- Manter `IE`, municípios inválidos, Mercado de Capitais, exportação e não reembolsável identificados, sem imputação silenciosa.
- Rotular resultados financeiros e de emprego como DESCRITIVOS até decisão sobre D-005 e alinhamento entre exposição e custo.

**Perguntas em aberto (precisam do Leonardo)**
1. O projeto aceitará a opção de usar desembolsos mensais como tratamento e contratos como análise fiscal separada, sem interpretar diretamente o custo fiscal por emprego como razão perfeitamente alinhada?
2. O estimando principal será crédito reembolsável para empresas ou todos os desembolsos observados do BNDES?
3. Mercado de Capitais será apenas excluído do tratamento principal ou também deverá aparecer numa análise descritiva de resultados?
4. `IE` será excluído da exposição estadual até confirmação do BNDES?
5. O Leonardo autoriza solicitar formalmente ao BNDES a definição de `IE` e da regra geográfica de UF/município?
6. O teste com setor público continuará sendo uma robustez se ele usar uma base com cobertura geográfica diferente da especificação principal?

> Gerado pelo Perplexity via API (sonar-pro) em 2026-11-12. Resposta integral em `research/respostas_perplexity/2026-11-12_REV_handoff.md`.

---
## Modelo
**Data:** 
**IDs das tarefas:** 
**Decisões aprovadas usadas:** D-...
**O que foi pesquisado:** 

**Dados a buscar**
| ID da fonte | URL / arquivo exato | Variáveis | Filtros | Observações |
|---|---|---|---|---|

**Definições e fórmulas a implementar**

**Limitações conhecidas / armadilhas**

**O que o Claude NÃO deve presumir**

**Perguntas em aberto (precisam do Leonardo)**

**Critérios de aceitação do trabalho do Claude**
