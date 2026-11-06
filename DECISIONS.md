# Decision Log
> **Single source of truth** for every methodological and technical choice. Decisions that appear anywhere else (chats, the planning doc, slides) are not valid until they are here.
> Only Leonardo moves a decision to **APPROVED**. Agents may propose, never decide.
> Status: OPEN → PROPOSED → APPROVED (or REJECTED). Never delete; supersede.

| ID | Decision | Status | Choice | Rationale | Alternatives | Date |
|---|---|---|---|---|---|---|
| D-001 | Fiscal-cost definition | PROPOSED | Implicit subsidy per operation = (opportunity cost − contract rate) × amount × term, in present value; calibrated against the official *Orçamento de Subsídios da União* | Only definition that can be built by UF/sector from BNDES operation-level data | Explicit (Treasury equalization) only; total (implicit + explicit) at national level only | 2026-11-06 |
| D-001a | Opportunity-cost benchmark for D-001 | OPEN | | Result is sensitive to it; report both either way | Selic; NTN-B (Treasury funding cost) | |
| D-002 | Geographic unit | PROPOSED | UF as main unit; municipality as robustness check | UF matches state GDP and keeps the panel tractable; municipality adds variation and reduces head-office attribution bias | UF only; municipality as main; microregion | 2026-11-06 |
| D-003 | Time period | PROPOSED | 2002–2023 (state GDP); employment to 2024 | Limited by IBGE Contas Regionais release lag; BNDES and RAIS cover longer | 2002–2021 (Insper Dataverse base); 2008+ if rate fields are poor before 2008 | 2026-11-06 |
| D-004 | BNDES operations in scope | OPEN | | Affects totals and comparability with official figures | All; reimbursable domestic only (exclude non-reimbursable and export); direct only; by sector | |
| D-005 | Causal vs descriptive scope | PROPOSED | Panel FE (UF + year) with lags 0–4 as baseline, labelled associational; TJLP→TLP (2018) event study as the closest-to-causal design | Feasible in 4 weeks; event study uses a policy shock | Descriptive only; IV (shift-share); synthetic control | 2026-11-06 |
| D-006 | Employment source | PROPOSED | RAIS stock (active links on 31/12) | Annual, long series, municipality × CNAE; Novo CAGED breaks in 2020 | Novo CAGED flows; both | 2026-11-06 |
| D-007 | Price deflator | PROPOSED | IPCA, constant 2024 R$ | Standard for financial values; GDP deflator for GDP only if needed | GDP deflator | 2026-11-06 |
| D-008 | Tech stack | APPROVED | Google Colab + pandas/statsmodels/linearmodels for code (as in `requirements.txt`); Quarto added only to build the HTML site and slides, published via GitHub Pages | Keeps the repo's existing Colab workflow; Quarto gives the HTML presentation the project needs | uv + polars + DuckDB + Quarto (original planning doc) | 2026-11-06 |

## Detail entries

### D-008 — Tech stack
- **Status:** APPROVED
- **Choice:** Exploration and pipeline in Python with pandas, statsmodels and linearmodels, runnable in Google Colab from the repo root with `requirements.txt`. Quarto (`.qmd` → HTML) only for the final site and reveal.js slides, published to GitHub Pages.
- **Why:** The repository structure and `CLAUDE.md` already assume Colab + pandas; switching to uv/polars would add setup cost with no analytical gain at this data size (aggregated UF × year panels). The HTML deliverable still needs a site generator.
- **Evidence:** Planning doc "Stack e arquitetura" vs repository `README.md` / `CLAUDE.md`.
- **Consequences:** No polars, DuckDB, uv or pre-commit in the pipeline. Heavy RAIS aggregation runs in BigQuery (Base dos Dados) and only aggregated tables are downloaded. A `site/` folder with Quarto files is added when the site work starts (T-14/T-15). GitHub Pages on a private repository requires a paid GitHub plan; otherwise the repo or a copy of `site/` must be public.
- **Approved by Leonardo on:** 2026-11-06 (in chat with Claude)

### D-000 — Title (template)
- **Status:** 
- **Choice:** 
- **Why:** 
- **Evidence:** (link to `research/` file or source ID S-xxx)
- **Consequences:** what changes in the code/report
- **Approved by Leonardo on:** 
