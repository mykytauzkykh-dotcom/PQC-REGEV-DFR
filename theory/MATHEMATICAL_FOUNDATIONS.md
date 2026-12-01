# MATHEMATICAL FOUNDATIONS — Phase 3

Drafted with AI assistance (2026-11-30). The proofs are in `THEOREMS_AND_PROOFS.md`, and the LaTeX version of the main derivations is in `DERIVATIONS.tex`.

> Educational and research implementation. Not intended for production cryptographic use.

## 1. From exact congruences to congruences with errors

A system of exact congruences b ≡ As (mod q) is solved by Gaussian elimination modulo q, in polynomial time. LWE adds a small error vector: b ≡ As + e (mod q). Elimination takes linear combinations of rows, and these combinations also add up the errors, so after a few steps the accumulated error fills Z_q and carries no information. This is the intuition, and not a proof, for why the problem is believed to be hard [Regev2010survey].

The same accumulation of errors is what threatens *correctness*. Decryption computes one specific linear combination, ⟨r, e⟩, of the key errors (Theorem 3.4). Correctness holds exactly when this combination stays inside the decoding region of Lemma 3.3.

## 2. Objects and parameters

| Symbol | Meaning |
|---|---|
| n | dimension of the secret s ∈ Z_q^n |
| m | number of LWE samples (rows of A) |
| q | modulus (any integer q ≥ 4 for correctness analysis; primes are used in experiments) |
| χ | error law on ℤ; e ← χ^m |
| r | encryption randomness, uniform in {0,1}^m (random subset of samples) |
| S = ⟨r, e⟩ | accumulated decryption noise |
| h = ⌊q/2⌋, c = ⌈q/2⌉ | encoding of bit 1; complementary half |
| C₀ = {−a₀..b₀} | residues decoded as 0 (Lemma 3.3) |
| M* = ⌊(q−2)/4⌋ | perfect-correctness bound (Theorem 3.5) |

## 3. The one-bit scheme and its exact correctness condition

These are Definitions 3.1 and 3.2 and Lemma 3.3. Two points matter in practice:

1. **The decoder must be specified exactly, including ties.** For q ≡ 1 (mod 4) the region decoded as 0 is asymmetric; for other q it is symmetric (corrected in Phase 13; the earlier text said "for odd q"). For q = 257 it is [−64 .. 63]. The rule "|d| < q/4" is an approximation.
2. **Modular wrap-around.** When |S| can exceed about q/2, the failure set is periodic modulo q (Theorem 3.6 works with S mod q). Bounds remain valid through Corollary 3.7. Normal and saddlepoint approximations are applied to the periodic failure set.

## 4. Noise distributions

| Law | Support | Variance | kurt χ | Exact rationals? |
|---|---|---|---|---|
| uniform U[−a..a] | [−a..a] | a(a+1)/3 | (3/5)(3a²+3a−1)/(a(a+1)) | yes |
| centred binomial CBD(η) | [−η..η] | η/2 | 3 − 1/η | yes |
| discrete Gaussian D_{ℤ,σ}: P(x) ∝ exp(−x²/2σ²) | ℤ | ≈ σ² (not exactly for small σ) | ≈ 3 | no (irrational normaliser) |
| rounded Gaussian ⌊N(0,s²)⌉ | ℤ | ≈ s² + 1/12 | < 3 for small s | no |

**Discrete Gaussian ≠ rounded continuous Gaussian.** They are different laws. At width 1, the discrete Gaussian has variance 0.99999979, while the rounded Gaussian has variance 1.0833. In equal-variance comparisons (E4), each law's width parameter is solved numerically so that the *actual* variances agree to within 10⁻¹⁰.

## 5. Convolutions and characteristic functions

S is the m-fold convolution of X = r·e. Its probability generating function is G_S(z) = G_X(z)^m. This is how the exact path computes it: binary exponentiation of an integer polynomial. The characteristic function is φ_S(t) = φ_X(t)^m. The cumulant generating function K_S = mK_X drives:
- the Chernoff bound, inf_θ exp(mK(θ) − θa);
- the saddlepoint equation K'(θ̂) = a/m;
- the exponential tilting used in importance sampling.

All three are built from the same function K, which makes their comparison natural.

## 6. Normal approximation and its limits

By the CLT, S/√(m Var X) → N(0,1). The CLT bounds the *absolute* error of the distribution function, of order m^{−1/2} for lattice laws. It says nothing about the *relative* error of tail probabilities of order 10⁻¹⁰. Lemma 3.8 predicts the sign of the deviation in the moderate tail: S is leptokurtic, so the normal law with the same variance underestimates the tail. Near and beyond the support bound mB, the true tail is exactly 0 while the normal tail is positive, so the error changes sign. This is hypothesis H1, tested in E5.

## 7. Concentration inequalities

- **Hoeffding** uses only the range [−B, B]. It ignores the actual variance Var X = σ²/2, which can be much smaller than B², so it is exponentially loose (H2a).
- **Chernoff** with the exact CGF is the tightest bound of the form exp(−rate). Its looseness compared with the exact tail is expected to be only polynomial (H2b).

## 8. Dependence; conditional and unconditional probabilities

- Given the key (e fixed), different encryptions are i.i.d. through r and μ. Empirical frequencies under one key therefore estimate **DFR(e)**, not DFR_avg.
- Encryptions under the same key are **not** independent with respect to the key-averaged law: they share e. For this reason binomial intervals for DFR_avg require a fresh key per trial (Protocol §2).
- E_e[DFR(e)] = DFR_avg (Theorem 3.6). The *spread* of DFR(e) is the object of H4.
- Multi-bit messages encrypted with the same r, as in Kyber-like schemes, have dependent coefficient failures [DVV2019]. This project analyses one bit only.

## 9. Rare events

When the DFR is p, direct Monte Carlo needs about 400/p trials for 10 % relative precision. Exponential tilting moves the sampling distribution towards the failure region. Because the failure event is two-sided, a mixture of +θ and −θ tilts is used [Sadowsky1996]. Proposition 3.11 gives unbiasedness and a bounded likelihood ratio.

## 10. From LWE to Ring-LWE, Module-LWE and ML-KEM (preview of E9)

Replace ℤ_q by the ring R_q = ℤ_q[X]/(X^N + 1), and scalars by polynomials:
- **Ring-LWE** [LPR2010]: one polynomial sample (a, as + e) replaces N scalar samples.
- **Module-LWE** [LS2015]: vectors of k polynomials.
- **Negacyclic multiplication** in R_q is what the NTT accelerates. For q = 3329 and N = 256, only 256-th roots of unity exist, so the transform used in ML-KEM [FIPS203] stops at quadratic factors.

The decryption noise in such schemes is a sum of *products* of small polynomials, not a subset sum. The toy results of this project therefore **do not transfer numerically** to ML-KEM.
