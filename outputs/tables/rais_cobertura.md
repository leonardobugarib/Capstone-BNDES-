# RAIS: cobertura do estoque de vínculos ativos em 31/12 (T-18)

> Gerado por `src/download_rais.py` em 2026-11-12. **DESCRITIVO.** Fonte: S-002, FTP do MTE, arquivos de estabelecimentos.

Vínculo ativo = um emprego formal existente em 31 de dezembro. Somamos os vínculos de todos os estabelecimentos por UF, divisão da CNAE (2 dígitos) e natureza jurídica (pública = código começa com 1).

| Ano | Estabelecimentos | Vínculos ativos | dos quais setor público | UFs | Versão da CNAE |
|---|---|---|---|---|---|
| 2002 | 5.898.612 | 28.683.913 | 6.998.140 | 27.0 | 1.0 |
| 2023 | 11.768.420 | 55.316.614 | 11.436.397 | 27.0 | 2.0 |

## Colunas encontradas em cada ano

| Ano | Separador | Vínculos | CNAE | Município | Natureza | Linhas sem UF (vínculos) |
|---|---|---|---|---|---|---|
| 2002 | `;` | Qtd Vínculos Ativos | CNAE 95 Classe | Município | Natureza Jurídica | 0 |

## Armadilhas conhecidas

- **Quebra da CNAE em 2006:** até 2005 a RAIS usa a CNAE 1.0 (95); de 2006 em diante, a CNAE 2.0. As divisões de 2 dígitos **não** são comparáveis entre as duas versões sem uma tabela de conversão (tarefa da T-05).
- O total nacional deve ser conferido contra o número oficial do MTE de cada ano antes de ir para o relatório.
- Estabelecimentos com RAIS negativa (sem empregados) entram com zero vínculos; não distorcem a soma.
