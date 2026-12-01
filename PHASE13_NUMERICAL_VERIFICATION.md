# Phase 13 — Numerical verification of the audit findings

Every number below was produced by a script in `phase13_17/` (outputs in JSON/CSV next to it). Environment:
Python 3.13.18, numpy 2.5.3, scipy 1.18.1, 2-CPU Intel Xeon 2.10 GHz, 7.8 GiB RAM (`phase13_17/reproduction/baseline_env.txt`).

| Check | Script → output | Result |
|---|---|---|
| Decoding-region formulas, q = 4 … 4000, both tie conventions | `math/counterexamples.py` → `counterexamples.json` | 0 violations; asymmetric only for q ≡ 1 (mod 4) |
| Threshold ⌊(q−2)/4⌋, both tie conventions | same | 0 violations (q = 4 … 4000); identical for ties → 0 |
| Converse of the threshold theorem | same | holds for full-interval supports (0 failures in 2136 cases); fails for {−B,0,B} (12), {−B,B} (12), {0,B} (13) |
| Kurtosis vs normal tail | same | normal tail > exact tail for CBD(1) at (m,t) = (64,64), (128,127), (128,128): +0.60, +1.51, +2.66 in log₁₀ |
| Certified DFR, all 118 float rows of E1–E5 | `certified/certify_all_float.py` → `float_certification.csv` | all within reported bounds; max rel. deviation 6.8·10⁻¹³ (direct float), 5.2·10⁻¹¹ (FFT) |
| Certified DFR, E3b q = 3079 | `certified/e3b_certified.py` → `e3b_certified.json` | [0.00184013157067704, same], rel. width 2.4·10⁻³²; 21 s |
| E3b alternative generators/sampler | `certified/e3b_resample.py` → `e3b_resample.json` | 3648, 3594, 3684 failures / 2·10⁶; p = 0.60, 0.16, 0.95; production-sampler χ² p = 0.105 |
| Old vs corrected float bound | `tests/test_certified.py` | old formula numerically larger in tested cases; corrected bound brackets exact values |
| Log-domain approximations on all 136 E5 rows | `saddlepoint/compare_variants.py` → `variants.csv`, `variants_summary.json` | 131 positive, 5 exactly zero; summary in the audit response (P13-09, P13-13) |
| Exact per-key law | `per_key/per_key_exact.py` → `per_key_exact.json` | η = 1: mean equals exact DFR as rationals; η = 2: rel. diff 4.5·10⁻¹⁴ |
| IS log domain | `tests/test_phase13_regressions.py` | q = 3079: log estimate −824.62 vs exact −824.68 (old code: 0.0) |
| Zero-failure bound | same | n = 10¹⁸: 2.996·10⁻¹⁸ (old formula: 0.0) |

What these checks do **not** show: they are computations by the same AI system that wrote the code, under the
assumptions stated in `NUMERICAL_ERROR_CERTIFICATION.md`; they are not human-reviewed and not formally verified.
