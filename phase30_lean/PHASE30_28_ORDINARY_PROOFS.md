# Phase 30.28: ordinary proofs of the real-exponent and asymptotic parts of T4, T5 and P5'

Status of everything in this file: **ORDINARY**. These are written proofs by an AI, not reviewed by a human, and they are not Lean theorems. Each quantitative finite input is a kernel-checked Lean statement, named in brackets, e.g. [`class_pos`]. The rest is elementary real analysis: real powers x^ν, limits, and O-terms in m → ∞ with all other parameters fixed. **Formal real limits remain OPEN** (Mathlib is not available in this environment; this was assessed in 30.27 and not re-attempted). Tests are cited only as tests.

## 0. Addendum to 30.27 (cor:growing exposition)

**Δ = Δ(m) → ∞ with Δ²/m → 0.** The standing hypothesis m ≤ h holds eventually:
* L = m − Δ and h ≥ 2L − 1 give h − m ≥ L − 1 − Δ = m − 2Δ − 1.
* Since Δ = o(√m), we have 2Δ + 1 ≤ m for large m, so m ≤ h.
* Likewise m < L + L₋, because L₋ ≥ L > Δ.

**The conditional law also tends to 0 in probability.** This follows from the TV bound [`T2b`] and from the comparison law A(1−ρ)^{N_Δ} → 0 in probability. For every η > 0: Pr[W_m > η | D] ≤ Pr[A(1−ρ)^{N_Δ} > η] + d_TV → 0.

The comparison uses the direct mixture bound of [`T2b`], not a continuity property of TV for moving atomic supports.

## 1. T4 (thm:moments): real ν > 0, fixed Δ ≥ 1, fixed residue class, fixed p ∈ (0,1], ρ ∈ (0,1)

### Classes

**Positive classes.** C_{i,n} = {P = L+i, N = n}, with 0 ≤ i ≤ Δ and 0 ≤ n ≤ Δ − i.

**Mirror classes.**
* If α₋ > 0: {N = L+i, P = n}.
* If α₋ = 0: {N = L+i, P = n}, with 1 ≤ i ≤ Δ.

**W_m is constant on each class.** For ternary keys the DFR depends only on the counts [`propH_pos`, `propH_neg`]. Hence
E[W_m^ν | D] = Σ_classes Pr[C | D]·W_C^ν exactly, for every real ν > 0.

**Class masses.**
* W[P = L+i, N = n] is given by [`joint_PL`, `cmass_closed`].
* The class probability satisfies Pr[P = L+i | D] = t_{Δ−i}/Pr[D] [`gP_closed`].
* Using t_{j−1}/t_j = j a/((m−j+1) b) exactly [`gP_ratio`, `gP_first`] and σt_Δ ≤ Pr[D] ≤ σt_Δ(1+ε)/(1−ε) [`finite_b`], we get Pr[P = L+i | D] = Θ(m^{−i}).
* The same holds for every fixed n with positive mass. When p = 1, the classes with zeros have mass 0 and are absent.

### Values on the classes

* **Positive class** [`class_pos`, `class_pos_lb`, `class_pos_ub`, `rising_binom`, `fct_binom_le`]:
  W_m = α₊(1−ρ)^{i+n} C(L+i,i) + R, with 0 ≤ R ≤ (L+i)^{i−1}·K and K independent of L.
  * Since C(L+i,i) = (L+1)⋯(L+i)/i!, this gives W_m = α₊(1−ρ)^{i+n}·L^i/i!·(1 + O(1/L)).
  * For i = 0, R = 0 and W_m = α₊(1−ρ)^n exactly.
* **Mirror class with α₋ = 0** [`class_neg0`]:
  W_m = ρ(1−ρ)^{i−1+n} C(L+i,i−1) + O(L^{i−2}) = ρ(1−ρ)^{i−1+n}·L^{i−1}/(i−1)!·(1 + O(1/L)).
  * This has degree i−1 and coefficient ρ(1−ρ)^{i−1+n}/(i−1)!.
* **Mirror class with α₋ > 0:** same as the positive class, with α₋ in place of α₊.

Class i therefore contributes Θ(m^{−i})·Θ(m^{νi}) = Θ(m^{(ν−1)i}) to E[W_m^ν | D]. The mirror classes with α₋ = 0 contribute Θ(m^{−i+ν(i−1)}) = Θ(m^{(ν−1)i−ν}).

### Case ν < 1

* Class i = 0 is the event G. On it, the law of W_m given G is exactly the law of W [`T2a`]. Hence
  E[W_m^ν 1_G | D] = Pr[G|D]·E W^ν, with Pr[G|D] = 1 − O(1/m) [`T2b`].
* The reference moment is E W^ν = E A^ν·E(1−ρ)^{νN_Δ} = E A^ν (1 − θ + θ(1−ρ)^ν)^Δ. This is the binomial theorem applied term by term; for integer ν = j it is [`ref_moment`].
* Classes i ≥ 1 contribute O(m^{(ν−1)i}) ≤ O(m^{ν−1}).
* α₋ = 0 mirror classes contribute O(m^{(ν−1)i−ν}) ≤ O(m^{−1}).

