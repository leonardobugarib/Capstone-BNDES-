# Handoff: Análise → Revisão (Claude → Perplexity)
> Handoff mais recente no topo. Envie as evidências, não só um resumo.

---
## 2026-11-22 (2) · T-22 (população e PIB em volume, D-015) e T-10 (modelos)
**Data:** 2026-11-22
**IDs das tarefas:** T-22, T-10
**Decisões usadas:** D-005, D-007, D-011, D-013, D-015 (aprovada hoje pelo Leonardo)
**Commit / branch:** main
**O que foi feito:** (1) população trocada pelas Projeções da População do IBGE (revisão 2024) em todos os anos; PIB em volume (Contas Regionais, Tabela 3) acrescentado como robustez; painel refeito (594 × 35). (2) Modelos da D-005: painel com efeitos fixos de UF e ano e defasagens 0 a 4 (8 especificações), estudo de evento da troca TJLP→TLP (5 variáveis, 3 versões) e diagnósticos.

**Arquivos produzidos**
- `src/analysis.py` (novo), `tests/test_analysis.py` (3 testes; 10 de 10 passam), `src/merge_bases.py` e `src/build_panel.py` (D-015), `src/download.py` (+2 fontes), `requirements.txt` (+`xlrd`).
- `outputs/tables/t10_modelos.md`, `outputs/tables/t10_coeficientes.csv`, `outputs/figures/t10_estudo_evento.png`; `t05_merges.md`, `dicionario_painel.md` e figuras da T-09 regenerados.
- Brutos: `data/raw/ibge_projecao_pop_2024_tab4_2026-11-22.xlsx`, `data/raw/ibge_contas_regionais_especiais_2002_2023_2026-11-22.zip` (com hash no manifesto).

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | Todas as junções 594 → 594, inclusive projeção de população e Contas Regionais |
| Chaves sem par | Nenhuma |
| Safra do PIB | Tabela 1 das Contas Regionais = SIDRA 5938 (diferença máxima 0,0000%): volume e nominal são da mesma edição |
| População | Variação Brasil 2021→2022: −4,8% na série antiga, +0,4% na projeção. A projeção fica 1,7% a 9,7% acima do Censo 2022, conforme a UF |
| Estimador | Coeficientes do PanelOLS = OLS com dupla remoção de médias (conferido); estatística t igual até a 2ª casa decimal (diferença de graus de liberdade) |
| Unidades | Tratamento em p.p. do PIB (principal) e R$ mil de 2024 por habitante; resultados em Δlog (painel) e log (estudo de evento) |

**Especificações rodadas**
- Modelo 1: Δln(y)ᵤₜ = Σₖ₌₀⁴ βₖ·desembolsoᵤ,ₜ₋ₖ + αᵤ + λₜ + ε; PanelOLS; amostra 2006–2023 (N = 486) e 2006–2021 (N = 432); EP agrupado por UF (debiased), Driscoll-Kraay e wild cluster bootstrap restrito (Webb, 9.999 repetições) para H0: Σβ = 0. Placebo com desembolso em t+1; leave-one-UF-out.
- Modelo 2: yᵤₜ = Σₐ≠₂₀₁₇ θₐ·(dep. TJLPᵤ/10)·1[t = a] + αᵤ + λₜ + ε; janela 2010–2023; EP por UF; teste de Wald conjunto dos θ pré-2018; versões até 2021 e com região × ano.

