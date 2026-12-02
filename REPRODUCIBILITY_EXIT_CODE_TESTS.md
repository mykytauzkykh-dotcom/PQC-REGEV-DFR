# Reproducibility script: exit codes and tests (Phase 29.1, audit point P29-03)

## Reproduction of the defect (Phase-29 `reproduce_all.py`)
* `run()` returned the child's exit code, the codes were stored in `REPRODUCTION_RUN.json`, and the script ended normally →
  process exit code **0 even when tests or experiments failed**. CONFIRMED by reading the code: the script ends with `print(log)` and never
  calls `sys.exit` with a non-zero value.
* `--quick` was documented as "tests + certification checks + Phase-21 Q1 subset" but ran only the tests and
  `certify_bounds.py`. CONFIRMED.
* Additional defect (not in the audit): `certify_bounds.py` and `recertify.py` wrote into tracked historical files
  (`phase18_23/certified_bounds.csv`, `CERTIFICATION_COMPARISON.csv`, `CERTIFIED_DFR_RESULTS.json`); `REPRODUCTION_RUN.json` was
  written into the repository root.

## New behaviour
| Status | Meaning |
|---|---|
| PASS | exit code 0 (subprocess) or the in-process check returned success |
| FAIL | non-zero exit code, exception, missing program, timeout, or failed in-process check |
| SKIPPED | step not part of the chosen mode (`--quick`) |
| NOT RUN | a step it requires did not pass |

Process exit code: **0** iff every step is PASS or SKIPPED; **1** otherwise; **2** for refused arguments (e.g. `--out` inside
`data/`, `src/`, `tests/`). Steps: dependencies (numpy, scipy, pandas, pytest; versions compared with `requirements-lock.txt`),
tests, certified_bounds, phase21_subset (39 comparisons, `phase29_1/phase21_subset_check.py`), experiments*, compare*, recertify*,
integrity (SHA-256 of 25 protected historical files against `SHA256SUMS_FINAL.txt`). *full mode only.
All outputs go to `--out` (default `reproduction_output/`, git-ignored); the certification scripts accept `MCPQC_OUTPUT_DIR`
(default behaviour unchanged when run by hand).

## Tests (`tests/test_phase29_1_reproduce.py`, 12 tests)
failing child → FAIL with its exit code and overall 1; dependants NOT RUN · all-pass → 0 · quick mode → SKIPPED, overall 0 ·
missing program → FAIL (FileNotFoundError) · exception in a check → FAIL · timeout → FAIL · missing module detected ·
dependency failure blocks dependants · end-to-end process exit code 1 and 0 (two tests, real subprocess, summary JSON checked) ·
refusal to write into `data/` · quick mode contains the Phase-21 subset.
Mutation: 5 mutants of `reproduce_all.py` (exit code forced to 0, gating removed, exceptions not caught, timeout ignored,
Phase-21 subset removed from quick) — all killed.

## Runs in this environment (Linux, Python 3.13.18)
| Mode | Result | Time |
|---|---|---|
| `--quick` | all PASS (experiments/compare/recertify SKIPPED), exit 0 | ~3 min |
| full | all 8 steps PASS, exit 0 | 1235 s |

Full-run comparison with `data/raw`: identical for E3a, E3b, E5 per-key, E7–E10; `abs_err_bound` differs as documented since
Phase 18; **new last-digit differences caused by the P29-04 CGF fix**: E5 saddlepoint ≤ 8.0·10⁻¹³ relative, E5 Chernoff
≤ 2.3·10⁻¹³, E6 tilting θ ≤ 8·10⁻¹⁶ and IS estimates ≤ 6.4·10⁻¹⁴ — floating-point rounding only, no conclusion changes.
Recertification: 180 configurations, identical certificates, statuses and float-route lower bounds (the N1 fix moves the bound
by less than one float ulp). Integrity: 25 protected files unchanged after the run.
Not tested: Windows; clean installation (package installation is disabled here).
