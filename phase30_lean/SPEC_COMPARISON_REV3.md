# SPEC_COMPARISON_REV3 — Lean definitions and statements vs revision 3 (A24-03)

Source text: `phase30_closure/proofs_body_revised.tex` (pinned in `acceptance/ACCEPTANCE_MANIFEST.sha256`), section
"Setting and notation", Lemma `lem:step`, Theorem `thm:T1M`, Corollary `cor:P0`. Lean: `Phase30Formal/*.lean`, with
the literal definition bodies frozen in `FrozenSpec.lean`. The comparison below was made by Claude (an AI) by reading both
texts; elaboration of `Acceptance.lean` / `FrozenSpec.lean` checks only that the Lean objects are the displayed formulas,
**not** that they mean what the manuscript means. **Human review (H0–H5, C08) is pending**; nothing here is a human check.

Verdicts: **MATCH** (same object), **ENCODING** (same object in a different representation, conversion stated),
**BROADER** (Lean proves more), **NARROWER** (Lean proves less), **NOT FORMALISED**.

| # | Revision 3 (TeX) | Lean | Verdict and comment |
|---|---|---|---|
| 1 | Fix $q\ge4$ | hypothesis `4 ≤ q` (q : Int) in every main theorem | MATCH. Definitions are total in q; only theorems assume q ≥ 4. |
| 2 | $h=\lfloor q/2\rfloor$ | `h q = q / 2` (Int, Euclidean division) | MATCH for q > 0 (Euclidean = floor). |
| 3 | $\lvert d\rvert_q$ (distance to $q\mathbb Z$) | `cyc q x = min (x % q) (q - x % q)` | MATCH: x % q ∈ [0,q) for q > 0, so this is the distance from x to the nearest multiple of q (for x % q = 0 it is min(0,q) = 0). |
| 4 | $\mathrm{Dec}_q(d)=0$ iff $\lvert d\rvert_q<\lvert d-h\rvert_q$, ties decoded as 1 | `dec q d = if cyc q d < cyc q (d - h q) then 0 else 1` | MATCH, tie → 1 (strict `<`). Pinned values: dec 4 1 = 1 (tie), dec 6 3 = 1 (FrozenSpec). Negative control S2 (`≤`) is rejected. |
| 5 | $f(s)=\tfrac12[\mathrm{Dec}_q(s)\ne0]+\tfrac12[\mathrm{Dec}_q(s+h)\ne1]$ ($\mu$ uniform) | `f2 q s = [dec q s ≠ 0] + [dec q (s+h) ≠ 1]` (Nat) | ENCODING: `f2 = 2f`. |
| 6 | $M^*=\lfloor (q-2)/4\rfloor$, $L=M^*+1=\lceil h/2\rceil$ | `L q = (q - 2) / 4 + 1` | MATCH for q ≥ 2. The identity L = ⌈h/2⌉ is not itself a Lean lemma (not needed by the proofs). Control S4 rejected. |
| 7 | $(\alpha_+,\alpha_-)$ table by $q\bmod4$; $L_-=L+[\alpha_-=0]$ | `a2p`, `a2m` (= 2α±); `Lm q = if q % 4 = 1 then L q + 1 else L q` | ENCODING (doubled weights) + MATCH: α₋ = 0 exactly for q ≡ 1. |
| 8 | Lemma `lem:step`: for $\lvert s\rvert\le h$ the step form; false beyond | `step_form` (hypotheses −h ≤ s ≤ h) | MATCH (doubled). The "false in general for |s| > h" remark: the q = 4, s = 3 instance is not a Lean lemma; `counterexample_q4` is the separate T1-M remark. |
| 9 | $e$ i.i.d. law χ, **symmetric**, supp ⊆ [−B,B], χ(B) > 0 | finite atom list `d : List (Nat × Int)`, keys `keys d m`, weight = product | BROADER: no symmetry, no support bound, no χ(B) > 0; duplicates and zero weights allowed. NARROWER: weights are natural numbers, i.e. **rational** probabilities w/W only (Cor. 7 itself assumes rational weights; T1–T5 elsewhere in rev. 3 are for real χ and are not formalised). |
| 10 | $W>0$ (implicit: $w/W$ is a probability) | `0 < total d` hypothesis of `P0`, `cor7_P0`, `P0_eq_rect` | MATCH. Numerator theorems (`exact_P0_num`, `cor7_P0num`, `cor7_printed`) hold even for W = 0. |
| 11 | $r_i$ i.i.d. Bernoulli(ρ), ρ ∈ (0,1) | masks `allMasks m` with weight a per selected, b − a per unselected; `0 < a < b` | NARROWER: ρ = a/b rational only. The identification "DFRnum/(2bᵐ) = E_r f(S)" is the definition of a finite expectation with these weights; it is a **modelling step**, not a Lean theorem about a probability space. |
| 12 | $S=\sum_i r_ie_i$; outcome depends only on S and μ (noise identity, Thm 3 of Phase 29.3) | `maskSum e msk` | Subset sum: MATCH. The noise identity linking S to the Regev scheme is **NOT FORMALISED** (F03). |
| 13 | $\mathrm{DFR}(e)=\mathbb E_r f(S)$ | `DFR q a b hb e = DFRnum/(2bᵐ)` in ℚ≥0 (`NNQ`) | ENCODING (see 11). `DFR_le_one`, `DFR_nonneg`. |
| 14 | T1-M: "Let ρ∈(0,1), q ≥ 4, **m ≥ 1** and e ∈ ℤᵐ arbitrary" | `T1M`, `T1M_core`: any `e : List Int` | BROADER: m = 0 included (then U = V = 0 < L and DFR = 0, both sides false). NARROWER: ρ rational (11). |
| 15 | $c_i$ = representative of $e_i \bmod q$ in [−h,h], $c_i=+h$ when q even and $e_i\equiv h$ | `cent q x = if x % q ≤ h q then x % q else x % q - q` | MATCH: range [0,h] ∪ [h−q+1,−1]; for even q, residue h ↦ +h; for odd q, [−h,h]. Pinned: cent 6 3 = cent 6 (−3) = 3, cent 7 4 = −3 (FrozenSpec). Control S3 (`<`) rejected. |
| 16 | $U=\sum\max(c_i,0)$, $V=\sum\max(-c_i,0)$ | `U q e = posSum (e.map (cent q))`, `V` likewise | MATCH. |
| 17 | DFR(e) > 0 iff U ≥ L or V ≥ L₋ | `0 < DFRnum q a b e ↔ L q ≤ U q e ∨ Lm q ≤ V q e` | MATCH up to encoding (DFR > 0 ⇔ DFRnum > 0 since 2bᵐ > 0); also `T1M_zero_iff`, `DFR_eq_zero_iff`. |
| 18 | "In particular, if \|e_i\| ≤ B ≤ h then … Σ⁺ ≥ L or Σ⁻ ≥ L₋, for every m" | `T1M_small` | MATCH (hypotheses 4 ≤ q, B ≤ h, all \|x\| ≤ B, 0 < a < b). |
| 19 | Counterexample q = 4, e = (4) | `counterexample_q4` | MATCH (combinatorial form: no failing selection, posSum = 4 ≥ L = 1). |
| 20 | Cor. 7: reduced law w(v)/W of c; $A(z)=\sum_{v>0}w(v)z^v$, $C(z)=\sum_{v<0}w(v)z^{-v}$ | `Aco q d k`, `Cco q d k`, `w0 q d` aggregating atoms by `cent`; `A_coef_reduced`, `C_coef_reduced`, `w0_reduced` | MATCH: [zᵏ]A = Σ weights of atoms with cent = k > 0, etc.; duplicates/zero weights aggregate. |
| 21 | $a_i=\sum_{k<L}[z^k]A(z)^i$, $b_j=\sum_{k<L_-}[z^k]C(z)^j$ | `rsum (L q).toNat (pA q d i)`, `rsum (Lm q).toNat (pC q d j)`; `pA i k = [zᵏ]Aⁱ` by the product recursion | MATCH. `pA` is the standard definition of power coefficients (Cauchy product); no separate polynomial library is used. |
| 22 | $\Pr_e[\mathrm{DFR}(e)=0]=W^{-m}\sum_{i+j\le m}\binom mi\binom{m-i}j a_ib_jw(0)^{m-i-j}$ | `cor7_P0`: `P0 … = NNQ.mk (cor7rhs q d (L q).toNat (Lm q).toNat) (total d ^ m) _`; `cor7rhs = Σ_{i≤m} Σ_{j≤m−i} binom m i * binom (m−i) j * a_i * b_j * w0^(m−i−j)` | MATCH as an identity of rational numbers, for q ≥ 4, 0 < a < b, every m ≥ 0, W > 0, no mB ≤ h. `binom` = Pascal recursion (C(n,k) = 0 for k > n proved); 0⁰ = 1 (Nat), the convention needed when w(0) = 0 and i + j = m. Hypotheses of rev. 3 (symmetric, bounded, χ(B) > 0) are a special case. |
| 23 | Pr_e[DFR(e) = 0] — probability over i.i.d. keys | `P0 = P0num / Wᵐ`, `P0num = sumK (keys d m) [DFRnum = 0]` | ENCODING of a finite expectation (as in 11); `keys_total` (Σ weights = Wᵐ), m = 0 is one empty key of weight 1. |
| 24 | Pr[D] = 1 − P0; inclusion–exclusion | `PrD_add_P0`, `inclusion_exclusion` | MATCH (finite weighted form). |
| 25 | Probability formulas of T1/L2/P2/P3, limit laws T2–T5, P5′, P6/C7 | — | NOT FORMALISED. |

