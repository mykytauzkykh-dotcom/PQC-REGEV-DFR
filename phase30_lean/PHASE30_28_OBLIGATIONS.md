# Phase 30.28: obligation-by-obligation matrix: T4 (thm:moments), T5 (thm:generalB), P5' (prop:weak)

Source: revision 3, `phase30_closure/proofs_body_revised.tex` (pinned). Toolchain: Lean 4.15.0 core, no Mathlib.

## Status labels

- **FORMAL:** kernel-checked for the stated finite model, with natural weights and every inequality cross-multiplied. This is not a human review.
- **ORDINARY:** written proof in `PHASE30_28_ORDINARY_PROOFS.md`. AI-written and unreviewed.
- **TEST:** exact enumeration only.
- **OPEN:** not proved.

No `sorry` or `admit` appears. Axioms are only `propext`, `Classical.choice` and `Quot.sound`.

## Scalings and order notation

| Theorem | Scaling | Setting |
|---|---|---|
| T4 | W_m = DFR/ρ^L | ternary key, m = L + Δ, `Std` |
| T5 | W_m = DFR/ρ^m | general bounded key, mB = L + Δ |

Integer moment orders are written j : Nat; real orders are written ν > 0. The selector is ρ = r/s, so the letter s never denotes an order.

## T4 (ternary higher moments)

| # | Obligation | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 4.1 | j-th moment numerators restricted to D, defined directly on keys; pushforward form | `MomD`, `MomN`, `mom_pushforward` | r ≤ s | FORMAL |
| 4.2 | Unconditioned scaling identity E[DFR^j] = ρ^{jL}·Pr[D]·E[W_m^j \| D], integer j ≥ 1 | `scaling_identity`, `MomN_eq_MomD` | j ≥ 1, m = L+Δ | FORMAL |
| 4.2′ | The same identity for every real ν > 0 | — | — | ORDINARY (§1 of the proofs file) |
| 4.3 | On G, for every Δ: moments of W_m given G equal the reference moments | `momG_ref` (via `T2a`) | `Std` | FORMAL |
| 4.4 | Δ = 0: exact branch law of W_m on D, so every integer moment equals E A^j | `mom_Delta0` | `Std`, m = L | FORMAL |
| 4.5 | Reference moment E A^j·(1−θ+θ(1−ρ)^j)^Δ, via the branch mixture and the binomial theorem | `ref_moment` | value range ≥ D0 | FORMAL (integer j) |
| 4.6 | H coefficients as an explicit binomial convolution (per-class selector sum, from PropH) | `H0_explicit`, `Hco_explicit`, `Hco_factor` | none | FORMAL |
| 4.7 | Positive class P = L+i, N = n (see note below) | `class_pos`, `class_pos_lb` | `Std`, ternary | FORMAL |
| 4.8 | Printed upper bound W_m ≤ (i+1)C(L+i,i)ρ^{−i} (a stronger bound without ρ^{−i} is proved) | `class_pos_ub`, `binom_mono_le`, `H0_partial_le` | `Std` | FORMAL |
| 4.9 | Mirror with α₋ = 0, class N = L+i, i ≥ 1 (see note below) | `class_neg0` | `Std`, a2m = 0, i ≥ 1 | FORMAL |
| 4.10 | Degree and leading coefficient in L as polynomials (see note below) | `rising_binom`, `fct_binom_le`, `binom_fct`, `fct` | none | FORMAL (finite identities) |
| 4.11 | Exact class probabilities: Pr[P = L+i] = t_{Δ−i}, the ratio t_{j−1}/t_j, Pr[D] bounds | `gP_closed`, `gP_ratio`, `gP_first`, `finite_b` (30.27) | `Std` | FORMAL |
| 4.12 | ν < 1 limit with error O(m^{ν−1}); ν = 1 is T3; ν > 1 leading term C_ν m^{(ν−1)Δ} | — | fixed Δ, ρ, p, residue | ORDINARY; formal limit OPEN |
| 4.12′ | α₋ = 0 branch exponent ≤ (ν−1)Δ − ν | — | same | ORDINARY |
| 4.13 | Printed factorial form of the trinomial coefficient (30.27 representation gap) | `tri_fct` | A + B ≤ m | FORMAL |

