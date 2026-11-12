# Handoff: Análise → Revisão (Claude → Perplexity)
> Handoff mais recente no topo. Envie as evidências, não só um resumo.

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
