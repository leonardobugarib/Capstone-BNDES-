# Revisão Metodológica
> Responsável: Perplexity. Só críticas e propostas — decisões vão para o `DECISIONS.md`.

## 1. Convenções de custo fiscal (alimenta D-001 e D-001a)
> Escrito pelo Perplexity em 2026-11-12 (T-02), via API. Resposta integral em `respostas_perplexity/2026-11-12_T02_custo_fiscal.md`. **Pendente de conferência do Leonardo.**

| Método | Fórmula (em palavras) | Quem usa (fonte) | Prós | Contras |
|---|---|---|---|---|
| 1. Equalização explícita | saldo médio × (custo da fonte + remunerações − taxa paga pelo tomador) | Tesouro, Boletim de Subsídios (S-007); Lei 12.096/2009 (PSI) | é despesa reconhecida no orçamento | não mede todo o custo econômico |
| 2. Subsídio implícito (diferença de taxas) | valor presente de Σ saldo × (custo de oportunidade − taxa contratual) | Boletim de Subsídios: Custo TN = custo médio de emissão da DPMFi (S-007) | calculável por UF, setor e operação | depende do benchmark, do saldo e do prazo |
| 3. Custo de oportunidade do Tesouro | valor financiado × (retorno de referência − retorno recebido), em valor presente | variação do método 2 com DPMFi, Selic ou NTN-B | premissa explícita; permite sensibilidade | não é gasto observado; rotular como estimativa |
| 4. Abordagem integrada do Boletim | explícito (equalização do PSI) + implícito (empréstimos do Tesouro ao BNDES) | Tesouro (S-007) | separa os dois mecanismos | não somar sem checar dupla contagem |

### Texto completo da seção (Perplexity, T-02)

**Data de acesso das fontes:** 7 de novembro de 2026.

### 1.1. Por que há mais de uma medida

“Custo fiscal” não é uma única coisa. Ele pode significar:

- o pagamento efetivo do Tesouro ao BNDES;
- o custo econômico de o Tesouro captar recursos a uma taxa e emprestá-los ao BNDES a outra;
- o valor presente das perdas esperadas em uma operação de crédito;
- ou a soma de subsídios explícitos e implícitos.

A diferença é semelhante à de um empréstimo familiar: o custo pode ser medido pelo dinheiro efetivamente transferido, pela renda que deixou de ser obtida ao emprestar a juros baixos ou pelo risco de inadimplência. Para evitar resultados incompatíveis, cada medida precisa ser nomeada e não deve ser somada a outra sem verificar se representa o mesmo fluxo.

### 1.2. Método 1 — Equalização explícita de taxas

A equalização explícita mede o pagamento que o Tesouro deve fazer para compensar o BNDES ou a FINEP por cobrar do mutuário uma taxa inferior ao custo da fonte de recursos, acrescido das remunerações previstas para o financiador e, nas operações indiretas, para o agente financeiro.

Em palavras simples:

> o Tesouro cobre a diferença entre o que o financiamento deveria render e o que o tomador efetivamente paga.

Uma representação simplificada é:

\[
\text{Equalização}_t =
\text{saldo médio da operação}_t
\times
(\text{custo da fonte}+\text{remunerações}-\text{taxa paga pelo mutuário})
\]

A apuração oficial considera os Saldos Médios Diários das Aplicações e pode continuar até a extinção do financiamento. Portanto, não se deve calcular a equalização apenas sobre o desembolso inicial.[5]

O Tesouro classifica esse subsídio como **financeiro ou explícito**, porque existe uma rubrica orçamentária específica para o pagamento ao BNDES e à FINEP.[5][6] O PSI foi criado pela Lei nº 12.096/2009, que autorizou a União a conceder subvenção econômica na forma de equalização de taxas de juros.[5]

**Vantagem:** mede uma despesa fiscal efetivamente reconhecida ou devida pelo Tesouro.

**Limitação:** não mede necessariamente todo o custo econômico do financiamento. Além disso, depende das regras de apuração, dos saldos médios e do calendário de reconhecimento.

### 1.3. Método 2 — Subsídio creditício ou implícito pela diferença entre custo do Tesouro e taxa contratual