Hence E[W_m^ν | D] = E W^ν + O(m^{ν−1}). The error O(m^{ν−1}) dominates the O(1/m) correction from Pr[G|D].

### Case ν = 1

This is T3 (30.27: [`T3_exact`, `finite_c`] and the ordinary squeeze).

### Case ν > 1

**The dominant class is i = Δ.** Since i + n ≤ Δ, this class has n = 0, i.e. P = m. Then:
* Pr[P = m | D] = a^m/Pr[D] = a^m/(σ C(m,Δ) a^{m−Δ} b^Δ)·(1 + O(1/m)) = θ^Δ/(σ C(m,Δ))·(1 + O(1/m)).
* W_m = α₊ C(m,Δ)(1−ρ)^Δ (1 + O(1/m)).
* The contribution is therefore α₊^ν θ^Δ (1−ρ)^{νΔ} C(m,Δ)^{ν−1}/σ·(1 + o(1)).

**The mirror class (α₋ > 0)** adds the same expression with α₋. Together, with C(m,Δ) = m^Δ/Δ!·(1 + O(1/m)):

> E[W_m^ν | D] = C_ν m^{(ν−1)Δ}(1 + o(1)), where C_ν = E A^ν·θ^Δ(1−ρ)^{νΔ}/(Δ!)^{ν−1}.

**Every other class is negligible.**
* Classes with i < Δ have exponent (ν−1)i < (ν−1)Δ.
* α₋ = 0 mirror classes have exponent at most (ν−1)Δ − ν.

All moments of order ν > 1 diverge. The unconditional scaling is E[DFR(e)^ν] = ρ^{νL} Pr[D] E[W_m^ν | D]; for integer orders this is [`scaling_identity`].

### Case Δ = 0

On D, W_m = A exactly, so every moment equals E A^ν. For integer ν this is [`mom_Delta0`, `T2_Delta0`].

## 2. T5 (thm:generalB) and P5' (prop:weak)

**Setting.** B ≥ 2 and Δ ≥ 0 are fixed; mB = L + Δ; the residue class is fixed; m ≤ h and mB < L + L₋ hold eventually. The scaling is W_m = DFR/ρ^m. The atom law is symmetric with support in [−B,B].

**Two notations for the weights.** In this section χ(v) denotes the atom probabilities. In the Lean lemmas `wAt`, the same quantities appear as natural weights:
* χ(B) is `wAt d B`;
* χ(B−1) is `wAt (lawNot d B) (B−1)`.

None of the Lean lemmas uses the full-support hypothesis.

### Patterns

[`deficit_ge_one`, `deficit_eq_one_iff`, `t_le_defi`, `posSum_add_defi`, `posD_iff`, `D_iff_budget`, `pattern_mass`]

* **Positive side.** D⁺ = {δ ≤ Δ}.
* **Negative side.** D⁻ = {δ⁻ + (L₋ − L) ≤ Δ}; the budget is Δ − 1 when α₋ = 0.
* **The two sides are disjoint:** mB < L + L₋ (branch disjointness).
* **Pattern masses.** A key with t non-B coordinates has mass C(m,t)·χ(B)^{m−t}·Q, where Q is the mass of the ordered t-tuple under the non-B law.
* **Finitely many patterns.** Since t ≤ δ ≤ Δ, the patterns form a finite set that does not depend on m. Patterns whose values lie outside the support have Q = 0 and are absent; this is the P5' point (1).

### T5(a)

Pr[D] = σ C(m,Δ) χ(B)^{m−Δ} χ(B−1)^Δ (1 + O(1/m)).

* On D⁺, t = Δ forces δ = t = Δ, i.e. all non-B coordinates equal B − 1. The mass of these keys is C(m,Δ)χ(B)^{m−Δ}χ(B−1)^Δ [`dominant_mass`].
* All other patterns have t ≤ Δ − 1. Their relative weight is C(m,t)/C(m,Δ) = O(m^{t−Δ}) = O(1/m).
* **Mirror side.**
  * If α₋ > 0 it is the same by symmetry, which gives σ = 2.
  * If α₋ = 0 its budget is Δ − 1, so every mirror pattern has t ≤ Δ − 1 and is O(1/m) relative; σ = 1.

