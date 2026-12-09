# Phase 30.27: obligation-by-obligation matrix (T2 = thm:law, T3 = thm:mean, prop:finite, cor:growing)

The statements come from revision 3, `phase30_closure/proofs_body_revised.tex`, which is pinned in the manifest. The work uses Lean 4.15.0 core, without Mathlib.

## Model

**Key law.** Key atoms are natural weights: wa at each of ±1 and w0 at 0, with W = 2wa + w0. This gives a = wa/W, b = (wa+w0)/W and θ = wa/(wa+w0).
- p = 1 is the case w0 = 0. All theorems allow it, since only wa > 0 is ever assumed.

**Selector.** ρ = r/s with 0 < r < s.

**Standing hypotheses.** The structure `Std q r s m` packages exactly the standing hypotheses of the section:
- 4 ≤ q;
- 0 < r < s;
- m ≤ h;
- m < L + L₋;
- L ≤ m.

**Scaled values and denominators.** W_m = DFR(e)/ρ^L = DFRnum(e)/(2 s^Δ r^L). The pushforward of W_m is therefore described exactly by the numerators v over the common denominator D0 = 2 s^Δ r^L. Every probability is a key mass divided by W^m, or a key×selector mass divided by (sW)^m. Every inequality is stated cross-multiplied, or additively, so there is no division by zero. The denominators are positive: `ZR_pos`, `ZG_pos`, `tDelta_pos`.

**TV distance.** d_TV(μ/Zμ, ν/Zν) = tvN/(2 Zμ Zν), with tvN = Σ_{v≤V} |μ(v) Zν − ν(v) Zμ|. The sum runs over a value range containing the union of supports; terms outside both supports vanish.

**Independence of the definitions.** The objects are defined on the actual key list; none is defined from the target law:
- `cmass`, `MD`, `MG`, `MC`, `ZD`, `ZG`, `ZC`, `EN`, `Jpt`;
- the reference mixture `RW` is defined separately.

## Matrix

**Status legend.**
- **FORMAL** means kernel-checked in Lean for the stated finite model. It is not a human review.
- **TEST** means exact enumeration only.
- **ORDINARY** means an AI-written proof that has not been reviewed.

### T2(a): conditional law on G

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 1a | Finite joint count mass (multinomial / nested binomial) | `cmass_closed`, `tri_succ`, `sumK_counts`, `count1_mass`, `countm1_mass` | none | FORMAL |
| 1b | Conditional law of N given P = L, and the symmetric converse | `joint_PL`, `joint_NL`, `cmass_symm` | none | FORMAL |
| 1c | t_Δ positive | `tDelta_pos` | wa > 0, L ≤ m | FORMAL |
| 1d | H coefficient at zero and one | `Hco_zero`, `Hco_one_lb` | none | FORMAL |
| 1e | Values of the scaled DFR on G | `key_on_PL`, `key_on_NL` | `Std`, ternary key | FORMAL |
| 1f | D ⇔ P ≥ L ∨ N ≥ L₋ | `key_D` | `Std` | FORMAL |
| 1g | Pushforward on G equals the branch-indexed reference mixture, exactly, for every m and v: MG(v)·ZR = RW(v)·ZG, with ZG = σ·C(m,L) wa^L (wa+w0)^Δ | `T2a`, `MG_eq`, `ZG_eq` | `Std` | FORMAL |

### T2(b): finite TV distance and the geometric bound

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 2a | Finite TV definition, the mixture inequality d_TV ≤ Pr[G^c\|D], and the lower lemma | `tvN`, `tv_mixture_le`, `tv_lower`, `T2b_tv_le` | `Std` | FORMAL |
| 2b | Exact binomial ratio and geometric tail | `gP_ratio`, `gP_first`, `geom_tail`, `Rt_geom` | L ≤ m | FORMAL |
| 2c | Pr[G^c\|D] ≤ c_q ε/(1−ε), and d_TV ≤ c_q ε/(1−ε), with c_q = 1 or 2 | `T2b_GC_add` (additive), `T2b` (subtraction form) | `Std`, ε < 1 | FORMAL |
| 2d | Masses of D, G and D∖G | `ZD_eq`, `ZC_eq`, `ZD_split`, `MD_split` | `Std` | FORMAL |
| 2e | Δ = 0: D = G and d_TV = 0 | `T2_Delta0` | `Std`, m = L | FORMAL |

**Note on the ε < 1 hypothesis of `T2b`.** `T2b` carries ε < 1 exactly as printed. The cross-multiplied form uses truncated subtraction, so it also holds trivially when ε ≥ 1. The hypothesis is kept for fidelity and is unused in the proof.