**Principais resultados**
1. **ASSOCIAÇÃO, H1:** efeito acumulado de 1 p.p. do PIB desembolsado sobre o emprego formal = 0,00% (p bootstrap 0,98). Nulo também em emprego privado, até 2021 e por habitante (p 0,04 pelo EP agrupado, mas 0,12 no bootstrap).
2. **ASSOCIAÇÃO, H2:** PIB real (IPCA) +0,09% (p bootstrap 0,40). PIB em volume +0,19% (p bootstrap 0,029): o único resultado que sobrevive ao bootstrap.
3. **Diagnósticos:** placebo do futuro nulo (p 0,82 e 0,82); retirando uma UF por vez, a soma do emprego vai de −0,28% (sem RO) a +0,13% (sem TO).
4. **Estudo de evento (desenho causal da D-005):** sem primeiro estágio. O desembolso não caiu mais depois de 2018 nos estados mais dependentes de TJLP (média +2,2% por +10 p.p., p 0,84), e há tendências pré-2018 no próprio desembolso (p < 0,001). Emprego e PIB: médias pós-2018 próximas de zero (p 0,78 e 0,83). **Nenhum resultado pode ser lido como causal.**

**Premissas adotadas**
- Tratamento principal em % do PIB (comparável entre estados de tamanhos muito diferentes); por habitante como alternativa. Ambos reportados.
- `quebra_serie_rais` fora da regressão (absorvida pelo efeito fixo de ano); robustez pelo corte em 2021.
- Dependência de TJLP escalada em +10 p.p. para leitura.

**Falhas / o que não funcionou**
- O estudo de evento, como especificado na D-005, não tem primeiro estágio. Hipóteses: a TLP entrou de forma gradual; a exposição medida em contratos 2015–2017 não prevê o desembolso; a queda do BNDES depois de 2015 foi geral (absorvida pelo efeito de ano).
- O teste de Wald com 27 grupos tende a rejeitar demais; os p baixos de pré-tendência são um alerta, não uma prova.

**Perguntas para o revisor (Perplexity)**
1. Na literatura sobre o BNDES e a TLP (por exemplo, trabalhos que usam a troca de 2018 ou o fim do PSI como choque), qual medida de exposição regional gerou primeiro estágio? Participação de contratos em TJLP, em TAXA FIXA (PSI) ou outra?
2. A projeção de população do IBGE (revisão 2024) parte do Censo 2022 ajustado pela cobertura? Isso explica ela ficar 2% a 10% acima do Censo?
3. Faz sentido reportar a associação com o PIB em volume (que sobrevive ao bootstrap) quando a medida principal (IPCA) não mostra nada? Como a literatura trata essa divergência?

**Perguntas para o Leonardo**
1. T-23: o estudo de evento fica como resultado nulo documentado, testamos outra medida de exposição (minha sugestão: a participação em TAXA FIXA/PSI de 2012–2014, com o fim do PSI em 2015–2016 como choque) ou ele vira só descritivo? Recomendo reportar o nulo agora e testar a alternativa como robustez, com uma nova decisão registrada antes.
2. A H2 passa a citar as duas medidas de PIB lado a lado?

---
## 2026-11-22 · RAIS 2023 Legado, merges (T-05), painel (T-08) e gráficos descritivos (T-09)
**Data:** 2026-11-22
**IDs das tarefas:** T-05, T-08, T-09 (+ refação da RAIS 2023 pela D-013)
**Decisões usadas:** D-003, D-004, D-005, D-006, D-007, D-010, D-011, D-013 (D-005, D-006, D-013 e D-014 aprovadas pelo Leonardo em 22/11)
**Commit / branch:** main (não commitado; aguarda o Leonardo)
**O que foi feito:** (1) RAIS 2023 refeita com o arquivo Legado e as 22 bases anuais reagregadas, agora com "estabelecimentos com vínculo" e com a classe CNAE 95 de 2002–2006; (2) BNDES (crédito elegível) × RAIS × PIB × população cruzados por UF e ano, mais um teste no nível de setor com a CNAE 1.0 convertida para 2.0; (3) painel UF × ano 2002–2023 com dicionário; (4) três gráficos descritivos. **Nenhum modelo foi rodado.**

