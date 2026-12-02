# Scientific novelty matrix (Phase 29.2)

**Conclusion unchanged: scientific novelty is not established.** No priority claim is made.

## Literature access in Phase 29.2 (2 December 2026)
| Source | Attempt | Result |
|---|---|---|
| Zhou et al. 2026, ePrint 2026/1350 | PDF fetched this time (earlier refused) | full text processed by an automated summariser, **not read line by line by a human or in full by us**; findings below |
| Cam 2026 (ePrint 2026/2751), Xiao 2026 (2026/2250) | PDF | refused (robots); abstract only (as before) |
| Yavas–Chen–Kadlec 2026 (MLST, doi 10.1088/2632-2153/ae3f75) | IOP article page | refused (robots); abstract only |
| WWJ2024 | — | not accessible (as before) |
| Daniels 1987, Butler 2007 | search | no legal open copy found; only secondary statements (below) |
| Fung & Robinson 2006, Stat. Prob. Letters 76(14) 1465–1469 | search (abstract) | newly identified relevant prior work on continuity corrections for integer-valued saddlepoint approximations |

What the processed Zhou 2026 full text says (via the summariser; to be confirmed by a human reader): it uses a saddlepoint approximation
for the tail of a weighted chi-squared variable (Lugannani–Rice-type form with w and v) applied per block, and reports
**no saddlepoint-versus-exact comparison and no approximation error**; no continuity correction for discrete noise (probability tables
and convolutions are used instead); **no per-key analysis**; no rigorous certification of the saddlepoint result
(only a truncation bound 2^{−prec} for a series).
Secondary sources state that Butler (2007, p. 114) describes the second continuity correction with the saddlepoint solved at
u − ½, which matches our CC2 definition. Fung & Robinson (2006, abstract) report that continuity corrections do not always improve
the tail accuracy of integer-valued saddlepoint approximations — so the question we benchmark is a known one.

## Classification
| # | Result | Class | Reason |
|---|---|---|---|
| 1 | decoding regions, threshold mB ≤ ⌊(q−2)/4⌋, exact DFR formula | **known / direct consequence** | elementary consequences of Regev's scheme; corrected remark on −(M*+1) is a minor clarification |
| 2 | noise identity, moments (Lemma 6) | **known** | standard |
| 3 | per-key reduction to (T, \|e\|-histogram); even-q reflection; zero condition; moment recursion mod q | **direct consequences**, novelty not established | short proofs; per-key/weak-key analysis exists for real schemes (failure boosting literature); no source found stating these toy-scale identities, but absence of evidence is not evidence of novelty |
| 4 | exact rational DFRs (incl. 10⁻³⁵⁸, 10⁻⁶⁹⁰) | **reproduced/standard method** | exact convolution is standard (FWZ2022-type); our values are new numbers, not a new method |
| 5 | benchmark of normal / LR hybrid / CC1 / CC2 / SPMF against exact values on 174 + 131 configurations | **methodological contribution (benchmark)**, novelty not established | the methods are known (Lugannani–Rice 1980, Daniels 1987, Butler 2007); the general question is known (Fung & Robinson 2006); Zhou 2026 does not compare with exact values. A benchmark for lattice-type sums may be useful, but CK2026 (exact-tail keywords) is unread |
| 6 | rare-key effect (median per-key DFR exactly 0 in 42/56 configurations, mean carried by rare keys; rigorous zero mass) | **reproduction of a known phenomenon** with rigorous toy-scale quantification | qualitatively known from weak-key/failure-boosting work |
| 7 | certified numerics (dyadic interval arithmetic, A5 removed, proved erfc enclosure via repeated-integral continued fraction) | **methodological/engineering contribution**, not new mathematics | interval methods and the erfc continued fraction are classical (Arb/MPFR do this with full rigour); our contribution is a dependency-free, documented implementation for this study |
| 8 | the six DG configurations certified in Phase 29.2 (exploratory) | **new data points**, not new results | extend the benchmark; same conclusions |

## What would be needed to establish novelty
Full reading (by the author or a human expert) of CK2026, WWJ2024, Daniels 1987, Butler 2007 (chapters 1–2), Fung & Robinson 2006,
and of failure-boosting/weak-key papers; then a judgement by a lattice-cryptography expert whether a toy-scale exact benchmark has
value for real-scheme DFR estimation.

Sources (not cited inline above): Zhou et al., Cryptology ePrint Archive 2026/1350 (PDF); Fung & Robinson (2006),
https://econpapers.repec.org/RePEc:eee:stapro:v:76:y:2006:i:14:p:1465-1469; secondary description of Butler (2007, p. 114) in
arXiv:2110.04025.
