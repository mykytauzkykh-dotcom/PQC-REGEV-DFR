# REVISED THEOREMS AND PROOFS (Phase 13.2)

Status: reconstructed from first principles by the AI assistant (2026-11-30), then cross-checked against the
Phase 3 text and against exhaustive/exact computations (`verification/counterexample_search.py`,
`phase13/math/COUNTEREXAMPLE_SEARCH.json`). **These proofs are AI-written and not yet human-verified.**

Labels: **[confirmed]** unchanged in substance; **[corrected]** the Phase 3 statement or its use in the manuscript
needed correction; **[new]** added in Phase 13.

Notation: q ≥ 2 an integer; h = ⌊q/2⌋, c = q − h = ⌈q/2⌉; |x|_q = min_k |x − kq|;
a₀ = ⌈c/2⌉ − 1; b₀ = ⌈h/2⌉ − 1; C₀ = {−a₀, …, b₀} mod q; M* = ⌈h/2⌉ − 1.

---

## R1. Scheme equations [confirmed]
KeyGen: b = As + e. Enc(μ): u = Aᵀr, v = ⟨b, r⟩ + μh. Dec: d = v − ⟨u, s⟩ (all mod q).
These are the equations of the cryptosystem in [Regev2009, §5] in the notation used here (r ∈ {0,1}^m chooses a
random subset of the m public samples; bit 1 is encoded as ⌊q/2⌋). Regev's paper uses a specific error
distribution and parameter regime; the correctness analysis below is for an arbitrary error law χ.

## R2. Noise identity [confirmed]
d ≡ ⟨r, e⟩ + μh (mod q), because ⟨As + e, r⟩ − ⟨Aᵀr, s⟩ = ⟨e, r⟩ (both inner products ⟨As, r⟩ and ⟨Aᵀr, s⟩
equal rᵀAs). Consequently the decryption outcome — and every failure probability — is a function of (e, r, μ, q)
only; A, s, n and the law of s are irrelevant. *Scope:* this holds for Regev's scheme. It does not hold for schemes
whose noise contains products with the secret (e.g. LP/Kyber: ⟨e, r⟩ − ⟨s, e₁⟩ + e₂).

## R3. Decoding region (Lemma 3.3) [confirmed, extended to q ≥ 2]
Dec_q(x) = 0 ⇔ x mod q ∈ C₀ (decoder: 0 iff |x|_q < |x − h|_q, ties → 1).
*Proof* as in Phase 3 (two cases on the representative x ∈ [−c+1, h]); the case analysis uses only q ≥ 2.
*Exhaustive check:* all residues for 2 ≤ q ≤ 3000, no counterexample.
**Ties [new, corrected statement].** A tie |x|_q = |x − h|_q occurs iff q ≢ 2 (mod 4): at x = h/2 when h is even,
and at x = −c/2 when c is even. (Phase 3 did not state when ties occur; an early Phase 13 conjecture "iff h even" was
refuted by the search and is not used.) For odd q the region is asymmetric (a₀ = b₀ + 1 iff q ≡ 1 mod 4).

## R4. Perfect-correctness threshold (Theorem 3.5) [confirmed + corrected converse]
(a) **Sufficiency [confirmed].** If supp χ ⊆ [−B, B] and mB ≤ M*, decryption never fails.
Identity M* = ⌈⌊q/2⌋/2⌉ − 1 = ⌊(q − 2)/4⌋ for all q ≥ 2 (case analysis q mod 4; exhaustive check 2 ≤ q ≤ 3000).
Proof unchanged: μ = 0 needs |S| ≤ b₀ (b₀ = M* ≤ a₀); μ = 1 needs b₀ + 1 ≤ S + h ≤ q − a₀ − 1, which follows from
|S| ≤ M* ≤ min(⌊h/2⌋, ⌊c/2⌋).

(b) **Converse, Phase 3 version [confirmed].** If χ(k) > 0 for all |k| ≤ B and mB ≥ M* + 1, then
DFR ≥ ½ P[S = M* + 1] > 0. (Contiguity makes every integer in [−mB, mB] attainable; S = b₀ + 1 lies outside C₀
because b₀ + 1 < q − a₀.)

(b′) **Converse without contiguity [new; replaces the claim, made in Phase 3's counterexample remark, that
contiguity is the essential assumption].** If χ(B) > 0 and M* < mB ≤ q − a₀ − 1, then
DFR ≥ ½ (χ(B)/2)^m > 0.
*Proof.* With probability (χ(B)/2)^m all rᵢ = 1 and all eᵢ = B, so S = mB. Since b₀ + 1 = M* + 1 ≤ mB ≤ q − a₀ − 1,
the residue mB mod q is not in C₀, so μ = 0 decodes to 1. ∎
*Why the upper condition is needed:* the naive converse "mB > M* ⇒ DFR > 0" is false. Search over all 15 symmetric
supports in [−4, 4] (2608 cases, 4 ≤ q ≤ 40, m ≤ 6) found 6 counterexamples, all of the form supp = {−4, 0, 4} with
q = 4, where every S is a multiple of q (S ≡ 0) — the noise is invisible modulo q. Contiguity is sufficient but not
necessary.

