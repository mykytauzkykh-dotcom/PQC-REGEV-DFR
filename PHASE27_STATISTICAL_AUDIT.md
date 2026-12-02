# Phase 27 — Statistical and computational robustness audit

Protocol fixed before running: `phase24_29/PHASE27_PROTOCOL.md` (SHA-256 in `PHASE27_PROTOCOL_SHA256.txt`, committed in 7e8404c).
Script `phase24_29/p27_stats.py`; results `PHASE27_RESULTS.json`, `PHASE27_PERKEY_ZERO_MASS.csv`, `PHASE27_SADDLEPOINT_FIX.csv`;
log `phase24_29/p27_run.log`. Grid not changed; Phase-21 CSV files not changed.

## Interval estimates, IS, multiple testing (re-checked, no new data)
* Wilson and Clopper–Pearson intervals: implementations re-tested in Phases 18 and 22 (exact endpoints, zero-failure case); 86/89
  intervals cover the exact value (coverage 0.966).
* **Holm.** p-values recomputed with `scipy.stats.binomtest` from (N, failures, exact DFR): identical to the stored values (max
  difference 0). Family 89, first Holm threshold 0.05/89 = 5.6·10⁻⁴; smallest p = 3.77·10⁻⁴ (E3b, q = 3079, 473 failures in
  217 376 trials, expected 400.0) → exactly one rejection, as before.
* **E3b interpretation.** Numerical error of the reference value is excluded by the certificate (conditional on A1–A5; Phase 25).
  A family-wise type-I error is a **possible explanation, not an established fact**: under the null, the probability of at least one
  Holm rejection in the family is ≤ 0.05, and four follow-up runs (three generators, inverse-CDF sampler) and a χ² test of the sampler
  did not reproduce the deviation. A subtle sampler defect specific to that run's stream cannot be excluded. The Phase-29 manuscript
  is reworded accordingly ("we cannot distinguish a type-I error from an undetected sampler defect; the follow-up runs are consistent
  with the former").
* **IS.** Weight e^{mK(θ)}/cosh(θS) is the likelihood ratio only for symmetric laws (Phase-24 counterexample outside the hypothesis);
  all IS experiments used symmetric laws. Coverage 0.9475 (binomial test vs 0.95: p = 0.82). The reported "variance reduction" is per
  sample (integrand variance), and the effective sample size reported in Phase 22 is the Kish ESS of the weights — these are different
  quantities and are labelled as such.

## Per-key distributions (P1, P2)
* **Median zero is exact, not underflow.** Every DFR(e) value is a sum of non-negative terms each ≥ 2⁻ᵐ·½, so a zero value is a
  structural zero (the smallest positive atom over all 56 configurations is 8.6·10⁻⁷⁸ ≫ 10⁻³⁰⁸). For all 42 configurations with Phase-21
  median 0, the exact zero mass satisfies P0 ≥ ½ + (dropped mass): median 0 is exact; for the other 14, the median is positive; 0
  undecided.
* **Frequent zero sample means.** Exact P(mean of K keys = 0) = P0^K. Compared with the Phase-21 simulated frequencies (20 000 / 2 000
  replicates): 166 of 168 inside the 99% Clopper–Pearson interval (≈ 1.7 outside expected by chance). 17 values of P0 exceeded 1 by
  ≤ 3.5·10⁻¹⁴ because of float rounding in the class weights; they were clipped to 1 for the interval comparison (a post-hoc rounding
  correction, documented here; without it, 15 of the 168 checks fail only because P0^K > 1).
* The Phase-21 statements are exact properties of the laws, not numerical artefacts: median 0 in 42/56 configurations (exact), and
  the mean of 1000 keys is 0 with exact probability ≥ 0.99 in **28** configurations (the same 28 as the simulated ≥ 99% criterion of
  Phase 21). The averaged DFR remains the mean of the per-key law (Phase 21: ≤ 6·10⁻¹⁵ relative difference).

## Saddlepoint (P3)
The two DG(1), m = 32 configurations (q = 502, 466) failed because the float pmf of X contains zero entries at the edge of the
support: at θ ≈ 41 the max-shifted weights of the positive atoms underflow while the largest atom has probability 0, so the normaliser
is 0 and K′ = NaN. Evaluating the same CGF on the positive-probability atoms only (mathematically identical) gives values for all four
variants. Consistency check on an already evaluated configuration (q = 342): identical to Phase 21 to float accuracy (see JSON).
Results: CC1 error 1.6·10⁻⁴ and 2.5·10⁻⁴ (log10), CC2 4.0·10⁻⁴ and 2.1·10⁻⁴, SPMF 4.3·10⁻³ and 4.2·10⁻³ — all within the 10% criterion;
hybrid 0.25 and 0.22 (outside); normal_cc off by 97 and 82 orders of magnitude. The Phase-21 conclusion (CC1/CC2 robust, hybrid not)
is unchanged and now covers all 180 rows. The fix lives in the Phase-27 script; `src/` is unchanged (a production fix would need a
separate, tested change).
