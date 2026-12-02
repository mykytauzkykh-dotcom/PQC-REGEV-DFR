# Certification assumptions (Phase 19)

A statement is called **certified** in this project only if it follows from the proofs in `RIGOROUS_NUMERICAL_PROOFS.md`
together with the assumptions below. Nothing here is formally verified (no proof assistant was available).
Algorithmic properties (proved mathematically) are separated from implementation assumptions (believed, tested, not proved).

## Implementation assumptions
| ID | Assumption | Used by | How it was checked |
|---|---|---|---|
| A1 | Python `int` and `fractions.Fraction` arithmetic is exact | everything | standard library; cross-checked against an independent standard-library implementation (Phase 15) |
| A2 | float64 is IEEE-754 binary64 with round-to-nearest; subnormals are supported (no flush-to-zero) | float route | `(1+2^-53)*(1+2^-53)-1 == 0`, `2**-1074 > 0` tested |
| A3 | every output of `np.convolve` and `np.sum` on float64 is a sum of the exact products in *some* order, each product and addition rounded once (FMA or pairwise summation only reduce or preserve the count) | float route | not verifiable from Python; numpy documents a direct (non-FFT) method for `np.convolve` |
| A4 | Python's `decimal` (libmpdec) implements the General Decimal Arithmetic specification: +, −, ×, ÷ correctly rounded in the context rounding mode; `exp`, `ln`, `sqrt` correctly rounded half-even; `Decimal(float)` and `Fraction(Decimal)` exact | Gaussian brackets, Chernoff, log10 brackets | specification of the module; spot-checked against scipy |
| A5 | the rounding allowance in `_erfc_bracket` (series branch: (ops+10)(k+2) ulps of the largest partial quantity plus the first omitted term; CF branch: 4(N+2) ulps) dominates the accumulated rounding error | rounded-Gaussian brackets only | argued in Proof 6; generous by many orders; tested against scipy at 7 points |

## Mathematical modelling assumptions
| ID | Assumption |
|---|---|
| M1 | The DFR is that of one-bit Regev with r uniform on {0,1}^m, e i.i.d. from the stated law, μ uniform, ties decoded as 1 (Theorem 3.6). |
| M2 | A Gaussian law is the exact law defined by the float64 width parameter stored in the distribution object (σ for D_{Z,σ}, s for round(N(0,s²))), on all of ℤ. |
| M3 | Monte Carlo, importance sampling and analytic approximations are **not** certified quantities; they are compared with certified values. |

## What is certified (Phase 19 results, `CERTIFIED_DFR_RESULTS.json`)
* 200 exact-rational DFR rows: exact (A1 only).
* 118 float-computed DFR rows (80 distinct configurations): enclosed by integer-interval certificates (A1, A4) with
  log10 width ≤ 1.2·10⁻¹³; the float route bounds (A1–A4) contain the interval certificate in every configuration.
* Extreme values 10^−358.155 and 10^−690.562: exact rationals with rigorous log10 brackets (A1, A4).
* Hoeffding and Chernoff DFR upper bounds for the exact-law E5 configurations: certified (A1, A4) in `phase18_23/certified_bounds.csv`.
* Not certified: Hoeffding/Chernoff values for Gaussian laws (evaluated in float64 from the truncated law plus m·ε_out),
  all approximations, all Monte Carlo / IS estimates.

## Phase 29.1 review (2 December 2026)
* `float_dfr_certified`: the lower bound did not subtract the truncation term m·ε_out although Proof 7 requires it
  (DFR_true ≥ DFR_W − m ε_out). Fixed; magnitude ≤ m·1.4·10⁻⁶² for the laws used, no reported value or certificate changes.
* `_widen`: the factor 1 ± 10^{1−p} is valid only for normal decimal results; a guard now raises on zero or subnormal results
  (unreachable for our arguments, |a| ≲ 10³ against Emin = −999 999).
* `_exp_neg_bracket`, `dgauss_bracket` (directed arguments, geometric tail bound), `rgauss_bracket`, `_interval_mul`
  (floor/ceil rescaling, Kronecker word size), `interval_dfr` (outside mass on the upper side only): re-derived, no defect found.
* A5 is still an assumption (heuristic allowances, not proved). Discrete-Gaussian certificates do not use A5.
* High-precision comparison (independently coded 520-digit series for exp, π, erf; widths 0.5, 0.7, 1.0, 1.3, 2.0, 4.0;
  τ = 12; truncated and untruncated pmfs of both Gaussian kinds; outside mass): all reference values lie inside the brackets.
  This is a consistency check, **not** a proof of inclusion. mpmath, Arb and MPFR are not installed in this environment.
* Per-key zero mass P0: rigorous under A1–A3 (28 configurations) or exact under A1 (28); see `PERKEY_CERTIFICATION_REPORT.md`.

## Phase 29.2 (2 December 2026): A5 removed
* A5 is **no longer used**. The Phase-18 erfc bracket was shown to fail (y = 500.1234567890…, prec = 120; also y = 100.… at prec = 80).
  Gaussian brackets, erfc, π, exp and the log10 brackets of the extreme values are now computed by `src/rigorous_interval.py`
  (exact rationals, outward dyadic rounding; proofs in `A5_RIGOROUS_PROOF.md`), i.e. under **A1 only**.
* A4 (decimal) is no longer used by DFR certificates; it remains for the certified Chernoff bounds (`log_chernoff_certified`) and the
  Phase-19 `log10_bracket` display function.
* A2–A3 remain for the float route and for the per-key float sums (28 configurations; the other 28 are exact).
* Recertification of all 180 configurations: identical float64 bounds (`RECERTIFICATION_COMPARISON.csv`).
