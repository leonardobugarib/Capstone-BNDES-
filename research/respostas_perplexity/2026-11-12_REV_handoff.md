# REV_handoff — resposta do Perplexity (sonar-pro, 2026-11-12)

O handoff do Claude é útil como diagnóstico, mas há três limites importantes: **“IE” não está interpretado na documentação pública localizada**, a base mensal não permite demonstrar como cada operação “IE” foi rateada, e a exposição por UF mistura uma medida geográfica limpa com uma definição de tratamento diferente da usada no cálculo fiscal.

## 1. O significado de `UF = "IE"`

### Fato

O portal do BNDES descreve a base de operações como contendo informações de financiamento, incluindo distribuição regional, mas o dicionário público de desembolsos não apresenta, no material localizado, uma definição textual de `IE` como unidade da Federação.[S-001][S-002]

A sigla `IE` **não é uma UF brasileira**. Portanto, ela não deve ser tratada como um estado adicional nem automaticamente convertida em uma UF existente.

O handoff informa que `IE` aparece na base de operações não automáticas, representa 18,2% do valor contratado em 2002–2023 e é acompanhada por municípios inválidos ou códigos agregados. Esses números são evidência produzida pelo Claude, não documentação do BNDES; devem ser registrados como diagnóstico interno, não como explicação oficial.

### Interpretação

A hipótese “IE = interestadual” é plausível, mas permanece **NÃO VERIFICADA**. Também pode significar uma categoria interna para operações sem localização estadual única, operações com abrangência nacional, infraestrutura linear ou erro de preenchimento.

Não é seguro afirmar que `IE` significa “interestadual” apenas porque essa leitura é intuitiva. A sigla pode ter sido usada pelo sistema de origem com outro significado.

### Relevância para nós

`IE` não pode ser distribuída entre UFs por inferência. Se for incluída no total nacional, deve ficar em uma categoria explícita de **localização não atribuível**. Se for excluída da exposição estadual, a perda de cobertura deve ser reportada por ano e por tipo de operação.

**Gravidade: A**

- **Problema:** a análise pode atribuir a uma UF valores que o BNDES não atribuiu a nenhuma UF.
- **Correção exigida:** obter confirmação formal no dicionário completo, metadados da API ou resposta do BNDES; até lá, rotular `IE` como “não atribuível”.
- **Teste de aceitação:** documento ou resposta institucional que defina `IE`; teste automatizado confirmando que nenhum valor `IE` entra em uma UF estadual sem regra documentada.

## 2. Como a base mensal distribui operações marcadas como `IE`

### Fato

A base de desembolsos mensais contém UF, município, produto, setor e valor desembolsado, e o portal a apresenta como uma base detalhada de desembolsos mensais.[1][6] A base oficial “por UF” contém os totais mensais por 27 UFs e está disponível desde 1995.[1]

O portal explica que desembolso é a parcela efetivamente liberada de uma operação, enquanto consulta e aprovação representam etapas anteriores e podem refletir o valor integral da operação.[1] Portanto, a base de operações contratadas e a base mensal de desembolsos não são registros equivalentes: uma mede contratos/subcréditos; a outra mede liberações ao longo do tempo.

A evidência do Claude mostra que a base mensal não contém `IE` e que seus totais por UF conciliam com a tabela oficial por UF. Isso demonstra consistência interna entre duas publicações de desembolsos, mas **não demonstra como os contratos `IE` foram distribuídos**.

### Interpretação

Há pelo menos três possibilidades:

- o contrato registrado como `IE` não aparece na base mensal com a mesma chave e foi agregado de outra forma;
- o desembolso foi atribuído à UF do projeto, do cliente, do agente financeiro ou do local da liberação;
- a operação `IE` foi desdobrada em várias linhas mensais e distribuída entre UFs, mas sem identificador que permita reconstruir o vínculo.

Sem número do contrato, CNPJ, identificador de operação ou documentação de regra de alocação comum às duas bases, a distribuição não é identificável.

Assim, a frase “a base mensal distribui as operações `IE` pelas UFs” não está comprovada. O que foi comprovado é apenas que a base mensal soma aos totais oficiais por UF.

### Relevância para nós

A base mensal pode ser usada como **medida observada de desembolso por UF**, mas não deve ser descrita como uma decomposição comprovada dos contratos `IE`. O texto metodológico deve dizer:

