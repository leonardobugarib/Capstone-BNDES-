# Onde estamos (atualizado em 2026-11-22)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado).

## Em uma frase
**O painel UF × ano está pronto** (`data/processed/painel_uf_ano.csv`, 27 UFs × 2002–2023, com dicionário). A RAIS 2023 agora bate com o oficial do MTE, as bases se cruzam sem perder nenhuma linha e há 3 gráficos descritivos. Nenhum modelo foi rodado. Duas escolhas de fonte esperam você (T-22) antes da T-10.

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados do BNDES (operações e desembolsos) | 🟢 baixados, conciliados e agregados por UF-mês | Claude |
| Juros e inflação (Selic, TJLP, TLP, IPCA, NTN-B, DPMFi) | 🟢 completos; DPMFi só desde dez/2010 (D-014 aprovada) | Claude |
| Emprego (RAIS) | 🟢 2002–2023; 2021, 2022 e 2023 (arquivo Legado) iguais ao oficial do MTE | Claude |
| PIB e população por UF | 🟡 completos, mas população de 2023 interpolada e degrau de −4,8% em 2022 (troca estimativa → Censo); PIB "real" só pelo IPCA | Leonardo decide (T-22) |
| Merges BNDES × RAIS × IBGE (T-05) | 🟢 594 de 594 UF-anos, nenhuma chave sem par | Claude |
| Painel (T-08) e gráficos descritivos (T-09) | 🟢 prontos | Claude |
| Modelos (T-10) | ⚪ não começou; aguarda o seu "pode começar" | Leonardo |

## O que foi feito, em ordem
1. **07/11:** ambiente montado, 13 fontes baixadas, raio-X dos dados.
2. **12/11:** Perplexity rodou T-01, T-02 e a revisão; conciliação do BNDES; D-011 e D-012 aprovadas.
3. **13/11:** RAIS 2002 a 2023 agregada.
4. **15/11:** salto da RAIS 2023 explicado; série da DPMFi. Propostas D-013 e D-014.
5. **22/11:** D-005, D-006, D-013 e D-014 aprovadas. RAIS 2023 refeita (Legado), merges (T-05), painel (T-08), gráficos (T-09).

## O que descobri de importante em 22/11
- **RAIS 2023 Legado = oficial**: 54.706.385 vínculos e 11.427.555 estabelecimentos, iguais ao MTE.
- **A população do IBGE tem buracos e um degrau.** A série de estimativas não tem 2007, 2010, 2022 e 2023. Preenchi com a Contagem 2007 e os Censos 2010 e 2022; 2023 não tem número oficial e foi interpolado. De 2021 para 2022 a população "cai" 4,8% só porque a fonte muda (de −16,4% no AP a +3,7% em SC). Isso infla o desembolso por habitante em 2022–2023.
- **O PIB baixado é só nominal.** O "PIB real" do painel é deflacionado pelo IPCA (D-007), o que não é o mesmo que PIB em volume.
- **Conversão da CNAE 1.0 → 2.0 feita com os próprios dados**: o arquivo de 2006 traz as duas classificações; erro de 0,4% no teste. Não afeta os totais por UF.
- **Dependência de TJLP em 2015–2017** varia de 15,6% (AP) a 96,2% (PI). É a intensidade para o estudo de evento de 2018.
- **DESCRITIVO:** sem controle nenhum, UFs que recebem mais crédito por habitante **não** crescem mais em emprego (correlação de postos −0,08 entre UFs). Não é resultado causal: o crédito vai para onde há projetos, e isso é o que a T-10 precisa tratar.

## O que só você pode fazer
1. **T-22: população e PIB.** (a) Recomendo trocar a população pela projeção revisada do IBGE (2000–2070, coerente com o Censo 2022): some o degrau de 2022 e a interpolação de 2023. (b) Recomendo baixar o PIB em volume das Contas Regionais como robustez da H2. As duas trocam a fonte de uma variável, então precisam do seu aval.
2. **Dizer se posso começar a T-10** (modelos).
3. **T-03:** registrar no `PROJECT_BRIEF.md` o que foi fechado com o orientador em 19/11.
4. **Registrar no Monday** (o conector não está autorizado para o Claude). Uma linha por tarefa:
   - `T-18b | RAIS 2023 refeita com o arquivo Legado (= oficial MTE) | Feito 22/11 | Claude | outputs/tables/rais_cobertura.md`
   - `T-05 | Merges BNDES x RAIS x IBGE + conversão CNAE | Feito 22/11 | Claude | outputs/tables/t05_merges.md`
   - `T-08 | Painel UF x ano 2002-2023 + dicionário | Feito 22/11 | Claude | data/processed/painel_uf_ano.csv; outputs/tables/dicionario_painel.md`
   - `T-09 | 3 gráficos descritivos (Seaborn) | Feito 22/11 | Claude | outputs/figures/t09_*.png`
   - `T-22 | Decidir fonte da população e PIB em volume | A fazer | Leonardo | handoff 22/11`

## Próximos passos do Claude (depois das suas respostas)
- T-22 aprovada: baixar a nova fonte, refazer o painel (minutos) e mostrar a diferença.
- T-10: modelo com efeitos fixos e defasagens 0 a 4 (associação) e estudo de evento TJLP→TLP, com `quebra_serie_rais` e robustez até 2021.
- T-07: memorando de viabilidade.

## Onde encontrar
| O que | Onde |
|---|---|
| Painel analítico e dicionário | `data/processed/painel_uf_ano.csv`, `outputs/tables/dicionario_painel.md` |
| Relatório dos merges | `outputs/tables/t05_merges.md` |
| Gráficos descritivos | `outputs/figures/t09_*.png` |
| Resultados e tabelas | `outputs/README.md` (índice) |
| Código | `src/README.md` (ordem de execução) |
| O que cada agente passou para o outro | `handoffs/` |
