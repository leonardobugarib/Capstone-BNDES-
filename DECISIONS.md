# Registro de Decisões
> **Fonte única** de todas as escolhas metodológicas e técnicas. Uma decisão que aparece em outro lugar (chats, plano mestre, slides) só vale depois de registrada aqui.
> Só o Leonardo move uma decisão para **APROVADA**. Os agentes podem propor, nunca decidir.
> Status: ABERTA → PROPOSTA → APROVADA (ou REJEITADA). Nunca apague; substitua por uma nova entrada.

| ID | Decisão | Status | Escolha | Justificativa | Alternativas | Data |
|---|---|---|---|---|---|---|
| D-001 | Definição de custo fiscal | APROVADA | Subsídio implícito por operação = (custo de oportunidade − taxa do contrato) × valor × prazo, em valor presente; calibrado contra o *Orçamento de Subsídios da União* | Única definição que pode ser construída por UF e setor a partir dos dados de operação do BNDES | Só explícito (equalização do Tesouro); total (implícito + explícito) só em nível nacional | 2026-11-07 |
| D-001a | Benchmark de custo de oportunidade da D-001 | APROVADA | Três cenários calculados sempre juntos: (1) custo médio de emissão da DPMFi = cenário principal; (2) Selic; (3) NTN-B | DPMFi é o "Custo TN" do Tesouro e permite calibrar contra o número oficial; Selic e NTN-B mostram o intervalo de sensibilidade | Benchmark único | 2026-11-06 |
| D-002 | Unidade geográfica | APROVADA | UF como unidade principal; município como teste de robustez | UF casa com o PIB estadual e mantém o painel tratável; município dá mais variação e reduz o viés de atribuição pela sede | Só UF; município como principal; microrregião | 2026-11-06 |
| D-003 | Período | APROVADA | 2002 a 2023 (PIB estadual); emprego até 2024 | Limitado pela defasagem de divulgação das Contas Regionais do IBGE; BNDES e RAIS cobrem mais anos | 2002 a 2021 (base do Dataverse Insper); 2008+ se os campos de taxa forem ruins antes de 2008 | 2026-11-06 |
| D-004 | Operações do BNDES no escopo | APROVADA | Principal: crédito reembolsável para empresas (diretas + indiretas). Robustez: incluir setor público (estados e municípios) como categoria separada. Fora da análise, mas na tabela de conciliação: não reembolsáveis e exportação | Mantém uma cadeia única (crédito com taxa → investimento local → emprego local) e permite explicar a diferença em relação ao total oficial | Todas; só empresas sem teste com setor público; só diretas | 2026-11-07 |
| D-005 | Escopo causal vs descritivo | APROVADA | Painel com efeitos fixos (UF + ano) e defasagens 0 a 4 como baseline, rotulado como associação; event study da troca TJLP→TLP (2018) como desenho mais próximo de causal | Viável em 4 semanas; o event study usa um choque de política | Só descritivo; variável instrumental (shift-share); controle sintético | 2026-11-22 |
| D-006 | Fonte de emprego | APROVADA | Estoque da RAIS (vínculos ativos em 31/12) | Anual, série longa, município × CNAE; o Novo CAGED tem quebra em 2020 | Fluxos do Novo CAGED; ambos | 2026-11-22 |
| D-007 | Deflator | APROVADA | IPCA, R$ constantes de 2024 | Padrão para valores financeiros; deflator do PIB só para PIB, se necessário | Deflator do PIB | 2026-11-06 |
| D-008 | Stack técnica | APROVADA | Google Colab + pandas/statsmodels/linearmodels para o código (como no `requirements.txt`); Quarto só para gerar o site e os slides em HTML, publicados no GitHub Pages | Mantém o fluxo em Colab já previsto; o Quarto dá a apresentação em HTML que o projeto precisa | uv + polars + DuckDB + Quarto (plano mestre original) | 2026-11-06 |
| D-009 | Idioma | APROVADA | Português em toda a documentação, nos resultados, no relatório e na apresentação; nomes de variáveis e funções no código podem ficar em inglês | Entrega e apresentação são em português | Inglês | 2026-11-06 |
| D-010 | Gráficos e visualização | APROVADA | Seaborn para gráficos estáticos (relatório, apêndice, slides); HoloViz (hvPlot + Panel) para gráficos e painéis interativos; mapas por UF com geopandas + geobr em hvPlot. Interativos exportados em HTML e embutidos no site Quarto | Apresentação mais visual e interativa, mantendo gráficos estáticos limpos para o relatório | Plotly; só matplotlib | 2026-11-07 |
| D-011 | Unidade da exposição por UF; tratamento de `uf = IE` e do Mercado de Capitais | APROVADA | Tratamento = desembolso observado por UF (base mensal, só crédito elegível); subsídio calculado por contrato e apresentado em análise separada, sem razão direta custo/emprego até alinhar as unidades; `IE` = categoria "não atribuível"; Mercado de Capitais fora do principal e do subsídio, dentro da conciliação | A base mensal tem geografia limpa e bate com o total oficial; a de operações tem taxa e prazo, mas 11% do valor sem UF. A revisão do Perplexity (12/11) classificou como gravidade A misturar as duas sem decisão explícita | Exposição por contratação (perde 11% do valor); rateio de `IE` por suposição (proibido pela revisão); incluir Mercado de Capitais no subsídio (sem taxa, não há fórmula) | 2026-11-12 |
| D-012 | Caminho de acesso à RAIS | APROVADA | FTP público do MTE (`ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`), arquivo de estabelecimentos por ano (`RAIS_ESTAB_PUB.7z`), agregado por UF e CNAE em `src/` | Não precisa de projeto no Google Cloud nem de cartão; cobre 1985 a 2023; o arquivo de estabelecimentos já traz o estoque de vínculos em 31/12 | Base dos Dados no BigQuery (exige Google Cloud); tabelas do IPEADATA (granularidade não confirmada) | 2026-11-12 |
| D-013 | Versão e tratamento da RAIS 2023 (e 2022) no painel | APROVADA | (1) Usar a versão **Legado** do arquivo de 2023 (pasta `2023/Legado` do FTP, dez/2025), que bate com o total oficial do MTE; (2) marcar 2022 e 2023 como **quebra de série** (dummy; robustez só até 2021); (3) contar estabelecimentos **com vínculo** (sem RAIS negativa); (4) não ler a classe CNAE de 5 dígitos do arquivo novo de 2023 | A versão nova (mai/2026) tem 611 mil vínculos a mais que o oficial e não tem tabela oficial para conferir; o MTE declara quebra de série em 2022 e 2023 (entrada no eSocial); o salto de estabelecimentos é de empresas sem empregado. Evidência: `outputs/tables/rais_2023_checagem.md` | Manter a versão nova (mais recente, não conciliada); tirar 2023 do painel principal (perde o último ano do PIB estadual) | 2026-11-15 |
| D-014 | Benchmark da D-001a para 2002 a nov/2010, período sem a série da DPMFi | APROVADA | Cenário principal (custo médio de emissão da DPMFi) começa em **dez/2010**; para contratos de 2002 a 2010 o custo fiscal é reportado só nos cenários Selic e NTN-B (este desde 2005), com rótulo explícito; a manchete de custo fiscal cobre 2011 a 2023 | A série oficial só existe desde dez/2010 (conferido em duas edições do anexo do RMD: jun/2021 e dez/2025). Não preencher por conta própria | Reconstruir 2002 a 2010 a partir dos resultados dos leilões (dataset ds013 do Tesouro, 2000 a 2024), replicando a conta do Tesouro; usar o custo médio do estoque da DPMFi (desde dez/2005) como substituto, que mede outra coisa; encadear com a Selic | 2026-11-15 |
| D-015 | População e PIB em volume no painel (T-22) | APROVADA | (1) População de 2002 a 2023 = **Projeções da População, revisão 2024** do IBGE (1º de julho), em todos os anos; (2) PIB real continua deflacionado pelo IPCA (D-007) no modelo principal; **PIB em volume** (série encadeada das Contas Regionais) entra como robustez da H2 | A série de estimativas tem buracos (2007, 2010, 2022, 2023) e um degrau de −4,8% em 2022 (troca estimativa → Censo); a projeção revisada é coerente com o Censo 2022 e não tem degrau. O IPCA não mede produção física | Estimativas + Censo com 2023 interpolado; PIB em volume como principal | 2026-11-22 |
| D-016 | Hipóteses alternativas, registradas antes de rodar | APROVADA | Fase 1: H4 setor (UF × setor × ano), H5 produtividade (PIB por trabalhador e salário médio), H6 focalização (o que explica para onde vai o desembolso). Fase 2: H7 porte (MPME x grandes) e H8 amortecedor de crise (efeito em anos de recessão). Todas reportadas, inclusive as nulas, e rotuladas como ASSOCIAÇÃO | A hipótese principal (H1) deu nula; as novas explicam o porquê e usam dados já baixados | Parar no nulo; testar tudo sem registro prévio | 2026-11-30 |
| D-017 | Destino do estudo de evento TJLP→TLP (T-23) e das duas medidas de PIB | APROVADA | (1) Reportar o nulo como está, explicando a falta de primeiro estágio; (2) robustez com outra exposição: participação de TAXA FIXA (PSI) em 2012 a 2014, com o fim do PSI como choque; (3) H2 sempre com as duas medidas de PIB lado a lado (IPCA e volume) | Transparência: um nulo bem documentado é resultado | Rebaixar a descritivo; reportar só uma medida de PIB | 2026-11-30 |
| D-018 | Escopo e prazo final | APROVADA | Apresentação em 15/12/2026. Garantido: painel, modelo de efeitos fixos, estudo de evento, H4 a H6, custo fiscal nos 3 cenários, ranking por UF, contexto macro e político, site e slides. Opcional (só se sobrar tempo após 10/12): LightGBM + SHAP e simulador interativo | Cabe no prazo com folga para revisão e ensaio | Manter tudo como obrigatório | 2026-11-30 |
| D-019 | Contexto macroeconômico e político | APROVADA | Linha do tempo das "eras" do BNDES e da economia (2002 a 2023) usada em três lugares: (1) como pano de fundo nos gráficos; (2) como períodos nos modelos (H8 e robustez); (3) na narrativa do relatório. Pesquisa feita pelo Perplexity com fonte para cada marco (T-24). Fatos e datas, sem juízo político | Conecta os números ao mundo real e responde "por que o resultado é este" | Sem contexto; contexto só no texto, sem uso nos modelos | 2026-11-30 |
| D-020 | Fonte do salário médio real da H5 (D-016) | APROVADA | CEMPRE do IBGE (salários e pessoal assalariado por UF, via SIDRA), deflacionado pelo IPCA (D-007); fonte verificada pelo Perplexity antes de entrar no modelo | Nenhuma base baixada tem salário (o arquivo de estabelecimentos da RAIS só traz vínculos); o CEMPRE é rápido de obter e cobre UF × ano | RAIS vínculos do FTP do MTE (mesma fonte da D-006, cerca de um dia de trabalho; fica como conferência se sobrar tempo depois de 10/12); retirar o salário da H5 | 2026-12-03 |
| D-021 | Ano-base do estudo de evento do PSI (D-017) | APROVADA | 2015 como principal (último ano em que o PSI podia contratar: prazo geral até 31/12/2015, Lei 12.096); 2014 como robustez, sempre lado a lado | Data legal achada na T-24; 2015 já foi um ano de queda para os mais expostos, por isso a robustez com 2014 | Só 2014; só 2015 | 2026-12-03 |
| D-022 | Eras da linha do tempo e lista de anos da H8 | APROVADA | (1) As 7 eras da T-24 (2002–2007 a 2023, incluindo a era de um ano só, 2023) nos gráficos e na narrativa; (2) H8 com 2009, 2015, 2016 e 2020, rotulados como "anos de queda do PIB anual (IBGE)"; a lista do CODACE (que inclui 2003, 2008 e 2014) só é citada no texto | As eras têm fonte primária (T-24); o rótulo evita confundir queda do PIB anual com recessão datada pelo CODACE | Lista do CODACE na H8; eras redesenhadas | 2026-12-03 |
| D-023 | Como calcular o subsídio de cada contrato (T-12, D-001) | APROVADA | (1) Visão na contratação: taxas do mês da contratação mantidas pela vida do contrato, valor presente na contratação; (2) saldo cheio na carência e amortização constante depois (saldo literal "valor × prazo" só como teto, na robustez); (3) inflação esperada = Focus do BCB (mediana do IPCA 12 meses à frente) para TLP, IPCA e cenário NTN-B; (4) indexadores sem fórmula verificada (TJ462, US$/cesta, taxa fixa em US$, CDI, TR e outros) fora do cálculo, numa tabela de cobertura | Não exige projetar juros futuros; perfil de saldo realista; coerente com a visão na contratação; não inventa taxa para indexador sem definição | Caminho realizado das taxas; saldo cheio o prazo todo; IPCA passado; TJ462 como TJLP | 2026-12-03 |
| D-024 | Manchete do custo fiscal (T-12) | APROVADA | Principal continua a D-001 (taxa do contrato, com spread); toda apresentação mostra também a versão sem spread e separa 2011–2017 de 2018–2023 | O total líquido mistura subsídio de política (PSI, TJLP) com o preço do risco embutido no spread da era da TLP; mostrar as duas versões evita esconder isso | Trocar a principal para sem spread; só o total líquido | 2026-12-03 |
| D-025 | Desenho da fase 2 da D-016 (T-26: H7 porte e H8 crise) | APROVADA | (1) H7 com o desembolso por porte da base mensal (MPME vs grandes; mesma base da H1), base de operações sem setor público como robustez; (2) H8 = desembolso das defasagens 0 a 4 × ano de queda do PIB anual, teste = soma das 5 interações; (3) família de Holm única com 17 testes (os 14 da T-25 + H7 MPME, H7 grandes e H8, todos com emprego); versões com PIB como robustez | MPME + grandes = tratamento da H1; leitura literal de "efeito em anos de recessão"; uma régua só para todas as hipóteses | Base de operações como principal; crédito liberado na crise; família separada para a fase 2 | 2026-12-03 |
| D-026 | Opcionais liberados e versão oficial da apresentação (registrada como D-025 numa sessão na nuvem; renumerada em 12/12 porque D-025 já era o desenho da T-26) | APROVADA | (1) Rodar também os opcionais da D-018: robustez completa (T-11), LightGBM + SHAP (T-32) e painel interativo (T-33); (2) o simulador passa a ser de **custo fiscal e distribuição** (cenário de juros, período, UF; "e se o crédito seguisse a população?"), não de empregos, porque não há efeito em emprego para simular; (3) o deck de 09 e 10/12 é só teste: a versão oficial (T-15) é refeita a partir de `outputs/` depois das análises, no roteiro do orientador (7 blocos, 20 min) | O Leonardo tem dias livres até 15/12; um simulador de empregos com efeito nulo seria enganoso | Manter opcionais fora | 2026-12-12 |
| D-027 | Decisões abertas pela T-28 e pela T-30 (T-34): salário da H5, TJ462, soma × composição e calibração | APROVADA | (1) H5 salário = **salário médio mensal oficial do IBGE** (CEMPRE, variável 10143; tabelas 1685 e 9509), em R$ de 2024 pelo IPCA, 2006–2023; 2022–2023 marcados como quebra, com versão até 2021; 2002–2005 não reconstruídos; substitui a razão anual da D-020 (a fonte continua o CEMPRE); Holm passa a 18 testes. (2) T-12b: TJ462 entra como TJLP + 1% a.a. (Circular BNDES 52/2009), depois de conferir nos dados que o 1% não está já em `juros`; custo total = indexador **somado** aos juros (dicionário do BNDES, p. 1), no lugar da composição da D-023; reportar a cobertura nova e a diferença para o número anterior. (3) Calibração: subsídio implícito oficial do Boletim do Tesouro ao lado do nosso, por ano, com o rótulo "ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa" | Usa a medida publicada pelo IBGE (comparável e sem conta nossa); segue a definição do próprio BNDES; põe de volta 6% do valor da fase mais subsidiada; a calibração mostra o contexto sem fingir um gabarito | Razão anual da D-020; reconstruir 2002–2005 pelas faixas da tabela 1733; manter TJ462 fora; manter a composição; calibração como teste de acerto | 2026-12-12 |
| D-028 | Formato da apresentação oficial (T-15) | APROVADA | Deck executivo em Quarto (reveal.js) em `site/apresentacao.qmd`, com tema visual próprio em `site/tema/`; sem slides só de título; uma mensagem por slide; figuras em formato de slide (16:9, fonte grande); o painel da T-33 embutido no slide da demonstração; PDF exportado como plano B. O PDF para celular foi provisório | Uma mensagem por slide é o que a banca retém em 20 minutos; o painel ao vivo é a demonstração; o PDF protege contra falha de projetor ou internet | Deck de teste de 09–10/12; só PDF | 2026-12-12 |
| D-029 | Modelo prescritivo de alocação (T-35) | APROVADA | Programação linear (scipy/HiGHS) que minimiza o subsídio (cenário DPMFi) mantendo o volume de crédito de 2011–2023; taxa de subsídio de cada UF fixa (mistura histórica de contratos); absorção entre 50% e 150% do observado; piso de 70% da média nacional por habitante; variante com piso por região (cada região com a sua fatia da população), viável só com absorção de ±100%. Rótulo PRESCRITIVO | O painel não encontrou efeito do crédito em emprego ou PIB; otimizar empregos seria otimizar um número que os dados não mostram. Cobertura regional contra custo fiscal é o que a política diz querer e o que ela custa | Maximizar emprego ou PIB (sem efeito estimado para usar); sem modelo prescritivo | 2026-12-16 |
| D-030 | Identidade visual única e nova ordem da apresentação | APROVADA | (1) Uma paleta (tinta azul-ardósia, verde-petróleo para crédito, âmbar para custo), conferida para daltonismo, e uma fonte (Public Sans, OFL) em figuras, site, deck e painel; títulos das figuras fora da imagem, gerados pelos números; (2) deck em 7 blocos: pergunta e objetivos (com literatura), o que os dados mostram (descritivo), o crédito gera emprego? (associação), consequências (custo e fronteira), preditivo, prescritivo com o painel, conclusão; (3) deck também num HTML autônomo em `outputs/apresentacao/` | Pedido do Leonardo em 16/12 (estética mais delicada e executiva; ordem pergunta, descritivo, consequências, preditivo, prescritivo). O bloco de associação entra antes das consequências porque o custo só se lê depois de saber que não há efeito | Ordem exata do pedido, sem o bloco de associação; manter o tema anterior | 2026-12-16 |
| D-031 | Subsídio por porte e forma de apoio (T-38) | APROVADA | (1) Mesmo cálculo contrato a contrato da T-12b (D-023), cenário DPMFi, só empresas e contratos calculados, 2011–2017 e 2018–2023; (2) porte = `porte_do_cliente` do BNDES: GRANDE = grandes; MICRO, PEQUENA e MÉDIA = MPME; (3) forma de apoio: base de operações automáticas = indireta automática; DIRETA = direta; INDIRETA da base não automática = indireta não automática; (4) cada um dos 6 grupos recebe o que a literatura acha (positivo, nulo ou misto, de `research/literature_review.md`); grandes · indireta automática fica como **misto**; (5) rótulo DESCRITIVO | Pedido do Leonardo em 16/12: ligar o custo fiscal ao lugar onde a literatura acha efeito. Misto porque o porte grande aponta para nulo, mas a forma indireta e o Finame têm efeito positivo em outros estudos | Classificar grandes · indireta automática como nulo (a fatia do subsídio em grupos de efeito nulo subiria de 51% para 74%) | 2026-12-16 |
| D-032 | Crédito direto × indireto automático por município (T-39) | APROVADA | (1) Grupo pelo produto do BNDES: DIRETO = FINEM, Microcrédito, Máquinas e Serviços, Médias Empresas, Outros Produtos, Prestação de Garantia; INDIRETO AUTOMÁTICO = FINAME, BNDES Automático, Cartão BNDES, Crédito Rural, Crédito Digital (FINEM repassado por banco fica no direto; FINAME em operação direta fica no indireto); (2) os dois na mesma regressão do painel municipal: efeitos fixos de município e UF × ano, defasagens 0–4, soma acumulada, EP por município, bootstrap por UF; (3) desfechos emprego formal e PIB municipal; heterogeneidade por porte (mediana da população de 2006) e região; Holm entre os 32 testes; (4) regra registrada antes de rodar: "Há direção se o indireto passar em Holm e o direto não" (passar = Holm < 0,05 com sinal positivo); (5) rótulo ASSOCIAÇÃO, exploratório | Pedido do Leonardo em 17/12: testar onde a literatura (Ehrl, Pereira e Zanchi, 2022) acha efeito. Agrupar pelo produto segue o pedido e mantém a pergunta (FINEM × repasse automático) | Agrupar pela forma de apoio, como na D-031 (FINEM repassado por banco, R$ 94,8 bi, viraria um terceiro grupo) | 2026-12-17 |
| D-033 | Onde cada real de subsídio rende mais (T-40) | APROVADA | (1) Coeficientes regionais da T-39 (D-032) com a covariância 2 × 2 direto-indireto de cada região (EP por município; robustez por UF); (2) subsídio por R$ 1 fixo da T-38: direto = forma direta (0,128), indireto automático = 0,0997; (3) decisão = crédito de 2011–2017 com município por região × tipo (R$ de 2024), mesmo total, subsídio ≤ atual, cada célula entre 50% e 150%, indireto ≥ atual; (4) três programas lineares (média; SAA com 500 cenários; CVaR 10% de Rockafellar–Uryasev sobre o ganho frente à divisão atual), para o PIB e para o emprego; avaliação em 10.000 cenários novos, VSS e gap da SAA em 20 lotes; (5) regra registrada antes de rodar: "A divisão CVaR vira recomendação só se, em 10.000 cenários novos, ganhar da divisão atual em pelo menos 90% deles e o CVaR 10% do ganho não for negativo"; (6) rótulo PRESCRITIVO sob incerteza sobre ASSOCIAÇÃO | Pedido do Leonardo em 17/12: juntar o efeito associado (T-39) ao custo (T-38) e levar a incerteza em conta. O CVaR sobre o ganho faz a divisão atual valer zero em todo cenário | Decidir só pela média (ignora a incerteza; perde emprego nos piores cenários); CVaR sobre o nível do PIB | 2026-12-17 |