Positivity of the leading mass needs only χ(B), χ(B−1) > 0 (P5' point (4)). The mass of D is lower-bounded by σ times this quantity; this is also tested.

### T5(b)

* **Dominant keys** (all coordinates in {B−1, B}, exactly Δ of them equal to B−1) have W_m = α₊ exactly [`dominant_exact`]. Their mirror images have W_m = α₋ when α₋ > 0.
* **Mixture bound.** These keys carry conditional mass 1 − O(1/m), and the conditional law on them is exactly that of A. The mixture bound (the argument of [`tv_mixture_le`]) then gives d_TV(L(W_m | D), L(A)) ≤ Pr[non-dominant | D] = O(1/m).

### T5(c): moments of real order ν > 0

**Contribution of one pattern.**
* By [`DFRpos_decomp`],
  W_m = Σ_{K ≤ m−t} C(m−t,K)·((1−ρ)/ρ)^K·ρ^{−t}·g_K(π)/(2 s^t),
  where g_K depends only on (π, Δ, B, K) and not on m.
* g_K = 0 for K > κ_π = ⌊(Δ−δ)/B⌋ [`gk_vanish`].
* g_{κ_π} > 0 [`gk_top_pos`], which needs m − t ≥ κ_π (true eventually).
* Hence W_m = Θ(m^{κ_π}) on the pattern. Its conditional probability is Θ(m^{t−Δ}), by (a) and [`pattern_mass`].
* So the pattern contributes Θ(m^{t + νκ_π − Δ}).

**Exponent analysis.** The exponent t + νκ_π, compared with Δ, is the real-ν version of [`expo_le`, `expo_lt_max_iff`, `expo_crit_max_iff`, `expo_super_max_iff`]. Those lemmas are proved for integer j. The real case uses the same three inequalities:
* B·κ ≤ Δ − δ;
* κ ≤ ⌊Δ/B⌋;
* νκ < Bκ when ν < B and κ ≥ 1.

The regimes are then as follows.
* **ν < B, or Δ < B.** The maximal exponent Δ is attained only at t = Δ (the dominant pattern, κ = 0). Every other pattern has a strictly smaller exponent, and there are finitely many patterns. Hence E[W_m^ν | D] → E A^ν. In particular the mean converges for every B ≥ 2.
* **ν = B ≤ Δ.**
  * **Maximisers.** The maximal exponent Δ is attained exactly by the patterns with δ = t and B ∣ (Δ − t). Correction A2 [`a2_eq_iff`, `a2_counterexample`] matters here: equality of the floors does not force δ = t in general, but the maximal exponent does, through d mod B = 0. Writing t = Δ − kB with 0 ≤ k ≤ k* = ⌊Δ/B⌋, these are the all-(B−1) patterns.
  * **Top coefficient** [`gk_allBm1`]. For the pattern with t = Δ − kB it is g_k = 2α₊ r^t. The only leading event selects every (B−1)-coordinate and leaves exactly k B-coordinates unselected. Omitting any (B−1)-coordinate makes S < L. So W_m ∼ α₊ C(m,k)((1−ρ)/ρ)^k.
  * **Contribution of pattern k.**
    [C(m,Δ−kB)/C(m,Δ)]·(χ(B)/χ(B−1))^{kB}·α₊^B·C(m,k)^B((1−ρ)/ρ)^{kB} → α₊^B·Δ!/((Δ−kB)!(k!)^B)·λ^{kB}, where λ = χ(B)(1−ρ)/(χ(B−1)ρ).
  * **Limit.** Adding the mirror (α₋ > 0) and dividing by σ gives
    E[W_m^B | D] → E A^B Σ_{k=0}^{k*} Δ!/((Δ−kB)!(k!)^B) λ^{kB}.
    The k = 1 term is positive because Δ ≥ B, so the limit is strictly larger than E A^B.
* **ν > B and Δ ≥ B.** The unique maximiser is t = δ = Δ − k*B, with exponent Δ + k*(ν−B) [`expo_super_max_iff`]. This gives
  E[W_m^ν | D] ∼ E A^ν·Δ!/((Δ−k*B)!(k*!)^ν)·(χ(B)/χ(B−1))^{k*B}((1−ρ)/ρ)^{k*ν}·m^{k*(ν−B)} → ∞.
* **α₋ = 0 mirror.** Every exponent is strictly lower [`expo_mirror_lt`, `gk_vanish0`, `gk_top_pos0`], so the mirror is negligible.

### P5'

Every Lean lemma used above is stated for an arbitrary weight list, so support enters only through masses:
* A pattern outside the support has mass 0. It cannot be a maximiser, because the maximisers are all-(B−1) patterns, which are present when χ(B), χ(B−1) > 0.
* The constants are sums over those patterns only, so they are unchanged.

Hence (a)–(c) hold under χ(B), χ(B−1) > 0, symmetry, and support in [−B,B]. Absent patterns are 0, not Θ(positive). Sparse laws may approach the ν = B limit non-monotonically; this is not a contradiction, and tests never establish the limit.

## 3. What remains open or outside this file

* Formal real limits and real powers: OPEN in Lean.
* Real-ν versions of the exponent lemmas: ORDINARY (identical arithmetic).
* T5 (a)/(b)/(c) as limit statements: ORDINARY. Their finite ingredients are FORMAL.
* Also open or limited:
  * L2;
  * SB1–SB3;
  * F08/F09;
  * EasyCrypt;
  * literature and novelty;
  * human understanding and independent review: pending.
