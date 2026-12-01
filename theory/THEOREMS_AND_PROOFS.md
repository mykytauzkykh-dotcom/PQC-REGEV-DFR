# THEOREMS AND PROOFS — Phase 3

Drafted with AI assistance (2026-11-30). Status labels:
- **[known]** — standard result, cited;
- **[adapted]** — a standard argument written out for this exact scheme and decoder;
- **[elementary]** — easy facts proved here for completeness (no novelty claimed).

Machine checks are noted where they exist. They are checks, not substitutes for the proofs.

Notation:
- q ≥ 4 is an integer, h = ⌊q/2⌋, c = q − h = ⌈q/2⌉.
- |x|_q = min_{k∈ℤ} |x − kq|.
- [lo..hi] denotes an integer interval.

---

## Definition 3.1 (Regev's one-bit scheme) [known, Regev2009]
Parameters n, m, q and an error law χ on ℤ.
- **KeyGen:** A ← ℤ_q^{m×n}, s ← ℤ_q^n, e ← χ^m, b = As + e mod q.
- **Enc(μ ∈ {0,1}):** r ← {0,1}^m uniform, u = Aᵀr, v = ⟨b, r⟩ + μh mod q.
- **Dec(u, v):** d = v − ⟨u, s⟩ mod q, output Dec_q(d).

## Definition 3.2 (decoder)
Dec_q(d) = 0 if |d|_q < |d − h|_q, and 1 otherwise. **Ties decode to 1.**

## Lemma 3.3 (decoding region) [elementary]
Let a₀ = ⌈c/2⌉ − 1 and b₀ = ⌈h/2⌉ − 1. Then Dec_q(x) = 0 ⇔ x mod q ∈ C₀ := {−a₀, …, b₀} mod q.

*Proof.* Every residue has exactly one representative x ∈ [−c+1 .. h]. There are q such integers.

**Case 0 ≤ x ≤ h.**
- Since x ≤ q/2, |x|_q = x.
- Since 0 ≤ h − x ≤ h ≤ q/2, |x − h|_q = h − x.
- Hence Dec = 0 ⇔ x < h − x ⇔ 2x < h ⇔ x ≤ ⌈h/2⌉ − 1 = b₀.

**Case −c+1 ≤ x ≤ −1.**
- |x|_q = −x, because −x ≤ c − 1 ≤ q/2.
- For x − h, the two nearest multiples of q are 0 and −q, at distances h − x and x − h + q = x + c. Since x ≤ −1 and h − c ∈ {0, −1}, we have x + c ≤ h − x. So |x − h|_q = x + c.
- Hence Dec = 0 ⇔ −x < x + c ⇔ −2x < c ⇔ −x ≤ ⌈c/2⌉ − 1 = a₀. ∎

*Machine check:* exhaustive for 4 ≤ q ≤ 2000 (`tests/test_lwe.py`; Phase 3 script).
*Remark (corrected in Phase 13, P13-03):* the region is **asymmetric only for q ≡ 1 (mod 4)** (a₀ = b₀ + 1); for q ≡ 0, 2, 3 (mod 4) it is symmetric. The earlier wording "for odd q" was wrong (q ≡ 3 mod 4 is odd and symmetric). Writing "|d| < q/4" is only an approximation.

## Theorem 3.4 (noise identity; independence of A, s, n) [elementary]
For every key and ciphertext, d − μh ≡ ⟨r, e⟩ (mod q).

*Proof.* d = ⟨b, r⟩ + μh − ⟨Aᵀr, s⟩ = ⟨As + e, r⟩ − ⟨r, As⟩ + μh = ⟨e, r⟩ + μh (mod q). ∎

**Corollary.** The decryption outcome depends only on (e, r, μ, q). Hence both the key-averaged DFR and the per-key DFR(e) are independent of A, s, n and of the distribution of s.
*Machine check:* `test_decryption_noise_identity`.
*Consequence:* in E2, dimension acts **only** through any rule that ties m to n.

## Theorem 3.5 (perfect-correctness threshold) [adapted]
Let M* := ⌈h/2⌉ − 1. Then M* = ⌊(q − 2)/4⌋.

(a) If supp χ ⊆ [−B .. B] and mB ≤ M*, then the scheme never fails (DFR = 0 for every key).

(b) If χ(k) > 0 for all |k| ≤ B, and mB ≥ M* + 1, then DFR_avg ≥ ½ · P[S = M* + 1] > 0.

*Proof of the identity.* Check q mod 4:
- q = 4k: ⌈2k/2⌉ − 1 = k − 1 = ⌊(4k−2)/4⌋.
- q = 4k+1: h = 2k, giving k − 1 = ⌊(4k−1)/4⌋.
- q = 4k+2: h = 2k+1, giving k = ⌊4k/4⌋.
- q = 4k+3: h = 2k+1, giving k = ⌊(4k+1)/4⌋.