## Detalhamento

### D-015 - População e PIB em volume no painel
- **Status:** APROVADA (proposta pelo Claude no handoff de 2026-11-22, tarefa T-22).
- **Em uma frase:** uma régua de população sem degrau e uma medida de PIB que acompanha a produção física, como teste.
- **Escolha:** (1) `populacao` = `POP_T` da tabela 4 das Projeções da População, revisão 2024 (`data/raw/ibge_projecao_pop_2024_tab4_*.xlsx`), para todos os anos; a série anterior (estimativas + Contagem/Censos, 2023 interpolado) fica só como comparação no relatório da T-05. (2) `pib_real` (IPCA, D-007) segue no modelo principal; `pib_volume` (Tabela 3 das Contas Regionais 2002–2023, série encadeada do volume) entra na robustez da H2.
- **Consequências:** `merge_bases.py` e `build_panel.py` refeitos; o desembolso por habitante deixa de saltar em 2022–2023 por causa da população.
- **Aprovada por Leonardo em:** 2026-11-22 (no chat com o Claude)

### D-001a - Benchmark de custo de oportunidade
- **Status:** APROVADA
- **Escolha:** o subsídio é calculado em três cenários de custo de oportunidade, sempre os três juntos:
    1. **Principal:** custo médio de emissão dos títulos da Dívida Pública Mobiliária Federal interna (DPMFi), série do Tesouro Nacional. É o único usado na manchete e na calibração contra o número oficial.
    2. **Selic:** custo de oportunidade de curto prazo; tende a ser o teto, porque os contratos do BNDES são longos.
    3. **NTN-B:** custo real de longo prazo. Como a TLP é construída a partir da taxa real da NTN-B de 5 anos, este cenário deve mostrar subsídio próximo de zero nas operações em TLP; isso é um resultado esperado, não um erro.
