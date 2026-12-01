# Phase 14 — Systematic literature review (priority sources)

Date of retrieval: 2026-12-01. Retrieval tools: web search and page fetch from the research workspace.
**Rule applied:** a text is marked *read* only if its full text was actually retrieved in this session.
Anything else is marked *abstract only* or *inaccessible*, and no claim below goes beyond what was seen.
Several ePrint PDFs and the IOPscience/Wiley pages refused automated retrieval (`robots_disallowed` or
client error). These are access limits of the tool, not of the sources; a human reader can open them.

## 1. Priority sources

| Key | Full bibliographic record | Access status (this session) | Inspected |
|---|---|---|---|
| FWZ2022 | Boyue Fang, Weize Wang, Yunlei Zhao. *Tight Analysis of Decryption Failure Probability of Kyber in Reality.* ICICS 2022, LNCS, DOI 10.1007/978-3-031-15777-6_9; preprint ePrint 2022/212 | **Full text read** (ePrint 2022/212 PDF) | §1–§4 (pp. 1–13), Table 2, references |
| BKLSS2025 | Manuel Barbosa, Matthias J. Kannwischer, Thing-han Lim, Peter Schwabe, Pierre-Yves Strub. *Formally Verified Correctness Bounds for Lattice-Based Cryptography.* ACM CCS 2025, DOI 10.1145/3719027.3765218; ePrint 2025/1562 | **Full text read** from the author-hosted PDF `cryptojedi.org/papers/frodoec-20250831.pdf` (ePrint PDF itself refused retrieval). This version may differ from the CCS camera-ready. | §1–§6, Table 1 |
| SLZ2024 | Mingyao Shao, Yuejun Liu, Yongbin Zhou, Yan Shao. *On the Security of LWE-based KEMs under Various Distributions: A Case Study of Kyber.* Cryptology ePrint Archive 2024/1979 (manuscript "for review"; no venue on the PDF) | **Full text read** (ePrint PDF) | §1–§7, App. A–C, Tables 1–3 |
| CK2026 | Cemil Emre Yavas, Lei Chen, Christopher Kadlec. *Probabilistic modeling of decryption-failure bounds in CRYSTALS-Kyber under the post-quantum threat model.* Machine Learning: Science and Technology 7(1), 2026, DOI 10.1088/2632-2153/ae3f75 | **Abstract only** (Georgia Southern University repository record). IOPscience full text refused retrieval. Article number not shown on the record. | abstract |
| Zhou2026 | Guoqing Zhou, Lin Wang, Yue Cao, Baosheng Huang, Sen Hou, Dawu Gu. *Refined Evaluation Methods of Decryption Failure Rate in Lattice-Based Public-Key Encryption with Message Encoding.* Cryptology ePrint Archive 2026/1350 | **Abstract only** (ePrint landing page); PDF refused retrieval | abstract, metadata |
| Xiao2026 | Yuyang Xiao. *Decryption Failures in NGCC Lattice KEMs: Correlated Blocks, Omitted Compression Noise, and Failure Boosting under a Query Cap.* Cryptology ePrint Archive 2026/2250 | **Abstract only** in this session (PDF refused retrieval). The Phase-1 bibliography recorded "ePrint page and PDF"; that earlier PDF access cannot be re-verified now and is downgraded to *abstract only*. | abstract, methods list on landing page |
| Cam2026 | Julien Cam. *An efficient Failure Probability Estimator for LWE-based encryption, and application to IBE.* Cryptology ePrint Archive 2026/2751 | **Abstract only** (landing page via search index); PDF refused retrieval | abstract |
| WWJ2024 | Lin Wang, Yang Wang, Huiwen Jia. *On Accuracy of Testing Decryption Failure Rate for Encryption Schemes under the LWE Assumption.* IET Information Security, vol. 2024, DOI 10.1049/2024/2786399 | **Inaccessible** this session (doi.org and Wiley returned client errors). Only the Phase-1 DOAJ abstract record exists. | none |

## 2. What each source does, and how it relates to this project

**FWZ2022 (read).** Fixes the public matrix A of Kyber and bounds the failure probability for that key between
a necessary and a sufficient condition, avoiding the coefficient-independence heuristic. 300 matrices per
parameter set (Section 3.3 says 900 — an internal inconsistency) are summarised by kernel density estimates.
Table 2: for Kyber1024 the sampled maximum is about 2^-142 against the claimed 2^-174; for Kyber512/768 all
sampled maxima stay below the claim. The fraction of keys above the claim is not reported numerically.
Regev's scheme is not discussed.
*Overlap:* key-conditional DFR and its spread across keys (our E5 per-key study).
*Difference:* we condition on the noise vector e of unstructured one-bit Regev and compute DFR(e)
exactly (subset-sum DP), not bounds; our parameters are toy-sized; we do not study Kyber.

