# Phase 30.27: asymptotic statements of T2/T3 (fixed Δ) and cor:growing. Ordinary proofs, mostly not formal

Status labels:
- **FORMAL** means a Lean theorem, kernel-checked.
- **ORDINARY** means a written proof, written by AI and not reviewed.
- **OPEN** means no Lean theorem exists.

Every ordinary proof below uses only the kernel-checked finite statements as its quantitative input. Each such input is named in brackets, e.g. [`T2b`]. Elementary real analysis does the rest: limits of rational expressions and squeezing. No numerical value is used as evidence.

## 0. Mathlib feasibility (prompt item 4)

Assessed in this session, 2026-12-09:
- **Cloning the source works.** `git ls-remote https://github.com/leanprover-community/mathlib4` succeeds through the proxy.
- **The binary cache is blocked.** Both cache hosts are refused by the network allow-list ("403 … no rule or network setting allows this host"): `lakecache.blob.core.windows.net` and `mathlib4.lean-cache.cloud`.
- **Building from source is infeasible.** The machine has 2 cores and 7 GB of RAM. A Mathlib build for Lean 4.15.0 would take many hours, and it could not be completed and audited within this phase.
- **Decision.** No Mathlib project was created, and nothing was added to the pinned core toolchain.

The formal real-analysis limits are therefore **OPEN**. An isolated pinned project is still possible on a machine with the cache reachable. It would be a separate directory with Mathlib `v4.15.0` and its own lakefile, importing nothing from `phase30_lean` except copied statements. That remains a proposal; nothing was fabricated.

One limit statement could be formalised without Mathlib: the TV convergence in ε–N form with rational tolerances. That is [`T2_tv_eventually`] (**FORMAL**, below).

## 1. Setting of the limits

Fix:
- the residue class c = q mod 4;
- Δ ≥ 0;
- p ∈ (0,1] (weights wa > 0, w0 ≥ 0);
- ρ ∈ (0,1).

Let q → ∞ in the class. Then L = ⌈h/2⌉ → ∞ and m = L + Δ. The standing hypotheses hold for all large q:
- m ≤ h, because h ≥ 2L − 1;
- m < L + L₋, because L₋ ≥ L > Δ;
- L ≤ m.

All finite theorems below hold for every such q (structure `Std`).

## 2. T2: TV convergence and its rate

**Statement:** d_TV(L(W_m | D), L(W)) → 0. For Δ ≥ 1 the rate is exactly Θ(1/m). For Δ = 0 the distance is 0.

- **Δ = 0 (FORMAL):** [`T2_Delta0`] gives D = G and d_TV = 0 for every m.
- **Convergence (FORMAL, ε–N with rational η):** [`T2_tv_eventually`] states the following. For every rational η = a/b > 0 there is L0 such that, for every admissible q and ρ with L ≥ L0, d_TV ≤ η. The bound is uniform in ρ and in the residue class.
  - Since the rationals are dense, this is the usual convergence d_TV → 0 of a real sequence.
  - Wording this as a Lean statement over ℝ is OPEN.
- **Upper rate (ORDINARY from FORMAL):**
  - ε = Δθ/(L+1) ≤ 1/2 for L ≥ 2Δθ.
  - [`T2b`] then gives d_TV ≤ c_q·ε/(1−ε) ≤ 2c_q·Δθ/(L+1) ≤ 4c_q·Δθ/m, using m = L + Δ ≤ 2(L+1) once L ≥ Δ.
- **Lower rate (ORDINARY from FORMAL), Δ ≥ 1:**
  - The hypothesis α₊(L+1)(1−ρ)^Δ > 1 of (c) holds once L + 1 > 1/(α₊(1−ρ)^Δ), because α₊ ≥ 1/2 and ρ, Δ are fixed.
  - [`T2c`] then gives d_TV ≥ ε(1−ε)/2 ≥ ε/4 for ε ≤ 1/2, i.e. d_TV ≥ Δθ/(4(L+1)) ≥ Δθ/(4m).
  - So d_TV = Θ(1/m), with explicit constants.

