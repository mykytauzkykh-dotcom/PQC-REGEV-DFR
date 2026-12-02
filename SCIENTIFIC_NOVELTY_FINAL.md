# Scientific novelty — final assessment (Phase 23)

Classification per item in `NOVELTY_MATRIX.csv`. Summary:

| Class | Results |
|---|---|
| **Known** | certified DFR evaluation (BKLSS2025, DT2026); threshold q/4 rule; importance sampling by exponential tilting; heterogeneity of per-key DFR (FWZ2022) |
| **Known in a more general form** | exact decoding regions; exact threshold with the support assumption; converse failure for sparse supports; kurtosis counterexample |
| **Reproduced** | exact rational DFR for toy Regev; normal-approximation underestimation on the 131 + 174 configurations; per-key heterogeneity; sampling law of K-key means |
| **Novelty not established** | per-key reduction to (T, |e|-histogram) (Lemma 7); moment recursion (Proposition 9); empirical accuracy of CC1/CC2 for Regev DFR on 131 + 172 configurations |
| **Potentially new (minor, unverified)** | exact laws of DFR(e) for several toy laws computed without key enumeration; the reflection property DFR(−e) = DFR(e) exactly for even q, failing for odd q; the observation that (T, histogram) is not the coarsest invariant |
| **Refuted (our own earlier claims)** | kurtosis explains normal underestimation; "factor ≈ 1200" as a characteristic constant; Phase-13 Gaussian certificates for the float σ (they bracketed repr(σ)) |

**Conclusion.** No result can currently be presented as an original research contribution. The defensible outcome is a careful,
reproducible methodological and replication study with exact ground truth, certified numerics under stated assumptions, documented
negative results and corrections. The "potentially new" items are elementary; whether they are new can only be decided after the
unread texts (CK2026, WWJ2024, Zhou2026, Xiao2026, Cam2026, Daniels 1987, Butler 2007) are read and an expert is asked. This file does
not try to create novelty where none is established.