**Small moduli [new].** For 2 ≤ q ≤ 5, M* = 0: perfect correctness requires S ≡ 0, i.e. degenerate noise. Results are
only meaningful for larger q; all experiments used q ≥ 61.

## R5. Exact key-averaged DFR (Theorem 3.6) [confirmed]
DFR_avg = ½ P[S mod q ∉ C₀] + ½ P[(S + h) mod q ∈ C₀], S = Σ rᵢeᵢ, with rᵢ ~ Bernoulli(½), eᵢ ~ χ, μ uniform, all
independent. The formula needs **neither symmetry of χ nor absence of wrap-around** (checked by enumeration for an
asymmetric law {−1, 2} and for heavy wrap-around, 90 configurations, exact rational equality).
*Independence is necessary:* with fully correlated errors (all eᵢ equal), q = 13, m = 4, CBD(1), the true DFR is 1/16
whereas the i.i.d. formula gives 7/2048.

## R6. Exact per-key DFR [confirmed]
DFR(e) = 2^{−m} Σ_{r ∈ {0,1}^m} ½ ([⟨r, e⟩ mod q ∉ C₀] + [(⟨r, e⟩ + h) mod q ∈ C₀]); E_e[DFR(e)] = DFR_avg.
**[new]** DFR(e) depends on e only through the multiset {eᵢ}, i.e. the histogram (n_v)_v of values; for symmetric
supports S = Σ_v v·(Bin(n_v, ½)) — this is exploited for the exact key distribution in Phase 13.6.

## R7. Moments and kurtosis (Lemma 3.8) [confirmed formula; corrected interpretation]
Var X = σ²/2, E X⁴ = μ₄/2, kurt X = 2 kurt χ, and the excess kurtosis of S is (kurt X − 3)/m.
CBD(η): kurt = 3 − 1/η; uniform on [−a, a]: kurt = (3/5)(3a² + 3a − 1)/(a(a + 1)). Both verified exactly for
a, η < 40. Terminology: *kurtosis* is E X⁴/Var²; *excess kurtosis* is kurtosis − 3. kurt(r·e) = 6 − 2/η for CBD is a
kurtosis (not an excess kurtosis); the excess kurtosis of S is (3 − 2/η)/m.
**Correction.** The Phase 3/manuscript sentence "S is leptokurtic, i.e. heavier-tailed than the normal law" is an
invalid inference. Positive excess kurtosis is a fourth-moment property and does **not** imply P(S ≥ t) ≥ normal tail:
every bounded S has a zero tail beyond mB, and the exact search found the normal approximation **over**estimating
P(S ≥ t) at t = mB (CBD(1), m = 64: exact 1.59·10⁻⁵⁸, normal 6.39·10⁻⁵⁸). A first-order Edgeworth expansion suggests
underestimation for moderate t when the excess kurtosis is positive, but that is a heuristic with an O(1/m) error,
not a theorem. The observed underestimation (1259 of 1260 tested tail points with t ≤ mB) is an **empirical
regularity of the tested grid**, not a general result.

## R8. Truncation and rounding bounds (Lemmas 3.9–3.10) [confirmed, with scope note]
Truncation: |DFR_χ − DFR_χ′| ≤ m·P_χ[|e| > τ] (total variation). Rounding: for float64 direct convolutions of
non-negative arrays each output has relative error ≤ γ_k = ku/(1 − ku) per level (standard bound for sums of
non-negative products, any summation order), compounded over L levels. Underflow below the smallest normal number
adds an absolute error ≤ (array length)·2⁻¹⁰²². **These bounds do not apply to the FFT path** (FFT convolution has
an absolute, norm-wise error); Phase 13.8 replaces the FFT path for E3b by the direct bounded path.

## R9. Importance sampling (Proposition 3.11) [confirmed]
For symmetric p, Q = ½p_θ^{⊗m} + ½p_{−θ}^{⊗m}: dP/dQ = e^{mK(θ)}/cosh(θS) ≤ e^{mK(θ)}; the estimator f·dP/dQ is
unbiased and has finite variance. Verified by full enumeration (3 configurations; identity to 10⁻¹²).
*Scope:* if p were not symmetric, K(θ) ≠ K(−θ) and the weight is 1/(½e^{θS−mK(θ)} + ½e^{−θS−mK(−θ)}).

## R10. Chernoff and Hoeffding bounds [confirmed]
Chernoff: P[S ≥ t] ≤ inf_{θ≥0} exp(mK(θ) − θt) (Markov on e^{θS}). Hoeffding: X ∈ [−B, B] ⇒
P[S − ES ≥ t] ≤ exp(−2t²/(m(2B)²)) = exp(−t²/(2mB²)) [Hoeffding1963]; ES = 0 for symmetric χ. Exact check:
no violation at 315 tail points (CBD(1..3), m ∈ {4, 16, 64}).

## R11. Failure set inside half-lines (Corollary 3.7) [confirmed]
μ = 0 fails ⇒ S ∉ [−a₀, b₀]; μ = 1 fails ⇒ S ∉ [−⌊h/2⌋, ⌊c/2⌋]. Hence bounds on the four half-line tails bound the
DFR even with wrap-around. Approximations (normal, saddlepoint) are applied to the periodic failure set {s : s mod q
fails}, which is the exact failure set.
