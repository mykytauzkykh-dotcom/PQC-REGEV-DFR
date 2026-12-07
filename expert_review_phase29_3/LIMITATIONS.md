# Limitations
* Toy parameters; one-bit Regev with subset-sum randomness; nothing transfers to ML-KEM without separate analysis.
* Proofs checked only by the AI that wrote them; no formal verification (Lean unavailable).
* Gaussian certificates conditional on A1–A5; no Arb/MPFR cross-check (unavailable in the build environment).
* Approximation errors are measured on grids, not bounded by theorems.
* Closest literature (CK2026, Zhou2026, Xiao2026, Cam2026, WWJ2024, Daniels 1987, Butler 2007) read at abstract level or not at all.
* Per-key enumeration limited to symmetric finite laws and moderate m; Gaussian per-key laws only through first two moments.
* One Holm rejection (E3b) is unexplained beyond a plausible type-I error.