O subsídio implícito mede a vantagem econômica concedida quando o Tesouro capta recursos a um custo superior à remuneração recebida nos empréstimos ao BNDES.

O Boletim de Subsídios define o **Custo TN** como o custo médio de emissão dos títulos da Dívida Pública Mobiliária Federal interna (DPMFi). O subsídio creditício é calculado pela diferença entre esse custo de captação e o custo contratual dos empréstimos concedidos ao BNDES.[6]

Em palavras simples:

> se o Tesouro paga 10% para captar e recebe 6% do BNDES, há uma diferença de 4 pontos percentuais, que representa o subsídio implícito antes de considerar o prazo e o saldo da operação.

Para uma operação ou carteira, a forma adequada é calcular o valor presente dessa diferença ao longo da vida do empréstimo:

\[
\text{Subsídio implícito}
=
\sum_t
\frac{
\text{saldo}_t
\times
(\text{custo de oportunidade}_t-\text{taxa contratual}_t)
}{
(1+\text{taxa de desconto}_t)^t
}
\]

Na implementação deste projeto, a fórmula deverá ser aplicada por operação ou grupo homogêneo, usando o prazo, o saldo ou fluxo de desembolso disponível e um dos três cenários aprovados na D-001a:

1. custo médio de emissão da DPMFi, como cenário principal;
2. Selic;
3. NTN-B.

A escolha do custo médio da DPMFi é a mais comparável ao Boletim, mas não elimina uma ressalva: muitas operações do BNDES foram financiadas com FAT, recursos próprios, organismos internacionais ou outras fontes. Portanto, o custo da DPMFi é uma **premissa de custo de oportunidade**, não uma observação direta do custo de cada fonte.

**Vantagem:** permite estimar o custo por UF, setor e operação, inclusive quando não há pagamento explícito individualizado.

**Limitação:** o resultado depende do benchmark, do tratamento dos saldos e do prazo. Uma operação com taxa fixa ou exposição cambial não pode ser tratada automaticamente como se tivesse uma taxa doméstica variável.

### 1.4. Método 3 — Custo de oportunidade do Tesouro

O custo de oportunidade é uma variação conceitual do método anterior. Em vez de perguntar apenas quanto foi pago pelo Tesouro, pergunta-se:

> quanto o governo teria obtido se mantivesse os recursos aplicados em uma alternativa de referência?

A fórmula em palavras simples é:

\[
\text{Custo de oportunidade}
=
\text{valor financiado}
\times
(\text{retorno de referência}-\text{retorno recebido})
\]

O retorno de referência pode ser:

- custo médio de emissão da DPMFi;
- Selic;
- rendimento real de uma NTN-B;
- ou outro benchmark definido antes da análise.

Essas escolhas não são equivalentes:

- **DPMFi:** aproxima o custo médio de captação do Tesouro e é o benchmark oficial do Boletim;
- **Selic:** representa uma alternativa de curto prazo e pode produzir um custo maior para empréstimos longos;
- **NTN-B:** representa uma referência real de prazo mais longo e exige cuidado para não misturar taxas nominais e reais.

O método deve ser calculado em valor presente e sempre com a mesma convenção de inflação. Como o projeto aprovou valores financeiros em reais de 2024 pelo IPCA, a taxa e o fluxo precisam ser transformados de modo consistente. Não se deve comparar uma taxa nominal com um fluxo real sem conversão.

**Vantagem:** deixa explícita a premissa econômica e permite análise de sensibilidade.

**Limitação:** não é, por si só, uma despesa orçamentária observada. Deve ser rotulado como **estimativa econômica de custo fiscal**, e não como gasto efetivamente pago.

### 1.5. Método 4 — Abordagem integrada do Boletim de Subsídios

O Boletim combina duas categorias:

- **subsídios financeiros explícitos**, associados à equalização de taxas no PSI;
- **subsídios creditícios implícitos**, associados à diferença entre o custo de captação do Tesouro e a remuneração dos empréstimos ao BNDES.[5][6]

A estrutura do Boletim é útil porque separa dois mecanismos fiscais diferentes:

