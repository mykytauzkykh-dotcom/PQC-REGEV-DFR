# Editorial copy; original 30.29 source remains frozen.

# Phase 30.29 — L2 reconciliation, errata to the 30.28 ordinary proofs, and the ordinary bridge to real ρ and real χ

Date: 2026-12-10. Status words: **FORMAL** = Lean 4.15 core theorem (kernel-checked in this archive, axioms ⊆ {propext,
Classical.choice, Quot.sound}); **ORDINARY** = written proof by an AI, not reviewed by a human; **TEST** = computation, never
a proof; **OPEN** = not done. History is not rewritten: `PHASE30_28_ORDINARY_PROOFS.md` stays byte-for-byte as in the
30.28 anchor; the corrections below supersede the listed sentences.

## 1. L2 = lem:perkey: exact mapping (item A1)

**Source.** `RESEARCH_MANUSCRIPT_REVISED.tex` l. 128–136 (= `RIGOROUS_PROOFS_REVISED.tex` l. 87, `proofs_body_revised.tex`
l. 73), verbatim: *If mB ≤ h then for every e ∈ [−B,B]^m, DFR(e) = α₊Pr[S=L] + Pr[S>L] + α₋Pr[S=−L] + Pr[S<−L], where S has
its law conditional on e (only r random). In particular, for the unconditional S (both e and r random), which is symmetric,
DFR = E_e DFR(e) = (α₊+α₋)Pr[S=L] + 2Pr[S>L].*

**Finite rational version (ρ = a/b, 0 < a < b; key law: finite weight list d, total W = Σ weights).**

| Manuscript object | Lean object | Relation |
|---|---|---|
| α₊, α₋ | `a2p q`, `a2m q` (Defs) | α± = a2p/2, a2m/2 (L1 table, `step_form`) |
| Pr[S ∈ E \| e] | `wmass a b e E` | = wmass / b^m; b^m > 0 (`denom_pow_pos`) |
| Pr[S ∈ E] (e and r random) | `jmass a b d m E` | = jmass / (b^m W^m); W > 0 needed (`L2_denoms_pos`) |
| normalisation | `wmass_add_compl`, `jmass_add_compl` (**new, 30.29**) | P[E] + P[not E] = 1, i.e. masses add to b^m and b^m W^m |
| DFR(e) | `DFR q a b hb e` = `DFRnum / (2 b^m)` (Rational) | denominator 2b^m > 0 (`dfr_den_pos`) |
| E_e DFR(e) | `sumK (keys d m) DFRnum / (2 b^m W^m)` | `L2_denoms_pos` |
| fixed-key identity | `perkey_fixed` (30.26): DFRnum = a2p·w[S=L] + 2w[S>L] + a2m·w[S=−L] + 2w[S<−L], hyp. e ∈ [−B,B]^m, \|e\|·B ≤ h | dividing by 2b^m gives the printed identity term by term |
| unconditional identity | `perkey_uncond` (no symmetry) and `perkey_uncond_sym` (hyp. `SymLaw d`): Σ_k w_k DFRnum = (a2p+a2m)J[S=L] + 4J[S>L] | dividing by 2b^mW^m gives (α₊+α₋)P[S=L] + 2P[S>L] |

Nothing mathematical was missing: the two printed identities are the Lean identities multiplied by the positive denominators
2b^m and 2b^mW^m. 30.29 adds the normalisation lemmas so that "probability" in the printed statement is the normalised mass.
The finite rational row **L2 is CHECKED (FORMAL, rational ρ, finite weight list, hypotheses atoms in [−B,B], mB ≤ h, W > 0;
symmetric form additionally `SymLaw d`)**. No new duplicate theorem was written. Note that the printed proof's remark
"symmetric" is a hypothesis of the second identity; `perkey_uncond` shows the non-symmetric form also holds.

**Real ρ and real key probabilities (ORDINARY, separate).** Both identities are finite sums of products. For a real
ρ ∈ (0,1) and real probabilities χ(v) ≥ 0 with Σχ = 1, the pointwise identity f2(s) = 2α₊[s=L] + 2[s>L] + 2α₋[s=−L] +
2[s<−L] for |s| ≤ h (`step_form`, `f2_four`) is multiplied by the real weight ρ^{|r|}(1−ρ)^{m−|r|}·Πχ(e_i) and summed; no
limit is involved. Alternatively: for fixed m both sides are polynomials in (ρ, χ(−B), …, χ(B)) that agree on all rational
points (Lean), hence identically. Positivity of the denominators is not needed for reals (probabilities are already
normalised). This is ORDINARY; a Lean real version is OPEN (no Mathlib).