- **Regra contra escolha a posteriori:** os três cenários aparecem em toda tabela de custo fiscal, e o cenário principal fica definido antes de ver os resultados.
- **Por quê:** o Boletim de Subsídios do Tesouro ao BNDES define o custo de captação do Tesouro ("Custo TN") como o custo médio de emissão da DPMFi. Usar o mesmo benchmark deixa nossa estimativa comparável ao subsídio oficial.
- **Evidência:** [Boletim de Subsídios do Tesouro Nacional ao BNDES e à FINEP, 3º bimestre de 2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/55183_1737678/Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%203%C2%BA%20Bimestre%202026.pdf).
- **Consequências:** precisamos da série mensal do custo médio de emissão da DPMFi (Relatório Mensal da Dívida). Atenção: esse benchmark mede bem o custo dos recursos que o Tesouro emprestou ao BNDES; para operações financiadas com FAT ou recursos próprios, o custo de oportunidade é discutível e precisa ser declarado como premissa.
- **Aprovada por Leonardo em:** 2026-11-06 (no chat com o Claude)

### D-004 - Operações do BNDES no escopo
- **Status:** APROVADA
- **Em uma frase:** entra o crédito que tem taxa de juros e vira investimento dentro da UF.
- **Escolha (opção C):**
    1. **Modelo principal:** operações reembolsáveis para empresas, diretas e indiretas (inclui FINAME e repasses por bancos).
    2. **Teste de robustez:** o mesmo modelo incluindo os empréstimos a estados e municípios, marcados como categoria separada.
    3. **Fora da análise:** operações não reembolsáveis (não têm taxa; funcionam como doação) e exportação (a demanda vem de fora e o efeito pode não ocorrer na UF). Elas aparecem numa tabela de conciliação que mostra quanto do total desembolsado ficou fora e por quê.