> “A exposição estadual é construída a partir dos desembolsos mensais publicados pelo BNDES. A relação entre esses registros e contratos classificados como `IE` na base de operações não é identificável com os identificadores públicos disponíveis.”

**Gravidade: A**

- **Problema:** pode haver falsa equivalência entre “UF do desembolso” e “UF do contrato/projeto”.
- **Correção exigida:** comparar, por ano e produto, totais da base de operações com a base mensal; procurar chave comum; solicitar ao BNDES a regra de alocação.
- **Teste de aceitação:** relatório de reconciliação que mostre, para cada ano, produto e categoria, a diferença entre contratos desembolsados e a base mensal; nenhuma afirmação de rateio de `IE` sem documentação.

**Gravidade: M**

- **Problema:** a base mensal não tem natureza do cliente nem modalidade, dificultando aplicar diretamente a D-004.
- **Correção exigida:** manter uma especificação principal baseada em desembolsos totais apenas se o escopo for redefinido; para crédito reembolsável a empresas, estimar a parcela elegível com a base de operações ou apresentar o resultado como exposição ampla do Sistema BNDES.
- **Teste de aceitação:** tabela que compare a cobertura da exposição mensal com a cobertura do tratamento elegível da D-004, incluindo Mercado de Capitais, exportação, não reembolsável e setor público.

## 3. Crítica às recomendações do Claude

### 3.1 Deixar BNDES Mercado de Capitais fora

#### Fato

O portal possui um conjunto separado de dados de **Carteira de Renda Variável**, descrito como histórico de desembolsos e participações da BNDESPAR, incluindo debêntures e participação acionária.[3][4] Isso confirma que “Mercado de Capitais” não é simplesmente a mesma coisa que crédito reembolsável convencional.

O perfil produzido pelo Claude informa que o produto “BNDES MERCADO DE CAPITAIS” representa 6,0% dos desembolsos da base mensal no período analisado. Esse percentual precisa ser tratado como resultado descritivo do perfil interno, não como fato publicado pelo portal.

#### Interpretação

A recomendação de excluir Mercado de Capitais do **modelo principal de crédito** é metodologicamente defensável: participação acionária e instrumentos de renda variável não têm necessariamente uma taxa contratual comparável à TJLP/TLP, prazo de amortização ou saldo devedor. Incluí-los no subsídio da D-001 sem fórmula própria produziria uma comparação inválida.

Mas excluir o item da pesquisa inteira seria excessivo. A pergunta do projeto é sobre os efeitos dos **desembolsos do BNDES** e seu custo fiscal. Mercado de Capitais pode ter efeitos econômicos e riscos fiscais, ainda que não caiba no subsídio implícito calculado para crédito.

A exclusão também pode gerar viés de composição se Mercado de Capitais estiver concentrado em determinadas UFs, setores ou anos. Nesse caso, o tratamento principal não representa “todos os desembolsos do BNDES”, mas apenas crédito reembolsável elegível.

#### Recomendação revisada

- **Modelo principal:** excluir Mercado de Capitais e declarar o estimando como efeito associado aos desembolsos de crédito reembolsável elegível.
- **Conciliação:** manter Mercado de Capitais em categoria separada, com valor, UF e ano.
- **Robustez descritiva:** apresentar resultados com e sem Mercado de Capitais quando a geografia estiver disponível.
- **Custo fiscal:** não aplicar automaticamente a fórmula da D-001; investigar se há custos fiscais, dividendos, perdas ou ganhos de carteira em fonte oficial separada.

**Gravidade: M**

- **Problema:** a recomendação original é correta para o cálculo do subsídio, mas incompleta para a pergunta ampla do projeto.
- **Correção exigida:** alterar o texto para “fora do tratamento principal e do cálculo de subsídio de crédito; incluído na conciliação e em análise descritiva separada”.
- **Teste de aceitação:** tabela anual e por UF com Mercado de Capitais identificado; soma das categorias reconciliada ao total oficial de desembolsos.

### 3.2 Usar desembolsos mensais como exposição principal e operações para subsídio/setor público

#### Fato

