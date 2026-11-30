# ASSUMPTIONS AND LIMITATIONS — Phase 3

## Modelling assumptions

| # | Assumption | Where used | If violated |
|---|---|---|---|
| A1 | rᵢ i.i.d. Bernoulli(½), independent of e and μ | Thm 3.6, all exact values | The DFR formula changes. With biased r, Var X = pσ² and the kurtosis changes |
| A2 | eᵢ i.i.d. from a symmetric law χ | Thm 3.6, Lemma 3.8, symmetry in approximations | With asymmetric χ, left and right tails differ. The code assumes symmetry in `dfr_approx` (checked by `is_symmetric`) |
| A3 | μ uniform on {0,1} | Definition of DFR_avg | Report the per-bit DFRs separately |
| A4 | Ties decode to 1 (Definition 3.2) | Lemma 3.3, all values | A different tie rule shifts the regions by one point when h is even |
| A5 | Contiguous support of χ | Thm 3.5(b) | Sufficiency (a) still holds; the exact threshold can be larger |
| A6 | One-bit messages | Whole study | Multi-bit schemes have dependent failures [DVV2019] |
| A7 | PRNG = PCG64 (non-cryptographic) | MC, IS | Statistical quality is adequate for simulation. The PRNG must never be used for keys |

## Numerical assumptions

- Exact rational values for uniform and CBD noise.
- Discrete and rounded Gaussian noise: float64 with truncation (Lemma 3.9) and rounding (Lemma 3.10) bounds. The reported error bars are rigorous under IEEE-754 round-to-nearest.
- The saddlepoint and normal approximations have **no proved error bound** here; their error is what is measured.

## Scope limitations

1. Toy parameters (q ≤ ~4100, m ≤ ~2300) provide **no security**. No security estimate is made.
2. The results concern Regev's subset-sum scheme. Kyber/ML-KEM noise is a sum of products of CBD variables plus compression errors; conclusions do not transfer numerically.
3. Direct MC cannot confirm probabilities below about 10⁻⁶ on this hardware. Smaller values rest on exact computation or IS validated against exact values.
4. The NTT timing is pure Python. Only asymptotic scaling and ratios are meaningful, not absolute speeds.
5. The incomplete NTT for q = 3329 is verified only against schoolbook multiplication, not against official FIPS 203 test vectors. **No conformance claim.**
6. The literature was read mostly at abstract level; novelty statements are provisional.
7. Verification and audit were performed by the same AI system that wrote the code. This is not an independent human review.
