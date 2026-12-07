# COUNTEREXAMPLES — Phase 30

(The Phase 29 file COUNTEREXAMPLES.md at the repository root is kept unchanged.)

These are counterexamples to **natural but wrong variants** of the Phase 30 statements. ChatGPT's package was not
available, so they are not counterexamples to ChatGPT's statements; they show which hypotheses cannot be dropped.
Every value is an exact rational, printed as a decimal (`phase30/counterexamples_phase30.py` →
`COUNTEREXAMPLES_PHASE30.json`).

| ID | Wrong claim | Instance | Exact value | Value of the wrong claim |
|---|---|---|---|---|
| CE1 | Pr[DFR(e)>0] = 2·Pr[Bin(m,p/2) ≥ L] for every q | CBD(1), q = 41 (≡ 1 mod 4), m = 12 | 3.98159 × 10⁻⁵ | 7.52211 × 10⁻⁵ (1.889 × too large) |
| CE2 | Conditional mean of DFR/ρ^L tends to the mean of the limit law | CBD(1), ρ = ½, q ≡ 0, Δ = 2; q = 160, 640, 2560 | 0.500635, 0.500170, 0.500043 → ½ (Theorem 3) | mean of limit law 0.347222 = ½·(5/6)² |
| CE3 | The mean mismatch persists for CBD(η ≥ 2) | CBD(2), ρ = ½, q ≡ 0, Δ = 2; m = 21, 81, 321 | mean / E A = 1.0860, 1.0229, 1.0058 → 1 (no mismatch) | — ; but E[W²]/E A² = 1.429, 1.206, 1.146 → 9/8 (mismatch at s = B = 2, Theorem 5) |
| CE5 | Theorem 1 also holds for ρ = 1 | CBD(1), q = 13, m = 4 | 0.0390625 | 0.0546875 |
| CE6 | Disjoint-sum formula without mB < L + L₋ | χ uniform on {±1} (p = 1), q = 8, m = 4 | 1 | 1.375 (> 1) |
| CE7 | d_TV(L(W_m\|D), L(W)) = o(1/m) | CBD(1), ρ = ½, Δ = 1; m = 41, 161, 641 | m·TV = 0.3306, 0.3326, 0.3332 → θ = 1/3 | — |

## Negative results (searches that found no counterexample)
* **CE4** (Theorem 1 without mB ≤ h): no counterexample for CBD(1), ρ = ½, 5 ≤ q ≤ 15, h < m ≤ 8. The proof uses
  mB ≤ h; whether the hypothesis is needed for the *criterion* is open. The *step representation* (Lemma 2) does fail
  beyond h (NR1 and NR2 in the verification JSON; e.g. q = 4, s = 3 gives f = ½, while the step form gives 1).
* Exhaustive and random searches (V2, V7) found no key violating the positivity criterion under the hypotheses.

## Errors in Claude's own drafts caught by computation
* Theorem 2(c): condition α₊(L+1)(1−ρ) > 1 was insufficient; corrected to α₊(L+1)(1−ρ)^Δ > 1.
* Theorem 5, s = B: the first draft of the constant omitted the mirror side (CBD(3), Δ = 3: predicted 1.014,
  computed → 1.028; corrected constant 1 + 1/36).
