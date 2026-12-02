# Per-key zero-mass certification (Phase 29.1, audit point P29-02)

Script: `phase29_1/perkey_certify.py` (480 s for all 56 configurations). Results: `PERKEY_P0_CERTIFIED.csv`,
`phase29_1/perkey_certify_summary.json`. Tests: `tests/test_phase29_1_perkey.py`. Historical files (`PER_KEY_EXACT_DISTRIBUTIONS.csv`,
`PHASE27_PERKEY_ZERO_MASS.csv`, `phase21/perkey_lib.py`, `src/perkey.py`, `phase24_29/p27_stats.py`) are unchanged.

## 1. Mathematical exactness vs numerical exactness
| Part | Mathematics | Phase 21 / 27 implementation | Phase 29.1 implementation |
|---|---|---|---|
| reduction DFR(e) = g(T, histogram of \|eᵢ\|) | exact (Lemma 7) | — | — |
| class weight m!/∏nₖ! ∏πₖ^{nₖ} | exact rational | `lgamma`, `log`, `exp` in float64; classes with log-weight < −745 dropped | exact integers over D^m; nothing dropped |
| P(T \| n) (sign counts / 2^C) | exact rational | float64 `np.convolve` | float64 with a proven relative error bound ε (below), or exact integers when only one non-zero class exists |
| test DFR(e) = 0 | exact | float `g == 0` | exact integer bit sets built from the second reference implementation's decoder; compared with the float test |
| P(mean of K keys = 0) = P0^K | exact | `P0 ** K` in float64 | [L^K, U^K] with L, U rounded outward to 200-bit dyadics, powers in exact rational arithmetic |

So the Phase-21 "exact per-key distributions" are an exact reduction evaluated in floating point; the name of the historical
CSV is kept, but the manuscript now says "law of the per-key DFR (exact reduction, float64 evaluation)".

## 2. Can a positive atom be classified as zero?
No, under A2 (IEEE-754 binary64, round to nearest, gradual underflow). Each positive entry of the sign law is ≥ 2^{−C} ≥ 2^{−256};
each product with a failure weight (½ or 1) is ≥ 2^{−257}, far above the smallest normal number; sums of non-negative terms
containing one positive term are positive. Exact zeros stay exactly zero because every contributing product contains an
exact 0. This argument is now backed by an independent check: the float zero mask agrees with the exact bit-set zero test for
every class of every configuration (**0 mismatches** over all 56 configurations, including 366 145 classes for CBD(3), m = 128).

## 3. Rigorous error bound
For one class, the sign law is built by at most three convolutions of binomial arrays. Each input entry carries a relative error
≤ u = 2⁻⁵³ (conversion of a binomial coefficient; division by 2^c is exact); each convolution output is a sum of N exact-
product terms computed in some order, so its relative error is ≤ γ_N = Nu/(1 − Nu) on top of the inputs' error (product rounding
adds u). Summing the zero entries adds γ_n. The script accumulates (1 + ε) = ∏(1 + u)(1 + γ_{N+1})·(1 + γ_n) in exact rational
arithmetic and uses the maximum ε over classes: **ε ≤ 1.58·10⁻¹³** over all configurations. The class weights are exact
integers, the float sums are converted exactly, so P0 ∈ [A/(1+ε), A/(1−ε)] / D^m with A an exact integer. The total mass bracket
contains 1 for every configuration (self-check). The bound relies on A2 and on the fact that `np.convolve` evaluates each output
as a sum of the exact products of its inputs (no FFT); it is not a formal proof.

For the 28 configurations with one non-zero class (CBD(1), U(1), {−2, 0, 2}) P0 is also computed as an exact rational with integer
binomial sums; all 28 exact values lie inside the bounds, and the float sum differs from the exact value (relative 10⁻²⁴…5·10⁻¹⁷),
so the widening is needed (a mutant without it is killed by `test_float_rounding_is_covered_by_the_bound`).

## 4. Results
| Claim (Phase 21/27) | Phase 29.1 status |
|---|---|
| median DFR(e) = 0 in 42/56 configurations | **confirmed**: P0_lo ≥ ½ in 42, P0_hi < ½ in the other 14, 0 undecided |
| P(mean of 1000 keys = 0) ≥ 0.99 in 28/56 | **confirmed**: L¹⁰⁰⁰ ≥ 0.99 in 28, U¹⁰⁰⁰ < 0.99 in 28, 0 undecided |
| Phase-27 float P0 values | within 6·10⁻¹⁴ of the certified midpoints (48/56 inside the certified bounds at 10⁻¹⁵ tolerance; the 8 others differ by ≤ 6·10⁻¹⁴ because of `lgamma`/`exp` rounding). No conclusion depends on this. |
| Phase-27 statement "17 values of P0 exceeded 1 by ≤ 3.5·10⁻¹⁴" | explained: float rounding of the class weights; certified upper bounds are clipped at 1 by construction |

The status of these results is: rigorous bounds under assumption A2 and the convolution structure (28 configurations), exact
rationals without numerical assumptions (28 configurations). Not formally verified; checked by the AI that wrote the code.

## 5. Remaining limitations
The per-key *values* DFR(e) (quantiles other than 0, variance, CV, P(DFR(e) > mean)) are still float64 estimates without a
certified error; they are reported as high-precision numerical estimates. Gaussian per-key laws are available only through moments.
