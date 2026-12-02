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
