# Regression test report (Phase 29.3)

All numbers below come from real runs; logs are in the repository. Nothing was removed or weakened to make a run pass.

## Environment
Repository Python: CPython 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, pytest 9.1.1 (= `requirements-lock.txt`), Linux x86-64
(cloud container). Second environment for the quick reproduction and the library check: the Claude Science compute environment
(same Python 3.13.18 and the same numpy/scipy/pandas/pytest versions, plus gmpy2 2.3.2 / MPFR 4.2.2, python-flint 0.9.0, mpmath 1.4.1).
The two environments share package versions, so the second run shows that the result does not depend on one particular interpreter
installation; it is **not** a clean installation from the lock file.

## Runs
| Run | Date | Result | Time | Log |
|---|---|---|---|---|
| Baseline: Phase-29.2 test suite on a clean worktree of 69d2755 | 2 Dec | 1934 passed, 0 failed, 0 skipped | 123 s | `phase29_3/baseline_tests_clean_worktree_69d2755.log` |
| New Phase-29.3 tests on the unmodified Phase-29.2 code | 2 Dec | 62 of 124 fail (as intended: they detect the sqrt defect and the squaring property) | — | `phase29_3/new_tests_on_phase29_2_code.log` |
| Full suite on Phase-29.3 code | 2 Dec | **2058 passed**, 0 failed, 0 skipped (1934 + 124 new) | 117 s | `phase29_3/full_suite.log` |
| Expert package suite (`expert_review_phase29_3/code`) | 7 Dec | **1136 passed**, 0 failed | 90 s | this report |
| Mutation testing (`phase29_3/mutation_p293.py`) | 2 Dec | 21 mutants, 19 killed, 2 proved equivalent | ~13 min | `phase29_3/mutation_p293.log`, `MUTATION_TESTING_PHASE29.3.md` |
| Reproduction of the Phase-29.2 mutation run | 2 Dec | 16 mutants, 14 killed (identical to Phase 29.2) | — | `phase29_3/mutation_phase29_2_reproduction.log` |
| Independent algorithms (exact rational references) | 2 Dec | 0 failures | — | `phase29_3/independent_algorithms.json` |
| External libraries: MPFR / Arb / mpmath | 7 Dec | 415 routine cases + 238 bracket values, **0 discrepancies** | 16 s | `phase29_3/independent_library_check_phase29_3.json` |
| `reproduce_all.py --quick` (repository Python) | 7 Dec | exit **0**; all steps PASS (2058 tests inside) | 160 s | `phase29_3/repro_quick/` |
| `reproduce_all.py --quick` (second environment) | 7 Dec | exit **0**; all steps PASS (2058 tests inside) | 186 s | `phase29_3/repro_quick_env2/` |
| `reproduce_all.py` full | 7 Dec | exit **0**; 8/8 steps PASS; E1–E10 column comparison identical to the Phase-29.2 run; recertification 180/180 identical to the committed certificates; 25 protected historical files unchanged | 1552 s | `phase29_3/repro_full/` |
| Clean virtual environment, offline (2 Dec) | 2 Dec | exit **1** — dependency step FAIL (numpy, scipy, pandas, pytest missing: no network for pip), other steps NOT RUN, integrity PASS. Correct behaviour of the script; a clean install could not be tested. | — | `phase29_3/clean_venv_quick.log` |

Exit codes: every run above returned the code its statuses require (0 only when every step was PASS or SKIPPED).
Warnings: 0 lines containing "warning" in the two 7-December reproduction logs. Skipped tests: 0.
Recertification and re-runs: 180 certificates, 56 per-key configurations, 2 extreme values and the 180-row CC1/CC2 grid are identical
to Phase 29.2 (`RECERTIFICATION_COMPARISON_PHASE29.3.csv`, `phase29_3/*_rerun*`, `phase29_3/saddle_regrid_summary.json`).

## Checksums
`SHA256SUMS_FINAL.txt` (all tracked files) is regenerated at the end of the phase and verified with `sha256sum -c`; the integrity step of
`reproduce_all.py` checks the 25 protected historical files against it.