- **Por quê:** misturar doação ou exportação com crédito para investimento local distorce o custo fiscal por emprego. Manter as indiretas é obrigatório para a H2 (efeito por porte), porque as empresas menores entram quase todas por elas.
- **Consequências:** a T-04 precisa conferir se os campos do BNDES (tipo de cliente, produto, forma de apoio, natureza pública/privada) separam bem essas categorias. Se o setor público não puder ser identificado com segurança, o teste de robustez cai e fica só o modelo principal (opção B), registrado aqui.
- **Aprovada por Leonardo em:** 2026-11-07 (no chat com o Claude)

### D-008 - Stack técnica
- **Status:** APROVADA
- **Escolha:** exploração e pipeline em Python com pandas, statsmodels e linearmodels, rodando no Google Colab a partir da raiz do repositório com `requirements.txt`. Quarto (`.qmd` → HTML) só para o site final e os slides reveal.js, publicados no GitHub Pages.
- **Por quê:** a estrutura do repositório e o `CLAUDE.md` já assumem Colab + pandas; trocar por uv/polars adicionaria custo de configuração sem ganho analítico neste tamanho de dados (painéis agregados UF × ano). A entrega em HTML ainda precisa de um gerador de site.
- **Evidência:** seção "Stack e arquitetura" do plano mestre vs `README.md` / `CLAUDE.md` do repositório.
- **Consequências:** sem polars, DuckDB, uv ou pre-commit no pipeline. A agregação pesada da RAIS roda no BigQuery (Base dos Dados) e só as tabelas agregadas são baixadas. Uma pasta `site/` com os arquivos do Quarto entra quando começar o trabalho do site (T-14/T-15). GitHub Pages em repositório privado exige plano pago do GitHub; sem ele, o repositório ou uma cópia de `site/` precisa ser pública.
- **Aprovada por Leonardo em:** 2026-11-06 (no chat com o Claude)

### D-009 - Idioma
- **Status:** APROVADA
- **Escolha:** português em toda a documentação do repositório, nos arquivos de `outputs/`, no relatório e na apresentação. Nomes de variáveis, funções e arquivos de código podem ficar em inglês, por convenção.
- **Por quê:** a entrega e a apresentação do Capstone são em português.
- **Consequências:** substitui a regra "Write in English" do antigo `CLAUDE.md`. Nomes dos arquivos de controle (`DECISIONS.md`, `TASKS.md` etc.) continuam iguais para não quebrar referências.
- **Aprovada por Leonardo em:** 2026-11-06 (no chat com o Claude)

### D-011 - Unidade da exposição por UF, `IE` e Mercado de Capitais
- **Status:** APROVADA (proposta pelo Claude em 2026-11-12, a partir da revisão do Perplexity).
- **Em uma frase:** o modelo mede "quanto dinheiro saiu em cada estado"; o custo fiscal mede "quanto o contrato custa ao Tesouro". São duas réguas diferentes e o relatório precisa dizer isso.
- **Escolha proposta:**
    1. **Tratamento (exposição):** desembolsos mensais por UF, só os produtos de crédito elegível (FINEM, FINAME, Automático, Cartão etc.). Rotulado como "desembolso observado por UF", não como "UF do projeto".
    2. **Custo fiscal:** calculado por contrato (bases de operações), com os três cenários da D-001a, e apresentado em tabela separada. A razão "custo por emprego" só entra depois que o Leonardo aprovar como alinhar contrato e desembolso (por ano de contratação, por cronograma de desembolso ou por saldo).
    3. **`uf = IE`** (R$ 188 bi, 11% do contratado): categoria "não atribuível". Nunca entra em um estado sem regra documentada do BNDES.
    4. **Mercado de Capitais** (R$ 114 bi, 5% do desembolsado): fora do tratamento principal e do subsídio; dentro da tabela de conciliação e de uma análise descritiva com e sem ele.
- **Por quê:** evidência em `outputs/tables/conciliacao_bndes.md`. Contratado e desembolsado elegível ficam próximos no acumulado (95%), mas descasam ano a ano.
- **Consequências:** `src/build_panel.py` usa a base mensal para a exposição; `src/fiscal_cost.py` usa as bases de operações; H3 passa a ser respondida em duas etapas.
- **Aprovada por Leonardo em:** 2026-11-12 (no chat com o Claude)

### D-012 - Caminho de acesso à RAIS
- **Status:** APROVADA (proposta pelo Claude em 2026-11-12).
- **Escolha proposta:** FTP público do Ministério do Trabalho, arquivo `RAIS_ESTAB_PUB.7z` de cada ano (estabelecimentos, com município, CNAE e estoque de vínculos ativos em 31/12). O Claude baixa e agrega por UF e CNAE em `src/download_rais.py`; só o agregado vai para `data/processed/`.
- **Por quê:** o Claude conferiu a listagem do FTP em 2026-11-12 (anos de 1985 a 2023). Não exige Google Cloud nem cartão de crédito, que era o bloqueio da T-04.
- **Riscos:** arquivos 7z grandes (centenas de MB por ano); layout pode mudar entre anos; 2024 ainda não publicada no FTP em 12/11.
- **Alternativas:** Base dos Dados (BigQuery, exige Google Cloud); IPEADATA (não confirmado se tem UF por CNAE).
- **Aprovada por Leonardo em:** 2026-11-12 (no chat com o Claude)

### D-005 - Escopo causal vs descritivo
- **Status:** APROVADA (proposta em 2026-11-06).
- **Escolha:** painel com efeitos fixos de UF e de ano e defasagens de 0 a 4 anos do desembolso como modelo de base, rotulado como **associação**; estudo de evento da troca TJLP→TLP (2018) como o desenho mais próximo de causal.
- **Consequências:** o painel (T-08) traz as defasagens 0 a 4 e a dependência de TJLP por UF em 2015–2017 (intensidade da exposição à troca). Nenhum modelo rodado antes da T-10.
- **Aprovada por Leonardo em:** 2026-11-22 (no chat com o Claude)

### D-006 - Fonte de emprego
- **Status:** APROVADA (proposta em 2026-11-06).
- **Escolha:** estoque da RAIS (vínculos ativos em 31/12).
- **Consequências:** `emprego_formal` no painel = soma dos vínculos ativos em 31/12 do arquivo de estabelecimentos (D-012); Novo CAGED fora.
- **Aprovada por Leonardo em:** 2026-11-22 (no chat com o Claude)