| Componente | O que mede | Natureza |
|---|---|---|
| Equalização do PSI | Diferença entre o encargo do mutuário e o custo da fonte, incluindo remunerações previstas | Explícita ou financeira |
| Empréstimo do Tesouro ao BNDES | Diferença entre o Custo TN e o custo contratual do empréstimo | Implícita ou creditícia |

Para este projeto, a abordagem integrada deve ser usada como referência institucional, mas não como uma soma automática dos dados disponíveis. A estimativa principal seguirá a D-001: subsídio implícito por operação, calculado em valor presente e calibrado contra o Orçamento de Subsídios da União. A equalização explícita será apresentada separadamente quando houver informação identificável.

### 1.6. Como tratar TAXA FIXA e US$/cesta de moedas

Os dados abertos do BNDES registram operações em **TAXA FIXA** e em **US$/CESTA**, mas a evidência consultada não fornece uma regra suficientemente detalhada para reconstruir, apenas com esses campos, o tratamento individual adotado pelo Boletim para cada contrato.

Assim:

- a afirmação sobre uma fórmula específica do Boletim para TAXA FIXA e US$/cesta permanece **NÃO VERIFICADA**;
- não se deve substituir automaticamente TAXA FIXA por Selic, TJLP ou TLP;
- não se deve tratar US$/CESTA como uma taxa doméstica sem incorporar o componente cambial;
- a taxa registrada na coluna `juros` deve ser interpretada como a remuneração contratual observada, mas isso não basta para reconstruir o custo econômico de uma operação em moeda estrangeira.

A recomendação metodológica é separar esses grupos:

1. **TAXA FIXA:** calcular o diferencial contra o benchmark escolhido, desde que a taxa esteja expressa na mesma base nominal e unidade do benchmark;
2. **US$/CESTA:** apresentar separadamente ou excluir da estimativa principal até que sejam confirmadas a composição da cesta, a convenção cambial, a forma de atualização do saldo e a taxa efetiva aplicável;
3. **taxas em moeda estrangeira:** não converter para uma taxa doméstica por aproximação simples.

O Boletim de 2018 informa que o subsídio implícito decorre da diferença entre o Custo TN e o custo contratual dos empréstimos do Tesouro ao BNDES, mas o trecho consultado não detalha a regra operacional para cada indexador registrado nos dados abertos do BNDES.[6] Essa lacuna deve ser registrada como limitação, e não preenchida por uma suposição.

### 1.7. PSI: subsídio explícito ou implícito?

No PSI, o subsídio é principalmente **explícito**, porque decorre da equalização de taxas autorizada em lei e paga pelo Tesouro ao BNDES e à FINEP.[5][6]

Isso não impede que uma mesma operação esteja associada a um subsídio implícito em outro nível. Há duas camadas possíveis:

- **camada da operação ao tomador:** o Tesouro paga equalização para cobrir a diferença entre a taxa favorecida e o custo da fonte;
- **camada do empréstimo do Tesouro ao BNDES:** pode existir uma diferença entre o custo de captação do Tesouro e a remuneração recebida pelo Tesouro.

O risco é contar duas vezes o mesmo benefício. Para evitar isso:

1. identificar se a base contém a equalização efetivamente paga ou apenas a taxa favorecida ao tomador;
2. calcular a equalização do PSI separadamente do subsídio implícito do empréstimo do Tesouro;
3. não somar os dois componentes quando o valor implícito já tiver sido calculado sobre um fluxo que incorpora a equalização;
4. comparar a soma apenas com uma referência oficial que também contenha os dois componentes;
5. rotular tabelas e gráficos como “explícito”, “implícito” ou “total”, nunca apenas como “subsídio”.

A regra prática é:

> se o valor representa uma transferência orçamentária de equalização, ele entra no componente explícito; se representa a diferença entre o custo de captação do Tesouro e a remuneração do empréstimo ao BNDES, entra no componente implícito. Só se soma depois de confirmar que as bases não descrevem o mesmo fluxo.

### 1.8. O que significam TJ462, TJ453 e TJ6?

Os dados abertos do BNDES apresentam `TJ462`, `TJ453` e `TJ6` como valores do campo `custo_financeiro`. A documentação consultada não identificou, de forma verificável, o significado dessas siglas nem confirmou se são variantes históricas da TJLP, códigos internos de contrato ou outra forma de indexação.