*Proof of (a).* Write S = ⟨r, e⟩, so |S| ≤ mB ≤ M*.
- **μ = 0.** We have M* = b₀ ≤ a₀ (because c ≥ h), so S ∈ [−a₀ .. b₀] and decoding is correct by Lemma 3.3.
- **μ = 1.** We need S + h ∉ C₀ mod q. From |S| ≤ M* ≤ ⌊h/2⌋:
  - S + h ≥ h − ⌊h/2⌋ = ⌈h/2⌉ = b₀ + 1;
  - S + h ≤ h + M* ≤ h + ⌊c/2⌋ = q − ⌈c/2⌉ = q − a₀ − 1.

  So S + h lies strictly between the two parts [0 .. b₀] and [q − a₀ .. q − 1] of C₀ (as residues in [0, q)).

*Proof of (b).* With contiguous support, S attains every integer in [−mB .. mB] with positive probability, in particular M* + 1 = b₀ + 1. For μ = 0 the value S = b₀ + 1 decodes to 1. It is not in C₀ because b₀ + 1 < q − a₀, since |C₀| = a₀ + b₀ + 1 < q. Hence DFR_avg ≥ ½ · P[S = b₀ + 1]. ∎

*Counterexample when (b)'s hypothesis fails:* for χ uniform on {−2, 0, 2}, S is always even. If M* + 1 is odd, the bound in (b) is attained by no value, and the true threshold is larger.
*Machine check:* `test_perfect_correctness_threshold_exhaustive` (4 ≤ q < 1500) and `test_threshold_zero_and_first_positive`.
*Numerical illustration:* for q = 257 and χ = CBD(2), M* = 63. Then m = 31 gives DFR = 0 exactly, and m = 32 gives DFR = ½ · 32^{−32} ≈ 3.42·10⁻⁴⁹, matching the computed value.

## Theorem 3.6 (exact DFR formula) [adapted]
Let μ be uniform on {0,1}. Then

  DFR_avg = ½ P[S mod q ∉ C₀] + ½ P[(S + h) mod q ∈ C₀],  with S = Σᵢ rᵢeᵢ,

where rᵢ ~ Bernoulli(½) and eᵢ ~ χ are all independent. Hence S is the m-fold convolution of the law of X = r·e:

  P[X = 0] = ½ + ½χ(0),  P[X = x] = ½χ(x) for x ≠ 0.

For a fixed key, DFR(e) is given by the same formula with only r random, and E_e[DFR(e)] = DFR_avg.

*Proof.* Combine Theorem 3.4 with Lemma 3.3 and condition on μ. Independence of r and e follows from the definitions. The last identity is the law of total probability. ∎
*Machine check:* equality with brute-force enumeration in exact rationals for 6 parameter sets (`test_exact_equals_brute_force`), and E_e[DFR(e)] = DFR_avg exactly for a tiny case.

## Corollary 3.7 (half-lines containing the failure event) [adapted]
- μ = 0 fails ⇒ S ≥ b₀ + 1 or S ≤ −(a₀ + 1).
- μ = 1 fails ⇒ S ≥ ⌊c/2⌋ + 1 or S ≤ −(⌊h/2⌋ + 1).

Consequently, for any right-tail bound T(a) ≥ P[S ≥ a] and symmetric S,

  DFR_avg ≤ ½ [T(b₀+1) + T(a₀+1)] + ½ [T(⌊c/2⌋+1) + T(⌊h/2⌋+1)].

This holds even when wrap-around modulo q occurs.

*Proof.* This is the contrapositive of the two interval arguments in the proof of 3.5(a), which only used −a₀ ≤ S ≤ b₀ (μ = 0), resp. −⌊h/2⌋ ≤ S ≤ ⌊c/2⌋ (μ = 1). ∎

## Lemma 3.8 (moments of the per-term noise) [elementary]
Let χ be symmetric with variance σ² and fourth moment μ₄. Then:
- E X = 0, Var X = σ²/2, E X⁴ = μ₄/2;
- kurt X = E X⁴ / (Var X)² = 2 · kurt χ;
- the excess kurtosis of S is (kurt X − 3)/m.

For CBD(η), kurt χ = 3 − 1/η. For uniform on [−a .. a], kurt χ = (3/5)(3a² + 3a − 1)/(a(a+1)).

*Proof.* Use E[rᵏ] = ½ for k ≥ 1 and the independence of r and e. Excess kurtosis (the fourth cumulant divided by the squared variance) is additive over i.i.d. sums, divided by m. CBD(η) is a sum of 2η centred Bernoulli(½) variables, each with excess kurtosis −2, giving −2/(2η). ∎
*Machine check:* exact Fraction tests (`test_cbd_exact_moments`).
*Consequence:* for every χ with kurt χ > 3/2 (CBD with η ≥ 1, discrete Gaussian, uniform with a ≥ 2), the subset structure makes S **leptokurtic**, i.e. heavier-tailed than the normal law with the same variance. Uniform on {−1, 0, 1} gives excess exactly 0.