### D-013 - Versão e tratamento da RAIS 2023 (e 2022) no painel
- **Status:** APROVADA (proposta pelo Claude em 2026-11-15, a partir da checagem pedida na T-05).
- **Em uma frase:** 2023 pode entrar no painel, mas com o arquivo certo e com a etiqueta de "quebra de série" que o próprio MTE colocou.
- **O que foi encontrado** (detalhe em `outputs/tables/rais_2023_checagem.md`):
    1. Os totais de 2021 (48.728.871) e 2022 (52.790.864) batem exatamente com o MTE. O arquivo de 2023 que está no painel soma 55.316.614 vínculos; o oficial é 54.706.385 (+611 mil, +1,1%). Esse arquivo é uma **republicação de mai/2026**, feita com uma ferramenta nova do MTE e com outro layout; a versão anterior ficou na pasta `Legado` do FTP e bate com o oficial até o último dígito (vínculos, estabelecimentos, setor público e RAIS negativa).
    2. O salto de estabelecimentos (8,45 para 11,43 milhões, também no oficial) é de **RAIS negativa**: empresas sem nenhum empregado, que o eSocial passou a cadastrar automaticamente. Elas somam zero vínculos. Estabelecimentos com vínculo subiram só 2,5%.
    3. O salto do setor público (9,83 para 10,23 milhões no oficial; 11,44 no arquivo novo) vem da entrada dos órgãos públicos no eSocial em 2023 (Grupo 4). A Nota Técnica da RAIS 2023 declara **quebra de série em 2022 e em 2023** e não recomenda comparar com anos anteriores. Dentro do grupo, as prefeituras mudaram de código (1031 para 1244), o que não afeta nosso agregado por grupo.
    4. No arquivo novo, a coluna `CNAE 2.0 Classe` traz a subclasse de 7 dígitos; a divisão (2 dígitos) usada no painel continua certa.
- **Escolha proposta:** (1) `download_rais.py` passa a baixar `2023/Legado/RAIS_ESTAB_PUB.7z` (já salvo em `data/raw/rais/RAIS_ESTAB_2023_legado_2026-11-15.7z`) e o painel é refeito para 2023; (2) variável indicadora para 2022 e 2023 no modelo e reestimação até 2021 na robustez; (3) a variável "estabelecimentos" do painel exclui RAIS negativa em todos os anos; (4) a mesma regra vale para 2024 (já no FTP, layout novo) até o MTE publicar as tabelas oficiais.
- **Alternativas:** manter a versão nova (é a mais recente, mas sem número oficial para conferir; as diferenças concentram-se em DF, RJ e MG, provavelmente declarações atrasadas de órgãos públicos); tirar 2023 do painel principal (perde o último ano em que há PIB estadual).
- **Consequências:** refazer `data/processed/rais_uf_cnae_ano.csv` para 2023 (cerca de 10 min); `build_panel.py` ganha a dummy de quebra e a variável de estabelecimentos com vínculo; a H1 para o setor público só pode ser testada até 2021 ou com a dummy.
- **Aprovada por Leonardo em:** 2026-11-22 (no chat com o Claude)

### D-014 - Benchmark da D-001a para 2002 a nov/2010
- **Status:** APROVADA, opção A (proposta pelo Claude em 2026-11-15).
- **Em uma frase:** a régua principal do custo de oportunidade só existe a partir de dez/2010; para os contratos anteriores precisamos dizer abertamente qual régua usamos.
- **O que foi encontrado:** a série "custo médio das emissões em oferta pública da DPMFi nos últimos 12 meses" (Tabela 4.2 do texto do RMD; aba 4.3 do anexo) começa em **dez/2010** nas duas edições conferidas (jun/2021 e dez/2025). Desde jan/2021 ela é calculada com metodologia nova (o Tesouro pondera taxa, indexador e volume de forma uniforme na janela de 12 meses). A série do custo médio do **estoque** da DPMFi em 12 meses (aba 4.2) começa em dez/2005, mas mede o custo da dívida antiga, não da captação nova.
- **Escolha proposta (A):** cenário principal da D-001a só a partir de dez/2010. Para operações contratadas entre 2002 e nov/2010, o custo fiscal é apresentado nos cenários Selic (desde 2000) e NTN-B (desde 2005), com rótulo "sem benchmark principal". A manchete de custo fiscal cobre 2011 a 2023. A troca de metodologia de jan/2021 fica marcada na tabela (`dpmfi_metodologia`) e é citada como limite.
- **Alternativas:** (B) reconstruir 2002 a 2010 a partir dos resultados dos leilões do Tesouro (dataset ds013, cobre 2000 a 2024), replicando a conta oficial e validando contra dez/2010 em diante: dá a série inteira, mas é trabalho grande e cria uma série "nossa"; (C) usar o custo médio do estoque (desde dez/2005) como substituto: ainda deixa 2002 a 2005 sem dado e mede outra coisa; (D) encadear com a Selic antes de dez/2010: mistura conceitos.
- **Recomendação:** A agora; B só se o orientador exigir a manchete para o período inteiro (viraria uma tarefa própria).
- **Consequências:** `fiscal_cost.py` precisa aceitar benchmark ausente por mês e rotular o cenário; o Boletim de Subsídios (S-007) começa em 2008, então a calibração contra o número oficial já era impossível antes disso.
- **Aprovada por Leonardo em:** 2026-11-22 (no chat com o Claude)

### D-016 - Hipóteses alternativas (registradas antes de rodar)
- **Status:** APROVADA
- **Em uma frase:** se o BNDES não aparece no emprego total do estado, testamos onde o efeito poderia estar escondido e para onde o dinheiro vai.
- **Fase 1 (até 03/12):**
    1. **H4 - Setor.** Painel UF × setor (seção CNAE) × ano: desembolso do setor contra emprego do mesmo setor, com efeitos fixos de UF × setor e de setor × ano, defasagens 0 a 4. Analogia: avaliar a campanha pelo produto anunciado, e não pelo faturamento da empresa inteira.
    2. **H5 - Produtividade.** Mesmo modelo da D-005, trocando o resultado por PIB real por trabalhador formal e salário médio real. Ideia: o crédito pode financiar máquinas que aumentam a produção sem aumentar o emprego.
    3. **H6 - Focalização.** Explicar o desembolso por PIB por habitante defasado, crescimento passado do emprego e do PIB, e região. Pergunta: o dinheiro vai para estados mais pobres ou para os que já cresciam?
- **Fase 2 (até 06/12):**
    4. **H7 - Porte.** Separar desembolso para micro, pequenas e médias empresas e para grandes (base de operações).
    5. **H8 - Amortecedor de crise.** Interação do desembolso com anos de recessão (2009, 2015, 2016, 2020), usando a linha do tempo da D-019.
- **Regras:** todas as hipóteses são reportadas, inclusive as nulas; com vários testes, mostrar também o p-valor corrigido (Holm), que é a forma de não confundir sorte com efeito; tudo rotulado como ASSOCIAÇÃO; erros-padrão agrupados por UF com bootstrap, como na T-10.
- **Aprovada por Leonardo em:** 2026-11-30 (no chat com o Claude)

### D-019 - Contexto macroeconômico e político
- **Status:** APROVADA
- **Escolha:** uma linha do tempo de 2002 a 2023 com os marcos que mudaram o papel do BNDES: crise de 2008 e resposta anticíclica, PSI (Lei 12.096/2009), empréstimos do Tesouro ao BNDES e as devoluções posteriores, recessão de 2015 e 2016, criação da TLP (Lei 13.483/2017, em vigor em 2018), pandemia de 2020, e mudanças de orientação de governo sobre o banco.
- **Uso:** faixas sombreadas nos gráficos; variáveis de período nos modelos (H8 e robustez); capítulo curto de contexto no relatório e um slide na apresentação.
- **Regras:** cada marco com data, fonte primária (lei, relatório do BNDES, Tesouro, IBGE, BCB) e uma frase do que mudou. Valores só com fonte. Descrever o que cada governo fez, sem juízo de valor.
- **Aprovada por Leonardo em:** 2026-11-30 (no chat com o Claude)

