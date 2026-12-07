# Counterexamples (all phases, consolidated in Phase 24)

Each entry: statement attacked → minimal counterexample → status. Machine-readable earlier data: `COUNTEREXAMPLES.json`,
`PHASE24_TEST_RESULTS.json`, `phase13_17/math/counterexamples.json`.

## New in Phase 24
1. **Remark after Theorem 4 ("±(M*+1) attainable suffices for DFR > 0").** False for the minus sign when q ≡ 1 (mod 4).
   Minimal example: χ uniform on {−1, 0}, m = 1, q = 5 (M* = 0, a₀ = 1, b₀ = 0). Attainable S ∈ {−1, 0}; S = −1 = −(M*+1).
   μ = 0: −1 ∈ C₀ = {−1, 0} → correct; μ = 1: −1 + 2 = 1 ∉ C₀ → correct. DFR = 0. (6 such cases in the search, all q ≡ 1 mod 4.)
   Reason: for q ≡ 1 (mod 4), a₀ = b₀ + 1, so −(M*+1) = −a₀ is still in C₀, and −a₀ + h = b₀ + 1 is outside C₀.
2. **Lemma 6 without mean zero.** χ uniform on {0, 1}: Var X = 3/16 ≠ σ²/2 = 1/8. The lemma's hypothesis (symmetric χ) excludes it;
   the minimal hypothesis is E χ = 0.
3. **Proposition 10 without symmetry.** χ uniform on {0, 1}, m = 4, q = 5, θ = 0.6: E_Q[f · e^{mK}/cosh(θS)] = 0.6316 ≠ DFR = 0.46875.
   With an asymmetric law the cosh form is not the likelihood ratio (K(θ) ≠ K(−θ)).
4. **Reflection for odd q** (already stated in Phase 23, now systematised): 158 keys with |eᵢ| ≤ 2, m = 3, q ∈ {5, 7, 9, 11} have
   DFR(e) ≠ DFR(−e); smallest: q = 5, e = (−1, −1, −1).

## From earlier phases (still valid)
5. Converse of the threshold for sparse supports: χ on {−4, 0, 4}, q = 4: DFR = 0 for all m although mB > M* (Phase 13).
6. Positive excess kurtosis does not imply normal underestimation: CBD(1), m = 128, t = 128, normal tail 10^{2.66} × exact (Phase 13).
7. Chernoff with θ < 0: CBD(1), m = 8, a = −5, θ = −0.1 gives 0.61 for a probability ≈ 1 (Phase 18).
8. (T, |e|-histogram) is not the coarsest invariant: CBD(2), m = 5, q = 11 — 35 values for 111 classes (Phase 20).
9. Float evaluation of the error recurrence: (1 + 2⁻⁵³)² − 1 = 0 in float64 (Phase 18).
10. Decimal widening ineffective in the default context: 1 − 10⁻⁷⁹ rounds to 1 at 28 digits (Phase 22).

## Searched without finding a counterexample (ranges in `THEOREM_VERIFICATION_MATRIX.md`)
Lemma 2 (both tie rules, q ≤ 2000), Theorem 4(a)(b), Theorem 5 (incl. asymmetric laws), Lemma 7 (incl. asymmetric laws), Proposition 8
(even q), Proposition 9 (k = 1, 2), zero condition, Proposition 11 containment (q ≤ 2000).
