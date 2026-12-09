# Phase 30.26: obligation-by-obligation matrix (lem:perkey, prop:bits, thm:nonzero finite parts, prop:H)

Source of the statements: revision 3, `phase30_closure/proofs_body_revised.tex` (pinned in the manifest).
Model: Lean 4.15.0 core, no Mathlib. Selection weights are natural numbers a, b with 0 < a < b (ρ = a/b), scaled:
`DFRnum = 2·bᵐ·DFR`, `a2p = 2α₊`, `a2m = 2α₋`, key law = list of (natural weight, atom) pairs, `keys d m` = all m-tuples
with product weights. Every statement below is quoted verbatim in `Acceptance.lean`; new definitions are frozen in `FrozenSpec.lean`.
Axioms of every theorem: only `propext`, `Classical.choice`, `Quot.sound` (logs/LEAN_AXIOM_AUDIT.txt).

"CHECKED" = kernel-checked in Lean for the stated finite/rational model. It is not a human review and says nothing about real ρ,
the sampler, or the match with the manuscript's scheme beyond what is listed.

| # | Prompt item | Lean declaration(s) | Hypotheses (exact) | Status |
|---|---|---|---|---|
| 1a | prop:bits, bit 0: fbit₀(s)=1 ⇔ s ≥ L₀⁺ ∨ s ≤ −L₀⁻ (literal decoder, ties to 1) | `bit0_iff` | 4 ≤ q, −h ≤ s ≤ h | CHECKED |
| 1b | prop:bits, bit 1: L₁⁺ = ⌊c/2⌋+1, L₁⁻ = ⌊h/2⌋+1 | `bit1_iff` | same | CHECKED |
| 1c | all q mod 4: min thresholds = (L, L₋); endpoint sums = (2α₊, 2α₋) | `bit_thresholds_min`, `bits_at_L`; FrozenSpec values for q = 8, 9, 10, 11 | 4 ≤ q | CHECKED |
| 1d | per-bit failure > 0 ⇔ Σ⁺ ≥ L_μ⁺ ∨ Σ⁻ ≥ L_μ⁻ | `DFRbit0_pos_iff`, `DFRbit1_pos_iff` | 0<a<b, entries in [−B,B], m·B ≤ h | CHECKED |
| 1e | zero sets of max-bit and message-averaged failure equal | `DFRnum_eq_bits`, `zero_sets_equal` | none (any key, no mB ≤ h) | CHECKED |
| 1f | T1-M preserved without mB ≤ h | `T1M` etc. (unchanged, 30.22–30.25) | as before | CHECKED (unchanged) |
| 2a | lem:perkey, fixed key: endpoint/tail sums | `perkey_fixed` | 4 ≤ q, entries in [−B,B], m·B ≤ h | CHECKED |
| 2b | lem:perkey, unconditional i.i.d. key law (no symmetry) | `perkey_uncond` | atoms in [−B,B], m·B ≤ h | CHECKED |
| 2c | lem:perkey, symmetric law: (α₊+α₋)·J[S=L] + 2·J[S>L] (scaled) | `perkey_uncond_sym`, `keys_sym`, `exchangeable`, `jmass_sym` | + `SymLaw d` (explicit hypothesis) | CHECKED |
| 3a | thm:nonzero: branch disjointness | `branch_disjoint` | entries in [−B,B], m·B < L + L₋ | CHECKED |
| 3b | exchangeability Σ⁻ ~ Σ⁺ | `exchangeable` | `SymLaw d` | CHECKED |
| 3c | ternary: #{+1} is binomial (weighted identity) | `pmass_tern` | tern w₋ w₀ w₊ (any naturals) | CHECKED (weighted identity) |
| 3d | ternary: W[D] = binomial tails at L and L₋ | `nonzero_ternary` | 4 ≤ q, 0<a<b, symmetric tern w w₀ w, m < L + L₋ | CHECKED (weighted identity; sampling claim not made) |
| 3e | q = 8, m = 4 overlap counterexample retained | `overlap_counterexample_q8` | concrete | CHECKED (decide) |
| 4a | coefficients defined independently as the Cauchy product of (a+(b−a)z)^P((b−a)+az)^N, denominator b^(P+N) | `H0`, `Hco` (recursive in P then N), `Hco_N_succ` | none | CHECKED (definition; not defined as the DFR) |
| 4b | omitted-positive/selected-negative count distribution; zero coordinates cancel as b^Z | `cnt_dist`, `maskSum_tern` | a ≤ b, σ = ±1, Tern e | CHECKED |
| 4c | positive branch, doubled α weights | `propH_pos` | 4 ≤ q, 0<a<b, Tern e, m ≤ h, m < L+L₋, P ≥ L | CHECKED |
| 4d | negative branch, incl. q ≡ 1 (mod 4) with α₋ = 0 | `propH_neg` (threshold index N − L; for q ≡ 1 the term a2m = 0 removes the endpoint, so the effective threshold is L+1 = L₋), `a2m_zero_of_Lm` | same, N ≥ L₋ | CHECKED |
| 4e | zero branch | `propH_zero` | P < L, N < L₋ | CHECKED |
| 4f | ρ = 1/2, q ≡ 2 (mod 4): printed binomial formula, incl. m = 0, empty sums, zero coordinates | `Hco_half`, `propH_half_q2_pos`, `propH_half_q2_neg`, `delta_minus_J` | q % 4 = 2, m ≤ h, m < L+L₋ | CHECKED |
| 4g | q = 8, m = 2 counterexample with α = 1/2 | `propH_counterexample_q8` | concrete | CHECKED (decide) |
| 5a | real ρ ∈ (0,1) | — | — | OPEN in Lean; ordinary proof sketch in SEMANTIC_BRIDGE_OBLIGATIONS.md [30.26] |
| 5b | SB2 sampler modelling | — | — | OPEN (unchanged) |
| 5c | SB3(i) modular Regev correspondence on well-formed dimensions | — | — | OPEN (unchanged) |
| 5d | Mathlib | — | — | not added; isolated pinned prototype only proposed |
| T | exact rational enumeration P2/P3 + negative controls | `gate_d/p2p3_enumeration.py` | — | TEST ONLY: 0 failures, 4/4 negative controls detected, exit 0 |

Not started (by instruction): formal T2–T5. Human understanding and independent mathematical review: pending.