**Arquivos produzidos**
- Código: `src/merge_bases.py` (novo, T-05), `src/build_panel.py` (novo, T-08), `src/descriptive_figures.py` (novo, T-09), `src/download_rais.py` (Legado em 2023, estabelecimentos com vínculo, classe CNAE 95, conferência com o MTE, `--refazer`), `src/download.py` (+3 fontes de população), `tests/test_merge_bases.py` (3 testes; 7 de 7 passam).
- Tabelas: `outputs/tables/t05_merges.md`, `outputs/tables/dicionario_painel.md`, `outputs/tables/rais_cobertura.md` (regenerada, com a conferência oficial).
- Figuras: `outputs/figures/t09_desembolso_pc_uf.png`, `t09_emprego_uf.png`, `t09_desembolso_x_emprego.png`.
- Dados: `data/processed/painel_uf_ano.csv` (594 × 33) e insumos intermediários (`base_uf_ano_t05.csv`, `bndes_desembolso_uf_mes.csv`, `bndes_desembolso_uf_ano_setor.csv`, `bndes_tjlp_uf_2015_2017.csv`, `ibge_pib_pop_uf_ano.csv`, `rais_uf_ano.csv`, `rais_uf_cnae20_ano.csv`, `cnae95_cnae20_pesos.csv`).
- Brutos novos: `data/raw/ibge_pop_contagem2007_uf_2026-11-22.json`, `ibge_pop_censo2010_uf_2026-11-22.json`, `ibge_pop_censo2022_uf_2026-11-22.json` (com hash no manifesto).

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| RAIS 2023 (Legado) × oficial MTE | 54.706.385 vínculos = oficial; 11.427.555 estabelecimentos = oficial (conferência automática em `rais_cobertura.md`, inclusive por UF) |
| Reagregação 2002–2022 × agregado anterior | Idêntica: 63.034 células UF × CNAE × natureza, nenhuma diferença em vínculos ou estabelecimentos. 2022 e 2023 também batem com o oficial **nas 27 UFs**, e os estabelecimentos com vínculo batem com o oficial nos dois anos |
| Estabelecimentos com vínculo | Sobem 15% de 2021 (3,88 mi) para 2022 (4,45 mi), igual ao oficial: é a quebra do eSocial em 2022, já marcada por `quebra_serie_rais` |
| Linhas antes/depois dos merges | BNDES elegível (594) × RAIS (594) × IBGE (594) → 594; PIB × população 594 → 594. Grade 27 UFs × 22 anos completa |
| Chaves sem par | Nenhuma no nível UF-ano. Setor: 20.023 células do BNDES, todas com par na RAIS; 6.619 células da RAIS sem desembolso (normal) |
| Totais | Crédito elegível 2002–2023 = R$ 1.766,0 bi nominais em todas as etapas (mensal, UF-ano, setor); = R$ 3.287,9 bi em R$ de 2024 |
| Conversão CNAE 1.0 → 2.0 | 98–99% dos vínculos convertidos pela classe, o resto pela divisão; 0% sem conversão; soma preservada. Teste em 2006: 0,4% dos empregos na caixa errada (UF × divisão) e 0,2% (UF × subsetor BNDES) |
| Dados faltantes | População sem 2007, 2010, 2022 e 2023 na série de estimativas: preenchidos com Contagem 2007, Censo 2010, Censo 2022; 2023 interpolado |
| Unidades / deflação | Desembolso deflacionado mês a mês pelo IPCA para R$ médios de 2024; PIB pelo IPCA médio do ano; % do PIB = nominal/nominal |

**Especificações rodadas:** nenhuma.

**Principais resultados** (todos **DESCRITIVOS**)
1. As bases se encaixam sem perda: 594 de 594 UF-anos com todas as variáveis.
2. Dependência de TJLP em 2015–2017 varia de 15,6% (AP) a 96,2% (PI); R$ 17,7 bi (11,2%) do contratado no período tem UF `IE` e fica fora.
3. Desembolso por habitante × crescimento do emprego: correlação de postos −0,08 entre médias das UFs e −0,15 entre UF-anos (2003–2021). Não há associação positiva bruta; isso não diz nada sobre efeito, porque o crédito não é distribuído ao acaso.
4. A população cai 4,8% de 2021 para 2022 só porque a fonte muda (estimativa → Censo); de −16,4% (AP) a +3,7% (SC).

