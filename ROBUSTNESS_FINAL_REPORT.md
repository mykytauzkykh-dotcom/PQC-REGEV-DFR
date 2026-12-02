# Robustness — final report (Phase 27)

| Conclusion | Before Phase 27 | After Phase 27 |
|---|---|---|
| Median per-key DFR = 0 in 42/56 configurations | from float enumeration | **exact** (structural zeros; P0 ≥ ½ proved numerically with margin) |
| Mean of 1000 keys = 0 with ≥ 99% probability in 28/56 | simulated | **exact** (P0^1000 ≥ 0.99 in the same 28) |
| Simulated zero-mean frequencies | — | 166/168 inside 99% CP intervals of the exact values |
| Holm: one rejection (E3b) among 89 | stored p-values | recomputed, identical |
| E3b explanation | "type-I error, cannot be proven" | "possible type-I error; sampler defect not excluded" (wording softened) |
| CC1/CC2 within 10% on the Phase-21 grid | 178/180 rows evaluated | 180/180 (2 rows fixed by evaluating the CGF on positive atoms) |
| Hybrid LR variant | within 10% at about half | unchanged; also outside at the 2 new rows |
| IS likelihood ratio | stated for symmetric laws | necessity of symmetry confirmed by counterexample |

No conclusion was reversed. Computational limits: per-key enumeration needs symmetric finite laws and grows as C(m + B, B) classes
(70.6 million atoms for CBD(3), m = 128); Gaussian per-key laws are available only through moments (k = 2); interval certificates
for m = 512 Gaussian configurations were dropped by Amendment A2 (cost).
