# Phase 21 — Results and analysis

Protocol: `PHASE21_EXPERIMENT_PROTOCOL.md` (hash recorded before computation; amendments A1–A4 with reasons, all
computational-feasibility or implementation fixes, none changing a success criterion). Data: `PER_KEY_EXACT_DISTRIBUTIONS.csv`,
`EXTENDED_SADDLEPOINT_RESULTS.csv`, `phase21/dgauss_moments.csv`; summary `phase21/analysis_summary.json`; scripts in `phase21/`.
Phase 21 has no hypothesis tests and reports no p-values (as planned). Nothing here extends to ML-KEM.

## Q1 — exact law of DFR(e) (planned; 56 configurations, all with positive DFR)
* Validation: the mean of every computed law equals the exact rational DFR to ≤ 6.2·10⁻¹⁴ relative.
* In 42 of 56 configurations (75%) the median key has DFR(e) = 0 in float64 (exactly 0, or below 10⁻³⁰⁸; Observation 5 of
  `PER_KEY_THEORY_EXTENDED.md` explains exact zeros). The key-averaged DFR is then carried by a small fraction of keys:
  P(DFR(e) > mean) ranges from 10⁻¹⁶² (CBD(2), m = 256, q = 1638) to 0.088 (uniform(1), m = 64, q = 66).
* Where the median is positive, log₁₀(mean/median) ranges from 2.1 (uniform(1)/sparse, m = 64, ρ = 4) to 18.0 (CBD(1), m = 256, q = 258).
* Coefficient of variation of DFR(e): from 9 (DFR ≈ 3·10⁻⁴) to 10⁸⁸ (DFR ≈ 5·10⁻²³³); it grows as the DFR decreases
  (descriptive; no asymptotic claim).

## Q2 — moments without enumeration (planned)
* Success criterion met in the numerical sense: the variance from the mod-q recursion agrees with the enumerated law to
  ≤ 4.0·10⁻¹⁴ relative in all 56 configurations. (The protocol said "equals exactly (rational)"; both computations are float64,
  so the criterion is met only up to rounding — stated as a deviation.)
* Discrete Gaussians: moments computed for 9 configurations before Amendment A3 stopped the run. For DFRs below the truncation
  bound 2m·ε_out (≈ 10⁻⁵⁸ here) the computed moments describe the truncated law only.

## Q3 — sampling error of the K-key mean (planned)
* Ratio mean/mean_K, median over 20 000 (K = 100, 1000) or 2000 (K = 10 000) resamples of the exact law. Examples:
  CBD(1), m = 256, q = 257: K = 1000 median 6.0·10³ (5–95%: 21 … 3.2·10⁵), K = 10 000 median 218;
  CBD(2), m = 256, q = 514: K = 1000 median 5.8·10²²; CBD(2), m = 256, q = 257: K = 1000 median 4.1 (0.30 … 23.5).
* In 28 of 56 configurations, the mean of 1000 sampled keys is exactly 0 in ≥ 99% of resamples, i.e. a key sample of this
  size shows no failures at all although the DFR is positive.
* Conclusion (descriptive): sample means over keys are unreliable estimators of the key-averaged DFR whenever the DFR is small;
  the error is a heavy-tailed under-estimate, not symmetric noise.

## Q4 — CC1/CC2 beyond the original 131 configurations (planned grid; criteria fixed in advance)
180 configurations (150 finite-law, 30 Gaussian with m ∈ {32, 128}; Gaussian m = 512 dropped by A2). 6 Gaussian configurations
could not be certified (truncation-dominated, A1) and are excluded; 174 used. 2 Gaussian configurations still fail to evaluate
in our LR/SPMF implementation after the A4 fix (NaN in K′ at θ ≈ 41) — reported as an implementation failure.

| method | evaluated | median \|log₁₀ err\| | max \|log₁₀ err\| | within ±10% |
|---|---|---|---|---|
| normal, cont. corr. | 174 | 5.3 | 708 | 9.8% |
| LR hybrid (first draft) | 172 | 0.037 | 0.49 | 51.2% |
| LR CC1 | 172 | 4.3·10⁻⁴ | 0.050 | 99.4% |
| LR CC2 | 172 | 2.5·10⁻⁴ | 0.030 | 100% |
| summed saddlepoint pmf | 172 | 1.6·10⁻³ | 0.051 | 99.4% |

**Protocol verdict:** CC1 and CC2 are both "robust on this grid" (≥ 95% within 10% and max |log₁₀ err| ≤ 0.1 among the evaluated
configurations). Worst cases: CC1 — uniform(2), m = 32, q = 250, ρ = 1.02 (12% error); CC2 — CBD(1), m = 32, q = 126, ρ = 1.02
(7%). The hybrid variant of the first draft is within 10% at only half of the new configurations. The normal approximation is
off by up to 708 orders of magnitude (CBD(6), m = 512, ρ = 1.02).

## Exploratory observations (not planned; chosen after seeing results)
* The per-key laws of uniform{−1, 0, 1} at q and of the sparse law {−2, 0, 2} at q' = 2q − 2 coincide in several configurations
  (e.g. m = 64: q = 206 vs 410; m = 128: q = 410 vs 818). A scaling explanation is plausible but not proved.
* Amendment-forced failures (A1–A4) are themselves results: certification of very small Gaussian DFRs requires windows and
  precisions that pure Python cannot afford at m = 512.