**Premissas adotadas**
- População de 2023 = média geométrica Censo 2022 × estimativa 2024 (não existe número oficial para 2023).
- "PIB real" = PIB nominal deflacionado pelo IPCA (D-007). Não é PIB em volume.
- Dependência de TJLP: custo financeiro exatamente "TJLP"; variantes (TJ462 etc.) mudam a medida em 0,16 p.p.; escopo principal = reembolsável, cliente não público; `IE` fora.
- Conversão da CNAE com pesos nacionais de 2006.
- Paleta dos gráficos: 5 primeiros tons da paleta categórica de referência (o validador de cores precisa de Node, que não está instalado; a região também aparece em legenda e rótulo).

**Falhas / o que não funcionou**
- A `.venv` não tinha matplotlib, Seaborn e pytest, apesar do `requirements.txt`; instalados.
- Node.js ausente: o validador automático de paleta não rodou.

**Perguntas para o revisor (Perplexity)**
1. A interpolação da população de 2023 é aceitável, ou é melhor usar a série das Projeções da População do IBGE (revisão 2024), que é coerente com o Censo 2022 e não tem o degrau de 2022?
2. O PIB real deflacionado pelo IPCA é defensável para a H2, ou a banca vai esperar o PIB em volume (índice encadeado das Contas Regionais)?
3. A dependência de TJLP medida em contratos (base de operações) é uma intensidade adequada para o estudo de evento de 2018, dado que o tratamento usa desembolsos?

**Perguntas para o Leonardo**
1. População: manter a interpolação de 2023 + degrau de 2022 (marcado), ou trocar toda a série pela projeção revisada do IBGE (2000–2070)? Recomendo trocar: elimina o degrau e não muda nenhuma decisão aprovada, mas troca a fonte de uma variável, então precisa do seu aval.
2. PIB: ficar com o IPCA (D-007 como está) ou baixar o PIB em volume para a H2? Recomendo baixar o volume, como robustez, antes da T-10.
3. Posso começar a T-10 (modelos)?

---
## 2026-11-15 · Checagem do salto da RAIS 2023 (T-20) e série da DPMFi (T-04)
**Data:** 2026-11-15
**IDs das tarefas:** T-20 (pré-requisito da T-05), T-04 (parte DPMFi, S-008)
**Commit / branch:** main (não commitado; aguarda o Leonardo)
**O que foi feito:** (1) os totais da RAIS de 2021 a 2023 foram conferidos com os números oficiais do MTE, e o salto de 2023 foi quebrado por UF, natureza jurídica, tipo de estabelecimento e RAIS negativa, lendo de novo os arquivos brutos; (2) descobri que o MTE republicou 2023 em mai/2026 com layout novo e guardou a versão anterior em `Legado`; baixei a Legado e comparei as duas; (3) baixei o anexo do Relatório Mensal da Dívida (edição dez/2025), extraí a série do custo médio de emissão da DPMFi e preenchi a coluna da tabela de juros. Nenhum dado existente foi alterado.

