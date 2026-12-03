# Contexto macroeconômico e político do BNDES, 2002 a 2023 (T-24, D-019)

> **Resumo** da pesquisa feita pelo Perplexity (`perplexity_research`) em 30/11/2026. A resposta **integral e sem edição** está em
> `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md`; em caso de dúvida, vale ela. Este resumo só reorganiza; a conclusão
> do Perplexity (seção 5) está copiada palavra por palavra. Datas de acesso: 30/11/2026. A pesquisa **ainda não foi revisada pelo Leonardo**.

## Para que serve
A D-019 pede uma linha do tempo para três usos: (1) faixas de fundo nos gráficos; (2) períodos nos modelos (H8 e robustez); (3) um capítulo
curto e um slide. Ela responde à pergunta "por que o número é este?". Exemplo: o desembolso cai pela metade entre 2014 e 2016; a linha do
tempo mostra que, nesses anos, acabou o PSI, veio a recessão e o banco começou a devolver dinheiro ao Tesouro.

**Regra de leitura:** a linha do tempo é DESCRITIVA. Coincidência de datas não prova que um marco causou uma mudança no crédito.

## 1. As eras (usadas nos gráficos)
Arquivo: `data/processed/linha_do_tempo.csv` (gerado por `src/timeline.py`). Critério do Perplexity: cortes anuais em mudanças de contexto ou de
instrumentos, sem buracos nem sobreposição. Como os dados são anuais, um marco no meio do ano põe o ano inteiro numa era só.

| # | Anos | Era | O que marca |
|---|---|---|---|
| 1 | 2002–2007 | Antes da crise global | Troca de gestão em 2003; prioridades de inclusão, infraestrutura, produção e exportações |
| 2 | 2008–2010 | Crise e PSI inicial | Crise global, medidas anticíclicas, créditos do Tesouro, início do PSI |
| 3 | 2011–2014 | Continuidade e mudanças do PSI | Prorrogações do PSI e novos contratos com o Tesouro; recessão começa no 2º trimestre de 2014 |
| 4 | 2015–2017 | Recessão e reorientação | Fim do prazo de contratação do PSI, devoluções ao Tesouro, revisão operacional, lei da TLP |
| 5 | 2018–2019 | TLP e parceria privada | TLP em vigor; em 2019, diretrizes de parceria privada e desinvestimento |
| 6 | 2020–2022 | Pandemia e garantias | Medidas emergenciais; garantias do FGI PEAC (reaberto em 2022) |
| 7 | 2023 | Nova estratégia | Troca de gestão; prioridades em indústria, infraestrutura e economia verde |

O Perplexity avisa que as eras são **uma proposta para o Leonardo decidir**, não uma especificação de modelo.

## 2. Marcos que mais importam para a nossa análise
Fonte primária e status de cada um: tabela A da resposta integral.

| Data | Marco | Por que importa aqui |
|---|---|---|
| 2008–2014 | Créditos do Tesouro ao BNDES (Leis 11.805/2008, 11.948/2009, 12.249/2010, 12.453/2011, MPs de 2013–2014) | O "combustível" da expansão de 2009–2014. **Autorização legal ≠ desembolso a clientes**: não somar |
| 07/2009 e 24/11/2009 | PSI começa a operar (jul) e ganha base legal (Lei 12.096, nov) | Taxa fixa subsidiada: a exposição da D-017 |
| **31/12/2015** | **Fim do prazo geral de contratação do PSI** (Lei 12.096 compilada) | Define o ano-base do estudo de evento da D-017: 2015 (2016 = 1º ano sem PSI) |
| 2º tri/2014 a 4º tri/2016 | Recessão (CODACE) | O fim do PSI acontece no meio da recessão: os dois efeitos se misturam |
| 23/12/2016 e 2017–2019 | Devoluções antecipadas ao Tesouro (R$ 100 bi em 2016; R$ 50, 130 e 100 bi em 2017–2019, TCU) | Ajuda a explicar o crédito baixo depois de 2016 |
| 21/09/2017, vigência 01/01/2018 | TLP (Lei 13.483), transição de 5 anos **só no fator de ajuste**; contratos até 2017 mantêm a regra antiga | Ajuda a entender por que o choque TJLP→TLP não gerou primeiro estágio na T-10 |
| 2020 | Pandemia: suspensão de pagamentos, crédito emergencial, FGI PEAC (garantia) | **Garantia não é desembolso**: parte do apoio de 2020 não aparece na nossa base |
| Trocas de presidência | Lessa (2003), Maria Silvia (06/2016), Levy (01/2019), Montezano (07/2019), Mercadante (01/2023) | Descritas de forma factual nas fontes do próprio BNDES |

