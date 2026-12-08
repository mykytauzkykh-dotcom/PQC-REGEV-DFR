# Checklist for a human mathematical reviewer (H0–H5)

Prepared by Claude (AI). Draft only, not sent. No review has taken place; no novelty is claimed. "H0–H5" are review
questions, not the project hypotheses H0–H6. Statement numbers refer to RIGOROUS_PROOFS_REVISED.pdf (revision 3).

| # | What to check | Where | Specific points |
|---|---|---|---|
| H0 | Model and conditioning | §1.1; Lemma 1; Prop. 3 | decoder with ties → 1; f on \|s\| ≤ h; residue table (α₊, α₋); DFR(e) conditional on the latent noise e (= full key), averaged over r and a uniform bit; fixed-bit and max-bit versions; public-key-only conditioning is **not** treated |
| H1 | Positivity criterion | Thm 4 (T1), **Thm 6 (T1-M)**, Cor. 7 | T1-M for arbitrary integer keys after centred reduction (even q: c = +h for e ≡ h); the bounds 2L−2 ≤ h−1 and 2L₋−2 ≤ h (q ≡ 1 mod 4); the case e = −h, q even, in the B ≤ h corollary; inclusion–exclusion vs branch disjointness; exact P0 formula |
| H2 | Limit law and rate | Thm 9 (T2), Prop. 8 (P3) | exactness on G; TV upper bound c_q ε/(1−ε); lower bound ε(1−ε)/2 under α₊(L+1)(1−ρ)^Δ > 1; rate Θ(1/m) for Δ ≥ 1, TV = 0 for Δ = 0 (A1); the ρ = ½ formula only for q ≡ 2 (mod 4) |
| H3 | Mean mismatch and ternary moments | Thm 10 (T3), Prop. 12, Thm 14 (T4) | κ vs 1−θρ, R > 1, R^Δ > 1 iff Δ ≥ 1; finite-m sandwich; class exponents (s−1)i; q ≡ 1 (mod 4) negative branch ≤ (s−1)Δ−s; fractional s |
| H4 | General B | Thm 15 (T5), Prop. 16 (P5′) | pattern exponents with correction A2 (equality iff u ≤ d mod B); s = B ≤ Δ constant Σ_k Δ!/((Δ−kB)!(k!)^B)λ^{kB}; s > B rate m^{⌊Δ/B⌋(s−B)}; whether χ(B), χ(B−1) > 0 suffices (P5′, kept separate) |
| H5 | Literature and significance | SCIENTIFIC_NOVELTY_MATRIX_UPDATED.md | is T5 (moment threshold s = B) or T3 known in probability/combinatorics (endpoint asymptotics of bounded lattice sums, conditional moments, uniform integrability)? Is T3+T5 enough for a short note, or only a computational appendix? |

For each item please classify findings as fatal / major / minor / suggestion and separate validity from novelty.
Evidence available to the reviewer (computation, not proof): REPRODUCTION_LOGS (exit codes), ADDENDUM_30_21_RESULTS.json,
CERTIFICATE_COMPARISON_RAW.csv. Machine-checked theorems: 0.