**Arquivos produzidos**
- `outputs/tables/rais_2023_checagem.md` + `outputs/tables/perfil/rais_2023/*.csv`, por `src/check_rais_2023.py`.
- `data/processed/dpmfi_custo_medio.csv` (novo, `src/dpmfi.py`) e `data/processed/taxas_mensais.csv` regenerado por `src/rates.py` com as colunas `dpmfi_custo_medio_aa` e `dpmfi_metodologia`.
- Novos brutos em `data/raw/`: `tesouro_rmd_anexo_dez2025_2026-11-15.zip`, `tesouro_rmd_texto_ago2026_2026-11-15.pdf`, `mte_rais_tabelas_2022x2023_2026-11-15.xlsx`, `mte_rais_nota_tecnica_2023_2026-11-15.pdf`, `mte_rais_nota_tecnica_2022_2026-11-15.pdf`, `rais/RAIS_ESTAB_2023_legado_2026-11-15.7z`, `rais/mte_comunicado_microdados_2026-11-15.htm`.
- `DECISIONS.md`: D-013 e D-014 PROPOSTAS. `research/source_register.csv`: S-008 e S-002 atualizadas.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Total de vínculos × oficial MTE | 2021: 48.728.871 = oficial. 2022: 52.790.864 = oficial. 2023 (arquivo no painel, versão mai/2026): 55.316.614 contra 54.706.385 oficial (+611 mil, +1,1%). 2023 Legado: 54.706.385 = oficial. |
| Estabelecimentos × oficial | 2022: 8.453.190 = oficial. 2023 Legado: 11.427.555 = oficial (6.865.999 RAIS negativa + 4.561.556 com vínculo, iguais ao oficial). 2023 novo: 11.768.420 (+341 mil, quase tudo RAIS negativa). |
| Setor público (natureza 1xxx) × oficial | 2022: 9.833.056 = soma oficial federal+estadual+municipal+outros (valida a definição). 2023 Legado: 10.233.587 = oficial. 2023 novo: 11.436.397 (+1,2 mi; 1023 estadual +540 mil, 1015 federal +326 mil, 1244 município +218 mil). |
| Onde está a diferença 2023 novo × oficial, por UF | DF +325 mil, RJ +207 mil, MG +128 mil, PB +74 mil; PR −43 mil, MT −33 mil, RS −22 mil, SC −20 mil, PE −20 mil. |
| Layout 2023 novo | separador `,` (era `;`), extensão `.comt`, nomes com sufixo ` - Código`, coluna `CNAE 2.0 Classe` com 7 dígitos (= subclasse), códigos de tipo/tamanho sem zero à esquerda, código 2 novo em RAIS negativa, 3 códigos de natureza desaparecem (3310, 4049, 9990). A divisão CNAE (2 dígitos) e o grupo de natureza (1º dígito) usados no painel não são afetados. |
| Série da DPMFi | 181 meses, dez/2010 a dez/2025; valores conferidos com o anexo (dez/2010 = 11,52; dez/2025 = 13,805). Metodologia nova desde jan/2021 (nota do próprio anexo). Não cobre 2002 a nov/2010. |
| Unidades | Todas as taxas em % a.a. nominal; a RAIS em contagem de vínculos em 31/12. |

**Especificações rodadas:** nenhuma.

**Principais resultados** (todos **DESCRITIVOS**)
1. O salto de estabelecimentos é de RAIS negativa (empresas sem empregado). Não altera a soma de vínculos; a variável correta para o painel é "estabelecimentos com vínculo" (+2,5% em 2023).
2. O salto do setor público é quebra de série pela entrada dos órgãos públicos no eSocial (Nota Técnica RAIS 2023). A recodificação das prefeituras (1031 → 1244) ocorre dentro do grupo 1 e não afeta o agregado.
3. O arquivo de 2023 em uso não é o da divulgação oficial; o Legado é. Recomendo trocar (D-013).
4. A série da DPMFi existe só desde dez/2010; para 2002 a 2010 proponho reportar só Selic e NTN-B, sem preencher (D-014).

**Premissas adotadas**
- "Setor público" = natureza jurídica começando com 1 (validada pela igualdade com o oficial de 2022).
- O oficial de 2021 vem do Sumário Executivo da RAIS 2021 (sem tabela por UF); a comparação por UF cobre 2022 e 2023.
- A edição dez/2025 do anexo do RMD foi obtida da cópia do Wayback Machine do arquivo oficial do CDN do Tesouro (o site estava fora). Mesmo nome, tamanho e conteúdo do arquivo oficial; registrado no `source_register.csv`.

**Falhas / o que não funcionou**
- Tesouro Transparente: todas as páginas do RMD respondem "Falha na integração THOT/3PRO" ou 503 desde 12/11; o link direto do CDN para o anexo de dez/2025 responde 404. Só a cópia arquivada funcionou. A edição set/2026 não foi baixada.
- Monday: o conector não estava autorizado nesta sessão; as linhas não foram registradas.
- O FTP do MTE não tem dicionário/leiaute para o layout novo de 2023 (só até 2018-2019); o comunicado promete uma tabela "de-para".

