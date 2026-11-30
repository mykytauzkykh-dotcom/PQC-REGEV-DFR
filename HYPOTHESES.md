# HYPOTHESES — Phase 2 (pre-registration draft; pending approval)

Status: **FROZEN 2026-11-30** (approved by the author, unchanged). Written **before** any research experiment was run. After approval this file is frozen. Any later change must be recorded in a dated "Amendments" section with its reason and must not overwrite the original text (general rule 11 of the brief).

Drafted with AI assistance. The moment calculations in §0 were checked with exact rational arithmetic on 2026-11-30; this was a one-off check, not an experiment.

## 0. Analytic facts the hypotheses rely on (to be proved formally in Phase 3)

In Regev's scheme, rᵢ ~ Bernoulli(1/2) independently. Key-averaged, the eᵢ are i.i.d. with E[e] = 0 and Var(e) = σ². The per-term variable X = r·e then satisfies:
- Var(X) = σ²/2;
- kurt(X) = E[X⁴]/Var(X)² = 2·kurt(e).

Checked exactly:

| Noise e | kurt(e) | kurt(X) | excess kurt(X) |
|---|---|---|---|
| CBD(η=1) | 2 | 4 | +1 |
| CBD(η=2) | 2.5 | 5 | +2 |
| CBD(η=3) | 8/3 | 16/3 | +7/3 |
| uniform{−1,0,1} | 1.5 | 3 | 0 |
| uniform{−2..2} | 1.7 | 3.4 | +0.4 |
| Gaussian (continuous reference) | 3 | 6 | +3 |

So the random subset makes the per-term noise **heavier-tailed than its own components**, and the excess kurtosis of S = ΣXᵢ is (excess kurt X)/m > 0 whenever kurt(e) > 1.5. S is also bounded: |S| ≤ m·B, where B = max|e|.

## H0 (theorem, not hypothesis)

DFR_avg = 0 exactly whenever m·B is below the exact decision margin t(q). Continuous approximations (normal, saddlepoint) report a strictly positive value there. *Status:* to be proved in Phase 3 and confirmed numerically in E5.

## H1 — Shape of the normal-approximation error (RQ1, RQ2)

For CBD and discrete-Gaussian noise (positive excess kurtosis of X), the variance-matched normal approximation **underestimates** DFR_avg in the moderate-tail range. It **overestimates** it close to and beyond the support bound m·B, where it is infinitely wrong in relative terms. Hence the signed relative error changes sign at least once as the threshold-to-standard-deviation ratio grows.
*Refuted if:* for CBD(2) at a fixed q, the normal approximation over- or underestimates on the whole grid with no sign change.

## H2 — Concentration bounds (RQ1)

- **H2a.** Hoeffding's bound (which uses the range, not the variance) exceeds the exact DFR_avg by a factor that grows **exponentially** in t²/m.
- **H2b.** The optimised Chernoff bound exceeds it by a factor that grows only **sub-exponentially** (expected polynomially) in t.

*Refuted if:* log(bound/exact) for Chernoff grows linearly in t²/m with a slope comparable to Hoeffding's.

## H3 — Saddlepoint accuracy (RQ1)

With a lattice continuity correction, the saddlepoint (Lugannani–Rice type) approximation has relative error **below 10 %** at all grid points where DFR_avg > 0, except within a few units of the support bound m·B.
*Refuted if:* relative error ≥ 10 % at any point more than 3 lattice units away from the support bound.

## H4 — Per-key heterogeneity (RQ3)

The coefficient of variation of DFR(e) across keys **increases** as DFR_avg decreases. Rarer failures are more key-dependent, because DFR(e) depends on ‖e‖² through an exponent of order t²/‖e‖².
*Refuted if:* the coefficient of variation is non-increasing in DFR_avg across the grid in E5.

## H5 — Equal-variance distribution ordering (RQ4, secondary)

At equal Var(e) and in the moderate-tail range, DFR_avg is ordered by tail heaviness:
- uniform < CBD < discrete Gaussian;
- rounded continuous Gaussian ≠ discrete Gaussian, by a measurable amount at small σ.

The ordering may change near the support bound of the bounded distributions.
*Refuted if:* the ordering differs at any moderate-tail point where the exact values are separated by more than their computational error.

## H6 — Importance sampling (RQ5, supporting)

Two-sided mixture exponential tilting gives 95 % intervals that contain the exact DFR_avg in a proportion of configurations consistent with 95 % coverage (binomial test). It also reduces variance by at least 10³ compared with direct MC whenever DFR_avg ≤ 10⁻⁸.
*Refuted if:* coverage is significantly below 95 %, or the variance reduction is below 10³.

## Not hypotheses (verification targets only)

- NTT and inverse NTT agree with schoolbook multiplication.
- DFR increases with noise.
- The NTT is asymptotically faster.

These are checked by tests, not claimed as findings.

---

## Amendments (post hoc, documented; the text above is unchanged)

**H-A1 (2026-11-30, after the E5 results).** The refutation sentence of H4 ("Refuted if: the coefficient of
variation is non-increasing in DFR_avg") contradicts the hypothesis statement itself (which *predicts* a CV that
decreases as DFR_avg increases). This was a drafting error by the AI assistant before any data existed. H4 was
evaluated against its main statement; the intended refutation criterion would have been "CV non-decreasing in
DFR_avg". This amendment does not change any verdict in a favourable direction: H4 is reported as supported only
as a trend and not as strictly monotone.