**Note on 4.7.** The theorem states DFRnum = r^L s^Z (2α₊(s−r)^{i+n} C(L+i,i) + RemP), with RemP ≤ (L+i)^{i−1}·KP and KP independent of L. This gives the lower bound α₊C(L+i,i)(1−ρ)^{i+n}. It covers i = 0, where RemP = 0, and i = Δ.

**Note on 4.9.** The threshold is L+1 with weight 1, and DFRnum = r^{L+1} s^Z (2(s−r)^{i−1+n} C(L+i,i−1) + RemN), with RemN ≤ (L+i)^{i−2}·KN. So W_m has degree i−1 and leading coefficient ρ(1−ρ)^{i−1+n}/(i−1)!.

**Note on 4.10.** i!·C(L+i,i) = (L+1)⋯(L+i) and x!·C(n,x) ≤ n^x. There is no general polynomial type in core Lean, so "degree i with leading coefficient c/i!" is stated in the binomial basis together with these identities. Finite differences are tests only.

## T5 (general bounded noise, B ≥ 2)

| # | Obligation | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 5.1 | Patterns (coordinates ≠ B), t, and the deficit δ = Σ(B − max(v,0)) | `nonB`, `defi` | — | FORMAL definitions |
| 5.2 | Each deficit ≥ 1, with equality iff v = B−1; t ≤ δ; Σ⁺ + δ = mB | `deficit_ge_one`, `deficit_eq_one_iff`, `t_le_defi`, `posSum_add_defi` | 2 ≤ B, entries in [−B,B] | FORMAL |
| 5.3 | Positive event iff δ ≤ Δ; negative budget Δ − (L₋−L), i.e. Δ−1 when α₋ = 0, written without Nat underflow | `posD_iff`, `D_iff_budget` | 4 ≤ q, B ≤ h, mB = L+Δ | FORMAL |
| 5.4 | Exact pattern mass (see note below) | `pattern_mass`, `split_law`, `wAt`, `lawNot` | none (any weight list) | FORMAL |
| 5.5 | Decomposition of the scaled positive DFR by the number K of omitted B coordinates; g_K independent of m; no opposite-branch failures included | `DFRpos_decomp`, `selSum_block`, `pascal_sum`, `DFRnum_split`, `DFRneg_zero`, `f2_split` | mB = L+Δ, mB ≤ h | FORMAL |
| 5.6 | g_K = 0 for BK > Δ−δ (K > ⌊(Δ−δ)/B⌋); top coefficient > 0 when BK ≤ Δ−δ | `gk_vanish`, `gk_top_pos` | r < s | FORMAL |
| 5.7 | Mirror with α₋ = 0: endpoint weight 0, reduced budget Δ−1 | `gk_vanish0`, `gk_top_pos0` | r < s | FORMAL |
| 5.8 | A2: k = ⌊(d−u)/B⌋ ≤ ⌊d/B⌋, with equality iff u ≤ d mod B; counterexample B=2, Δ=2, π=(0) | `a2_le`, `a2_eq_iff`, `a2_counterexample` | 0 < B, u ≤ d | FORMAL |
| 5.9 | Integer orders j: universal bound and maximisers in the three regimes (see note below) | `expo_le`, `expo_lt_max_iff`, `expo_crit_max_iff`, `expo_super_max_iff`, `expo_mirror_lt` | t ≤ δ ≤ Δ | FORMAL (integer j) |
| 5.9′ | The same exponent analysis for real ν | — | — | ORDINARY |
| 5.10 | Dominant keys (all coordinates in {B−1, B}, exactly Δ equal to B−1) have W_m = α₊ exactly; their mass is C(m,Δ)χ(B)^{m−Δ}χ(B−1)^Δ | `dominant_exact`, `dominant_mass`, `all_value_mass` | 4 ≤ q, 2 ≤ B, mB = L+Δ ≤ h | FORMAL |
| 5.11 | Leading coefficient of the all-(B−1) patterns with t = Δ − kB (see note below) | `gk_allBm1` | 2 ≤ B, Δ = t + Bk | FORMAL |
| 5.12 | T5(a): Pr[D] = σC(m,Δ)χ(B)^{m−Δ}χ(B−1)^Δ(1+O(1/m)) | finite ingredients: `pattern_mass`, `dominant_mass`, `D_iff_budget` | — | ORDINARY (limit) |
| 5.13 | T5(b): d_TV(L(W_m\|D), L(A)) = O(1/m) | finite ingredients: `dominant_exact`, mixture bound | — | ORDINARY |
| 5.14 | T5(c): ν < B or Δ < B gives E A^ν; ν = B ≤ Δ gives the printed constant > E A^B; ν > B, Δ ≥ B gives the printed divergence; for B ≥ 2 the mean converges | finite ingredients: 5.5–5.11 | fixed Δ, B, ρ, residue | ORDINARY; formal limits OPEN |