**Perguntas para o revisor (Perplexity)**
1. O MTE publicou alguma nota sobre a republicação dos microdados de 2023 em mai/2026 (ferramenta nova, `.comt`)? Existe tabela oficial atualizada que explique os +611 mil vínculos (DF, RJ, MG)?
2. Qual é a tabela de natureza jurídica (CONCLA) vigente para os códigos 1325/1333 que aparecem na RAIS 2023?
3. Há alguma série oficial do custo médio de emissão da DPMFi anterior a dez/2010 (por exemplo, nos RMDs de 2007 a 2010 ou nas "Notas para a Imprensa")?

**Perguntas para o Leonardo**
1. D-013: trocar o arquivo de 2023 pela versão Legado e tratar 2022 e 2023 como quebra de série? (recomendo sim)
2. D-014: aceitar que a manchete de custo fiscal no cenário principal cubra 2011 a 2023, com 2002 a 2010 só em Selic/NTN-B? (recomendo sim; a alternativa é reconstruir a série a partir dos leilões, tarefa grande)

---
## 2026-11-12 · Resposta à revisão de 12/11 + fontes verificadas (T-01, T-04)
**Data:** 2026-11-12
**IDs das tarefas:** T-04 (continuação), T-01 (verificação na fonte do que o Perplexity não conseguiu abrir)
**Commit / branch:** main (ver `git log`)
**O que foi feito:** (1) gravei as três respostas do Perplexity no repositório; (2) produzi a tabela de conciliação que a revisão exigiu; (3) verifiquei na fonte as URLs marcadas como NÃO VERIFICADO; (4) baixei NTN-B e TLP; (5) propus D-011 e D-012.

**Arquivos produzidos**
- `outputs/tables/conciliacao_bndes.md` (+ CSVs em `outputs/tables/perfil/`), gerado por `src/reconcile.py`.
- `research/source_register.csv` reescrito: 13 fontes, 9 verificadas na fonte.
- `research/respostas_perplexity/2026-11-12_*.md`: respostas integrais (T-01, T-02, revisão).
- `data/raw/tesouro_direto_precos_taxas_2026-11-12.csv` (NTN-B, 2004–2026) e `data/raw/bcb_tlp_27572_2026-11-12.json`.
- `STATUS.md` na raiz.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Conciliação desembolsos × contratos | Desembolsado 2002–2023: R$ 2.103 bi; elegível pela D-004: R$ 1.766 bi (84%); contratado nas bases de operações: R$ 1.680 bi = 95% do elegível. Fora: EXIM R$ 218 bi, Mercado de Capitais R$ 114 bi, não reembolsável R$ 6 bi. |
| `uf = IE` | R$ 188 bi, 11,2% do contratado 2002–2023 (concentrado nas não automáticas: 18%). Tratado como "não atribuível", conforme a revisão. |
| Setor público (robustez da D-004) | R$ 229 bi contratados (14%), separável nas bases de operações. |
| Fontes | Tesouro Direto: arquivo aberto e lido (178 mil linhas). SGS 27572: começa em jan/2018, valores compatíveis com a NTN-B de 5 anos; **nome oficial não confirmado**. FTP da RAIS: listagem aberta (1985–2023). DPMFi: não está no CKAN do Tesouro; RMD deu 503. |

**Especificações rodadas:** nenhuma. A revisão proibiu modelar antes da D-011.

**Principais resultados** (todos **DESCRITIVOS**): ver tabela acima.

**Premissas adotadas**
- "Crédito elegível" na base mensal = todos os produtos exceto EXIM, Não Reembolsável e Mercado de Capitais (tabela `PRODUTO_CATEGORIA` em `src/reconcile.py`).
- "Setor público" nas bases de operações = natureza do cliente contém "PÚBLICA" (direta e indireta).

