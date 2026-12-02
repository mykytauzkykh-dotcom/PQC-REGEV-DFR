# Reproducibility report (Phase 22)

Supplements `PHASE15_REPRODUCIBILITY_REPORT.md` (E1–E10 bit-identical reproduction, independent reference implementation).

## Components
| Item | Where | Status |
|---|---|---|
| Independent reference module (standard library only) | `INDEPENDENT_REFERENCE_IMPLEMENTATION/` | 280 differential tests pass |
| Differential tests vs brute force for the new per-key library | `tests/test_phase22_properties.py` | full enumeration of all keys in 3 small cases |
| Property-based tests | `tests/test_phase22_properties.py` | 58 seeded randomized tests (`hypothesis` not installed; numpy PCG64 seed 20261222) |
| Boundary tests | same file; `tests/test_phase18_regressions.py` | q = 4…7, m = 1, threshold edges, invalid inputs |
| Mutation tests | `tools/mutation_test.py`, `MUTATION_TESTING_REPORT.md` (Phase 15), `phase18_23/mutation_phase22_*.log` | see below |
| Pinned dependencies | `requirements-lock.txt` (exact versions of 2026-12-01) | — |
| Full reproduction script | `reproduce_all.py` (pure Python, Windows and Linux) | `--quick` mode ≈ 10 min, full ≈ 30 min on 2 cores |
| Machine-readable test report | `PHASE18_TEST_RESULTS.json`, `FINAL_TEST_RESULTS_PHASE23.json` | 0 skipped tests in every run |

## Phase-22 mutation testing
Round 1 (14 mutants targeting Phase-18/22 code, run on a copy): 9 killed, 5 survived. The survivors exposed weak tests **and one real
defect**: `_widen` computed the factors 1 ∓ 10⁻⁷⁹ in Python's default 28-digit decimal context, where they round to 1 — the widening
of correctly rounded `exp`/`ln` results had silently no effect. Fixed (factors formed in the directed context); certificates were
re-computed afterwards (`CERTIFIED_DFR_RESULTS.json`, regenerated on 2026-12-02). New tests were added for each survivor; round 2/3
results are in `phase18_23/mutation_phase22_round*.log`.

## Instructions
**Linux / macOS**
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-lock.txt
python reproduce_all.py --quick      # tests + certified bounds
python reproduce_all.py              # + E1–E10 into data_reproduced/ and column-level comparison
```
**Windows (PowerShell)**
```powershell
py -3.13 -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
python reproduce_all.py --quick
```
Notes: results depend on IEEE-754 float64 behaviour (assumption A2) and numpy's direct convolution (A3); on a different BLAS or
CPU the float columns may differ in the last digits while certified intervals must still contain them. Data in `data/raw/` are never
modified; reproduced data go to `data_reproduced/`.

## What was not reproduced in Phases 18–23
E1–E10 were not re-run a third time (they were reproduced bit-for-bit in Phase 15, and the post-fix footprint is documented).
Phase-21 Gaussian configurations with m = 512 and part of the Gaussian moment computations were not computed (Amendments A2, A3).