## 2. Errata to `PHASE30_28_ORDINARY_PROOFS.md` (item A2)

| Location in 30.28 file | 30.28 text | Correction (supersedes) | Support |
|---|---|---|---|
| §2 "Setting" | "m ≤ h and mB < L + L₋ hold eventually" | **mB ≤ h** (not m ≤ h) and mB < L + L₋ hold eventually. With mB = L + Δ and q ∈ {4L−2, 4L−1, 4L, 4L+1} (exactly the moduli with level L): h ≥ 2L−1, so h − mB ≥ mB − 2Δ − 1 always; mB ≤ h as soon as Δ ≤ L−1; L₋ ≥ L, so mB < L + L₋ as soon as Δ < L. For fixed Δ both hold for all large m (L = mB − Δ → ∞). | FORMAL `T5_setting`, `T5_residues` (new) |
| §2 "Two notations" | "χ(B) is `wAt d B`; χ(B−1) is `wAt (lawNot d B) (B−1)`" | **χ(v) = wAt d v / total d** with total d > 0. In `pattern_mass`/`dominant_mass` the non-B coordinates are drawn from `lawNot d B` (d without the atom B); since B−1 ≠ B, `wAt (lawNot d B) (B−1) = wAt d (B−1)`, so the dominant mass divided by total^m is C(m,Δ)χ(B)^{m−Δ}χ(B−1)^Δ. Standing assumptions stated explicitly: total > 0; symmetric law (`SymLaw`) for σ = 2 and the mirror; selector ρ = r/s with 0 < r < s fixed (does not vary with m); endpoint weights α₊ = a2p/2, α₋ = a2m/2 (α₋ = 0 iff q ≡ 1 mod 4, then the mirror threshold is L+1 with weight 1). | definitions `wAt`, `lawNot` (FrozenSpec) |
| §0 (B = 1, cor:growing) | "m ≤ h" | correct as written for B = 1 (there m = mB). | — |
| §1 mirror class, α₋ = 0 | "W_m = ρ(1−ρ)^{i−1+n} C(L+i,i−1) + O(L^{i−2})" | add: for **i = 1 the remainder is exactly 0** (`RemN … 0 = 0`), so W_m = ρ(1−ρ)^n on {N = L+1, P = n}; the O-term only matters for i ≥ 2. | FORMAL `RemN_zero` (new), `class_neg0` |
| §2 T5(c), ν = B | "equality of the floors does not force δ = t in general, but the maximal exponent does, through d mod B = 0" | kept, with the precise statement: for u ≤ d, ⌊(d−u)/B⌋ = ⌊d/B⌋ **iff u ≤ d mod B** (`a2_eq_iff`); the version "equality iff δ = t" is false (`a2_counterexample`: B = 2, π = (0), t = 1, δ = 2). The maximisers of t + B⌊(Δ−δ)/B⌋ = Δ are exactly δ = t and B \| (Δ − t), because B⌊(Δ−δ)/B⌋ ≤ Δ−δ ≤ Δ−t with equality in both places. No generic "equality iff δ = t" is claimed anywhere. | FORMAL `a2_eq_iff`, `expo_crit_max_iff` |

