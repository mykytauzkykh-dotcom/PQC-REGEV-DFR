# MATHCRYPT PQC Research

**Exact ground truth for decryption failures in Regev's LWE encryption at small parameters**

> ⚠️ Educational and research implementation. **Not intended for production cryptographic use.**
> Random generators are seeded research PRNGs (not cryptographically secure); toy parameters give no security.
> Status: preprint draft prepared with substantial AI assistance — **not peer reviewed, not yet verified by the author**.

Author: Mykyta Uzkykh, Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine · ORCID [0009-0001-7704-8083](https://orcid.org/0009-0001-7704-8083)
Follows: MATHCRYPT 6.0 (DOI [10.5281/zenodo.24540765](https://doi.org/10.5281/zenodo.24540765)); MATHCRYPT 6.0/7.0 are not modified by this project.

## Phase 29.3 status (7 December 2026)
- Two AI-audit points: `sqrt_interval` crashed for very large arguments (fixed; never reached in the study) and the atanh remainder was
  mis-indexed in the proof text (code was correct). All 180 certificates, 56 per-key results and the extremes are unchanged.
- Interval routines cross-checked against MPFR and Arb (0 discrepancies). 2058 tests pass; mutation 19/21 killed, 2 proved equivalent.
- No human review yet: see `HUMAN_REVIEW_PENDING.md`. Manuscript `REVISED_MANUSCRIPT_PHASE29.3.*`.

## Phase 29.2 status (2 December 2026)
- Audit point on `_erfc_bracket` confirmed (fails at y = 500.1234567890…, prec = 120). Assumption A5 removed: Gaussian brackets,
  erfc, π, exp and log10 now use proved dyadic interval arithmetic (`src/rigorous_interval.py`, `A5_RIGOROUS_PROOF.md`).
  All 180 certificates recomputed — identical float bounds; no conclusion changed. 6 remaining DG grid rows certified (exploratory).
- Novelty still not established; no human review. Manuscript `REVISED_MANUSCRIPT_PHASE29.2.*`.

## Phase 29.1 status (2 December 2026)
- External AI audit (P29-01…P29-06) reproduced and addressed: see `EXTERNAL_AUDIT_RESPONSE_PHASE29.1.md`. One further rigour
  fix in the float-route lower bound. No scientific conclusion changed; novelty still not established; no human review yet.
- Current manuscript: `REVISED_MANUSCRIPT_PHASE29.1.{tex,pdf,docx}`. Reproduction: `python reproduce_all.py --quick`
  (exit code 0 only if every step passes; statuses in `reproduction_output/REPRODUCTION_RUN.json`).

## Phase 24–29 status (2 December 2026)
- Adversarial audit found **one false remark** (corrected) and no error in any proved statement; nothing is human-verified or
  formally verified. Novelty is **not established**. See `PHASE24_29_FINAL_REPORT.md`, `REMAINING_BLOCKERS.md`.
- Current manuscript: `REVISED_MANUSCRIPT_PHASE29.{tex,pdf,docx}` (AI-generated working draft). Expert package:
  `HUMAN_EXPERT_REVIEW_PACKAGE_PHASE29.zip`. Author materials (Ukrainian): `AUTHOR_LEARNING_GUIDE_UK.md`,
  `AUTHOR_INDEPENDENT_TASKS_UK.md`, `AUTHOR_ORAL_DEFENCE_QUESTIONS_UK.md`, `AUTHOR_CONTRIBUTION_CHECKLIST.md`.
- Reproduce: `pip install -r requirements-lock.txt` then `python reproduce_all.py --quick` (Windows or Linux; ~5–10 min) or
  `python reproduce_all.py` (full, ~1 h on 2 cores).

## What this project does
For Regev's one-bit LWE encryption the decryption-failure rate (DFR) can be computed **exactly** at small parameters.
We use that as ground truth to measure how accurate the normal approximation, a saddlepoint approximation, Hoeffding
and Chernoff bounds, direct Monte Carlo and importance sampling are — and where they fail.

## Main findings (toy parameters only; revised after the Phase-13 external audit)
- Exact decoding regions for every q ≥ 4 (asymmetric only for q ≡ 1 mod 4) and the perfect-correctness threshold
  **mB ≤ ⌊(q−2)/4⌋**: sufficient for every noise law, and necessary when the noise support is the whole interval [−B, B]
  (counterexample otherwise: support {−4, 0, 4}, q = 4).
- The DFR does not depend on n, A or s — only on the error law, m and q.
- On 131 configurations with positive DFR: Lugannani–Rice with Daniels' continuity corrections (CC1/CC2) is within 10 %
  everywhere; the hybrid variant of the first draft was within 10 % at 93.1 % and off by a factor 5 at the worst point.
  Just above the threshold the normal approximation is off by up to 199 orders of magnitude.
- Hoeffding bounds: up to 635 orders of magnitude loose; Chernoff: at most a factor ≈ 41.
- Certification (scope corrected in Phase 29.1): of 180 distinct DFR configurations of E1–E5, 100 are exact rationals (no
  assumptions) and 80 others (47 discrete Gaussian, 30 rounded Gaussian, 3 large binomial) are enclosed in integer-interval certificates that rely on stated
  floating-point/decimal assumptions A1–A5 (since Phase 29.2: exact rational interval arithmetic, A1 only); the 118 reported
  float values lie within their stated bounds of those certificates. Monte Carlo, importance sampling and analytic approximations are **not** certified. 595 certificates
  of an earlier phase used the wrong σ and are invalid (kept as history).
- Importance sampling (two-sided tilting): coverage 0.9475 over 400 intervals; variance reductions up to 7·10¹³.
- Per-key DFR (exact reduction, float64 evaluation; zero mass bounded rigorously in Phase 29.1): for CBD(1) the mean exceeds the median by 10^17.6; the mean of 1000 sampled keys typically
  underestimates it by a factor between 21 and 3.4·10⁵.
- Pre-registered hypotheses (unchanged): H0, H2a, H2b, H6 supported; H1, H4 partially; **H3, H5 refuted** — four of seven
  refuted or partial.
- Status: no independent human review; nothing published. See `PUBLICATION_READINESS_REPORT.md`, `REMAINING_BLOCKERS.md`.

## Phases 18–23 (2 December 2026)
Start with `PHASE18_23_FINAL_REPORT.md` and `PUBLICATION_READINESS_FINAL.md`. Manuscript: `REVISED_MANUSCRIPT_PHASE23.pdf/.docx`
(AI-assisted working draft). Rigour: `RIGOROUS_NUMERICAL_PROOFS.md`, `CERTIFICATION_ASSUMPTIONS.md`, `CERTIFIED_DFR_RESULTS.json`.
Mathematics: `THEOREM_BY_THEOREM_AUDIT.md`, `COUNTEREXAMPLES.json`, `PER_KEY_THEORY_EXTENDED.md`. Experiments: `PHASE21_*`.
For the author: `AUTHOR_LEARNING_GUIDE_UK.md`, `AUTHOR_INDEPENDENT_TASKS_UK.md`. For a reviewer: `HUMAN_EXPERT_REVIEW_PACKAGE.zip`.
Reproduce: `python reproduce_all.py --quick`.

## Phases 13–17 deliverables
`PHASE13_EXTERNAL_AUDIT_RESPONSE.md`, `PHASE13_NUMERICAL_VERIFICATION.md`, `PHASE14_LITERATURE_REVIEW.md`,
`SCIENTIFIC_NOVELTY_MATRIX.md`, `PHASE15_REPRODUCIBILITY_REPORT.md`, `INDEPENDENT_REFERENCE_IMPLEMENTATION/`,
`FINAL_TEST_RESULTS.json`, `MUTATION_TESTING_REPORT.md`, `NUMERICAL_ERROR_CERTIFICATION.md`, `PER_KEY_DFR_ANALYSIS.md`,
`REVISED_HYPOTHESIS_RESULTS.md`, `REVISED_MANUSCRIPT.tex/.pdf/.docx`, `AUTHOR_GUIDE_UK.md`, `AUTHOR_GUIDE_EN.md`,
`AI_USE_DISCLOSURE.md`, `AUTHOR_CONTRIBUTION_CHECKLIST.md`, `PUBLICATION_READINESS_REPORT.md`, `REMAINING_BLOCKERS.md`,
`CHANGELOG.md`, `SHA256SUMS.txt`. Working files of these phases are in `phase13_17/`.

## Repository map
| Path | Content |
|---|---|
| `RESEARCH_PLAN.md`, `RESEARCH_PROTOCOL.md`, `HYPOTHESES.md` | plan, frozen protocol v1.0, pre-registered hypotheses |
| `literature/` | review, 51 verified references (`REFERENCES.bib`), matrix, gap analysis |
| `theory/` | foundations, theorems and proofs, `DERIVATIONS.tex/.pdf`, assumptions |
| `src/` | research code (exact/float DFR, approximations, MC, IS, NTT, LWE, statistics) |
| `reference/` | independent reference implementations (brute force, pure Python) |
| `tests/` | unit, property, differential, exhaustive and Phase-13 regression tests |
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
make test                 # test suite (~1 min)
python3 -m pytest -q INDEPENDENT_REFERENCE_IMPLEMENTATION   # differential tests vs the independent reference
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
