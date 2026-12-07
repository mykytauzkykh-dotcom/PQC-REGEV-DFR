# MAIN_THEOREMS — Phase 30 (boundary-layer asymptotics of key-dependent DFR, Regev one-bit LWE)

Status labels: **W** = written proof (RIGOROUS_PROOFS.tex), **C** = checked computationally with exact rational
arithmetic (INDEPENDENT_VERIFICATION_RESULTS.json), **A** = asymptotic claim checked numerically along sequences
(convergence observed, not proved by computation), **M** = machine-checked proof. **No statement has status M**
(no proof assistant was available; see FORMAL_VERIFICATION_REPORT.md). All proofs were written by Claude (AI) and
have not been reviewed by a human mathematician.

Provenance: the ChatGPT Phase 30 package referred to in the task was **not available** in this session. The results
below are Claude's own derivations on the five topics the task names. They are *not* a reproduction or audit of
ChatGPT's statements, whose exact wording, constants and conditions are unknown here.

## Setting (summary)
q ≥ 4, h = ⌊q/2⌋, L = M\*+1 = ⌊(q−2)/4⌋+1. Noise e ∈ ℤ^m i.i.d. symmetric χ, |e_i| ≤ B; r_i ~ Bernoulli(ρ),
ρ ∈ (0,1); S = Σ r_i e_i; per-key failure probability DFR(e) = E_r f(S). Residue table
(α₊, α₋) = (½,½), (½,0), (1,1), (½,1) for q ≡ 0,1,2,3 (mod 4); L₋ = L + [α₋ = 0]; σ = 1 + [α₋ > 0];
ᾱ = (α₊+α₋)/σ; A uniform on the nonzero α's. Ternary χ_p: P(±1) = p/2, θ = p/(2−p). Boundary layer: mB = L + Δ.

| # | Statement (short) | Hypotheses | Status |
|---|---|---|---|
| L1 | Step form: f = 0 on (−L, L), f(L) = α₊, f(−L) = α₋, f = 1 for L < \|s\| ≤ h | \|s\| ≤ h | W, C (q ≤ 1200, all s) |
| L2 | DFR(e) = α₊P[S=L] + P[S>L] + α₋P[S=−L] + P[S<−L]; DFR = (α₊+α₋)P[S=L] + 2P[S>L] | mB ≤ h | W, C |
| T1 | DFR(e) > 0 ⇔ Σ⁺(e) ≥ L or Σ⁻(e) ≥ L₋; P[D] = P[Σ⁺≥L or Σ⁻≥L₋] = P[Σ⁺≥L] + P[Σ⁺≥L₋] if mB < L+L₋; ternary: P[Bin(m,p/2) ≥ L] + P[Bin(m,p/2) ≥ L₋] | ρ ∈ (0,1), mB ≤ h | W, C |
| T2 | Conditional on D, W_m = DFR(e)/ρ^L → W = A·(1−ρ)^N, N ~ Bin(Δ, θ); exact on the good set G; ε(1−ε)/2 ≤ d_TV ≤ c_q ε/(1−ε), ε = Δθ/(m−Δ+1) | ternary, m = L+Δ ≤ h, m < L+L₋ | W, C (exact parts), A (rate) |
| T3 | E[W_m \| D] → ᾱ κ^Δ, κ = 2(1−ρp)/(2−p), but E W = ᾱ(1−θρ)^Δ; ratio R^Δ, R = (2−2ρp)/(2−p−ρp) > 1 for Δ ≥ 1. CBD(1), ρ=½: limit ᾱ for every Δ vs E W = ᾱ(5/6)^Δ | as T2, Δ fixed, q → ∞ in a residue class | W, C (exact finite-m formula), A |
| P6 | Finite-m two-sided bounds for P[S=m−d], P[D], E[W_m\|D] | ε, ε′, λ_Δ < 1 | W, C |
| C7 | Growing Δ with Δ²/m → 0: same leading terms; mismatch ratio ~ R^Δ → ∞ | ternary | W, A |
| T4 | Moments: s<1 converge to E W^s (error O(m^{s−1})); s=1 mismatch (T3); s>1 diverge, E[W_m^s\|D] ~ C_s m^{(s−1)Δ}, C_s = E A^s θ^Δ(1−ρ)^{sΔ}/(Δ!)^{s−1} | ternary, Δ ≥ 1 fixed | W, A |
| T5 | B ≥ 2, full support: P[D] ~ σ C(m,Δ) χ(B)^{m−Δ} χ(B−1)^Δ; W_m = DFR/ρ^m → A in TV at rate O(1/m); E[W_m^s\|D] → E A^s iff s < B or Δ < B; at s = B ≤ Δ the limit is E A^B Σ_k Δ!/((Δ−kB)!(k!)^B) λ^{kB} > E A^B; for s > B it grows like m^{⌊Δ/B⌋(s−B)} | χ symmetric, χ(k) > 0 for \|k\| ≤ B; mB = L+Δ | W, A |
| R | Mean mismatch persists iff B = 1 and Δ ≥ 1; for CBD(η ≥ 2) it vanishes, and the mismatch moves to the moment of order s = B | as T4/T5 | W, A |

## What is new relative to Phase 29.3
Phase 29.3 proved the perfect-correctness threshold (Theorem 4), the per-key invariant (Lemma 7) and moment
recursions (Prop. 9), and reported numerically that the median per-key DFR is 0 in 42/56 configurations.
Phase 30 explains *why* (T1: the positive-probability set is a binomial tail that is exponentially small in the
boundary layer) and adds the conditional limit theory T2–T5. These are Claude's results; their novelty status is
assessed in SCIENTIFIC_NOVELTY_MATRIX.md (best case: "potentially original, elementary").

## Not claimed
* Nothing here applies to ML-KEM/Kyber (module structure, compression, different noise; no transfer is argued).
* No limit law is proved for Δ growing faster than o(√m) or for Δ proportional to m.
* No statement is machine-checked.
