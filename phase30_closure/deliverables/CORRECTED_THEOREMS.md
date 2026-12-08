# CORRECTED_THEOREMS — Phase 30 closure (revision 3 = revision 2 + addendum 30.21, 2026-12-08)

Supersedes `phase30/deliverables/MAIN_THEOREMS.md` (baseline commit 57b6070, kept unchanged). Proofs:
`RIGOROUS_PROOFS_REVISED.tex/.pdf`. Labels: **W** written proof (AI-written, not human-reviewed), **C** exact rational
check, **A** asymptotic claim checked numerically, **M** machine-checked. **No statement has status M.**

## 0. Common notation and conditioning
| Symbol | This revision | ChatGPT draft (PHASE30_BOUNDARY_NOVELTY.md) |
|---|---|---|
| noise mass | χ(±1) = p/2, χ(0) = 1−p (ternary), general symmetric χ on [−B, B] | p_G = χ(±1) = p/2 |
| selector | r_i ~ Bernoulli(ρ), ρ ∈ (0,1) | fixed ρ = ½ |
| modulus | any q ≥ 4; residue q mod 4 matters | q = 4L−2 only (q ≡ 2, α₊ = α₋ = 1) |
| level | L = M\*+1 = ⌊(q−2)/4⌋+1 | L = mB − d (same L when q = 4L−2) |
| distance | Δ = mB − L | d |
| zero/non-(+1) ratio | θ = p/(2−p) = P(−1 \| not +1); ζ = 1−θ | its "ρ" = ζ = (1−2p_G)/(1−p_G) |
| scaled DFR | W_m = DFR(e)/ρ^L (B = 1); W_m = DFR(e)/ρ^m (B ≥ 2) | Y_m = 2^m DFR(e) = 2^Δ W_m |

**Conditioning.** DFR(e) = failure probability conditional on the latent noise vector e of key generation (equivalently on the
full key pair, by the noise identity), averaged over r and a uniform message bit (*message-averaged*). Fixed-bit DFR_μ(e) and
max-bit max_μ DFR_μ(e) are treated in Prop. 2 / Thm 1. **Public-key-only conditioning E[DFR(e) | A, b] is not studied.**

## 1. Statements
Numbering in RIGOROUS_PROOFS_REVISED.pdf (revision 3): L1 = Lemma 1, L2 = Lemma 2, P2 = Prop. 3, T1 = Thm 4, T1-M = Thm 6, Cor. P0 = Cor. 7, P3 = Prop. 8, T2 = Thm 9, T3 = Thm 10, P6 = Prop. 12, C7 = Cor. 13, T4 = Thm 14, T5 = Thm 15, P5′ = Prop. 16.