### D-020 - Fonte do salário médio real da H5
- **Status:** APROVADA
- **Escolha:** CEMPRE do IBGE (Cadastro Central de Empresas: salários e outras remunerações e pessoal ocupado assalariado por UF e ano, via SIDRA). Salário médio real = salários / pessoal assalariado, em R$ de 2024 pelo IPCA (D-007).
- **Por quê:** a H5 da D-016 pede o salário médio real, e nenhuma base já baixada tem salário. O CEMPRE é rápido de obter e cobre UF × ano.
- **Evidência:** `outputs/tables/t25_hipoteses.md`, seções 2 e 7.
- **Consequências:** nova tarefa: o Perplexity verifica a fonte (tabela do SIDRA, cobertura 2002–2023, quebras de série, diferença de conceito em relação à RAIS) e o Claude baixa, monta e roda a H5 salário. Como é outra fonte, a diferença de conceito em relação à RAIS vai explícita no relatório. RAIS vínculos fica como conferência opcional depois de 10/12 (D-018).
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude)

### D-021 - Ano-base do estudo de evento do PSI
- **Status:** APROVADA
- **Escolha:** ano-base 2015 no modelo principal; 2014 como robustez, sempre reportado ao lado.
- **Por quê:** o prazo geral de contratação do PSI acabou em 31/12/2015 (Lei 12.096, achado da T-24). Como 2015 já foi um ano de queda para os estados mais expostos, a base 2014 mostra o quanto o resultado depende dessa escolha.
- **Evidência:** `outputs/tables/t25_hipoteses.md`, seção 4; `research/contexto_macro.md`.
- **Consequências:** nenhuma mudança no código (é o que `src/hypotheses.py` já faz).
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude)

### D-022 - Eras da linha do tempo e lista de anos da H8
- **Status:** APROVADA
- **Escolha:** (1) as 7 eras propostas pelo Perplexity na T-24, inclusive a era de um ano só (2023); (2) a H8 usa 2009, 2015, 2016 e 2020, com o rótulo "anos de queda do PIB anual (IBGE)". A lista do CODACE (2003, 2008, 2009, 2014, 2015, 2016, 2020) aparece só no texto, como leitura mais ampla do ciclo.
- **Por quê:** cada era tem fonte primária; os dois critérios de recessão respondem a perguntas diferentes, e o rótulo evita misturá-los.
- **Evidência:** `research/contexto_macro.md` (seções 1 e 3); `data/processed/linha_do_tempo.csv`; resposta integral em `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md`.
- **Consequências:** os gráficos da T-25 ficam como estão; a T-26 (H8) usa a lista de 4 anos. Pendência do Perplexity: 2002, 2022 e 2023 ainda estão NÃO VERIFICADOS na série do PIB anual que ele consultou (conferir com o PIB em volume do painel, D-015).
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude)

### D-023 - Como calcular o subsídio de cada contrato (T-12)
- **Status:** APROVADA
- **Em uma frase:** para cada contrato, quanto o Tesouro "deixa de ganhar" ao emprestar mais barato que o próprio custo de captação, somado mês a mês pela vida do contrato e trazido para o dia da contratação.
- **Escolha (as 4 perguntas da T-12):**
    1. **Visão na contratação.** Taxa do contrato e custo de oportunidade são os do mês da contratação e ficam fixos pela vida do contrato. Valor presente na data da contratação.
    2. **Saldo devedor.** Saldo cheio durante a carência (só juros); depois, amortização constante até zerar. A leitura literal "valor × prazo" (saldo cheio até o fim) entra só como teto, na robustez.
    3. **Inflação esperada.** Mediana do Focus (BCB) para o IPCA dos 12 meses seguintes, média do mês. Usada para levar TLP, contratos em IPCA e o cenário NTN-B (taxas reais) à mesma base nominal da DPMFi e da Selic.
    4. **Cobertura.** Entram TJLP, TAXA FIXA, TLP, SELIC e IPCA (88% do valor reembolsável de 2002 a 2023). TJ462, US$/cesta, taxa fixa em US$, CDI, TR, "sem custo" e outros ficam fora do cálculo e aparecem numa tabela de cobertura por indexador e ano.
- **Detalhes que decorrem das escolhas (premissas declaradas no relatório):**
    - Valor = **valor desembolsado** do contrato (o que de fato saiu), liberado no mês da contratação (a base não traz o cronograma de liberações).
    - Taxa do contrato = indexador no mês da contratação + `juros` (spread). Na **TAXA FIXA**, `juros` é a taxa cheia (a mediana acompanha as taxas do PSI, por exemplo 3% em 2013, e depois as de mercado). TLP e IPCA: (1 + taxa real) × (1 + Focus) − 1, mais o spread.
    - Custo de oportunidade (D-001a): DPMFi (principal, desde dez/2010, D-014), Selic e NTN-B de 5 anos convertida para nominal com o Focus (desde dez/2004). Sem benchmark no mês, o contrato fica sem valor naquele cenário, com rótulo.
    - Desconto pelo próprio custo de oportunidade do cenário (o custo do dinheiro para o Tesouro).
    - Subsídio negativo (contrato mais caro que o benchmark) é mantido, não zerado.
    - Resultado em R$ de 2024 pelo IPCA do mês da contratação (D-007).
    - Escopo da D-004: principal = reembolsável para empresas; setor público como robustez. `IE` entra no total nacional e fica fora do ranking por UF (D-011).
- **Evidência:** perfil das bases de operações em 03/12 (valor por indexador e ano; distribuição de spread, carência e prazo); `research/methodology_review.md`, seção 1.
- **Consequências:** `src/download.py` ganha a fonte do Focus; `src/rates.py` ganha a coluna `ipca_esperado_12m`; novo `src/fiscal_cost.py`. A razão custo por emprego continua fora (D-011).
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude, respostas às 4 perguntas)

### D-024 - Manchete do custo fiscal (T-12)
- **Status:** APROVADA
- **Escolha:** a versão principal continua a da D-001 (taxa do contrato, com spread). Toda tabela, slide ou frase de manchete mostra também a versão sem spread (só o indexador contra o custo do Tesouro) e separa 2011–2017 de 2018–2023.
- **Por quê:** no total líquido de 2011–2023 (R$ 61 bi no cenário DPMFi), o subsídio de política de 2011–2017 (+R$ 107 bi) é compensado pelo spread da era da TLP (−R$ 46 bi), que é preço do risco, não ganho do Tesouro. Sem spread: R$ 156 bi.
- **Evidência:** `outputs/tables/t12_custo_fiscal.md` (resumo e seção 5).
- **Consequências:** nenhuma mudança no cálculo; regra para o relatório, o site e os slides (T-14/T-15).
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude)

### D-025 - Desenho da fase 2 da D-016 (T-26)
- **Status:** APROVADA
- **Escolha:**
    1. **H7 porte.** Desembolso de crédito elegível da base mensal (D-011) separado em MPME (micro, pequena e média) e grandes, cada um em % do PIB da UF, com defasagens de 0 a 4, os dois no mesmo modelo da D-005. Testes principais: soma das 5 defasagens de MPME e soma das 5 de grandes, com o emprego formal como resultado. Robustez: diferença MPME − grandes; PIB (IPCA e volume, D-017); até 2021 (D-013); base de operações sem setor público (valor desembolsado no ano do contrato, sem UF `IE`).
    2. **H8 crise.** Modelo da D-005 mais a interação de cada defasagem do desembolso com o ano de queda do PIB anual (2009, 2015, 2016, 2020; D-022). Teste principal: soma das 5 interações, com o emprego formal como resultado ("no ano de crise, o crédito dos 5 anos anteriores está associado a uma queda menor do emprego?"). Robustez: PIB (IPCA e volume), sem 2020 (a pandemia é uma crise de outra natureza), até 2021.
    3. **Holm.** Uma família só para a D-016: os 14 testes da T-25 mais H7 MPME, H7 grandes e H8 = 17 testes. A T-25 é atualizada.
- **Por quê:** a soma MPME + grandes é exatamente o tratamento da H1, então a H7 mostra de onde vem o nulo. Uma família só evita a crítica de que dividir a família afrouxa a régua.
- **Limites conhecidos:** na base mensal, o setor público entra como "grande" (na base de operações, 18% do porte grande é setor público); a robustez com a base de operações mostra o tamanho disso. A H8 tem só 4 anos de crise.
- **Consequências:** novo `src/hypotheses_fase2.py`; `src/hypotheses.py` passa a incluir H7 e H8 no relatório e na família de Holm.
- **Aprovada por Leonardo em:** 2026-12-03 (no chat com o Claude, respostas às 3 perguntas)