Portanto, a definição desses três códigos permanece:

- `TJ462`: **NÃO VERIFICADO**;
- `TJ453`: **NÃO VERIFICADO**;
- `TJ6`: **NÃO VERIFICADO**.

Eles não devem ser recodificados automaticamente como TJLP. A semelhança textual não prova equivalência econômica. Até obter documentação do BNDES, o pipeline deve:

- preservar os códigos originais;
- contabilizar o valor contratado e desembolsado por código;
- marcar essas operações como “indexador não documentado”;
- excluí-las do cálculo principal do subsídio se não houver série de referência compatível;
- incluí-las em uma análise de sensibilidade ou em uma tabela de cobertura perdida.

A documentação necessária é uma fonte primária do BNDES que informe, para cada código, a fórmula de atualização, a periodicidade, a unidade da taxa e a relação com TJLP, TLP, Selic ou outra referência.

### 1.9. Convenção recomendada para este projeto

A convenção aprovada na D-001 deve ser mantida:

> **subsídio implícito por operação = valor presente da diferença entre o custo de oportunidade e a taxa contratual, aplicada ao saldo ou fluxo da operação e calibrada contra o Boletim de Subsídios do Tesouro.**

A análise deve apresentar sempre os três cenários da D-001a:

- DPMFi, como cenário principal;
- Selic;
- NTN-B.

A equalização explícita do PSI deve aparecer separadamente. Operações em TAXA FIXA, US$/CESTA, TJ462, TJ453 e TJ6 devem ser identificadas em tabelas próprias, com cobertura, valor financeiro e decisão de inclusão ou exclusão documentadas. Nenhum resultado agregado deve esconder a parcela cujo indexador não pôde ser verificado.

### Fontes

- **S-007 — Tesouro Nacional.** *Boletim de Subsídios do Tesouro Nacional no âmbito do PSI e nos empréstimos ao BNDES — 4º Bimestre de 2026.* URL consultada: https://www.tesourotransparente.gov.br/publicacoes/boletim-de-subsidios-do-tesouro-nacional-no-ambito-do-psi-e-nos-emprestimos-ao-bndes/2026/16. Acesso em 7 nov. 2026.
- **Tesouro Nacional.** *Relatório de Subsídios — 6º Bimestre de 2015.* URL consultada: https://www.tesourotransparente.gov.br/ckan/dataset/6d99f766-54ec-4dcf-9376-0b297df3ab17/resource/09f0cffb-4e1b-4305-9b81-5363cdf4ee9b/download/relatorio-de-subsidios-6o-bimestre-de-2015.pdf. Acesso em 7 nov. 2026.
- **Tesouro Nacional.** *Boletim de Subsídios do Tesouro Nacional no âmbito do PSI e nos empréstimos ao BNDES — 3º Bimestre de 2018.* URL consultada: https://www.tesourotransparente.gov.br/ckan/dataset/6d99f766-54ec-4dcf-9376-0b297df3ab17/resource/94d89ef5-a39a-4570-b40c-4b005bc7d2a5/download/boletim-de-subsidios-do-tesouro-nacional-no-ambito-do-psi-e-nos-emprestimos-ao-bndes3bim-2018v4.pdf. Acesso em 7 nov. 2026.

### Situação da fonte do custo médio de emissão da DPMFi (S-008)
> Perplexity (T-01, 2026-11-12) + checagem do Claude na fonte.

A metodologia do Tesouro confirma que o custo médio de emissão da DPMFi é um indicador oficial da dívida. Mas a série mensal **não está no CKAN do Tesouro** (o Claude conferiu os 91 conjuntos de dados em 2026-11-12) e as páginas do Relatório Mensal da Dívida (onde o anexo em Excel traz o custo médio) responderam com erro 503 no mesmo dia. A base de emissões diretas (ds018) **não** serve de substituta: é transacional, não o indicador já calculado.

Até confirmar o arquivo, S-008 fica `a_verificar` e o cenário principal da D-001a não deve ser calculado como resultado final com uma série improvisada. Alternativa documentada: os próprios Boletins de Subsídios (S-007) publicam o Custo TN de cada período.