### T2(c): lower bound

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 3a | W_m > 1 on P = L+1, and max supp W ≤ 1 | `key_PL1_big`, `RW_zero_above`, `refVal_le` | `Std`, 2 s^Δ < 2α₊(L+1)(s−r)^Δ | FORMAL |
| 3b | d_TV ≥ Pr[P=L+1\|D] ≥ ε(1−ε)/2 (three inequalities) | `T2c` | `Std`, Δ ≥ 1, α₊(L+1)(1−ρ)^Δ > 1 | FORMAL |

**Note on the ε < 1 hypothesis of `T2c`.** ε < 1 is not needed in the cross-multiplied Nat form. The bound is vacuous when ε ≥ 1.

### T3: exact conditional mean

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 4a | Exact conditional mean from unconditional S: E[W_m\|D] = EN/(2 s^Δ r^L ZD) | `T3_exact`, `EN_pushforward` | 4 ≤ q, m ≤ h, L ≤ m | FORMAL |
| 4b | Unconditional S is the thinned i.i.d. law (u, 1−2u, u) | `thin_sum`, `law_equiv_sum`, `thin_tern`, `J_thin` | none | FORMAL |
| 4c | Trinomial point masses Pr[S=m−d], valid range b' ≤ ⌊d/2⌋ | `J_point`, `trterm_zero` | d ≤ m | FORMAL, in binomial-product form C(m,m−d+b)·C(d−b,b) |

**On the printed factorial form of 4c.** The factorial form m!/((m−d+b)!b!(d−2b)!) is not restated in Lean, because the core library has no factorial. Its equality to the binomial-product form is checked only exactly in tests (TEST).

### T3: κ, the reference mean and R

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 5a | Leading term τ_d; τ_Δ/(ρ^L t_Δ) = κ^Δ exactly | `tau`, `tau_kappa` | L ≤ m | FORMAL |
| 5b | E W = ᾱ(1−θρ)^Δ | `EW_closed` | value range ≥ D0 | FORMAL |
| 5c | R > 1; R^Δ > 1 ⇔ Δ ≥ 1 | `V0_split`, `R_gt_one`, `ratio_pow` | wa > 0, r < s | FORMAL |
| 5d | CBD(1) with ρ = 1/2: κ = 1 and 1−θρ = 5/6 | `cbd1_half` | concrete | FORMAL (decide) |

### prop:finite

| # | Item | Lean declaration(s) | Exact hypotheses | Status |
|---|---|---|---|---|
| 6a | prop:finite(a): τ_d ≤ Pr[S=m−d] ≤ τ_d/(1−λ_d) | `finite_a`, `trterm_ratio` | d ≤ D ≤ m (D = d gives the printed λ_d) | FORMAL (additive) |
| 6b | prop:finite(b) | `finite_b` | `Std` | FORMAL |
| 6c | prop:finite(c), including p = 1 and the d = 0 boundary | `finite_c`, `tau_tail`, `tau_step`, `alpha_ineq` | `Std`, ε' ≤ 1 | FORMAL |

**The 1 − 2u > 0 condition.** It is automatic for weights, since V0 ≥ (s−r)W > 0. That covers p = 1 as well.

**Hypotheses of `finite_c`, explained.**
- ε, λ < 1 enter only through truncated subtraction; outside that range the bound is vacuous.
- ε' ≤ 1 is needed and is assumed.

### Asymptotic statements

| # | Item | Lean declaration(s) | Status |
|---|---|---|---|
| 7a | Fixed Δ: d_TV → 0 in ε–N form, with rational tolerance, uniform in ρ and in the residue class | `T2_tv_eventually` | FORMAL |
| 7b | Θ(1/m) rate for Δ ≥ 1 | from `T2b` and `T2c`, see PHASE30_27_ASYMPTOTICS.md | ORDINARY; formal limit OPEN |
| 7c | T3 mean limit, by squeezing | from `finite_c` | ORDINARY; formal limit OPEN |
| 7d | cor:growing | from `finite_b`, `finite_c`, `T2a`, `T2b`, `ratio_pow` | ORDINARY; formal OPEN |
| 7e | Isolated pinned Mathlib project | — | Assessed, not feasible here: cache hosts blocked, 2-core machine. Not created. |

### Tests

| # | Item | Lean declaration(s) | Status |
|---|---|---|---|
| T | Exact rational tests and mutation tests | `gate_d/t2t3_enumeration.py` | TEST ONLY (counts in the report) |
| O | Supplied `phase26_independent_oracle.py`, run unchanged | `gate_d/third_party_30_26/` | TEST ONLY: exit 0 |

## Unchanged and open

- Real ρ in Lean: OPEN. The ordinary argument is the one for SB1 in SEMANTIC_BRIDGE_OBLIGATIONS.md.
- Sampler modelling SB2, and the modular Regev correspondence SB3(i): OPEN.
- L2: OPEN, tracked separately, not solved. T4 and T5 are deferred until the T2/T3 audit.
- F08 and F09: OPEN. EasyCrypt: none. Literature, originality and human understanding/review: pending.
