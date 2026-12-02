# Phase 21 experiment protocol (frozen before any Phase-21 computation)

Frozen on 2026-12-01; SHA-256 recorded in `phase21/PROTOCOL_SHA256.txt` before the scripts below were run. Later changes go
to an amendment section with a date; nothing above it is edited. H0–H6 are not replaced or re-scored.

## Research questions (pre-planned)
* **Q1** Exact law of the per-key DFR(e) for CBD(1), CBD(2), CBD(3), uniform(1), uniform(2) and the sparse symmetric law
  uniform on {−2, 0, 2}: mean, median, quantiles (1, 10, 90, 99, 99.9%), variance, P(DFR(e) > mean), log₁₀(mean/median).
* **Q2** Exact second moment E[DFR(e)²] without enumerating keys, by a two-dimensional convolution of the law of (r·e, r'·e)
  (Proposition in `PER_KEY_THEORY_EXTENDED.md`); validated against the enumerated laws of Q1; then applied to discrete
  Gaussians (σ = 1, 1.5, 2; truncation error bounded by 2m·ε_out).
* **Q3** Sampling error of the mean of K sampled keys, K ∈ {100, 1000, 10 000}: median and 5–95% range of DFR/mean_K from
  20 000 resamples of the exact law.
* **Q4** Robustness of CC1 and CC2 beyond the 131 original configurations, on a new grid fixed here.

## Parameter grids (fixed)
* Q1: (law, m, q) ∈ {CBD(1), CBD(2)} × {64, 128, 256} × {q such that mB/M* ∈ {1.25, 2, 4}} plus q = 257;
  {CBD(3), uniform(1), uniform(2), {−2,0,2}} × {64, 128} × the same mB/M* targets. For a target ratio ρ, q is the smallest
  integer ≥ 4 with M*(q) ≤ mB/ρ, i.e. q = 4⌊mB/ρ⌋ + 2 (then M* = ⌊mB/ρ⌋). Configurations whose DFR is 0 are reported and skipped.
* Q4: laws CBD(1…6), uniform(1…4), discrete Gaussian σ ∈ {1, 2, 4}; m ∈ {32, 128, 512}; ratios mB/M* ∈ {1.02, 1.1, 1.5, 3, 6}
  (for Gaussians B := ⌈4σ⌉, used only to define q). Exact rational DFR for finite laws; integer-interval certificate (prec="auto")
  for Gaussians. Methods: lr_hybrid, lr_cc1, lr_cc2, spmf, normal_cc (log domain).

## Success criteria (decided now)
* Q2 succeeds if the 2-D-convolution second moment equals the enumerated value exactly (rational) for every Q1 law with an
  exact law.
* Q4: CC1 (resp. CC2) is called "robust on this grid" iff its relative error is ≤ 10% at ≥ 95% of the new positive configurations
  **and** its maximum |log₁₀ error| is ≤ 0.1. Otherwise "not robust on this grid". The result is descriptive.

## Statistics
Q1/Q2 are exact computations (no statistics). Q3 uses resampling from exact laws with seeds 20261221 + (index of law).
Q4 has no random component. No hypothesis tests are planned; no p-values will be reported for Phase 21.

## Generators and seeds
numpy PCG64 via `numpy.random.default_rng(seed)`; seeds 20261221 … 20261240 reserved for Phase 21.

## Separation of planned and exploratory work
Anything decided after looking at Phase-21 results is labelled **exploratory** in `PHASE21_STATISTICAL_ANALYSIS.md`.
No conclusion is extended to ML-KEM or to real cryptosystems.

## Amendment A1 (2026-12-01, after the finite-law part of Q4 had run and before any Gaussian configuration with m = 512 was computed)
Reason: computational feasibility. With the default window (outside mass ≤ 10⁻⁶⁰) the Gaussian certificate cannot be informative
when the DFR is below ~m·10⁻⁶⁰ (observed: DG(1), m = 128, q = 2006 gave the valid but useless bracket [10⁻⁴⁶⁷, 10⁻⁷⁶]), and the
automatic precision then grows to 8192 bits, which is infeasible for m = 512 in pure Python.
Change: Gaussian laws in Q4 use the window `discrete_gaussian(σ, tail=1e-300)`; `interval_dfr` precision is capped at 4096 bits;
a Gaussian configuration whose certificate has relative width > 10⁻⁶ is reported as **not certified** and excluded from the Q4
accuracy summary (it stays in the CSV). The finite-law part of Q4 (run 1, log `phase21/q4_run1.log`) is kept unchanged. The
DG(1) configurations already computed in run 1 are recomputed under the amended rule.

## Amendment A2 (2026-12-01, after DG(1) with m = 32, 128 under A1; before any DG(2)/DG(4) result)
Reason: computational feasibility. The first Gaussian configuration with m = 512 (DG(1), q = 8194) did not finish within ~10 minutes:
the integer-interval route needs > 2000 bits for ~4·10⁴ coefficients, and pure-Python big-integer multiplication is too slow.
Change: Gaussian configurations with m = 512 are **dropped** from Q4 (reported as "not computed"); for m ∈ {32, 128} the precision cap is
2560 bits. Finite laws are unaffected.

## Amendment A3 (2026-12-01)
Reason: computational feasibility. The Q2 moment recursion for discrete Gaussians costs O(m·q²·|window|); for DG(1.5), m = 128,
q = 1538 and larger it did not finish in reasonable time while other Phase-21 jobs shared the two CPUs. The run was stopped after
the configurations listed in `phase21/dgauss_moments.csv` (all DG(1.0) configurations and DG(1.5) with m = 64); the remaining Gaussian
moment configurations are reported as "not computed". Q1 and Q3 (finite laws) were complete before the stop.

## Amendment A4 (2026-12-02) — implementation fix, no change of grid or criteria
In 15 Gaussian configurations (m = 32 and m = 128, ρ = 1.5) every Lugannani–Rice/SPMF evaluation failed with a root-bracketing
error: the saddlepoint equation was solved on [10⁻¹⁴, 400/B], too small for the wide 10⁻³⁰⁰ windows of Amendment A1. The bracket
is now enlarged adaptively (`saddlepoint._solve_saddle`). Only the approximation columns of these 15 rows are recomputed; the exact
values are unchanged. The failure of the first evaluation is kept in `phase21/q4_gauss.csv` (columns *_error).
