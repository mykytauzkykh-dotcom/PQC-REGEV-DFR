# CHECKPOINT — MATHCRYPT_PQC_RESEARCH (final state of the AI work session, 2026-11-30)

**Status:** all phases 0–12 completed as AI-produced drafts. The project is **not ready for publication**: two
critical audit items remain, (C1) verification by the author and (C2) reading the full texts of closest prior work.
Nothing was published, deposited, pushed or e-mailed. MATHCRYPT 6.0/7.0 were not touched.

## Where things are
| What | Path |
|---|---|
| Overview | `README.md`, `README_UK.md` |
| Plan / protocol / hypotheses | `RESEARCH_PLAN.md`, `RESEARCH_PROTOCOL.md` (v1.0 frozen), `HYPOTHESES.md` (frozen + Amendment H-A1) |
| Literature | `literature/` (51 sources, review, gap analysis, verification) |
| Theory | `theory/` (foundations, theorems & proofs, DERIVATIONS.tex/.pdf, assumptions) |
| Code / tests | `src/`, `reference/`, `tests/` (76 passing) |
| Experiments | `experiments/run.py` (E1–E10), `experiments/diagnostic_d1.py`, `experiments/analyze.py`, `experiments/report_tables.py` |
| Data | `data/raw` (write-once), `data/processed`, `data/metadata` (seeds, commits, SHA-256) |
| Figures | `figures/` (11 × PNG/SVG/PDF) |
| Reports | `reports/` (statistics, hypothesis results, verification, coverage, mutation, limitations, audit, checklist, critique, open problems, run log) |
| Interactive lab | `dashboard/index.html` (UK/EN) |
| Manuscript | `manuscript/main.pdf` (15 pages), `manuscript.docx`, `manuscript.md`, `main.tex`, `references.bib` |
| Education | `education/AUTHOR_GUIDE_EN.md`, `education/AUTHOR_GUIDE_UK.md` |
| AI log | `AI_CONTRIBUTION_LOG.md` |
| Reproduction | `Makefile`, `reproducibility/REPRODUCIBILITY.md`, `tools/compare_reproduction.py` |

## Key results (toy parameters only)
H0, H2a, H2b, H6 supported; H1, H4 partially supported; H3, H5 refuted. Details in `reports/HYPOTHESIS_RESULTS.md`.

## Known problems found during the work (all documented)
1. Formatting crash in the first E1 launch (no data written; fixed) — `reports/RUN_LOG.md`.
2. E3b q = 3079 Monte Carlo rejected after Holm correction → diagnostic D1 confirmed the exact value (sampling fluctuation).
3. Mutation testing round 1 found 4 test gaps (incl. untested vectorised decoder) → fixed; code itself was correct.
4. Pre-registration wording defects (H1, H4, H5) → reported, Amendment H-A1.
5. Per-key analysis undersamples weak keys for η ≤ 3.

## Git
Local repository only (no remote). Commits: 9729bd7 (checkpoint 1) → a35b0b2 (Phases 0–2) → 3052a9d (pre-experiment
freeze) → … → final commit in `CHECKPOINT_COMMIT.txt`.

## How to continue in a new chat
1. Upload `MATHCRYPT_PQC_RESEARCH_final_2026-11-30.tar.gz` and its `.sha256`; verify with `sha256sum -c`, then
   `sha256sum -c SHA256SUMS.txt` inside the folder.
2. Do **not** re-run experiments unless reproducing deliberately (`make experiments-key` writes to `data_reproduced/`).
3. Next steps belong to the author: work through `education/AUTHOR_GUIDE_UK.md`; run `make test` and
   `make experiments-key` locally; read full texts of CK2026, FWZ2022, Zhou2026, Xiao2026; complete SLZ2024/CK2026
   author lists; fill section 8 of `AI_CONTRIBUTION_LOG.md`; decide licences, venue, and whether to ask permission to
   name the external researcher. Any publication (GitHub, Zenodo, journal) only with the author's explicit decision.
4. Optional research extensions: `reports/OPEN_PROBLEMS.md` (LP/Kyber-structure noise is the most valuable next step).
