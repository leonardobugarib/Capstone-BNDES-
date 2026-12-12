# T-11: robustez do modelo principal (H1 emprego e H2 PIB)

> Gerado por `src/robustness.py` em 2026-12-12. **Tudo é ASSOCIAÇÃO** (não causal). Mesmo modelo da T-10 (D-005): efeitos fixos da unidade e do ano, defasagens de 0 a 4 do desembolso em % do PIB, soma das 5 defasagens = efeito acumulado. p principal = wild cluster bootstrap por UF (9.999 repetições).

## Em uma frase

**H1 (emprego) e H2 (PIB pelo IPCA, a medida principal) não mudam em nenhum dos 14 testes:** o crédito do BNDES continua sem associação com o emprego nem com o PIB, seja por município, com ou sem setor público, com Mercado de Capitais, sem SP, RJ e DF ou até 2021.

O sinal fraco do **PIB em volume** (robustez da H2, D-017) se mantém em 3 de 5 testes, mas deixa de passar a 5% em: (b) Base de operações, só empresas (referência da mesma base) (p bootstrap 0,076, efeito +0,16%); (b) Base de operações, com setor público (estados e municípios) (p bootstrap 0,065, efeito +0,15%). Ou seja, o tamanho fica parecido, mas a evidência é frágil: depende da base usada para medir o crédito.

**Regra de leitura (fixada antes de rodar).** O resultado **muda** se a conclusão a 5% pelo bootstrap se inverte em relação ao principal (deixa de ser zero ou passa a ser), ou se o sinal se inverte com p de bootstrap abaixo de 0,10. Analogia: refazer a conta por outro caminho; se o número só aparece num caminho, ele é frágil.

## Tabela única

Efeito acumulado = quanto o emprego (ou o PIB) muda, em %, 4 anos depois de um desembolso de 1% do PIB num ano. "Muda?" compara cada linha com a linha principal do mesmo resultado.

| Teste | Resultado | N | Efeito acumulado | EP | p (EP agrupado por UF) | p (bootstrap) | Muda? |
|---|---|---|---|---|---|---|---|
| Principal (T-10): UF, base mensal, crédito elegível, 2006–2023 | Emprego formal (H1) | 486 | +0,00% | 0,18 | 0,988 | 0,984 | — |
| Principal (T-10): UF, base mensal, crédito elegível, 2006–2023 | PIB real, IPCA (H2) | 486 | +0,09% | 0,12 | 0,453 | 0,402 | — |
| Principal (T-10): UF, base mensal, crédito elegível, 2006–2023 | PIB em volume | 486 | +0,19% | 0,06 | 0,006 | 0,029 | — |
| (a) Município como unidade | Emprego formal (H1) | 100.168 | −0,01% | 0,01 | 0,617 | 0,648 | não muda |
| (a) Município como unidade | PIB real, IPCA (H2) | 100.184 | +0,03% | 0,02 | 0,193 | 0,086 | não muda |
| (a) Município, tratamento limitado ao percentil 99 (sensibilidade extra) | Emprego formal (H1) | 100.168 | +0,06% | 0,06 | 0,349 | 0,356 | não muda |
| (a) Município, tratamento limitado ao percentil 99 (sensibilidade extra) | PIB real, IPCA (H2) | 100.184 | +0,19% | 0,12 | 0,131 | 0,200 | não muda |
| (b) Base de operações, só empresas (referência da mesma base) | Emprego formal (H1) | 486 | +0,01% | 0,16 | 0,944 | 0,950 | não muda |
| (b) Base de operações, só empresas (referência da mesma base) | PIB real, IPCA (H2) | 486 | −0,03% | 0,06 | 0,618 | 0,612 | não muda |
| (b) Base de operações, só empresas (referência da mesma base) | PIB em volume | 486 | +0,16% | 0,05 | 0,003 | 0,076 | **muda**: deixa de ser diferente de zero |
| (b) Base de operações, com setor público (estados e municípios) | Emprego formal (H1) | 486 | +0,02% | 0,15 | 0,904 | 0,909 | não muda |
| (b) Base de operações, com setor público (estados e municípios) | PIB real, IPCA (H2) | 486 | −0,02% | 0,07 | 0,811 | 0,815 | não muda |
| (b) Base de operações, com setor público (estados e municípios) | PIB em volume | 486 | +0,15% | 0,05 | 0,004 | 0,065 | **muda**: deixa de ser diferente de zero |
| (c) Com Mercado de Capitais | Emprego formal (H1) | 486 | −0,03% | 0,19 | 0,885 | 0,860 | não muda |
| (c) Com Mercado de Capitais | PIB real, IPCA (H2) | 486 | +0,08% | 0,11 | 0,441 | 0,397 | não muda |
| (c) Com Mercado de Capitais | PIB em volume | 486 | +0,17% | 0,06 | 0,005 | 0,029 | não muda |
| (d) Sem SP, RJ e DF | Emprego formal (H1) | 432 | +0,02% | 0,18 | 0,915 | 0,888 | não muda |
| (d) Sem SP, RJ e DF | PIB real, IPCA (H2) | 432 | +0,08% | 0,12 | 0,494 | 0,449 | não muda |
| (d) Sem SP, RJ e DF | PIB em volume | 432 | +0,17% | 0,06 | 0,011 | 0,032 | não muda |
| (e) Até 2021 (sem a quebra da RAIS) | Emprego formal (H1) | 432 | +0,12% | 0,14 | 0,376 | 0,575 | não muda |
| (e) Até 2021 (sem a quebra da RAIS) | PIB real, IPCA (H2) | 432 | +0,08% | 0,11 | 0,459 | 0,398 | não muda |
| (e) Até 2021 (sem a quebra da RAIS) | PIB em volume | 432 | +0,20% | 0,09 | 0,039 | 0,023 | não muda |