**Falhas / o que não funcionou**
- Perplexity: a API antiga (`/chat/completions`) deu erro 403 uma vez e a nova (`/v1/responses`) não aceita o modelo `sonar-pro`; a segunda tentativa na antiga funcionou. O T-01 veio quase todo como NÃO VERIFICADO; a verificação foi feita pelo Claude na fonte.
- Tesouro: páginas do Relatório Mensal da Dívida com erro 503.
- SIDRA: a página de descrição das tabelas bloqueia acesso automatizado (403); a verificação ficou pelos metadados que vêm no próprio JSON baixado.

**Perguntas para o revisor (Perplexity)**
1. Qual é o nome oficial da série SGS 27572 no BCB? É a parcela real pré-fixada da TLP?
2. O arquivo `RAIS_ESTAB_PUB.7z` traz o estoque de vínculos ativos em 31/12 por estabelecimento em todos os anos de 2002 a 2023, ou o layout muda?
3. Em qual anexo do Relatório Mensal da Dívida está a série mensal do custo médio de emissão da DPMFi?

---
## 2026-11-07 · T-04 (parcial): download e perfil dos dados brutos
**Data:** 2026-11-07
**IDs das tarefas:** T-04 (parcial: BNDES, BCB e IBGE feitos; RAIS, DPMFi e NTN-B pendentes)
**Commit / branch:** ainda não commitado (aguarda o Leonardo)
**O que foi feito:** a T-04 foi puxada antes do handoff da T-01, com aval do Leonardo. As URLs saíram direto da API do portal de dados abertos do BNDES (CKAN), do SGS do Banco Central e do SIDRA do IBGE. **O Perplexity precisa conferir essas fontes** e registrá-las no `source_register.csv` (T-01).

**Em uma frase:** o gate de 11/11 passa. Quase todo o valor contratado tem custo financeiro, juros e prazo, então o subsídio por operação é calculável. Os problemas estão na geografia e na separação da D-004, não na taxa.

**Arquivos produzidos**
- `src/download.py`: baixa as 13 fontes para `data/raw/` com a data no nome. Retoma downloads interrompidos e grava URL, tamanho e SHA-256 (a "impressão digital" do arquivo) em `outputs/tables/download_manifest.csv`.
- `src/profile_data.py`: gera `outputs/tables/data_profile.md` e as tabelas `gate_*.csv`, `d004_*.csv`, `custo_financeiro_*.csv` e `desembolsos_mensais_por_ano.csv`.
- `tests/test_profile_data.py`: 4 testes (conversão de número, validade do código de município, grupos de natureza do cliente, formato brasileiro). Todos passam.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | Nenhum merge feito ainda (é a T-05). |
| Chaves sem correspondência | **Não automáticas:** 18,2% do valor contratado em 2002–2023 tem UF = "IE" (não é um estado; provavelmente interestadual) e 48,5% não tem código de município válido (0 = "SEM MUNICÍPIO", 9999999 = "DIVERSOS"). **Automáticas:** 0% nos dois casos. **Desembolsos mensais:** todas as 27 UFs, sem "IE"; 10% a 35% do valor sem município válido, conforme o ano. |
| Dados faltantes | Custo financeiro e juros: ~100% preenchidos nas duas bases de operações. Prazo: 98–100% do valor, exceto 2017 (83,3%) e 2021 (84,7%) nas não automáticas. População do IBGE (SIDRA 6579) sem 2007, 2010, 2022 e 2023. |
| Unidades / deflação | Tudo **nominal**; nada deflacionado ainda. `desembolsos_por_uf` está em R$ milhões (confirmado: bate 100% com a soma da base mensal, ano a ano). PIB do SIDRA em R$ mil. Juros em % a.a. |
| Conciliação de totais | Desembolsos mensais × total oficial por UF: diferença de 0,0% em todos os anos de 2002 a 2026. |

**Especificações rodadas:** nenhuma. Só contagens.