**BKLSS2025 (read, author-hosted version).** EasyCrypt proofs reduce ML-KEM/FrodoKEM correctness to a
single-coefficient event and prove that the coefficient distribution has a computable formula. The numbers
are computed outside EasyCrypt in an OCaml mirror using MPFR at 500 bits with rounding toward +infinity;
the authors state that double-and-add and memoisation are not yet verified. Heuristic ML-KEM-768 bound
2^-164; a provable (MLWE-based) bound 2^-80. Regev's scheme: not mentioned.
*Overlap:* our Phase-13 integer interval arithmetic (directed rounding of a convolution) is the same idea as
their upward-rounded MPFR evaluation. *Consequence:* certified numerical evaluation of DFR convolutions is
**established**, not new. Our version is only a small, self-contained re-implementation for toy parameters.

**SLZ2024 (read).** Compares Kyber with centred binomial noise against uniform noise *over the same range*
(so larger variance): core-SVP hardness up by about 20 bits, DFR up sharply (Kyber512 2^-139 → 2^-25.4).
DFR computed by convolution with the pq-crystals script; key recovery by Bayesian per-coefficient analysis
with majority voting; proposes uKyber. No saddlepoint or importance sampling.
*Overlap:* our E4 distribution comparison. *Difference:* E4 compares laws at **equal variance**, at toy
parameters; this is a different question and its conclusion must not be read as contradicting SLZ2024.

**CK2026 (abstract only).** Exact tails by FFT convolution compared with Hoeffding/Bernstein bounds for
Kyber, per-ciphertext bounds and margins for 2^-λ targets. *Overlap:* our E5 "exact vs approximations vs
bounds" comparison. Without the full text we cannot say whether they use continuity correction,
saddlepoint methods or certified arithmetic. **Unresolved** overlap — must be read before any novelty
claim about E5.

**Zhou2026 (abstract only).** Message-encoding schemes (Barnes–Wall MLD, BDD), noncentral chi-squared
models and a saddlepoint approximation of a weighted chi-squared law. *Overlap:* saddlepoint methods for
DFR are already used. *Difference:* multidimensional encodings, not one-bit rounding.

**Xiao2026 (abstract only).** Exponentially tilted 1-D FFTs, covariance-aware block models, validation on a
scaled-down instance with observable failures. *Overlap:* exponential tilting (our E6 importance sampling
uses tilting in a Monte Carlo rather than FFT sense) and validation on scaled-down instances.

**Cam2026 (abstract only).** Faster failure-probability estimator in C/CUDA, generalising the Kyber script;
applied to IBE. *Overlap:* computational DFR tooling. Method details unknown.

**WWJ2024 (inaccessible).** According to the abstract record from Phase 1: floating-point and
small-probability-discarding effects on convolution-based DFR, and a test with guaranteed precision.
*Overlap:* directly with our P13-01/P13-07 remediation. Must be read before any claim about certified
DFR computation.

## 3. Additional sources found in this phase

* Boyue Fang, Songlin Li, Yunlei Zhao. *Decryption-Failure Rate with Multidimensional Lattice Decoders:
  Unified Framework, Theory Refinement, and More Accurate Evaluation.* ePrint 2026/1924 (search snippet
  only). Exact noncentral chi-square mixtures for block tails of discrete noise; aggregation at
  ciphertext or key level.
* C. Majenz, F. Sisinni. *Provable security against decryption failure attacks from LWE*, ePrint 2024/835
  (search snippet): treats PVW, a generalisation of Regev's PKE, under discrete Gaussian noise.
* Saddlepoint references used by the planned SADDLEPOINT protocol: H. E. Daniels (1987), *Tail probability
  approximations*, International Statistical Review 55, 37–48 (cited through secondary sources in this
  session; the original was not read); R. W. Butler (2007), *Saddlepoint Approximations with Applications*,
  Cambridge University Press, ISBN 978-0-521-87250-8. The publisher index lists "first continuity-corrected"
  and "second continuity-corrected" lattice approximations (pp. 17–18, 63). Book chapters were not read.

## 4. Sources whose full text must be read by the author before submission

CK2026, WWJ2024, Zhou2026, Xiao2026, Cam2026 (full texts), Daniels 1987 (original), Butler 2007 §1.2 and §2.4.
Until then, every novelty statement touching E5 (approximation accuracy), certified numerics, or
importance sampling stays labelled **unresolved** in `SCIENTIFIC_NOVELTY_MATRIX.md`.