PIB em volume não existe por município; por isso a linha (a) tem só emprego e PIB pelo IPCA. EP em pontos percentuais.

## O que cada teste faz e o que encontrou

**(a) Município como unidade (D-002).** Em vez de 27 estados, cerca de 5.570 municípios. Ganha variação e reduz o problema de atribuir o crédito ao estado inteiro; perde porque o município registrado no BNDES costuma ser o da sede do cliente, e porque PIB e emprego municipais são mais ruidosos. Efeitos fixos de município e de ano; erro agrupado por UF (mais conservador, porque municípios vizinhos se parecem) e bootstrap por UF.

- Insumos: PIB dos Municípios (SIDRA 5938, 5570 municípios, 2002–2023), RAIS por município (`src/rais_municipio.py`, mesmos arquivos brutos da T-18) e a base mensal do BNDES por código do município.
- Conferência dos merges: 21,8% do crédito elegível (R$ 384,8 bi nominais) não tem município válido (código 9999998 = "DIVERSOS" e afins) e fica fora; 0,00% dos vínculos da RAIS estão em códigos sem PIB municipal; 74 município-ano sem RAIS (ficam sem variação do emprego).
- Tratamento: 16% dos município-ano não recebem nada; o percentil 99 é 15,1% do PIB e o máximo, 2.371% (uma obra grande num município pequeno). Por isso há a linha (a) com o tratamento limitado ao percentil 99, uma sensibilidade que **não** estava prevista na D-002 e vai marcada como tal.

- (a) Município como unidade, Emprego formal (H1): −0,01% (p agrupado por UF 0,617; agrupado por município 0,545; bootstrap 0,648; 5.570 municípios).
- (a) Município como unidade, PIB real, IPCA (H2): +0,03% (p agrupado por UF 0,193; agrupado por município 0,125; bootstrap 0,086; 5.570 municípios).
- (a) Município, tratamento limitado ao percentil 99 (sensibilidade extra), Emprego formal (H1): +0,06% (p agrupado por UF 0,349; agrupado por município 0,205; bootstrap 0,356; 5.570 municípios).
- (a) Município, tratamento limitado ao percentil 99 (sensibilidade extra), PIB real, IPCA (H2): +0,19% (p agrupado por UF 0,131; agrupado por município < 0,001; bootstrap 0,200; 5.570 municípios).

**(b) Setor público (D-004).** A base mensal, que é o tratamento principal, **não** tem a natureza do cliente: os empréstimos a estados e municípios já estão dentro do crédito elegível e não dá para tirá-los (limite registrado na D-004 e na T-05). Por isso o teste é feito na base de operações, que separa o setor público: comparamos "só empresas" com "com setor público", as duas com o valor desembolsado posto no ano do contrato, reembolsável, sem `IE`. O setor público é 12,9% desse valor (R$ 178 bi nominais, 2002–2023). A pergunta certa é: a linha b2 difere da b1? A comparação com o principal também aparece, mas mistura a troca de base.

- Emprego formal (H1): só empresas +0,01% (p 0,950) × com setor público +0,02% (p 0,909); PIB real, IPCA (H2): só empresas −0,03% (p 0,612) × com setor público −0,02% (p 0,815); PIB em volume: só empresas +0,16% (p 0,076) × com setor público +0,15% (p 0,065).

- **Leitura:** incluir o setor público quase não mexe no número (diferença menor que 0,05 p.p. em todos os resultados, mesma conclusão). Onde a linha b muda em relação ao principal, a causa é a troca da base mensal pela base de operações (valor posto no ano do contrato), não o setor público.

**(c) Mercado de Capitais (D-011).** O principal já é **sem** Mercado de Capitais (participações e debêntures da BNDESPAR não são crédito). O teste soma o Mercado de Capitais ao crédito elegível: R$ 114 bi nominais em 2002–2023, 6,1% do total.

**(d) Sem SP, RJ e DF.** São as UFs onde ficam as sedes das grandes empresas e do governo federal, ou seja, onde o "desembolso observado por UF" (D-011) mais pode diferir de onde o projeto acontece. Sobram 24 UFs.

**(e) Até 2021.** Tira 2022 e 2023, anos de quebra de série da RAIS (D-013). Reproduz a T-10.

## Premissas, falhas e limites

1. Tudo é ASSOCIAÇÃO. Nenhum teste aqui resolve o problema de o BNDES emprestar mais onde já há projetos.
2. (a) O município do BNDES é o registrado no desembolso (provavelmente o do cliente); a regra geográfica não está documentada pelo BNDES (revisão de 12/11). Desembolsos em "DIVERSOS" ficam fora.
3. (a) O p por município (agrupado por município) é bem menor que o por UF; usamos o por UF e o bootstrap por UF, que são os conservadores.
4. (b) A base de operações põe todo o valor desembolsado no ano do contrato, e não no ano em que o dinheiro saiu; por isso b1 e o principal não são iguais.
5. As linhas não entram na família de Holm da D-025: são robustezes do mesmo teste, não perguntas novas.
