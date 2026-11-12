# Handoff: Pesquisa → Análise (Perplexity → Claude)
> Handoff mais recente no topo. Copie o modelo para cada novo handoff.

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