**Principais resultados** (todos **DESCRITIVOS**)
1. **Gate de 11/11: passa.** Parte do valor contratado em 2002–2023 com custo financeiro, juros e prazo preenchidos: 98,1% nas não automáticas e 100,0% nas indiretas automáticas.
2. **O indexador muda o cálculo.** Nas automáticas, 55,9% do valor é TAXA FIXA (o campo `juros` já é o custo total). Nas não automáticas, 43,2% é TJLP e 24,7% é TLP. Há ainda US$/cesta de moedas (6,6% das não automáticas), TR, IPCA, CDI e variantes da TJLP (TJ462, TJ453, TJ6). Cada indexador precisa de uma série de juros própria.
3. **Geografia.** Para a UF, a base de **desembolsos mensais** é a mais limpa: todas as UFs, sem "IE", e bate com o total oficial. Mas ela é agregada: não tem natureza do cliente nem modalidade.
4. **D-004.** As bases de operações separam bem reembolsável × não reembolsável e privada × pública. A base de desembolsos só permite separar por `produto`: BNDES-EXIM (10,5% do desembolsado) e BNDES NÃO REEMBOLSÁVEL (0,3%).

**Premissas adotadas**
- "Utilizável" = custo financeiro não vazio + juros numérico + prazo (carência + amortização) > 0. Isso ainda não garante que exista uma série de juros para cada indexador.
- Município válido = 7 dígitos, começando por um código IBGE de UF.
- Os dados de 2026 estão incompletos e ficam fora do escopo (D-003).

**Falhas / o que não funcionou**
- O primeiro download de 1,2 GB caiu aos 1,08 GB. Corrigido: o script agora retoma de onde parou. O arquivo final tem exatamente o tamanho informado pelo portal (1.208.333.910 bytes).
- **Ainda não baixados:** RAIS (precisa de um projeto no Google Cloud para consultar o BigQuery da Base dos Dados, D-008), custo médio de emissão da DPMFi (S-008, sem URL), NTN-B e TLP (o SGS não tem a TLP como série simples).

**Perguntas para o revisor (Perplexity)**
1. O que significa UF = "IE" nas operações não automáticas? Interestadual? Existe documentação do BNDES?
2. Como a base de desembolsos mensais distribui pelas UFs as operações que, na base de operações, aparecem como "IE"?
3. Convenção para o subsídio de operações em TAXA FIXA e em US$/cesta: existe referência no Boletim de Subsídios (S-007)?
4. O que são as variantes TJ462, TJ453 e TJ6?
5. Onde está a série mensal do custo médio de emissão da DPMFi (S-008) e a série histórica da TLP?

**Perguntas para o Leonardo**
1. **BNDES Mercado de Capitais** (compra de ações e debêntures, não crédito) é 6,0% do desembolsado. A D-004 não fala dele. Fica fora, como exportação? Recomendo que sim: não tem taxa de juros, então não tem subsídio pela fórmula da D-001.
2. **Qual base vira a exposição por UF?** (a) Desembolsos mensais: geografia limpa, mas não separa o setor público. (b) Operações: separa o setor público, mas 18% do valor das não automáticas está sem UF. Recomendo (a) no modelo principal e (b) para o subsídio e para o teste com setor público, registrando a escolha numa nova decisão.
3. **RAIS:** você tem (ou pode criar) um projeto no Google Cloud para a Base dos Dados? Sem ele, a alternativa é o FTP do MTE, com arquivos muito maiores.

---
## Modelo
**Data:** 
**IDs das tarefas:** 
**Commit / branch:** 
**O que foi feito:** 

**Arquivos produzidos** (caminhos em `outputs/`, `src/`)

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | |
| Chaves sem correspondência | |
| Dados faltantes | |
| Unidades / deflação | |

**Especificações rodadas** (equação, amostra, estimador, erros-padrão)

**Principais resultados** — rotule cada um como DESCRITIVO ou CAUSAL

**Premissas adotadas**

**Falhas / o que não funcionou**

**Perguntas para o revisor**
