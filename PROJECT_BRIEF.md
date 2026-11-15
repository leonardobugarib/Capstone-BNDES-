# Brief do Projeto
> Responsável: Leonardo. Os dois agentes leem isto antes de qualquer tarefa. Os itens marcados como A DEFINIR serão fechados na reunião com o orientador, em 19/11.

## Pergunta de pesquisa
Os desembolsos do BNDES geram efeitos em emprego formal e PIB que justifiquem seu custo fiscal?
- A DEFINIR: refinar a redação com o orientador na reunião de 19/11.

## Hipóteses
- H1: Desembolsos maiores do BNDES por região estão associados a maior crescimento do emprego formal.
- H2: Os desembolsos estão associados a maior crescimento do PIB regional.
- H3: O custo fiscal estimado por emprego gerado pode ser comparado a um benchmark de referência. A DEFINIR: qual benchmark (fechar com o orientador).

## Escopo
| Item | Valor |
|---|---|
| Unidade de análise | UF como principal; município como robustez (D-002, aprovada) |
| Período | 2002 a 2023; emprego até 2024 (D-003, aprovada) |
| Operações do BNDES incluídas | Crédito reembolsável para empresas (diretas + indiretas); setor público como robustez; não reembolsáveis e exportação fora (D-004, aprovada) |
| Variáveis de resultado | Emprego formal (RAIS, estoque em 31/12; D-006 proposta) e PIB (contas regionais e municipais do IBGE) |
| Tratamento / exposição | Desembolsos mensais do BNDES por UF, só crédito elegível (dados abertos do BNDES; D-011, aprovada) |
| Definição de custo fiscal | Subsídio implícito = (custo de oportunidade − taxa do contrato) × valor × prazo, em valor presente (D-001, aprovada), com três benchmarks sempre juntos: custo médio de emissão da DPMFi (principal), Selic e NTN-B (D-001a, aprovada) |
| Estratégia de identificação | Proposta (D-005): painel com efeitos fixos por UF e ano como base, rotulado como associação, e estudo do choque da troca TJLP para TLP (2018) como aproximação de causal. A DEFINIR: avaliação com o orientador em 19/11 |
| Deflator | IPCA, R$ de 2024 (D-007, aprovada) |

## Fontes
Mapeadas na T-01 (12/11). Detalhes, status e ressalvas de cada uma: `research/source_register.csv` (13 fontes, 9 verificadas).
- Portal de dados abertos do BNDES: desembolsos por UF, município, setor e produto
- RAIS (MTE): estoque de emprego formal, baixada do FTP público (D-012, aprovada)
- IBGE: PIB dos Municípios e Contas Regionais
- Tesouro Nacional e BCB: Selic, TJLP, TLP, IPCA, NTN-B, custo médio de emissão da DPMFi, boletins de subsídios

## Entregas
1. Memorando de viabilidade (fim da Sprint 0)
2. Pipeline reprodutível (`src/`)
3. Relatório final + apresentação
4. Apêndice técnico

## Prazos
| Marco | Data |
|---|---|
| Reunião de alinhamento com o orientador | 19/11/2026 |
| Memorando de viabilidade (levar à reunião) | 18/11/2026 |
| Pipeline de dados completo (painel UF × ano) | 18/11/2026 |
| Modelos + robustez | 25/11/2026 |
| Site, simulador, slides e rascunho do relatório | 02/12/2026 |
| Revisão e ensaio | 03 e 04/12/2026 |
| Entrega final | Início de dezembro de 2026 (data exata a confirmar em 19/11) |

> Datas internas propostas pelo plano mestre. A reunião de 19/11 confirma ou ajusta; até lá, elas valem.

## Restrições
- Ferramentas: Python, Google Colab + Drive, GitHub, Quarto (D-008).
- Orientador: Prof. Michel Fornaciali (reunião de alinhamento em 19/11).
- Idioma: português (D-009).

## Pauta da reunião de 19/11 com o orientador
1. **Pergunta x D-011.** A pergunta e a H3 falam em "custo fiscal por emprego", mas a D-011 proíbe essa razão direta enquanto as unidades não estiverem alinhadas: o subsídio sai do contrato e o emprego é comparado com o desembolso. Proposta: reformular para "efeito do desembolso no emprego e no PIB e, em análise separada, o custo fiscal do crédito subsidiado". Validar com o orientador.
2. **H3:** qual benchmark de comparação para o custo fiscal (outros programas públicos de emprego, literatura).
3. **D-005 e D-006:** desenho do modelo e fonte de emprego.
4. **Prazos:** confirmar as datas internas acima e a data exata da apresentação.
5. **Entrega:** validar o formato (site HTML com simulador + slides), tarefa T-16.
