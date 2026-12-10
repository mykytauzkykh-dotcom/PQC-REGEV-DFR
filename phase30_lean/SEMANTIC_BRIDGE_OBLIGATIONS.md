# SEMANTIC_BRIDGE_OBLIGATIONS — scoped gate for A24-03 (Phase 30.25)

Scope: the six items named in CLAUDE_PHASE30_25_PROMPT.md, step 4. Lean results are in `Phase30Formal/SemanticBridge.lean`
(new module; no baseline definition changed; the new definitions are frozen in `FrozenSpec.lean`, the statements restated in
`Acceptance.lean`). Status words: **CHECKED** (Lean kernel, standard axioms only, environment audit), **PARTIAL**,
**OPEN** (not discharged). Written by Claude (AI). This is not a human review; no claim is made about the author's
understanding or about human validation.

| ID | Obligation | What is proved in Lean | What stays open | Status |
|---|---|---|---|---|
| SB1 | T1-M for **real** Bernoulli ρ ∈ (0,1): every selection has positive probability | `T1M_any_positive_weights`: for **any** weight function `wt : List Bool → ℕ` that is positive on every mask of length m, `0 < Σ_masks wt·f2 ⇔ U ≥ L ∨ V ≥ L₋`. Hence the criterion depends only on positivity of the mask weights. | The statement with ρ ∈ ℝ: Lean core has no real numbers (Mathlib not used). The step "ρ^{\|I\|}(1−ρ)^{m−\|I\|} > 0 for real ρ ∈ (0,1)" and "a real sum of nonnegative terms is positive iff some term is" are standard but not formalised here. | **PARTIAL** (combinatorial core CHECKED; real-ρ statement OPEN) |
| SB2 | Finite weighted expectation = E_r f(S) for i.i.d. Bernoulli(ρ) selections | `weight_eq_pow`: weight = a^{#1}(b−a)^{#0} (the Bernoulli(a/b) mass times bᵐ); `weight_append`: product structure; `marginal_true`/`marginal_false`: first-coordinate marginals a·bⁿ, (b−a)·bⁿ; with `weight_total` (Σ = bᵐ) and `f2 = 2f`, DFR = DFRnum/(2bᵐ) = Σ_I ρ^{\|I\|}(1−ρ)^{m−\|I\|} f(S_I) is arithmetic. | That the scheme's selection vector r *is* i.i.d. Bernoulli(ρ), and the same identification for the key law (i.i.d. χ, `keys`): modelling assumptions about the sampler, not Lean theorems. Real ρ: see SB1. | **PARTIAL** (finite rational correspondence CHECKED; sampler modelling OPEN) |
| SB3 | Scheme noise identity (decryption depends only on S = Σ r_i e_i) | Integer model of one-bit Regev: rows (a_i, e_i), b_i = ⟨a_i,s⟩ + e_i, u = Σ_{r_i=1} a_i, v = Σ_{r_i=1} b_i + μh. `regev_noise_identity`: v − ⟨u,s⟩ = μh + Σ_{r_i=1} e_i exactly (any s, any vector length n for the a_i). `dec_congr`: decoding is invariant under reduction mod q. `f2_eq_regev_failures`: f2(S) = [decryption of μ=0 fails] + [decryption of μ=1 fails] for the reduced residue. | (i) That this integer model is the scheme of the manuscript (Phase 29.3, Thm 3) — requires a human comparison; (ii) the distributions of a_i (uniform), s, e (χ), r (Bernoulli) and their independence; (iii) any statement about ML-KEM or security. F03 therefore moves from OPEN to PARTIAL, not to done. | **PARTIAL** (algebraic identity CHECKED) |
| SB4 | L = ⌈h/2⌉ (stated in rev. 3, Setting) | `L_eq_ceil_half_h`: `L q = (h q + 1) / 2` for every integer q (Euclidean division; equals ⌈h/2⌉ for h ≥ 0). | — | **CHECKED** |
| SB5 | Explicit counterexample: the step form is false beyond \|s\| ≤ h | `step_form_fails_beyond_h`: q = 4 (h = 2), s = 3: f2 = 1, step formula `stepRHS 4 3` = 2. `step_form_rhs` restates Lemma 1 with the named RHS. | — | **CHECKED** |
| SB6 | m = 0 extension (rev. 3's T1-M assumes m ≥ 1) | `T1M_m0`: for q ≥ 4, DFRnum(q,a,b,[]) = 0, U = V = 0 < L ≤ L₋, so both sides of T1-M are false and the Lean T1-M (which includes m = 0) is consistent with the empty key. | Whether the manuscript should mention m = 0 is an editorial question for the author. | **CHECKED** |

## What this gate does not do
* No T2–T5, P2, P3, L2, F04c, F07, F08–F09, C03 work (by instruction: not before this scoped gate is accepted).
* No claim that the Lean model equals the manuscript's scheme: SB3(i), SPEC_COMPARISON_REV3.md and human review (H0–H5,
  C08) remain the anchors.
* No journal submission, publication readiness, novelty or security claim.

## [30.26] SB1: ordinary (paper) proof for real ρ — recorded separately, NOT a Lean theorem

Claim. For real ρ ∈ (0,1), fixed key e and DFR(e) = Σ_I ρ^{|I|}(1−ρ)^{m−|I|} f(S_I): DFR(e) > 0 ⇔ some selection I has f(S_I) > 0;
and every identity of PerKey.lean / PropH.lean holds with ρ in place of a/b.

Proof sketch (AI-written, unreviewed). (1) Each weight ρ^{|I|}(1−ρ)^{m−|I|} is a product of positive reals, hence > 0; f ≥ 0, so a finite sum of
nonnegative terms is 0 iff every term is 0. The combinatorial side is `T1M_any_positive_weights` and the fixed-bit criteria of PerKey.lean.
(2) The identities proved in Lean are polynomial identities in a, b with b > 0 after dividing by b^m: both sides are polynomials in
ρ = a/b of degree ≤ m (the Lean Nat statements fix them at the infinitely many rational points a/b ∈ (0,1)), and two real polynomials that agree on
infinitely many points are equal; so the identity holds for every real ρ. Step (2) is the standard polynomial-identity argument; it is not
formalised (no Mathlib, no ℝ).

Status: P26-R1 remains OPEN in Lean. An isolated, pinned Mathlib prototype (separate lake project, not a dependency of phase30_lean) could
formalise (1)–(2); it is proposed only and was NOT added.

The modular Regev correspondence on well-formed dimensions (SB3(i)) and the sampler modelling (SB2) remain separate OPEN obligations.

## [30.29] Update (history above unchanged)
* **SB2**: finite idealised product space proved in `Reconcile.lean` (`EXP_one`, `EXP_factor`, `EXP_fail`, `EXP_fail_modular`, `EXP_pub_modular`, `weight_half`). Correspondence with an actual RNG/sampler/runtime remains a modelling assumption (OPEN).
* **SB3(i)**: explicit modular scheme with enforced dimensions in `ModRegev.lean` (`WF`, `modRes_eq`, `decMod_eq`, `failMod_bits`, `failMod_f2`, `DFRnum_modular`). The identification with the manuscript's scheme was compared by the AI (manuscript l. 62–104); human comparison pending.
* **SB1**: unchanged (real rho ORDINARY; see also PHASE30_29_ERRATA_AND_REAL_BRIDGE.md §3).
* Details and the F01–F07 mapping: PHASE30_29_SCHEME_BRIDGE.md.