### D-026 - Opcionais liberados e versão oficial da apresentação
- **Status:** APROVADA
- **Em uma frase:** com alguns dias livres, rodamos tudo o que era opcional, mas sem prometer o que os dados não mostram.
- **LightGBM + SHAP (T-32):** árvore de decisão em conjunto que procura padrões que o modelo linear não vê (efeitos não lineares e combinações de estado, setor e período). Com 594 observações, é **exploratório**: validação fora do tempo (treino até 2016, teste 2017 a 2023), comparação com um modelo ingênuo e SHAP só para descrever, nunca como causa.
- **Painel interativo (T-33):** HoloViz/Panel (D-010), exportado em HTML para o site e a demonstração: mapa por UF, ranking e o simulador de custo fiscal e distribuição.
- **Apresentação oficial (T-15):** refeita a partir das tabelas e figuras finais em `outputs/`, nos 7 blocos do Prof. Michel (problema 2 min, dados 2, metodologia 3, resultados 4, demonstração 3, impacto e limitações 2, conclusão 2). O deck de teste serve só de rascunho de estrutura.
- **Aprovada por Leonardo em:** 2026-12-12 (no chat com o Claude)

### D-027 - Salário da H5, TJ462, soma × composição e calibração (T-34)
- **Status:** APROVADA
- **Em uma frase:** usamos as medidas e as definições publicadas pelo IBGE e pelo BNDES, em vez de contas nossas, e mostramos o número oficial do Tesouro ao lado do nosso sem chamá-lo de gabarito.
- **Escolha:**
    1. **H5 salário (T-29).** Salário médio mensal oficial do IBGE (CEMPRE, variável 10143, "salário médio mensal"; tabela 1685 para 2006–2021 e 9509 para 2022–2023), levado a R$ de 2024 pelo IPCA (D-007). Período 2006–2023; 2022 e 2023 marcados como quebra de série (mudança de metodologia do CEMPRE), com a versão até 2021 ao lado. 2002–2005 **não** são reconstruídos. Substitui a razão anual "salários / pessoal assalariado" da D-020; a fonte continua o CEMPRE. A família de Holm passa de 17 para **18 testes**.
    2. **Custo fiscal (T-12b).** (a) TJ462 entra no cálculo como TJLP + 1% a.a. (Circular BNDES nº 52/2009), **depois** de conferir nos dados que o 1% não está já dentro de `juros`. (b) Custo total do contrato = indexador **somado** aos juros, como define o dicionário do BNDES (p. 1), no lugar da composição (1 + indexador) × (1 + juros) − 1 da D-023. (c) Reportar a cobertura nova e a diferença em relação ao número anterior (T-12 de 03/12).
    3. **Calibração.** O subsídio implícito oficial (Boletim do Tesouro) aparece ao lado do nosso, ano a ano, com o rótulo: "ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa".
- **Por quê:** a medida do IBGE é a que qualquer leitor pode conferir no SIDRA; a soma é a definição do próprio BNDES; a TJ462 tem agora definição verificada e pesa 6% do valor, quase todo na fase mais subsidiada (2009–2012).
- **Evidência:** `handoffs/research_to_analysis.md` (entradas de 12/12: T-28 e T-30); `research/respostas_perplexity/2026-12-12_T28_cempre.md`; `research/respostas_perplexity/2026-12-12_T30_subsidio_oficial.md`.
- **Consequências:** T-29 roda a H5 salário em `src/hypotheses.py` (linha nova em `t25_hipoteses.md`); T-12b muda `src/fiscal_cost.py`, `t12_custo_fiscal.md`, a figura e `src/site_numeros.py`. Os itens 4 (TJ462 fora) e "taxa do contrato = composição" da D-023 ficam substituídos; o resto da D-023 continua valendo.
- **Aprovada por Leonardo em:** 2026-12-12 (no chat com o Claude)

### D-028 - Formato da apresentação oficial (T-15)
- **Status:** APROVADA
- **Escolha:** deck executivo em Quarto (reveal.js) em `site/apresentacao.qmd`, com tema visual próprio em `site/tema/`. Sem slides só de título; uma mensagem por slide; figuras feitas para slide (16:9, fonte grande, uma mensagem só); o painel da T-33 embutido no slide da demonstração; PDF exportado como plano B. O PDF para celular foi provisório.
- **Por quê:** em 20 minutos a banca guarda uma ideia por slide; o painel ao vivo é a própria demonstração; o PDF protege contra falha de projetor ou de internet.
- **Consequências:** figuras de slide em `site/figuras/slide_*.png` (geradas por código); o deck será refeito à parte (o Claude não edita `site/apresentacao.qmd` nesta rodada).
- **Aprovada por Leonardo em:** 2026-12-12 (no chat com o Claude)

### D-029 - Modelo prescritivo de alocação (T-35)
- **Status:** APROVADA
- **Em uma frase:** o prescritivo otimiza cobertura regional contra custo fiscal, não emprego, porque o painel não encontrou efeito em emprego ou PIB.
- **Escolha:** programação linear (scipy, método HiGHS). Mesmo volume de crédito de 2011–2023 (só redistribui). Taxa de subsídio de cada UF fixa (subsídio ÷ crédito, mistura histórica de contratos, cenário DPMFi). Absorção: cada UF recebe entre 50% e 150% do que tomou de fato. Piso: 70% da média nacional por habitante. Variante com piso por região (cada região com pelo menos a sua fatia da população), viável só com absorção de ±100%. Rótulo **PRESCRITIVO**.
- **Por quê:** sem efeito estimado em emprego ou PIB (T-25, T-26, T-11), o objetivo defensável é o que a política diz querer (cobertura regional) contra o que ela custa (subsídio implícito).
- **Evidência:** premissas, limites e sensibilidade (piso de 50%, 70% e 90%; absorção de ±25%, ±50% e ±100%) em `outputs/tables/t35_prescritivo.md`.
- **Consequências:** `src/prescritivo.py`, `outputs/tables/t35_*.csv`, `site/figuras/slide_prescritivo.png`, seção PRESCRITIVO no relatório e slide no deck.
- **Aprovada por Leonardo em:** 2026-12-16 (no chat com o Claude)