**Printed constants re-derived (ORDINARY check, 30.29).**
* T4, Pr[P = m | D] = θ^Δ/(σC(m,Δ))(1+O(1/m)): with χ(1) = p/2, χ(1)^m/(σC(m,Δ)χ(1)^{m−Δ}(1−χ(1))^Δ) = (p/(2−p))^Δ/(σC) = θ^Δ/(σC). ✓ (In the 30.28 text "a, b" there denote the atom weight of +1 and the weight of its complement, not the selector r, s.)
* T4, C_ν = E A^ν θ^Δ(1−ρ)^{νΔ}/(Δ!)^{ν−1}: the positive and mirror classes give (α₊^ν + α₋^ν)θ^Δ(1−ρ)^{νΔ}C(m,Δ)^{ν−1}/σ and E A^ν = (α₊^ν+α₋^ν)/σ (σ = 2), = α₊^ν (σ = 1). ✓
* T4 mirror coefficient ρ(1−ρ)^{i−1+n}: from `class_neg0`, DFRnum/(2s^mρ^L) with s^m = s^{Z+n+L+i}. ✓
* T5 k-th contribution α₊^B Δ!/((Δ−kB)!(k!)^B)λ^{kB}, λ = χ(B)(1−ρ)/(χ(B−1)ρ): C(m,Δ−kB)/C(m,Δ) ~ m^{−kB}Δ!/(Δ−kB)!, C(m−t,k)^B ~ m^{kB}/(k!)^B, mass ratio (χ(B)/χ(B−1))^{kB}. ✓
* T5, ν > B: exponent Δ + k*(ν−B) and constant Δ!/((Δ−k*B)!(k*!)^ν)(χ(B)/χ(B−1))^{k*B}((1−ρ)/ρ)^{k*ν}. ✓
* These agree with the 30.28 exact tests (`gate_d/t4t5_enumeration.py`) and the supplied phase27/phase28 oracles (TEST).

## 3. Ordinary bridge to real ρ and real χ; review of T2–T5 (item A4)

All statements below are ORDINARY. Lean real analysis is OPEN (Mathlib not available; not re-attempted).

**(i) Exact finite identities.** Every finite statement proved in Lean for natural weights (L2, P3 `prop:H`, T1 finite
parts, T3 exact mean, `pattern_mass`, `dominant_mass`, `dominant_exact`, `DFRpos_decomp`, `scaling_identity`) is an
identity between finite sums of products of weights. Two routes to real parameters: (a) repeat the proof with real
weights — every step is ring arithmetic and reindexing of finite sums, none uses integrality; (b) for fixed m both sides are
polynomials in ρ and in the atom probabilities, equal on all rational points with positive denominators, hence equal as
polynomials. Route (b) is used only for equalities. Normalisation: real probabilities sum to 1, so the denominators
2b^m, b^mW^m become 2 and 1.

**(ii) Finite inequalities.** `finite_a/b/c`, `class_pos_ub` are inequalities between finite sums
with explicit constants. For fixed m each side is a polynomial (or a ratio with positive denominator) in the parameters,
so it is continuous on the open parameter set; a non-strict inequality valid on the dense rational points extends to all
real points. This is the only place continuity is used, and it is continuity of **finitely many fixed scalar
expressions**, not of a law.

**(iii) Total variation with moving atoms.** The law of W_m given D has atoms that move with m (e.g. α₊(1−ρ)^{N}C(L+i,i)).
For T2(a), match the atoms α±(1−ρ)^j and their binomial weights in each eligible branch directly, summing the weights of coincident atoms. Fixed-v pushforward probabilities need not be polynomial as ρ varies. TV is **not** extended by continuity. It is bounded directly: if L(W_m | D) is the mixture (1−η)L(W_m | G, D) + η·μ_bad and
L(W_m | G) = L(W) exactly (T2a), then d_TV(L(W_m|D), L(W)) ≤ η = Pr[D \ G | D] (`tv_mixture_le`, with real weights by (i)).
The lower bound (T2c) uses one event: |Pr[W_m ∈ E | D] − Pr[W ∈ E]| ≥ Pr[P = L+1 | D] for E the atom set of the bad class
when α₊(L+1)(1−ρ)^Δ > 1. Both arguments are pointwise in m.

**(iv) Asymptotics.** For fixed Δ, residue class and parameters, the m → ∞ statements follow from (i)–(iii) and elementary
limits of rational functions of m (C(m,Δ−i)/C(m,Δ) = Θ(m^{−i}), (L+i)^j/L^j → 1). Real powers x^ν for real ν > 0 enter only
through monotonicity and x^ν y^ν = (xy)^ν on positive reals.

**Review result (T2/T3/T4/T5, P5′).** Re-read against the corrected setting above: no further mathematical change found.
The only setting error was m ≤ h vs mB ≤ h (T5); T2–T4 are B = 1, where the two coincide. Real ρ in T1-M (`P26-R1`)
is covered by (i). The optional rational ε–N mean bound was not added (not needed; `finite_c` already gives explicit
two-sided bounds for every m).