## Residual differences that a human reviewer should look at
1. Rows 9, 11, 14: Lean is stated for **rational** χ and ρ; revision 3 states T1-M for real ρ ∈ (0,1). The real-ρ case follows
   mathematically (positivity of every subset weight is all that is used) but is not a Lean theorem.
2. Rows 11, 12, 23: the bridge "finite weighted sum = expectation of the scheme's random variables" and the noise identity are
   modelling steps outside Lean (F03, F05, F06 remain PARTIAL/OPEN).
3. Row 6: L = ⌈h/2⌉ (stated in TeX) is not a Lean lemma; Lean uses ⌊(q−2)/4⌋ + 1 only.
4. Row 8: the "false beyond |s| ≤ h" example is not a Lean lemma.
5. Row 14: Lean includes m = 0, which revision 3 excludes from T1-M; this is an extension, not a conflict.

## Semantic drift controls (logs/negative_controls_30_24/)
Definition bodies (including the noise laws `cbd`, `unif`, `sparse2`) are frozen by `rfl` in `FrozenSpec.lean`; `FrozenSpec.lean`,
`Acceptance.lean` and the TeX source are pinned in the external manifest.
* S1–S6 (ISOLATED): one definition body changed (weight swap, decoder tie `≤`, centring tie `<`, threshold L, m = 0 key weight,
  sparse law {−2,0,2} → {−1,0,1}), statements untouched: all rejected (stage in the table; S6 is caught only by FrozenSpec,
  because every proof still compiles).
* A3: coordinated weight swap + FrozenSpec + manifest, published hash kept: rejected by the manifest anchor.
* A4 (residual, INFO): the coordinated sparse-law drift + FrozenSpec + manifest **with the published hash replaced as well** is
  ACCEPTED (exit 0). A consistent but different specification whose proofs still compile cannot be detected by any internal
  check; the out-of-band manifest hash and this comparison (to be confirmed by a human) are the trust anchors.
* A5: the same drift with the published hash kept: rejected.