O portal distingue desembolso de aprovação e contrato: desembolso é a parcela efetivamente liberada conforme a evolução do projeto.[1] A base mensal oferece granularidade temporal e geográfica, enquanto a base de operações contém campos de custo financeiro, prazo, modalidade, forma de apoio e natureza do cliente, conforme o perfil interno do Claude.

#### Interpretação

A recomendação combina duas unidades conceituais diferentes:

- **exposição mensal:** dinheiro liberado em uma UF;
- **subsídio por operação:** custo implícito calculado com taxa, prazo e saldo contratual.

Isso pode ser válido, mas somente se o relatório deixar claro que são dois objetos distintos. Caso contrário, o denominador do custo por emprego pode ser desembolso, enquanto o numerador é subsídio calculado sobre valor contratado, criando uma inconsistência temporal e financeira.

Há ainda três riscos:

1. **Contrato versus desembolso:** o valor contratado pode ser liberado em vários anos; atribuir todo o subsídio ao ano da contratação não coincide com a exposição anual.
2. **UF do projeto versus UF do desembolso:** a base mensal pode usar uma regra geográfica diferente da base de operações.
3. **Escopo D-004:** a base mensal não separa diretamente setor público, não reembolsável e outras categorias exigidas pelo desenho aprovado.

A recomendação é, portanto, aceitável apenas como estratégia de medição, não como solução já validada.

#### Correção exigida

A análise deve escolher e documentar um estimando coerente:

- **Opção 1 — exposição por desembolso:** usar desembolsos mensais por UF como tratamento; calcular o custo fiscal somente para operações que possam ser ligadas ou agregadas de forma consistente aos desembolsos.
- **Opção 2 — exposição por contratação:** usar contratos por UF e ano; calcular o subsídio sobre contratos; aceitar perda de cobertura por `IE` e municípios inválidos.
- **Opção 3 — duas análises separadas:** usar desembolsos para os resultados de emprego/PIB e contratos para uma análise fiscal descritiva, sem afirmar que o custo por emprego é uma razão perfeitamente alinhada.

A opção 3 é a mais viável com os dados atuais, mas precisa ser submetida ao Leonardo porque altera a interpretação da H3.

Para o setor público, a base de operações pode ser usada como teste de robustez somente se a exposição principal também puder ser separada por natureza do cliente, ou se o teste for explicitamente rotulado como uma análise em amostra diferente.

**Gravidade: A**

- **Problema:** numerador e denominador do custo por emprego podem medir fluxos e estoques financeiros diferentes.
- **Correção exigida:** definir se o custo fiscal é alocado por contratação, desembolso ou saldo; alinhar ano e UF entre subsídio e exposição.
- **Teste de aceitação:** tabela de auditoria por UF-ano com desembolso, valor contratado elegível, saldo usado no subsídio e cobertura percentual; diferenças explicadas.

**Gravidade: A**

- **Problema:** a base mensal não separa diretamente as categorias da D-004.
- **Correção exigida:** construir uma regra documentada de exclusão/estimativa ou rebaixar a medida mensal para “desembolso total observado do BNDES”.
- **Teste de aceitação:** reconciliação por UF-ano entre exposição principal e categorias elegíveis; nenhuma categoria é silenciosamente misturada.

**Gravidade: M**

- **Problema:** usar a base de operações para o teste com setor público pode selecionar observações com cobertura geográfica muito pior, especialmente por `IE`.
- **Correção exigida:** reportar cobertura por UF, ano e natureza do cliente; incluir análise de sensibilidade excluindo `IE`.
- **Teste de aceitação:** estimativas do teste com e sem `IE`, com número de UFs e observações efetivamente utilizadas.

**Gravidade: M**

- **Problema:** não há ainda prova de que a geografia da base mensal corresponda à localização econômica do efeito.
- **Correção exigida:** consultar o dicionário e solicitar ao BNDES a definição operacional de UF e município nos desembolsos.
- **Teste de aceitação:** definição documentada da unidade geográfica e teste com municípios conhecidos ou operações com localização inequívoca.

## Conclusão operacional

O handoff deve ser corrigido antes de qualquer modelo:

1. `IE` fica como categoria não atribuível até confirmação do BNDES.
2. Não se afirma que a base mensal distribui contratos `IE` entre UFs.
3. Mercado de Capitais fica fora do tratamento principal e do subsídio de crédito, mas entra na conciliação e em análise descritiva separada.
4. A exposição mensal só pode ser chamada de “desembolso observado por UF”, não de exposição contratual por UF.
5. O custo fiscal e a exposição precisam ser alinhados por uma decisão explícita do Leonardo.

## Handoff pronto para colar

```markdown
# Handoff: Pesquisa → Análise (Perplexity → Claude)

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
```

## Perguntas que só o Leonardo pode responder

1. O projeto aceitará a opção de usar desembolsos mensais como tratamento e contratos como análise fiscal separada, sem interpretar diretamente o custo fiscal por emprego como razão perfeitamente alinhada?
2. O estimando principal será crédito reembolsável para empresas ou todos os desembolsos observados do BNDES?
3. Mercado de Capitais será apenas excluído do tratamento principal ou também deverá aparecer numa análise descritiva de resultados?
4. `IE` será excluído da exposição estadual até confirmação do BNDES?
5. O Leonardo autoriza solicitar formalmente ao BNDES a definição de `IE` e da regra geográfica de UF/município?
6. O teste com setor público continuará sendo uma robustez se ele usar uma base com cobertura geográfica diferente da especificação principal?

### Atualizações necessárias no repositório

- `research/source_register.csv`: atualizar S-001 e S-002 com as URLs exatas do portal e do dicionário; registrar data de acesso de 2026-11-12; manter `status=verificada` somente após abrir e conferir os arquivos.
- `research/methodology_review.md`: incluir as críticas A/M/B e os testes de aceitação acima.
- `handoffs/research_to_analysis.md`: colar integralmente este handoff no topo.
- `DECISIONS.md`: Leonardo deve registrar uma nova decisão sobre `IE`, Mercado de Capitais e a unidade da exposição antes da modelagem.
```

Há uma limitação documental: a busca pública localizada confirma a existência do dicionário e das bases do BNDES, mas não fornece uma definição verificável de `IE`; portanto, a resposta correta para o significado oficial da sigla é **NÃO VERIFICADO**.[1][2]

## Fontes citadas
[1] https://dadosabertos.bndes.gov.br/dataset/desembolsos
[2] https://dadosabertos.bndes.gov.br/dataset/desembolsos/resource/1af8099c-421a-4063-8653-4f7981bfe177
[3] https://dadosabertos.bndes.gov.br/pt_BR/dataset/?tags=Desembolsos&tags=Deb%C3%AAntures&tags=Mercado+de+capitais&tags=BNDESPAR&tags=Opera%C3%A7%C3%B5es+financeiras&res_format=CSV&res_format=PDF&organization=bndes
[4] https://dadosabertos.bndes.gov.br/my_MM/dataset/?tags=Mercado+de+capitais&tags=Desembolsos&license_id=odc-odbl&organization=bndes&_tags_limit=0&groups=carteira-de-renda-variavel&tags=Opera%C3%A7%C3%B5es+financeiras
[5] https://dadosabertos.bndes.gov.br/is/dataset/?_tags_limit=0&tags=Desembolsos&tags=Deb%C3%AAntures&license_id=odc-odbl&tags=Mercado+de+capitais
[6] https://dadosabertos.bndes.gov.br/dataset/?tags=Desembolsos
[7] https://www.bndes.gov.br/SiteBNDES/bndes/bndes_en/
[8] https://www.bndes.gov.br/wps/portal/site/home/bndes-data/bndes-data-tabelas-especiais/!ut/p/z0/fY67DoJAFES_xYJys2AQaQmFBsWAscBtyAVWuIq74F5ffy8aEy2M3Uwy52S44BkXCi5YA6FW0A59K7x8ms7CeeA6Sz_aOLaXRn6ydhfjVTLhERf_B4NhfIrDuOaiA2oYqp3mWaEqaVgFBIygkC0YJk0nSwQ0TwT3fS8CLkqtSN7oDeSoDCGdy9c5y270UVr2x_Wdf3i7gyju12D0AOSDOVM!/
[9] https://www.bndes.gov.br/hotsites/Relatorio_Anual_2023/BNDES_RA2023_en.pdf
[10] https://dadosabertos.bndes.gov.br/tr/dataset/desembolsos/resource/bdd4473f-f011-405d-99c6-fa30dc0bd67f