## 3. Anos de recessão: dois critérios diferentes
| Critério | Anos | Para que usar |
|---|---|---|
| Queda do PIB anual (IBGE) | 2009, 2015, 2016, 2020 | **É a lista da H8 (D-016).** Rótulo correto: "anos de queda do PIB anual" |
| CODACE: algum trimestre em recessão | 2003, 2008, 2009, 2014, 2015, 2016, 2020 | Leitura mais ampla do ciclo; o PIB anual pode crescer num ano com trimestres de recessão (ex.: 2014, +0,5%) |

Nos gráficos da T-25, os anos de queda do PIB anual aparecem como ▲ no eixo, separados das eras (são camadas diferentes, como pede o Perplexity).

**Pendência do Perplexity:** a série do PIB anual consultada cobre 2003–2021; 2002, 2022 e 2023 estão **NÃO VERIFICADOS** nessa fonte.
(Observação do Claude, a conferir: o nosso painel já tem o PIB em volume das Contas Regionais 2002–2023, D-015, que pode fechar essa lacuna.)

## 4. Ressalvas do Perplexity
- Ele não recebeu os arquivos do projeto nesta chamada (só a pergunta e o `PERPLEXITY.md`). Por isso marcou a atribuição da tarefa como "não conferida".
- As fases do PSI depois da 3ª (2012 em diante) e o dia exato de algumas posses estão **NÃO VERIFICADOS**.
- Há divergência entre dois acórdãos do TCU sobre o ano das primeiras devoluções (2015 ou jan/2016): conciliar antes de mostrar valores por ano.
- Uma variável de era sozinha é absorvida pelo efeito fixo de ano; só uma interação (era × desembolso) diria algo, e isso depende da especificação aprovada.

## 5. Conclusão do Perplexity (seção E da resposta, copiada inteira e sem edição)

Os marcadores `[web:N]` remetem à lista de fontes no fim da resposta integral.

> **Fato.** Bazzi, Muendler, Oliveira e Rauch, *Credit Supply Shocks and Firm Dynamics: Evidence from Brazil*, Banco Central, 2024, estudam uma expansão associada ao Cartão BNDES em municípios e encontram mudanças em entrada e saída de empresas sem mudança detectável no emprego formal agregado municipal. Esse é um instrumento e nível geográfico diferentes dos desembolsos totais por UF. https://aprendervalor.bcb.gov.br/content/publicacoes/WorkingPaperSeries/WP589.pdf [web:164]
>
> **Fato.** Uma nota federal reúne avaliações anteriores de desembolsos do BNDES sobre emprego e PIB municipais, com resultados que variam por estudo, instrumento e método. Portanto, simplesmente repetir a pergunta “BNDES se relaciona ao emprego local?” já se aproxima de literatura existente. https://www.gov.br/gestao/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/cmap/politicas/2021/subsidios/nota-tecnica-conjunta-ap-e-adig-avaliacao-dos-beneficios-crediticios-do-fat.pdf [web:177]
>
> **Interpretação — DESCRITIVA.** Um resultado nulo no painel estadual seria compatível com várias histórias: efeitos diferentes que se compensam entre empresas ou setores; resposta que demora mais que o intervalo observado; ou uma associação pequena demais para ser distinguida da incerteza estatística. Não prova ausência de efeito, nem prova que qualquer uma dessas explicações ocorreu.
>
> **Relevância para nós.** A contribuição possível é documentar a **associação estadual ao longo de mudanças de contexto entre 2002 e 2023**, deixando claro como ela difere dos estudos municipais e de linhas específicas. A leitura deve considerar, no mínimo, precisão das estimativas, mudanças na composição do crédito, garantias que não aparecem necessariamente como desembolso e o fato de que crédito e emprego podem responder ao mesmo choque econômico. Nenhuma dessas ressalvas transforma a associação em causalidade.

Os dois trabalhos citados nos parágrafos de Fato (Bazzi et al., BCB WP 589, 2024, sobre o Cartão BNDES; e a nota técnica do CMAP sobre o FAT) ainda não estão no `literature_review.md`.

## 6. Perguntas do Perplexity para o Leonardo
1. A H8 fica com os quatro anos (rotulados como "anos de queda do PIB anual") ou usa a lista do CODACE?
2. As sete eras servem para os gráficos, inclusive a era de um ano só (2023)?
3. Qual série anual do IBGE adotar depois da conferência de 2002, 2022 e 2023?
4. As fases posteriores do PSI e a conciliação das devoluções voltam para a pesquisa antes de fechar a T-24?