*Caution (Phase 13, P13-02):* positive excess kurtosis does **not** imply that the normal approximation underestimates tail probabilities. Counterexample: χ = CBD(1), m = 128, t = 128 = mB: the normal tail exceeds the exact tail by a factor 10^2.66 (exact rational computation, `phase13_17/math/counterexamples.json`). Any statement of the form "this is why the normal approximation underestimates" is withdrawn; the underestimation seen in E5 is an empirical observation for those configurations.

## Lemma 3.9 (truncation of irrational laws) [elementary]
Let χ' be χ conditioned on [−τ, τ], with ε = P_χ[|x| > τ]. Then |DFR_χ − DFR_χ'| ≤ m ε.

*Proof.* TV(χ, χ') = ε, so TV(χ^m, χ'^m) ≤ m ε by subadditivity. DFR is the expectation of a [0,1]-valued function of (e, r, μ), so it changes by at most the total variation. ∎

For D_{ℤ,σ}, ε ≤ 2 Σ_{x>τ} ρ(x) / Σ_{|x|≤τ} ρ(x). Using x² ≥ t² + 2t(x − t) with t = τ + 1,

  Σ_{x≥t} e^{−x²/2σ²} ≤ e^{−t²/2σ²} / (1 − e^{−t/σ²}).

This is implemented in `noise_distributions._gauss_tail_bound`. With the default τ, ε < 10⁻⁷⁰ for all widths used.

## Lemma 3.10 (rounding in non-negative float convolutions) [known in substance; standard floating-point analysis]
If all inputs are non-negative, each output of a float64 convolution satisfies fl(y) = y(1 + δ) with |δ| ≤ (k + 1)u / (1 − (k + 1)u), where k is the number of terms summed and u = 2⁻⁵³. ~~Composing L convolution levels gives a relative error of at most ≈ L(k + 1)u.~~ **Corrected (Phase 13, P13-01/P13-07):** composing is multiplicative, (1+ε_c) ≤ (1+ε_a)(1+ε_b)(1+γ_k), so each squaring roughly *doubles* the relative error; after binary exponentiation to the power m the bound is of order Σ_l 2^{L−l} γ_{k_l}, not L·(k+1)u. The input-pmf error must be included (for Gaussian laws it is up to ≈ 3t·u, not 4u). No cancellation occurs because no subtraction is performed. Underflow below about 10⁻³⁰⁸ adds an absolute error smaller than the length times 10⁻³⁰⁸.

The Phase-4 code used 2·L·len·u, which has no valid derivation (it happened to be numerically larger than the corrected bound in every tested case). Since Phase 13 `dfr_float` uses `certified.float_dfr_certified` (corrected recurrence) and `certified.interval_dfr` gives a bound without floating point.
*Machine check:* the float path agrees with the exact path well within this bound (`test_float_path_within_bound`).

## Proposition 3.11 (importance-sampling estimator) [adapted, Siegmund1976; AG2007]
Let p be the law of X (symmetric), K its CGF, and θ > 0. Use the proposal Q = ½ p_θ^{⊗m} + ½ p_{−θ}^{⊗m} with p_θ(x) = p(x)e^{θx − K(θ)}. The likelihood ratio is

  L = dP/dQ = e^{mK(θ)} / cosh(θS),

and the estimator f(S)·L, with f the μ-averaged failure weight from Theorem 3.6, is unbiased. It satisfies 0 ≤ f·L ≤ e^{mK(θ)}, so its variance is finite.

*Proof.* Π p_{±θ}(Xᵢ) = Π p(Xᵢ) · e^{±θS − mK(θ)}, using K(−θ) = K(θ). Hence Q = P · e^{−mK(θ)} cosh(θS). Since Q > 0 wherever P > 0, E_Q[fL] = E_P[f]. Finally cosh ≥ 1 gives the bound. ∎
*Machine check:* `test_is_unbiased_against_exact`. The coverage study is in E6.

## Known results used without proof
- **Chernoff bound:** P[S ≥ a] ≤ inf_{θ≥0} exp(mK(θ) − θa), by Markov's inequality applied to e^{θS}.
- **Hoeffding:** P[S ≥ a] ≤ exp(−2a² / (m(2B)²)) [Hoeffding1963].
- **Saddlepoint tail approximation** [LR1980]; this project applies it at a − ½ as a continuity correction. This is an *approximation without a proved error bound in this setting*, which is why its error is measured (H3).
- **Central limit theorem** for the normal approximation. The CLT controls absolute, not relative, error in the tails, so the relative accuracy of the normal approximation is precisely what E5 measures.
