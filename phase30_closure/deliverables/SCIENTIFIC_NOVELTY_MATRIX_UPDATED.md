# SCIENTIFIC_NOVELTY_MATRIX_UPDATED — Phase 30 closure (30.19)

Statuses: **S** standard mathematics · **K** known in the cryptographic literature · **DC** direct consequence ·
**MS** model-specific refinement (not found, elementary) · **PO** potentially original · **ID** insufficient data.
"Not found" = not found in the sources and depth listed below. **No firstness or priority claim. No expert endorsement exists.**

## Sources and depth of reading (accessed 2026-12-07/08)
| Source | Locus used | Depth |
|---|---|---|
| Regev, arXiv:2401.03703 v1 (J. ACM 2009) | §5, scheme p. 31, Lemma 5.1 and Claim 5.2 p. 32 | full text, §5 |
| Peikert, *A Decade of Lattice Cryptography* (2016 manuscript) | §4.2.3 p. 25; §5.2.1 pp. 35–38, Eqs. (5.2.1)–(5.2.3), footnote 2 p. 36 | full text of those sections |
| Barbosa, Kannwischer, Lim, Schwabe, Strub, CCS 2025 (author PDF) | §2.1 (δ-correctness game), §3.2, §4.2 (FrodoKEM), §5.1–5.4 (EasyCrypt, MPFR, OCaml bridge), §6 | full text of those sections (PDF has no page numbers in the extracted text) |
| Bindel, Schanck, PQCrypto 2020 (author PDF) | §2.1 Def. 1; §§3–4; §5.1; §6 | full text (formula of Def. 1 garbled in extraction) |
| Hövelmanns, Hülsing, Majenz, ASIACRYPT 2022, arXiv:2203.10182 | §6.1 Def. 5 (δ_ik, σ_δik), PDF p. 33 | full text of that section |
| D'Anvers et al., PKC 2019 (KU Leuven repository) | weak-key sections | **access failed** in this session (server error); passages inspected by the ChatGPT audit only |
| Stehlé, ePrint 2026/3104 | abstract | **full text not accessible** (PDF fetch refused by robots.txt) |
| Majenz, Sisinni, ePrint 2024/835 and 2025/1997 (FFP-NG) | abstracts/snippets | abstract |
| Cam, ePrint 2026/2751 (failure probability estimator) | abstract | abstract |
| Billingsley, *Probability and Measure*, 3rd ed. 1995, Thm 25.12, p. 338 (via a citing paper) | uniform integrability ⇒ convergence of means | standard reference, not re-read |
| Probability literature search: conditional limit theorems with moment convergence (Cambridge, J. Appl. Prob. line of work; Janson's "approximation in distribution and moments", arXiv 2003.02725 App. B) | search snippets | general mechanisms only |

## Findings
* **What the papers do.** Regev bounds the failure probability over all of the randomness for full-support Gaussian noise; he does not analyse failures per key, across keys, or near a hard threshold. Peikert's survey states correctness when |⟨e,x⟩| < q/4, with e fixed and the bound over x; it does not quantify per-key failure. It only remarks that overly long e can be rejected at key generation (footnote 2, p. 36). Barbosa et al. use a game-based δ-correctness with keys sampled inside the game and do not study per-key distributions, moments or limit laws. Bindel–Schanck study key-dependent adaptive correctness and approximations, but not the distribution of per-key failure probability or its moments. HHM22 Def. 5 studies the variance of a randomness-indexed failure rate. So the idea of moments of failure probabilities is not new; our key-indexed object is a different conditioning.

| Result | Closest prior work | Status |
|---|---|---|
| L1, P2 decoder steps | Regev §5 decision rule; Peikert §5.2.1 (|⟨e,x⟩| < q/4) | S / DC (exact tie-breaking and residue table are bookkeeping) |
| L2, P3 exact per-key law (H(z)) | — | S (elementary generating functions); P3 co-derived with the ChatGPT audit |
| T1 positivity criterion, P[D] | Phase 29.3 zero condition; extreme subset sums | DC / S |
| T2 conditional limit law, rate Θ(1/m) (Δ ≥ 1), exact for Δ = 0 | weak-key heterogeneity (D'Anvers et al. 2019, qualitative) | MS |
| T3 mean mismatch R^Δ | non-uniform integrability (S, Billingsley Thm 25.12) | MS (explicit instance of a standard mechanism) |
| T4 ternary moment asymptotics | HHM22 Def. 5 (different object); fixed-index coefficient asymptotics (S) | MS |
| **T5** moment threshold s = B and its constant | none found in the sources above; the probability search returned only general UI/moment-convergence results | **PO (strongest candidate), elementary; not confirmed** |
| P5′ weaker support | — | PO, AI-derived, separate |
| Reproduction of ChatGPT 48 configs / 27,126 cases | — | reproduced (not a novelty item) |

## Toy model versus correctness versus real security
All results concern correctness of the textbook one-bit Regev scheme with bounded noise at toy parameters near the
perfect-correctness threshold. They say nothing about the hardness of LWE, IND-CCA security, or ML-KEM/FrodoKEM, whose failure
probabilities (≈ 2⁻¹³⁸ and below) are analysed in a very different regime (Stehlé 2026; Barbosa et al. 2025).

## Assessment for 30.19, item 7
T3 + T5 could support a **short mathematical note** (probability/combinatorics), only after (i) a human probabilist has checked the
proofs, especially T5 with correction A2 and P5′, and (ii) a fuller search of the probability literature (endpoint asymptotics of
bounded lattice sums, conditional moments). Otherwise the right home is a **computational appendix** to the Phase 29 work. In
the current state this is an AI-assisted candidate, not an established result.