## 3. T3: limit of the conditional mean

**Statement:** E[W_m | D] → ᾱκ^Δ, where κ = 2(1−ρp)/(2−p). Also E W = ᾱ(1−θρ)^Δ, and the ratio of the two is R^Δ with R > 1. The limits coincide iff Δ = 0.

- **Exact for every m (FORMAL):**
  - [`T3_exact`] gives E[W_m|D] = ((α₊+α₋)Pr[S=L] + 2Pr[S>L])/(ρ^L Pr[D]).
  - [`EN_pushforward`] shows that the same mean is computed from the pushforward law of T2.
  - [`J_point`] gives the trinomial point masses.
  - [`tau_kappa`] gives τ_Δ/(ρ^L t_Δ) = κ^Δ.
  - [`EW_closed`] gives E W = ᾱ(1−θρ)^Δ.
  - [`R_gt_one`] and [`ratio_pow`] give R > 1, and R^Δ > 1 ⇔ Δ ≥ 1.
- **Squeeze (ORDINARY from FORMAL):**
  - u = ρp/2 < 1/2, so 1 − 2u > 0.
  - ε = O(1/L), ε' = Δu/((L+1)(1−2u)) = O(1/L), and λ_Δ = Δ²u²/((L+1)(1−2u)²) = O(1/L).
  - [`finite_c`] gives (1−ε)/(1+ε) ≤ E[W_m|D]/(ᾱκ^Δ) ≤ (1+4ε'/(1−ε'))/(1−λ_Δ) as soon as ε, ε', λ_Δ < 1.
  - Both bounds tend to 1, which proves the limit.
  - Since E W does not depend on m, the ratio of the limits is κ^Δ/(1−θρ)^Δ = R^Δ.
- **Formal limit statement: OPEN.** An ε–N version analogous to [`T2_tv_eventually`] would need the squeeze in cross-multiplied form. It was not written in this phase.

## 4. cor:growing (Δ = Δ(m) → ∞, Δ²/m → 0)

**Status: ORDINARY only. The formal statement is OPEN.**

1. **Standing hypotheses.** Δ < L₋ eventually, because Δ = o(√m). So `Std` holds.
2. **Small parameters.** ε = Δθ/(L+1) and ε' are O(Δ/m) → 0, and λ_Δ = O(Δ²/m) → 0.
3. **Mass of D.** [`finite_b`] gives 1 ≤ Pr[D]/(σt_Δ) ≤ (1+ε)/(1−ε), so Pr[D] ∼ σt_Δ.
4. **Conditional mean.** [`finite_c`] gives E[W_m|D] ∼ ᾱκ^Δ.
5. **TV.** [`T2a`] holds for every m, with the moving Δ. [`T2b`] then gives d_TV(L(W_m|D), L(A(1−ρ)^{N_Δ})) ≤ c_q ε/(1−ε) → 0.
6. **Mismatch ratio.** E[W_m|D]/E[A(1−ρ)^{N_Δ}] = (E[W_m|D]/(ᾱκ^Δ))·R^Δ ∼ R^Δ → ∞, by [`EW_closed`] and [`ratio_pow`].
7. **Degenerate comparison law.** N_Δ ~ Bin(Δ, θ) with θ > 0. Chebyshev gives Pr[N_Δ < Δθ/2] ≤ 4(1−θ)/(Δθ) → 0, so (1−ρ)^{N_Δ} → 0 in probability. A(1−ρ)^{N_Δ} therefore has no non-degenerate limit. This is a moving comparison law, not a fixed limit law; no claim beyond this is made.

## 5. Not claimed

- No numerical extrapolation is used as a proof.
- The following are not covered: T4 and T5 (deferred), L2 (tracked separately, OPEN), SB1–SB3 (unchanged), and F08/F09.
- Human review and originality checks are pending. EasyCrypt limits are unchanged.
