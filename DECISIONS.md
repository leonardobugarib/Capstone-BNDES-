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
| D-005 | Escopo causal vs descritivo | PROPOSTA: avaliar durante o projeto | Painel com efeitos fixos (UF + ano) e defasagens 0 a 4 como baseline, rotulado como associação; event study da troca TJLP→TLP (2018) como desenho mais próximo de causal | Viável em 4 semanas; o event study usa um choque de política | Só descritivo; variável instrumental (shift-share); controle sintético | 2026-11-06 |
| D-006 | Fonte de emprego | PROPOSTA: avaliar durante o projeto | Estoque da RAIS (vínculos ativos em 31/12) | Anual, série longa, município × CNAE; o Novo CAGED tem quebra em 2020 | Fluxos do Novo CAGED; ambos | 2026-11-06 |
| D-007 | Deflator | APROVADA | IPCA, R$ constantes de 2024 | Padrão para valores financeiros; deflator do PIB só para PIB, se necessário | Deflator do PIB | 2026-11-06 |
| D-008 | Stack técnica | APROVADA | Google Colab + pandas/statsmodels/linearmodels para o código (como no `requirements.txt`); Quarto só para gerar o site e os slides em HTML, publicados no GitHub Pages | Mantém o fluxo em Colab já previsto; o Quarto dá a apresentação em HTML que o projeto precisa | uv + polars + DuckDB + Quarto (plano mestre original) | 2026-11-06 |
| D-009 | Idioma | APROVADA | Português em toda a documentação, nos resultados, no relatório e na apresentação; nomes de variáveis e funções no código podem ficar em inglês | Entrega e apresentação são em português | Inglês | 2026-11-06 |
| D-010 | Gráficos e visualização | APROVADA | Seaborn para gráficos estáticos (relatório, apêndice, slides); HoloViz (hvPlot + Panel) para gráficos e painéis interativos; mapas por UF com geopandas + geobr em hvPlot. Interativos exportados em HTML e embutidos no site Quarto | Apresentação mais visual e interativa, mantendo gráficos estáticos limpos para o relatório | Plotly; só matplotlib | 2026-11-07 |
| D-011 | Unidade da exposição por UF; tratamento de `uf = IE` e do Mercado de Capitais | APROVADA | Tratamento = desembolso observado por UF (base mensal, só crédito elegível); subsídio calculado por contrato e apresentado em análise separada, sem razão direta custo/emprego até alinhar as unidades; `IE` = categoria "não atribuível"; Mercado de Capitais fora do principal e do subsídio, dentro da conciliação | A base mensal tem geografia limpa e bate com o total oficial; a de operações tem taxa e prazo, mas 11% do valor sem UF. A revisão do Perplexity (12/11) classificou como gravidade A misturar as duas sem decisão explícita | Exposição por contratação (perde 11% do valor); rateio de `IE` por suposição (proibido pela revisão); incluir Mercado de Capitais no subsídio (sem taxa, não há fórmula) | 2026-11-12 |
| D-012 | Caminho de acesso à RAIS | APROVADA | FTP público do MTE (`ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`), arquivo de estabelecimentos por ano (`RAIS_ESTAB_PUB.7z`), agregado por UF e CNAE em `src/` | Não precisa de projeto no Google Cloud nem de cartão; cobre 1985 a 2023; o arquivo de estabelecimentos já traz o estoque de vínculos em 31/12 | Base dos Dados no BigQuery (exige Google Cloud); tabelas do IPEADATA (granularidade não confirmada) | 2026-11-12 |

## Detalhamento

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

### D-000: Título (modelo)
- **Status:** 
- **Escolha:** 
- **Por quê:** 
- **Evidência:** (link para arquivo em `research/` ou ID de fonte S-xxx)
- **Consequências:** o que muda no código ou no relatório
- **Aprovada por Leonardo em:** 