## 2. Unidade geográfica (D-002, aprovada: UF principal, município como robustez)

## 3. Estratégia de identificação (alimenta D-005)
Ameaças a considerar: causalidade reversa (o BNDES empresta onde se espera crescimento), seleção de empresas, transbordamentos entre regiões, choques simultâneos, quebra metodológica do CAGED em 2020.

## 4. Testes de robustez a planejar

## 5. Premissas que precisam de aprovação do Leonardo
| # | Premissa | Por que é necessária | Padrão proposto |
|---|---|---|---|

## Registro de revisão (depois da análise do Claude)
| Problema | Evidência | Gravidade (A/M/B) | Correção exigida | Teste de aceitação | Status |
|---|---|---|---|---|---|
| UF = "IE" pode ser atribuída indevidamente a um estado (18% do valor das não automáticas) | handoff 2026-11-07; data_profile.md | A | Manter `IE` como "UF não atribuível" até definição oficial do BNDES | Nenhum valor `IE` entra em UF sem regra documentada | ABERTO |
| Contratação, desembolso e subsídio podem medir coisas diferentes (numerador × denominador do custo por emprego) | recomendação do Claude no handoff | A | Leonardo define a unidade financeira do custo fiscal (D-011 proposta) | Tabela UF-ano com desembolso, contratação, saldo e cobertura | ABERTO |
| Base mensal não separa as categorias da D-004 (natureza do cliente, modalidade) | data_profile.md | A | Regra explícita de exclusão por produto ou redefinir o estimando | Reconciliação por categoria e UF-ano | EM ANDAMENTO (outputs/tables/conciliacao_bndes.md) |
| Mercado de Capitais (6%) pode mudar a composição por UF | data_profile.md | M | Fora do principal e do subsídio; dentro da conciliação e de análise descritiva | Tabelas com e sem Mercado de Capitais | EM ANDAMENTO (conciliação) |
| Teste com setor público usa base com cobertura geográfica pior | data_profile.md | M | Reportar cobertura por UF-ano e natureza; sensibilidade sem `IE` | Estimativas com e sem `IE` | ABERTO |
| Regra geográfica da base mensal (UF do projeto ou do cliente?) não documentada | dicionário do BNDES | M | Pedir definição ao BNDES | Documento de definição | ABERTO (precisa do Leonardo) |

> Revisão do Perplexity em 2026-11-12 sobre o handoff de 2026-11-07. Resposta integral em `respostas_perplexity/2026-11-12_REV_handoff.md`.

### Revisão T-13 (16/12/2026): resultados de t25, t12, t32 e t35
> Revisão do Perplexity (`perplexity_reason` via MCP) sobre `t25_hipoteses.md`, `t12_custo_fiscal.md`, `t32_desempenho.md` e `t35_prescritivo.md`. Resposta integral em `respostas_perplexity/2026-12-16_T13_revisao_resultados.md` (pergunta em `perguntas_perplexity/2026-12-16_T13_revisao_resultados.txt`). O revisor só leu os quatro relatórios, não o código. Status preenchido pelo Claude em 16/12; nenhum número de resultado mudou com as correções.

