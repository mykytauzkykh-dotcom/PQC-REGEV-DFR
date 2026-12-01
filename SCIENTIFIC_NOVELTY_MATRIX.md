# Scientific novelty matrix (Phase 14)

Categories: **established** (in the literature), **elementary** (follows in a few lines from definitions;
likely folklore even if no citation was found), **replication** (a known phenomenon reproduced in a new
toy setting), **methodological** (a known technique applied or packaged carefully), **potentially original**
(no prior statement found in the sources inspected, but the search is not exhaustive), **unresolved**
(the overlapping source could not be read).

| # | Claim of the project | Category | Evidence / closest source | What may be claimed |
|---|---|---|---|---|
| 1 | Perfect correctness iff the noise support is within M* = ⌊(q−2)/4⌋ (with the P13-06 support assumption) | elementary / established | The "error ≤ q/4 ⇒ correct decryption" fact is textbook (e.g. MIT 6.5610 and Columbia LWE lecture notes); the exact integer threshold with the tie convention is a short computation | "We record the exact integer threshold for our decoder convention." Not a contribution. |
| 2 | Decoding regions differ by residue class of q mod 4 (q≡3 mod 4 symmetric) | elementary | Direct computation (Lemma 3.3, corrected in P13-03) | Statement of a convention-dependent detail only |
| 3 | Exact rational DFR of one-bit Regev at toy parameters | replication / methodological | Convolution of noise laws is the standard method (pq-crystals script, SLZ2024, CK2026 abstract) | "Exact rational values as a ground truth for toy parameters" |
| 4 | Certified (interval) DFR evaluation | methodological; close prior art | BKLSS2025 (MPFR, upward rounding); WWJ2024 (guaranteed precision; not read) | "A small self-contained certified evaluator used to validate our float values." No originality claim. |
| 5 | The Phase-4 float error bound | withdrawn | P13-01/P13-07 | Replaced by the corrected recurrence and the interval method |
| 6 | Accuracy ranking normal < normal_cc < Lugannani–Rice at toy parameters | replication / unresolved | Saddlepoint accuracy is classical (Lugannani–Rice 1980, Daniels 1987, Butler 2007); CK2026 compares exact tails with bounds (not read) | Empirical observation for the listed configurations only |
| 7 | "Positive excess kurtosis implies the normal approximation underestimates" | **refuted** (P13-02) | Counterexample CBD(1), m = 64 and 128 | Must not be claimed |
| 8 | DFR(e) depends on e only through T = Σe_i and the histogram of \|e_i\| | elementary; potentially original as an explicit statement | Follows from S = T/2 + ½Σ ε_i \|e_i\| with Rademacher ε_i; not found in FWZ2022 (which studies Kyber with fixed A) | May be stated as a lemma with proof; label as elementary |
| 9 | Per-key DFR is heterogeneous (spread over orders of magnitude) | replication | FWZ2022 (Kyber1024 key max 2^-142 vs 2^-174 claimed) | "We observe the same qualitative phenomenon in toy one-bit Regev." |
| 10 | Mixture-tilted importance sampling reaches tails MC cannot | established / methodological | Exponential tilting is standard; Xiao2026 uses tilted FFTs (abstract) | Implementation and coverage study only |
| 11 | Equal-variance comparison of CBD / uniform / Gaussian laws | methodological | SLZ2024 compares equal *range*, not equal variance | Present as a different, complementary question |
| 12 | E3b q = 3079 Monte Carlo disagreement | resolved as statistical (P13-08) | Certified value; three new generators agree | Report as a false alarm of the planned test family |
| 13 | Any statement about ML-KEM/Kyber security | out of scope | — | Must not be claimed |

**Overall assessment.** No result of the project can currently be defended as an original research
contribution to cryptography. The defensible contribution is a carefully verified, reproducible
educational study with exact ground truth, certified numerics and documented negative results. Rows 6 and 8
are the only candidates for a modest novelty statement, and row 6 stays **unresolved** until CK2026 has been
read in full.