**Note on 5.4.** W[#non-B = t, pattern ∈ ·] = C(m,t)·χ(B)^{m−t}·(mass of the ordered t-tuple under the non-B law). Absent support values have weight 0 and are absent; they are not Θ(positive). The set of possible patterns, with t ≤ δ ≤ Δ, does not depend on m.

**Note on 5.9.**
- j < B: the maximum Δ is attained only at t = Δ.
- j = B: the maximum Δ is attained iff δ = t and B ∣ (Δ−t), i.e. d = kB and u = 0.
- j > B: the unique maximiser is t = δ = Δ − B⌊Δ/B⌋.
- Mirror with budget Δ−1: strictly below the maximum.

**Note on 5.11.** g_k = 2α₊ r^t exactly. Omitting any B−1 coordinate gives S < L, so the top term of W_m is C(m−t,k)((1−ρ)/ρ)^k·α₊. The /k! appears only in the ordinary asymptotics of C(m−t,k).

## P5' (weaker support)

| # | Obligation | Lean declaration(s) | Status |
|---|---|---|---|
| P.1 | Symmetry, support in [−B,B], and χ(B), χ(B−1) > 0 only; no full-support assumption | all T5 lemmas are stated for arbitrary weight lists; positivity of the dominant mass needs only `wAt d B`, `wAt (lawNot d B) (B−1)` > 0 | FORMAL (finite parts) |
| P.2 | Absent patterns cannot be maximisers; dominant mass and constants preserved | — | ORDINARY |

## Tests (TEST ONLY)

| # | Item | Artefact | Status |
|---|---|---|---|
| T | Exact tests: residues, α₋ = 0, p = 1, Δ = 0/1/<B/=B/=B+1/>B+1, ρ ∈ {1/50, 1/2, 49/50}, full and sparse laws (only ±B, ±(B−1)), zero/nonpositive coordinates, A2 counterexample, maximisers. Mutations: scaling (both), missing α, factorial, mirror degree, mirror budget, top coefficient, A2 claim | `gate_d/t4t5_enumeration.py` | TEST ONLY |
| O | Supplied `phase27_independent_oracle.py`, run unchanged, together with the 30.22–30.26 oracles | `gate_d/third_party_30_27/` | TEST ONLY |

## Retained limitations

- Real ρ in Lean, SB1–SB3: open.
- L2: open, not solved.
- F08/F09, EasyCrypt: open.
- Literature and novelty: not assessed.
- Human understanding and independent review: pending.
- Formal real limits: OPEN.
- The project is not complete. Stop for audit.
