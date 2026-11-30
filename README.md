# MATHCRYPT PQC Research

**Exact ground truth for decryption failures in Regev's LWE encryption at small parameters**

> ⚠️ Educational and research implementation. **Not intended for production cryptographic use.**
> Random generators are seeded research PRNGs (not cryptographically secure); toy parameters give no security.
> Status: preprint draft prepared with substantial AI assistance — **not peer reviewed, not yet verified by the author**.

Author: Mykyta Uzkykh, Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine · ORCID [0009-0001-7704-8083](https://orcid.org/0009-0001-7704-8083)
Follows: MATHCRYPT 6.0 (DOI [10.5281/zenodo.24540765](https://doi.org/10.5281/zenodo.24540765)); MATHCRYPT 6.0/7.0 are not modified by this project.

## What this project does
For Regev's one-bit LWE encryption the decryption-failure rate (DFR) can be computed **exactly** at small parameters.
We use that as ground truth to measure how accurate the normal approximation, a saddlepoint approximation, Hoeffding
and Chernoff bounds, direct Monte Carlo and importance sampling are — and where they fail.

## Main findings (toy parameters only)
- Exact decoding regions for every q ≥ 4 and an exact perfect-correctness threshold **mB ≤ ⌊(q−2)/4⌋** (proved; checked exhaustively).
- The DFR does not depend on n, A or s — only on the error law, m and q.
- Saddlepoint approximation: within 10 % at 94.6 % of 129 points, but up to 61 % off just above the threshold, where
  the normal approximation is off by up to 10 orders of magnitude.
- Hoeffding bounds: up to 158 orders of magnitude loose; Chernoff: at most a factor ≈ 41.
- Importance sampling (two-sided tilting): coverage 0.9475 over 400 intervals; variance reductions up to 7·10¹³.
- The average DFR is dominated by rare weak keys (median key > 17 orders of magnitude better than the average for CBD(1)).
- Pre-registered hypotheses: H0, H2a, H2b, H6 supported; H1, H4 partially; **H3, H5 refuted** (reported openly).

## Repository map
| Path | Content |
|---|---|
| `RESEARCH_PLAN.md`, `RESEARCH_PROTOCOL.md`, `HYPOTHESES.md` | plan, frozen protocol v1.0, pre-registered hypotheses |
| `literature/` | review, 51 verified references (`REFERENCES.bib`), matrix, gap analysis |
| `theory/` | foundations, theorems and proofs, `DERIVATIONS.tex/.pdf`, assumptions |
| `src/` | research code (exact/float DFR, approximations, MC, IS, NTT, LWE, statistics) |
| `reference/` | independent reference implementations (brute force, pure Python) |
| `tests/` | 76 tests (unit, property, differential, exhaustive) |
| `experiments/` | experiment runner E1–E10, analysis, diagnostic D1 |
| `data/raw` · `data/processed` · `data/metadata` | write-once raw data, derived tables, seeds/commits/checksums |
| `figures/` | 11 figures × PNG/SVG/PDF + generator script |
| `dashboard/index.html` | bilingual interactive laboratory (open in a browser; no network access needed) |
| `manuscript/` | paper (LaTeX, PDF, DOCX, Markdown), tables, supplementary materials |
| `reports/` | statistics, hypothesis results, verification, coverage, audit, limitations |
| `education/` | author-understanding package (UK + EN), 50 jury questions |
| `AI_CONTRIBUTION_LOG.md` | what the AI did and what still needs human checking |

## Quick start
```bash
python3 -m pip install -r requirements.txt
make test                 # 76 tests, ~10 s
make experiments-key      # reproduce E1, E2, E4, E5 into data_reproduced/ and compare (~6 min)
make analysis figures     # statistics and figures from data/raw
make paper                # manuscript PDF (needs LaTeX)
```
Single experiment: `python3 -m experiments.run E2`. Raw data are write-once; use `MCPQC_DATA_DIR=<dir>` to reproduce
into a fresh directory. Root seed 20261130; every configuration has its own `SeedSequence` stream.

## Licences
Code: MIT (`LICENSE`). Text, data, figures: CC BY 4.0 proposed (`LICENSES.md`). Citation: `CITATION.cff`.

## Acknowledgement
The research directions were inspired by informal suggestions received in private correspondence from a researcher
in lattice cryptography (named only with permission). This does not imply endorsement.
