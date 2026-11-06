# Tasks
> Rule: max **3 items in NOW**. Finish before pulling more.
> Owner: L = Leonardo, P = Perplexity, C = Claude.

## NOW — Sprint 0: Feasibility
| ID | Task | Owner | Input | Done when | Status |
|---|---|---|---|---|---|
| T-01 | Map data sources: URL, coverage, granularity, limitations | P | PROJECT_BRIEF | `source_register.csv` has every candidate source filled | TODO |
| T-02 | Fiscal-cost conventions in literature + official reports | P | D-001 | `methodology_review.md` section 1 with ≥3 sourced methods | TODO |
| T-03 | Fill TODOs in PROJECT_BRIEF (deadlines, advisor, question) | L | — | No TODO left in Scope and Deadlines | TODO |

## NEXT
| ID | Task | Owner | Done when |
|---|---|---|---|
| T-04 | Download raw data, report schemas, coverage, missingness | C | `outputs/tables/data_profile.md` exists |
| T-05 | Test merges BNDES × RAIS × IBGE at UF and municipality | C | Merge-rate report per level |
| T-06 | Approve or reject PROPOSED decisions D-001–D-007; close OPEN D-001a and D-004 | L | No PROPOSED or OPEN left in DECISIONS |
| T-16 | Validate scope and deliverable (HTML site + simulator) with Prof. Michel | L | Advisor feedback logged in DECISIONS |
| T-07 | Write feasibility memo | C draft, P review, L approve | `outputs/feasibility_memo.md` |

## LATER
- T-08 Build analytical panel (`src/build_panel.py`)
- T-09 Descriptive analysis
- T-10 Main model + diagnostics
- T-11 Robustness checks
- T-12 Fiscal cost per job / per GDP real
- T-13 Independent review round (P)
- T-14 Report writing
- T-15 Presentation

## DONE
| ID | Task | Date |
|---|---|---|
| T-00 | Create repository and structure | 2026-11-06 |

## Blockers
- (none)
