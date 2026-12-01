# Phase 15 — Reproducibility report

## Environment (recorded in `phase13_17/reproduction/baseline_env.txt`)
Intel Xeon 2.10 GHz, 2 CPUs, 7.8 GiB RAM; Linux; Python 3.13.18; numpy 2.5.3; scipy 1.18.1; pandas 3.0.5;
matplotlib 3.11.2. Root seed 20261130 (`numpy.random.SeedSequence` streams per configuration). New Phase-13 seeds:
20261201–20261203 (E3b generators), 20261210–20261213 (per-key checks and resampling), 20261299 (sampler GOF).

## 1. Baseline reproduction (frozen code, commit 648e4c8 = f45a8c1 + archive commit)
Command: `MCPQC_DATA_DIR=/tmp/repro_full python3 -m experiments.run all`, then `python3 tools/compare_reproduction.py /tmp/repro_full`.
Runtime 1067 s (E1 246, E2 190, E3 141, E4 43, E5 71, E6 259, E7 2, E8 11, E9 6, E10 99 s).
**Result: 13 of 13 raw CSV files identical** to `data/raw/` (timing columns excluded). D1 is a post-hoc diagnostic and
was not re-run as part of `all`. Evidence: `phase13_17/reproduction/baseline/`.

## 2. Post-fix reproduction (code after the Phase-13 fixes, commit 2386a35)
Same command into `/tmp/repro_fixed`; runtime 1002 s. Column-level comparison (`phase13_17/reproduction/column_diff.py`,
output `postfix_column_diff.json`):
* 8 files identical (E3a, E3b, E5 per-key, E5 per-key checks, E7–E10).
* E1, E2, E4, E5: **only `abs_err_bound` changes** (109 float rows) — the corrected rigorous bound replaces the legacy
  formula; the new bound is 0.14–0.60 times the old one (i.e. 40–86% smaller). Every DFR value is identical.
* E6: estimate, standard error, ESS and variance differ by at most 1.5·10⁻¹⁴ relative (log-domain summation order);
  coverage decisions are identical.
This is the expected and complete footprint of the fixes; no scientific number changed.

## 3. Independent reference implementation
`INDEPENDENT_REFERENCE_IMPLEMENTATION/refimpl.py` imports nothing from `src/` and uses only the Python standard library
(literal decoder, sequential convolution, residue DP, Wilson closed form, Clopper–Pearson by bisection on rational tails,
decimal Gaussians, Mersenne-Twister Monte Carlo). `test_differential.py` (280 tests) checks exact equality with production
for: the decoder on all residues of 79 moduli; failure weights and thresholds (q ≥ 4); exact rational DFR in 12
configurations; per-key DFR against brute force (60 random keys); E_e[DFR(e)] = DFR by full enumeration; Wilson,
Clopper–Pearson and zero-failure bounds; discrete-Gaussian pmf and DFR; an independent Monte Carlo.
Findings: production rejects q < 4 by design (now a test); float64 Gaussian pmf errors exceed 4u (fixed in the certificate).

## 4. Tests, coverage, mutation
`FINAL_TEST_RESULTS.json`: 806 collected, 806 passed, 0 failed, 0 errors, **0 skipped** (29 s). Line coverage of `src/`
96.2% (`phase13_17/coverage/`). Mutation testing: 36/36 non-equivalent mutants killed after two rounds
(`MUTATION_TESTING_REPORT.md`). A headless run of the dashboard JavaScript found and led to fixing a Wilson-interval
boundary defect (k = 0 gave a lower end of about 10⁻¹⁷); it did not affect any reported coverage figure.

## 5. Verification of listed claims
| Claim | Status | Evidence |
|---|---|---|
| Exact DFR values (200 rational rows) | reproduced bit-for-bit; independent reference agrees exactly | §1, §3 |
| Float DFR values (118 rows) | certified by integer interval arithmetic | `NUMERICAL_ERROR_CERTIFICATION.md` |
| Threshold and region theorems | exhaustive checks q ≤ 4000; corrected statements | `PHASE13_NUMERICAL_VERIFICATION.md` |
| MC agreement (86/89 Wilson coverage) and the E3b rejection | reproduced; E3b explained as statistical | audit response P13-08 |
| IS coverage 0.9475 | reproduced (coverage decisions identical after fixes) | §1, §2 |
| Approximation accuracy (E5) | recomputed in log domain on 131 points; numbers updated | `phase13_17/saddlepoint/` |
| Per-key claims | exact law computed; "factor 1200" replaced | `PER_KEY_DFR_ANALYSIS.md` |

## 6. Reproduction commands for a reader
```bash
make test
python3 -m pytest -q INDEPENDENT_REFERENCE_IMPLEMENTATION
MCPQC_DATA_DIR=my_repro python3 -m experiments.run all && python3 tools/compare_reproduction.py my_repro
python3 phase13_17/certified/certify_all_float.py          # ~2 min
python3 phase13_17/saddlepoint/compare_variants.py         # ~5 min
python3 phase13_17/per_key/per_key_exact.py                # ~2 min
python3 tools/final_test_results.py
```
Note: with the current code, `compare_reproduction.py` will report E1, E2, E4, E5 and E6 as DIFFERENT for the reasons in §2.
