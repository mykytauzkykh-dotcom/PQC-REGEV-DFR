# RESEARCH GAP ANALYSIS — Phase 1

Drafted with AI assistance, 2026-11-30. The analysis is based on the 50 sources in `REFERENCES.bib`, mostly read at the abstract level. A "gap" below means *not found in this search*. It does **not** mean the work does not exist.

## 1. What is already well covered (not gaps)

| Topic | Covered by | Consequence for this project |
|---|---|---|
| Exact DFR of real schemes via convolution, under independence assumptions | Kyber2021spec, KyberSecEst, CK2026, Cam2026 | Reproducing this is *replication*, not novelty |
| Dependence between coefficient failures | DVV2019, FWZ2022 | State independence assumptions explicitly; do not claim to discover dependence |
| Key-conditional DFR for real Kyber keys | FWZ2022, DGJNVV2019 (weak keys) | Per-key DFR heterogeneity is known *in principle* |
| Effect of noise or secret distribution on DFR | BGPT2019, SLZ2024, ADPS2016 | Distribution comparison at equal variance is at most a partial gap |
| Exact tails via exponential tilting | Xiao2026 | Tilting itself is not new for DFR |
| Analytic approximations (chi-squared, saddlepoint) | Zhou2026, FLZ2026 | A saddlepoint comparison is not new as a method |
| Exact tails vs Hoeffding/Bernstein for CBD noise | CK2026 | Closest prior art to Direction A |
| Numerical precision of DFR computation | WWJ2024 | Must cite; can adopt their concerns |
| Formal verification of DFR bounds | BKLSS2025 | Direction E is not novel; at most an application |
| Binomial CIs, zero-failure bounds, IS theory | Wilson1927, CP1934, BCD2001, HLH1983, Siegmund1976, Sadowsky1996, AG2007 | Standard tools, used as such |

## 2. Candidate gaps (narrow, and still to be confirmed)

**G1. Exact small-parameter ground truth for Regev's original one-bit scheme.**
Regev's scheme [Regev2009] uses subset-sum randomness r ∈ {0,1}^m, which differs from the LP/Kyber structure. At toy (n, m, q), its DFR can be computed **exactly, in rational arithmetic**, both averaged over keys and for each fixed key. No paper found publishes a reusable benchmark of this kind with exact values.
*Value:* mainly methodological and educational, as a validation set for estimators.
*Risk:* textbook-level; reviewers may consider it trivial.

**G2. Accuracy of standard approximations in the finite-parameter regime, against exact values.**
The question is how wrong the normal approximation, Hoeffding, Chernoff (the optimised exponential bound) and the saddlepoint approximation are at small m and q. This includes:
- the regime just above the perfect-correctness threshold m·B ≈ q/4, where the true DFR is exactly 0 below the threshold while every continuous approximation is positive;
- the effect of parity of q and of rounding ties.

CK2026 does a related comparison for Kyber-like parameters and Zhou2026 for encoded schemes. The **toy, unstructured, near-threshold** regime was not found.
*Value:* modest; a measurable, falsifiable question.
*Risk:* partial overlap with CK2026.

**G3. Distribution of per-key DFR in Regev's scheme.**
For a fixed error vector e, the failure probability over r is a subset-sum tail. Its distribution across keys (variance, skewness, fraction of "weak" keys) is exactly computable at toy size. FWZ2022 studies concrete Kyber keys. An exact *distribution over keys* for the unstructured scheme was not found.
*Value:* modest. It connects to failure-boosting intuition [DGJNVV2019] and gives a principled reason why binomial CIs over many encryptions under one key estimate the *per-key* DFR, not the average.

**G4. Equal-variance distribution comparison with exact values, including discrete vs rounded Gaussian.**
Compare uniform, CBD, discrete Gaussian and rounded continuous Gaussian at equal variance. The hypothesis is that the DFR ordering is governed by tail heaviness (e.g. kurtosis and the cumulant generating function), not by variance alone. BGPT2019 and SLZ2024 cover parts of this for real schemes.
*Value:* small, but a clean controlled experiment.
*Risk:* largely expected from large-deviation theory, so a confirmation rather than a discovery.

**G5. Importance sampling validated against exact ground truth.**
Exponential tilting for the two-sided event |S| ≥ t (mixture tilting), with relative-error and effective-sample-size diagnostics checked against exact values.
*Value:* educational and methodological.
*Risk:* standard rare-event methodology [Siegmund1976, Sadowsky1996, AG2007]; Xiao2026 already uses tilting, though exactly rather than as a simulation.

## 3. What is *not* a gap and must not be claimed

- Showing that DFR grows with noise, dimension or 1/q.
- Implementing Regev or toy LWE encryption.
- Showing that the NTT is faster than schoolbook multiplication.
- Any statement about the security or correctness of ML-KEM based on toy experiments.
- "Experimental confirmation" of probabilities smaller than about 10⁻⁶ from direct Monte Carlo.

## 4. Conclusion

The defensible gap is narrow: **G1 + G2 (with G3 as part of G1, and G4 as one controlled secondary experiment)**. Together they form a methodological study with exact ground truth at toy parameters. Its honest classification is *methodological / replication / educational computational study*, not new cryptographic results. See `NOVELTY_ASSESSMENT.md`.