| ID | Arquivo | Problema (resumo) | Gravidade | Status |
|---|---|---|---|---|
| R-04 | t12 | "No cenário NTN-B, o subsídio da TLP fica perto de zero" contradiz a tabela (−R$ 29,8 bi, −14,3%) | A | **CORRIGIDO.** Conferido: "perto de zero" só vale sem spread (−R$ 1,3 bi); com spread, −R$ 29,8 bi. Texto gerado a partir da tabela; teste `test_tlp_ntnb_frase_bate_com_a_tabela` |
| R-08 | t12 × t35 | R$ 69,7 bi (T-12) × R$ 64,9 bi (T-35) sem ponte | A | **CORRIGIDO.** Ponte somada de forma independente no agregado de contratos: R$ 69,65 bi = R$ 4,70 bi (UF `IE`, D-011) + R$ 64,95 bi (UFs); resíduo < R$ 1 mil. Nova linha em "Como ler" da T-35; teste `test_ponte_com_a_manchete_da_t12_fecha` |
| R-09 | t32 | Emprego: resumo diz "não muda o erro" pelo MAE, mas o RMSE cai (−0,25 [−0,37; −0,09]) | A | **CORRIGIDO.** Resumo separa MAE e RMSE ("a conclusão depende da métrica"); relatório, notas do deck e números finais passam a usar as variáveis `prev.*`; teste `test_resumo_separa_mae_e_rmse` |
| R-15 | t35 | Subtrações dos números impressos não fecham (arredondamento) | B | **CORRIGIDO** (nota na ponte da R-08) |
| R-01 | t25 | "Nulo" lido como "efeito zero"; pedir IC | M | **CORRIGIDO** em 16/12: IC 95% (EP agrupado, t com 26 g.l.) no resumo, na tabela do PSI, no site e no slide; leitura "não se distingue de zero" no lugar de "nulo"; parágrafo sobre o que o intervalo da H1 permite dizer; teste `test_hipoteses_ic.py` |
| R-02 | t25 | H5 "produtividade" = PIB estadual ÷ emprego formal, não produtividade das firmas financiadas | M | **CORRIGIDO** em 16/12: "PIB estadual por trabalhador formal" no título, na pergunta, na família e no site, com um parágrafo sobre o que o indicador mede e não mede |
| R-03 | t25 | Estudo de evento do "PSI" mede exposição a taxa fixa (proxy) | M | **CORRIGIDO** em 16/12: seção renomeada "exposição prévia à taxa fixa (proxy do PSI)", rótulos da família, figura, conclusão e site dizem que nada é atribuível ao PSI como mecanismo |
| R-05 | t12 | "Teto" (saldo cheio) não é limite superior do líquido (Selic: teto R$ 7,9 bi < principal R$ 8,5 bi) | M | **CORRIGIDO** em 16/12: "saldo cheio até o fim, contrafactual" na tabela e no texto, que explica por que não é limite superior |
| R-06 | t12 | Manchete pode ser lida como gasto orçamentário observado | M | **CORRIGIDO** em 16/12: "estimativa do subsídio implícito" na manchete da T-12, no site e no deck, com a diferença para o gasto do Orçamento |
| R-07 | t12 | Taxa de desconto e convenção do valor presente não explicitadas no relatório | M | **CORRIGIDO** em 16/12: seção "Como o valor presente é calculado" com fórmula, taxa de desconto de cada cenário e convenção de tempo; contrato de exemplo refeito mês a mês (`t12_exemplo_contrato.csv`), igual à fórmula fechada; teste |
| R-10 | t32 | Especificação principal usa desembolso do ano (nowcast, não previsão ex ante) | M | **CORRIGIDO** em 16/12: resumo da T-32, relatório e notas do deck separam a estimativa do ano corrente da previsão antecipada (defasagens 1–4), com os números de cada uma |
| R-11 | t32 | "Sinal clássico de sobreajuste" e unidade do SHAP | M | **CORRIGIDO** em 16/12: "compatível com sobreajuste, mas não o demonstra"; SHAP documentado como média do valor absoluto, em p.p.; conferência valor-base + soma dos SHAP = previsão |
| R-12 | t32 | Uma janela só; bootstrap por UF não capta choques comuns de ano | M | **CORRIGIDO** em 16/12: procedimento do bootstrap documentado (sorteia UFs, não reestima); erro por ano, por UF e intervalo sorteando anos (no PIB real, passa a cruzar o zero); principal × exploratório; limite da janela única declarado. Origem móvel continua não feita |
| R-13 | t35 | Objetivo ligado ao nulo da T-25 em vez do escopo da D-029 | M | **CORRIGIDO** em 16/12: objetivo atribuído à D-029 na T-35, no relatório, no deck e no percurso; o nulo aparece só como contexto |
| R-14 | t35 | Banda de absorção não aparece em cada linha da tabela | M | **CORRIGIDO** em 16/12: banda, piso por habitante e piso por região em cada linha (relatório e site); restrições e precedência escritas formalmente |
| R-16 | t35 | Sem tabela de alocação por UF no relatório | M | **CORRIGIDO** em 16/12: tabela das 27 UFs com população, taxa de subsídio, crédito em cada política e a restrição em que cada estado parou; total conferido; exceções do piso listadas; teste |
