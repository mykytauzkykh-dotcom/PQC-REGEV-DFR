# Theorem-by-theorem audit of the revised manuscript (Phase 20)

Method: every statement was re-read, re-proved on paper (by the AI — not an independent human check), and attacked with
exhaustive exact-arithmetic searches (`phase18_23/theorem_audit.py` → `COUNTEREXAMPLES.json`). "Holds" below means: proof
re-checked and no counterexample in the stated search range. Nothing is formally verified (`FORMAL_VERIFICATION_STATUS.md`).

| # | Statement (revised manuscript numbering) | Verdict | Evidence / correction |
|---|---|---|---|
| D1 | Decoder: Dec = 0 iff \|d\|_q < \|d−h\|_q, ties → 1 | definition | — |
| L2 | Decoding region C₀ = {−a₀..b₀}, a₀ = ⌈c/2⌉−1, b₀ = ⌈h/2⌉−1; residue-class table | holds | 0 violations for q = 4 … 10 000, **both** tie conventions (ties → 0: q = 4k+3 gives a₀ = k+1, b₀ = k; other classes a₀ = b₀ = k); region size a₀+b₀+1 checked |
| T3 | Noise identity d − μh ≡ ⟨r,e⟩ (mod q); DFR independent of A, s, n | holds | one-line ring identity; end-to-end Monte Carlo agreement (E10) |
| T4(a) | mB ≤ M* = ⌊(q−2)/4⌋ ⇒ DFR = 0 (any law supported in [−B,B]) | holds | proof re-checked |
| T4(b) | χ(k) > 0 for all \|k\| ≤ B and mB ≥ M*+1 ⇒ DFR ≥ ½P(S = M*+1) > 0 | holds | 0 violations in 5548 exact cases (q = 4…79, CBD(1,2), uniform(1,2,3)); the support assumption is necessary ({−4,0,4}, q = 4) |
| T5 | Exact formula DFR = ½P(S ∉ C₀) + ½P(S+h ∈ C₀) | holds | equals brute force over all (e, r, μ) in 5 cases (exact) |
| L6 | Var X = σ²/2; kurt X = 2 kurt χ; excess(S) = (kurt X − 3)/m; CBD: kurt χ = 3 − 1/η; uniform formula | holds | exact check for CBD(1..8), uniform(1..8), m = 2, 3, 5 |
| Caution after L6 | positive excess kurtosis does not imply normal underestimation | holds (it is a counterexample) | CBD(1), m = 64, 128 |
| L7 | Per-key structure: DFR(e) depends only on T and the multiset {\|eᵢ\|} | holds (sufficiency) | exhaustive: CBD(2), m = 5, q = 11 (3125 keys, 111 classes, no class with two values) and uniform(2), m = 4, q = 9 |
| L7 — necessity? | Is (T, histogram) the *coarsest* invariant? | **no** | the same searches give only 35 and 21 distinct DFR values for 111 and 65 classes. One identified extra symmetry: if q is even, f(s) = f(−s), hence DFR(e) = DFR(−e); for odd q this fails (q = 9, 11, 13, 17: 2000–2500 of 3125 keys change under e → −e). f symmetric ⇔ q even was checked for q = 4 … 399 (proof: for even q, C₀ is symmetric and h ≡ −h mod q; for odd q, h ≢ −h). Remaining coincidences are not explained (open question) |
| P8 | IS estimator f(S)·e^{mK(θ)}/cosh(θS) is unbiased under the ±θ mixture | holds | exact expectation (60-digit decimal) equals the exact DFR to 0E−60 for CBD(1), m = 6, q = 7, θ = 0.7 |
| C3.7 | Failure set ⊆ four half-lines; union of one-sided tail bounds is a valid DFR bound | holds | certified Hoeffding and Chernoff bounds ≥ exact DFR in all 93 exact-law E5 configurations (`phase18_23/certified_bounds.csv`) |
| Bnd | Hoeffding exp(−a²/(2mB²)) for X ∈ [−B, B]; Chernoff with θ ≥ 0 | holds with the domain restriction | P18-04: θ < 0 gave an invalid value before Phase 18 |
| Num | Float error recurrence; interval brackets | holds under A1–A5 | `RIGOROUS_NUMERICAL_PROOFS.md`; P18-01/02/03 corrections |

## Statements in the manuscript that are observations, not theorems
* "The normal approximation underestimates at all 131 positive points" — observation for these configurations.
* Accuracy of CC1/CC2 (≤ 8.7% relative error) — measured, not proved; the Phase-21 protocol tests it on new configurations.
* Per-key quantiles and the sampling law of the 1000-key mean — exact computations for two laws, not general results.

## Errors found in this audit that require text changes (applied in the Phase-23 manuscript)
1. The manuscript calls (T, histogram) "the" information that determines DFR(e); it is sufficient, not minimal.
2. Theorem 3.5(b) should state that ties → 1 is assumed; the threshold value is the same for ties → 0 (checked), the
   region formula is not.
3. The Hoeffding constant should be stated with its hypothesis (bounded X, mean 0) next to the formula.