### D-030 - Identidade visual única e nova ordem da apresentação
- **Status:** APROVADA
- **Em uma frase:** uma paleta, uma fonte e uma ordem de apresentação que vai da pergunta à prescrição, com o deck também num arquivo que abre sem internet.
- **Escolha:** (1) paleta de `src/estilo.py` e `site/tema/` (tinta #18222F, verde-petróleo #0E6E6B para crédito, âmbar #C0712F para custo, neutros frios), conferida para daltonismo; fonte Public Sans (SIL OFL) servida pelo próprio site e embutida no painel; títulos das figuras escritos pelos números e mostrados em HTML. (2) Deck em 7 blocos: pergunta e objetivos (com a literatura), o que os dados mostram, o crédito gera emprego?, consequências (custo e fronteira de eficiência), preditivo, prescritivo com o painel, conclusão. (3) `python -m src.apresentacao_offline` gera o deck num HTML autônomo.
- **Por quê:** pedido do Leonardo em 16/12. A ordem pedida foi pergunta, descritivo, consequências, preditivo e prescritivo; o Claude recomendou pôr o teste de associação antes das consequências, porque o custo fiscal só tem leitura depois de se saber que não há efeito em emprego.
- **Consequências:** novos `src/estilo.py`, `src/apresentacao_offline.py`, `site/tema/fontes/`; figuras, site, deck e painel refeitos. Nenhum número mudou.
- **Aprovada por Leonardo em:** 2026-12-16 (no chat com o Claude, com a ordem recomendada de 7 blocos)

### D-031 - Subsídio por porte e forma de apoio (T-38)
- **Status:** APROVADA
- **Em uma frase:** quanto do subsídio foi para cada tipo de empresa e de operação, lado a lado com o que a literatura acha de efeito em cada grupo.
- **Escolha:** (1) o mesmo cálculo contrato a contrato da T-12b (D-023), cenário DPMFi, só empresas e contratos com custo calculado, em 2011–2017 e 2018–2023; a soma dos grupos tem de bater com a manchete da T-12b. (2) Porte pela classificação do próprio BNDES (`porte_do_cliente`, pela receita bruta anual): GRANDE = grandes; MICRO, PEQUENA e MÉDIA = MPME. (3) Forma de apoio: toda a base de operações automáticas = indireta automática; na base não automática, DIRETA = direta e INDIRETA = indireta não automática. (4) Cada um dos 6 grupos recebe a leitura da literatura (`research/literature_review.md`): MPME nas duas formas indiretas = positivo; grandes em direta e em indireta não automática = nulo; MPME em direta e grandes em indireta automática = misto. (5) Rótulo **DESCRITIVO**: a coluna da literatura resume outros estudos, não é estimativa nossa.
- **Por quê:** o painel não acha efeito do crédito no emprego nem no PIB do estado, e a literatura acha efeito numa fatia específica (empresas pequenas atendidas por bancos). A T-38 mostra quanto do subsídio foi para essa fatia. Grandes · indireta automática (sobretudo Finame) fica como misto porque o porte grande aponta para nulo, mas a forma indireta tem efeito no PIB municipal (Ehrl, Pereira e Zanchi, 2022) e o Finame gera investimento (Barboza e Vasconcelos, 2019).
- **Alternativa descartada:** classificar esse grupo como nulo. A fatia do subsídio de 2011–2017 em grupos de efeito nulo subiria de 51% para 74%; o Leonardo preferiu a leitura mais conservadora.
- **Evidência:** `outputs/tables/t38_subsidio_porte.md` (2011–2017: 44% do subsídio para grandes em operação direta, com 38% do crédito; 25% para MPME via bancos).
- **Consequências:** `src/fiscal_cost.py` (chaves de agrupamento com porte e forma), `src/t38_subsidio_porte.py`, `tests/test_t38.py`, `site/figuras/slide_subsidio_porte.png`, bloco `porte` em `src/site_numeros.py`, slide no deck, seção no relatório e primeira diretriz ao BNDES.
- **Aprovada por Leonardo em:** 2026-12-16 (no chat com o Claude, mantendo o misto)

### D-032 - Crédito direto × indireto automático por município (T-39)
- **Status:** APROVADA
- **Em uma frase:** a regra e o de-para do teste "qual crédito anda junto com emprego" foram fixados antes de rodar; pela regra, não há direção.
- **Escolha:** (1) de-para pelo **produto** do BNDES (tabela em `outputs/tables/t39_depara_produto.csv`): DIRETO = FINEM, Microcrédito, Máquinas e Serviços, Médias Empresas, Outros Produtos e Prestação de Garantia; INDIRETO AUTOMÁTICO = FINAME, BNDES Automático, Cartão BNDES, Crédito Rural e Crédito Digital. O FINEM repassado por banco (R$ 94,8 bi) conta como direto e o FINAME em operação direta (R$ 11,2 bi) como indireto; as duas células aparecem na tabela. (2) Os dois tipos na mesma regressão do painel municipal da T-11: efeitos fixos de município e de UF × ano, defasagens 0 a 4, soma acumulada, erro agrupado por município e bootstrap por UF (este decide). (3) Desfechos: emprego formal e PIB municipal. Heterogeneidade só por porte (corte na mediana da população de 2006, SIDRA 6579: 10.688 habitantes) e por região. Holm entre os 32 testes. (4) Regra registrada antes de rodar, no topo de `outputs/tables/t39_direto_indireto.md` (commit `0985794`): **"Há direção se o indireto passar em Holm e o direto não"**; passar = Holm < 0,05 com sinal positivo. (5) Rótulo **ASSOCIAÇÃO**, exploratório.
- **Por quê:** a literatura regional acha efeito do crédito indireto no PIB municipal (Ehrl, Pereira e Zanchi, 2022), e a D-031 mostrou quanto do subsídio vai para cada forma de apoio. A T-39 confere se o nosso painel vê a mesma coisa. Registrar antes de rodar impede escolher a regra depois de ver o resultado.
- **Alternativa descartada:** agrupar pela forma de apoio, como na D-031. O FINEM repassado por banco viraria um terceiro grupo e a pergunta deixaria de ser FINEM × repasse automático.
- **Evidência:** `outputs/tables/t39_direto_indireto.md`. No emprego, nenhum dos 32 testes passa; no PIB, só o indireto nos municípios grandes (+0,30% por desembolso de 1% do PIB, Holm 0,045). Na amostra completa nenhum dos dois passa: **sem direção**. Limite: 45% do crédito direto (R$ 374 bi) não tem município na base do BNDES.
- **Consequências:** `src/t39_direto_indireto.py`, `tests/test_t39.py`, fonte `ibge_pop_municipios_2006` em `src/download.py`, `site/figuras/slide_direto_indireto.png`, bloco `dirind` em `src/site_numeros.py`, subseção no relatório e slide no deck. Diretriz 1 sem mudança, porque a regra não deu direção.
- **Aprovada por Leonardo em:** 2026-12-17 (no chat com o Claude)

### D-033 - Onde cada real de subsídio rende mais (T-40)
- **Status:** APROVADA
- **Em uma frase:** com o mesmo crédito e sem mais subsídio, dividir o crédito entre tipo e região protegendo os piores cenários; pela regra fixada antes de rodar, mover crédito para o indireto automático passa, como associação.
- **Escolha:** (1) os coeficientes regionais da T-39 (D-032), com a covariância 2 × 2 entre o direto e o indireto de cada região, estimada de novo com as mesmas regressões (erro agrupado por município; robustez por UF). (2) Subsídio por R$ 1 emprestado fixo, da T-38 (DPMFi, 2011–2017): direto = taxa da forma direta (R$ 0,128), indireto automático = R$ 0,100. (3) Decisão: crédito de 2011–2017 com município, por região × tipo, em R$ de 2024. Restrições: mesmo crédito total, subsídio igual ou menor, cada célula entre 50% e 150% do observado, indireto no mínimo o observado (mínimo para MPME). (4) Três programas lineares (scipy, HiGHS), para o PIB e para o emprego: pela média; SAA, com a média de 500 cenários; CVaR 10% (Rockafellar–Uryasev), medido sobre o **ganho** frente à divisão atual. Avaliação em 10.000 cenários novos, com VSS, gap da SAA em 20 lotes e robustez com o erro por UF. (5) Regra registrada antes de rodar, no topo de `outputs/tables/t40_retorno.md` (commit `da33403`): **"A divisão CVaR vira recomendação só se, em 10.000 cenários novos, ganhar da divisão atual em pelo menos 90% deles e o CVaR 10% do ganho não for negativo."** (6) Rótulo **PRESCRITIVO sob incerteza, sobre ASSOCIAÇÃO**.
- **Por quê:** a T-39 mostrou quanto o PIB e o emprego andam junto com cada tipo de crédito, e a T-38, quanto subsídio cada tipo custa. Juntar os dois responde onde cada real de subsídio rende mais. Os efeitos regionais são incertos, e o CVaR escolhe a divisão que se sai melhor quando eles vêm abaixo do esperado.
- **Alternativa descartada:** decidir só pela média. Ganha um pouco mais na média, mas perde empregos nos piores cenários (−33,5 mil).
- **Evidência:** `outputs/tables/t40_retorno.md`. Por R$ 1 de subsídio: indireto R$ 1,40 de PIB por ano, direto R$ 0,25. A divisão CVaR move R$ 56,8 bi para o indireto, ganha da atual em mais de 99% dos cenários (R$ 28,2 bi de PIB por ano) e passa na regra no PIB e no emprego. Limites: o "mais de 99%" supõe que a associação é efeito; a divisão tira crédito do Norte (−50%) e do Nordeste (−17%); 45% do direto não tem município.
- **Consequências:** `src/t40_retorno.py`, `tests/test_t40.py`, `site/figuras/slide_retorno.png`, bloco `retorno` em `src/site_numeros.py`, primeira camada da seção prescritiva do relatório (o modelo de menor custo da D-029 virou a segunda), slide no deck, número na diretriz 1 e SAA, CVaR e VSS no glossário.
- **Aprovada por Leonardo em:** 2026-12-17 (no chat com o Claude)

### D-000: Título (modelo)
- **Status:** 
- **Escolha:** 
- **Por quê:** 
- **Evidência:** (link para arquivo em `research/` ou ID de fonte S-xxx)
- **Consequências:** o que muda no código ou no relatório
- **Aprovada por Leonardo em:** 
