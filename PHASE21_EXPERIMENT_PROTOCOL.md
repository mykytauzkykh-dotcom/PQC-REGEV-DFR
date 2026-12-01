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
