# Per-key DFR — extended theory (Phase 21)

Setting: one-bit Regev, fixed noise vector e ∈ ℤ^m ("key"), r uniform on {0,1}^m, μ uniform, ties → 1, f(s) ∈ {0, ½, 1} the
μ-averaged failure weight of s mod q, DFR(e) = E_r[f(⟨r, e⟩)]. χ is a symmetric law on ℤ.
Status labels: **proved** (proof given here, checked by the AI, not by a human), **computed** (exact or certified computation
only), **open**.

## 1. Sufficient invariants — proved
**Lemma 1 (representation).** With εᵢ = 2rᵢ − 1, S = T/2 + ½Σεᵢeᵢ, T = Σeᵢ, and, conditionally on e,
(εᵢeᵢ)ᵢ has the same law as (εᵢ|eᵢ|)ᵢ. Hence DFR(e) = Σ_w P(W_n = w) f((T + w)/2), where W_n = Σ_k k·Σ_{j=1}^{n_k} ε_{k,j} and
n = (n₀, n₁, …) is the histogram of |eᵢ|. *Proof:* substitution, then symmetry and independence of the εᵢ. ∎
**Corollary 2.** DFR(e) depends on e only through (T, n). Permutations of coordinates and sign changes that preserve T leave DFR(e)
unchanged.

## 2. Which keys share the same DFR — partly proved, partly open
**Proposition 3 (reflection, proved).** f(s) = f(−s) for all s if q is even; therefore DFR(e) = DFR(−e) for even q.
*Proof:* for q = 4k and 4k+2 the region C₀ is symmetric (a₀ = b₀), and 2h = q gives −h ≡ h, so both terms of f are invariant
under s ↦ −s. ∎ For odd q the statement is false (q = 11: f(3) = ½, f(−3) = 1; computed counterexamples for q = 9, 11, 13, 17).
**Observation 4 (computed, open).** (T, n) is not the coarsest invariant: exhaustive enumeration gives 35 distinct DFR values for
111 classes (CBD(2), m = 5, q = 11) and 21 for 65 (uniform(2), m = 4, q = 9). Proposition 3 does not apply (q odd); the
remaining coincidences (e.g. classes whose attainable residues never meet the failure set, all with DFR 0) are not characterised.
**Observation 5 (proved, elementary).** If max(Σ_{eᵢ>0} eᵢ, Σ_{eᵢ<0} |eᵢ|) ≤ M*, then DFR(e) = 0 (Theorem 3.5(a) applied to the
attainable sums). This is why the median DFR(e) is exactly 0 in many Phase-21 configurations.

## 3. Computing the law of DFR(e) without enumerating keys — proved (algorithm), computed (results)
**Algorithm.** Enumerate histograms n of {|eᵢ|} (multinomial weights m!/∏n_k! ∏π_k^{n_k}, π_k = P(|e| = k)); for each, compute the
law of W_n (convolution of scaled symmetric binomials, support step 2k per class), and DFR(T, n) for all T at once by one
correlation of P(W_n = ·) with f; T has the same law as W_n given n. *Correctness:* Lemma 1 and the law of total probability. ∎
**Complexity.** Number of histograms C(m + B', B') with B' + 1 = number of classes with π_k > 0 (polynomial in m for fixed B,
exponential in B); each costs O(L²) with L ≤ 2mB + 1 (direct correlation) — overall O(m^{B'} · (mB)²). Brute force needs
|supp χ|^m keys × 2^m subsets. Practical limits in pure Python: B ≤ 3 for m ≤ 128, B ≤ 2 for m = 256.
**Precision.** DFR(e) values are float64 sums of non-negative terms (relative error ≲ L·u); values below ~10⁻³⁰⁸ underflow to 0.
The mean of the computed law equals the exact rational DFR to ≤ 2·10⁻¹⁴ relative in every Phase-21 configuration (validation).

## 4. Exact moments without enumeration — proved
**Proposition 6.** E_e[DFR(e)^k] = Σ_{s₁…s_k} P(S⁽¹⁾ = s₁, …, S⁽ᵏ⁾ = s_k) ∏ f(s_j), where S⁽ʲ⁾ = Σᵢ rᵢ⁽ʲ⁾eᵢ with independent
r⁽¹⁾, …, r⁽ᵏ⁾ sharing the same e. *Proof:* given e the S⁽ʲ⁾ are i.i.d. with conditional mean DFR(e), so
E[∏f(S⁽ʲ⁾) | e] = DFR(e)^k; take expectations. ∎
Because f is q-periodic, the joint law is only needed modulo q: the vector (S⁽¹⁾,…,S⁽ᵏ⁾) mod q evolves by m steps of a Markov
recursion on (ℤ_q)^k with per-coordinate increments (r⁽¹⁾e, …, r⁽ᵏ⁾e). Cost O(m · q^k · 2^k · |supp χ|) — polynomial in m and q for
fixed k, and it works for any law with finite (or truncated) support, including discrete Gaussians (truncation adds at most
m·ε_out to each moment). Implemented for k = 2 (`src/perkey.moments_modq`); variance and coefficient of variation follow.
Validated against the enumerated laws (Phase 21 Q2, relative difference ≤ 2·10⁻¹⁴).

## 5. Asymptotics — open
No asymptotic theorem is claimed. Computed trends (Phase 21): for fixed law and q = 257, log₁₀(mean/median) and the CV grow as
the DFR falls; with mB/M* close to 1 the median key has DFR exactly 0 (Observation 5) while the mean is positive, so the
mean/median ratio is infinite. A large-deviation description of DFR(e) (e.g. via the joint law of (T, n)) is a natural open
question.

## 6. Domain of validity
Exact results need a symmetric law with finite support (CBD, uniform, sparse symmetric laws). For infinite support (discrete
Gaussian) the law of DFR(e) is computed for the truncated law; the total-variation distance to the true per-key law is at most
m·ε_out (probability that some eᵢ falls outside the window). Asymmetric laws: Lemma 1 and Proposition 6 hold for any law
(εᵢeᵢ and εᵢ|eᵢ| agree in law whenever εᵢ is symmetric and independent of eᵢ); the enumeration algorithm as implemented
assumes a symmetric law, because it uses that the sign of eᵢ given |eᵢ| = k is uniform, so that T has the law of W_n.
Nothing here concerns ML-KEM, whose noise has a different structure.
