# Literature review — updated (Phase 20)

Supersedes nothing: `PHASE14_LITERATURE_REVIEW.md` remains valid; this file adds what was found in Phase 20 and the
topic-by-topic overlap assessment requested for Phases 18–23. Access status per source: `LITERATURE_ACCESS_LOG.md`.
Rule: absence of a result in abstracts or search snippets is **not** taken as evidence that it does not exist.

## New source read in Phase 20
**Duriez & Tommasini (arXiv 2609.09983, Sep 2026), preprint.** Certifies an upper bound of about 2^−164.81 on the failure
probability of ML-KEM-768 within a random-function/centred-binomial abstraction, keeping the dependence between the two
compression errors; decisions use rational interval arithmetic and exact integer checks; no per-key distribution and no
saddlepoint method; the authors state the work had not been peer reviewed by specialists. *Overlap:* certified (interval)
evaluation of DFR quantities is being done for real schemes — our certified numerics are again **not** novel as a technique.

## Topic-by-topic overlap
| Topic | Sources (read in full = ✔) | Overlap with this project |
|---|---|---|
| Exact DFR by convolution | Kyber script; SLZ2024 ✔; CK2026 (abstract) | standard technique; we only apply it to toy Regev with exact rationals |
| Certified DFR computation | BKLSS2025 ✔ (MPFR, upward rounding); DT2026 ✔ (rational intervals); WWJ2024 (abstract: guaranteed precision) | our interval route is an independent small re-implementation of an established idea |
| Per-key failure distribution | FWZ2022 ✔ (Kyber, fixed A, 300 keys, KDE); DT2026 ✔ contrasts with per-key sampling | phenomenon known for Kyber; our *exact* law of DFR(e) for toy Regev via the (T, histogram) reduction was not found — **novelty not established** |
| Lattice saddlepoint approximations | Daniels 1987, Butler 2007 (not read); Zhou2026 (abstract: weighted χ² + saddlepoint) | CC1/CC2 are classical; applying them to Regev DFR is an application |
| Rare-event estimation | Xiao2026 (abstract: tilted FFT); classical IS literature | standard |
| Rigorous convolution bounds | numerical analysis folklore (non-negative sums); BKLSS2025 ✔ | standard |
| Subset-sum probability distributions | the law of Σ rᵢeᵢ for fixed e is a subset-sum distribution; the ε-representation r = (1+ε)/2 is a textbook device | the per-key lemma is elementary; whether it has been used for DFR is not established |
| Conditional failure probabilities in LWE | FWZ2022 ✔; failure-boosting literature (D'Anvers et al.) | known that failures depend on keys and ciphertexts |

## What would change the novelty assessment
Reading CK2026 and WWJ2024 in full; a targeted search (by a human, with library access) for exact per-key DFR laws in
LWE/LPN-type schemes and for the ε-representation in decryption-failure analyses.
