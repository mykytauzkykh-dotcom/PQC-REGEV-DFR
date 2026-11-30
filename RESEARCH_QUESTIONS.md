# RESEARCH QUESTIONS — Phase 2 (proposal; pending approval)

Main direction: **C (finite-parameter accuracy), measured by A (exact ground truth)**, with one secondary experiment **B**.
Scheme: Regev's one-bit LWE encryption [Regev2009] with subset-sum randomness r ∈ {0,1}^m. An LP-style scheme [LP2011] appears only in the E9 bridge.

Notation (to be fixed rigorously in Phase 3):
- S = Σᵢ rᵢeᵢ is the accumulated decryption noise.
- t(q) is the exact decision margin.
- DFR is the probability that decryption returns the wrong bit.

Estimands:
- **DFR_avg**, averaged over key generation and encryption randomness;
- **DFR(e)**, conditional on a fixed error vector e of the key.

| ID | Question | Type | Main experiment |
|---|---|---|---|
| RQ0 | What is the exact correctness condition, including the rounding regions for even and odd q, ties, and wrap-around mod q? For which (m, B, q) is the scheme perfectly correct (DFR = 0)? | Mathematical (proof) | Phase 3; checked by E5 |
| RQ1 | How large are the absolute and relative errors of (a) the normal approximation with and without continuity correction, (b) Hoeffding, (c) the optimised Chernoff bound and (d) the saddlepoint approximation, relative to the exact DFR_avg, as functions of noise level, m and q? | Computational / methodological | E1, E3, E5 |
| RQ2 | How does this approximation error behave as parameters approach the perfect-correctness threshold m·B ≈ t(q)? | Computational | E2, E5 |
| RQ3 | How is DFR(e) distributed across keys (mean, coefficient of variation, upper quantiles)? How does the spread change as DFR_avg decreases? | Computational, with partial analytic explanation | E5 (per-key), E10 |
| RQ4 (secondary, B) | At equal variance, how does the DFR differ between uniform, centred binomial, discrete Gaussian and rounded continuous Gaussian noise, and does tail shape (kurtosis, cumulant generating function) predict the ordering? | Computational + analytic | E4 |
| RQ5 (supporting, D) | Under which conditions does importance sampling with two-sided (mixture) exponential tilting reproduce exact DFR values within its confidence intervals, and with what variance reduction compared with direct MC? | Methodological | E6 |

Educational questions (no research claims): E7 (geometry of rounding regions), E8 (cyclic and negacyclic NTT; why q = 3329 allows only an incomplete transform), E9 (from scalar LWE to module polynomial arithmetic).

## Success criteria for the study

1. Every reported "exact" value is reproduced by **two independent implementations**: a DP/convolution, and brute-force enumeration or `Fraction` arithmetic at tiny sizes.
2. Every Monte Carlo point estimate comes with a Wilson or Clopper–Pearson interval and the estimand it targets (per-key or averaged). Every zero-failure result is reported as an upper bound, never as zero.
3. For every RQ there is a **pre-registered** hypothesis (see `HYPOTHESES.md`). Results that refute a hypothesis are reported as such.
4. All figures are regenerated from saved raw data by one command, with seeds recorded.
5. No statement about ML-KEM security or correctness is derived from toy results.
6. The author can re-derive the correctness condition (RQ0) and explain each figure without AI help (Phase 12 check).