| # | Statement | Hypotheses | Status | Change vs baseline |
|---|---|---|---|---|
| L1 | Step form of f on \|s\| ≤ h with (α₊, α₋) table | q ≥ 4 | W, C | — |
| L2 | DFR(e) = α₊P[S=L]+P[S>L]+α₋P[S=−L]+P[S<−L] (S conditional on e); DFR = (α₊+α₋)P[S=L]+2P[S>L] (S unconditional) | mB ≤ h | W, C | conditioning labels made explicit |
| P2 (new) | Fixed-bit thresholds L⁰₊ = L, L⁰₋ = ⌈c/2⌉, L¹₊ = ⌊c/2⌋+1, L¹₋ = ⌊h/2⌋+1; min over bits = (L, L₋) | \|s\| ≤ h | W, C (R6) | new |
| T1 | DFR(e) > 0 ⇔ Σ⁺ ≥ L or Σ⁻ ≥ L₋; DFR_μ(e) > 0 ⇔ Σ⁺ ≥ L^μ₊ or Σ⁻ ≥ L^μ₋; P[D] = P[Σ⁺≥L] + P[Σ⁻≥L₋] − P[both]; the last term vanishes under **branch disjointness mB < L + L₋** | 0 < ρ < 1, mB ≤ h | W, C (R4: overlap example q = 8, m = 4, χ uniform on {±1}: P[D] = 1, disjoint formula 11/8) | inclusion–exclusion and fixed-bit version added |
| P3 (new) | Exact ternary per-key law: DFR(e) = α₊[z^{P−L}]H + Σ_{j<P−L}[z^j]H, H(z) = (ρ+(1−ρ)z)^P((1−ρ)+ρz)^N; mirrored with α₋ (or threshold L+1, weight 1, if α₋ = 0) | ternary, m ≤ h, m < L+L₋ | W, C (R5, 74,560 checks) | integrated from the ChatGPT audit, re-derived; rev. 3: the ρ = ½ formula Y_m = 2^Z Σ_{i≤Δ−J} C(m−Z, i) needs q ≡ 2 (mod 4) (J = m−P, Z = #zeros; mirror branch with J = m−N); counterexample otherwise: q = 8, m = 2, e = (1,1): Y_m = ½, unweighted formula 1 |
| T2 | Conditional law of W_m given D → W = A(1−ρ)^{Bin(Δ,θ)}; exact on G; d_TV ≤ c_q ε/(1−ε), and ≥ ε(1−ε)/2 when Δ ≥ 1 and α₊(L+1)(1−ρ)^Δ > 1. **For Δ ≥ 1 the rate is Θ(1/m); for Δ = 0, D = G and d_TV = 0 for every m.** | ternary, m = L+Δ ≤ h, m < L+L₋ | W, C, A | **correction A1** |
| T3 | E[W_m \| D] → ᾱκ^Δ, κ = 2(1−ρp)/(2−p), but E W = ᾱ(1−θρ)^Δ; ratio R^Δ with R = (2−2ρp)/(2−p−ρp); R > 1 always (p > 0, ρ < 1), so R^Δ > 1 iff Δ ≥ 1 | as T2, Δ fixed | W, C, A | — |
| P6/C7 | Finite-m two-sided bounds; growing Δ with Δ²/m → 0 compared only with the moving reference law A(1−ρ)^{Bin(Δ,θ)} (which → 0) | ternary | W, C, A | wording: no fixed limit law |
| T4 | Moments: s < 1 → E W^s (error O(m^{s−1})); s = 1 → T3; s > 1: ~ C_s m^{(s−1)Δ}, C_s = E[A^s] θ^Δ (1−ρ)^{sΔ}/(Δ!)^{s−1}. q ≡ 1 (mod 4): negative branch exponent ≤ (s−1)Δ − s | ternary, Δ ≥ 1 fixed, s > 0 real | W, A (R8, R9) | negative-branch bound stated; no negative moments |
| T5 | B ≥ 2, full support: P[D] ~ σC(m,Δ)χ(B)^{m−Δ}χ(B−1)^Δ; W_m → A, TV O(1/m); E[W_m^s \| D] → E A^s iff s < B or Δ < B; s = B ≤ Δ: limit E A^B Σ_{k≤⌊Δ/B⌋} Δ!/((Δ−kB)!(k!)^B) λ^{kB}, λ = χ(B)(1−ρ)/(χ(B−1)ρ); s > B: ~ const · m^{⌊Δ/B⌋(s−B)} | χ symmetric, χ(k) > 0 for \|k\| ≤ B | W, A (V5, V5b, ChatGPT check_T5_leading: 3,708 exact coefficient comparisons) | **correction A2** in the proof (equality condition u ≤ d mod B, not δ = t); conclusions unchanged |
| P5′ | T5 holds verbatim under χ(B) > 0 and χ(B−1) > 0 only | B ≥ 2 | W (separate, proof by inspection of every use of the support), A (R7 + follow-up) | new, kept separate; human review required |

| **T1-M** (new, rev. 3) | For any m and any integer key: DFR(e) > 0 ⇔ U ≥ L or V ≥ L₋, with U, V the positive/negative sums of the centred representatives c_i ∈ [−h, h] (c = +h if e ≡ h, q even). If \|e_i\| ≤ B ≤ h, the unreduced Σ⁺, Σ⁻ criterion holds for every m | 0 < ρ < 1, q ≥ 4 | W (ChatGPT post-closure audit; Claude's independent proof), C (addendum A family) | removes the hypothesis mB ≤ h from the criterion; false without reduction for B > h (q = 4, e = (4)) |
| **Cor. P0** (new, rev. 3) | P0 = W^{−m} Σ_{i+j≤m} C(m,i)C(m−i,j) a_i b_j w(0)^{m−i−j} | as T1-M | W, C (56/56 archived rows) | exact zero mass for all m |

In the conclusions on moments, "converges" means convergence to the moment E[W_∞^s] of the limit law (W_∞ = W for B = 1, A for B ≥ 2); there is no pointwise limit of W_m. All statements about s ≥ B in T5 require Δ ≥ B; the mean mismatch (T3) and the Mechanism remark require Δ ≥ 1.

Corrections recorded but **not** errors of the statements: L1 must not be applied beyond |s| ≤ h (wrap-around); T1 needs ρ < 1; the hypothesis mB ≤ h is needed only for the probability formulas and L2, not for the criterion (T1-M).

## 2. ChatGPT Proposition A / Theorem B reconciled
* Proposition A (q = 4L−2, ρ = ½): "g(e) > 0 iff max(P, N) ≥ L" = T1 with α₋ > 0, L₋ = L; the polynomial formulas
  W_m = 2Σ_{j≤d}[z^j]K^m and D_m = 2Σ_{j≤d}[z^j]A^m are the deficit form of T1 and of L2. Verified independently (R1).
* Theorem B(i) = T2 at ρ = ½, q ≡ 2: 2^Δ W = 2^Z, Z ~ Bin(Δ, ζ). (ii) = T3: E[Y_m | D] → 2^Δ vs E 2^Z = (1+ζ)^Δ = (2−θ)^Δ.
  (iii) = T4 for integer k ≥ 2: C_k·2^{kΔ} = (p_G/(1−p_G))^Δ (Δ!)^{1−k}. Constants agree exactly (R1, 1,433 checks).
* ChatGPT's hypothesis m ≥ 2d+1 is exactly branch disjointness for q = 4L−2 (m < 2L).
