# LITERATURE_REVIEW — Phase 30 (30.14)

Search performed by Claude on 2026-12-07 with web search and page fetches. **Depth of reading is stated for every
item.** "Abstract/metadata" means only the ePrint/publisher page or search snippet was read; it is not enough to
exclude that a specific result appears inside the paper. No paywalled full text was obtained.

## Missing inputs
* The **Riepel literature addendum** and the **approved Phase 30 plan (tasks 30.3–30.12)** referred to in the task
  were not found (container, Google Drive folder MATHCRYPT_AI_COORDINATOR, linked computer, past chats). The works
  "recommended by Doreen Riepel" are therefore **unknown** to this review; a web search for her name together with
  decryption-failure / KEM-correctness topics returned no paper authored by her on this topic. This is reported as a
  gap, not filled by guessing.
* The works recommended by M. Albrecht and P. Schwabe (Stehlé 2026/3104; Barbosa–Kannwischer–Lim–Schwabe–Strub
  2025/1562) were reviewed in Phase 29.3 (see LITERATURE_REVIEW_UPDATED.md and expert_review_phase29_3/). These
  recommendations are not peer review and do not confirm novelty.

## Works examined

| Ref | Work | Read | Relevance to Phase 30 |
|---|---|---|---|
| [Reg09] | O. Regev, *On lattices, learning with errors, random linear codes, and cryptography*, J. ACM 56(6), 2009 (STOC 2005) | known scheme; not re-read | Defines the one-bit scheme; correctness only for Gaussian noise far from the boundary. |
| [HHK17] | Hofheinz, Hövelmanns, Kiltz, *A modular analysis of the FO transformation*, TCC 2017, ePrint 2017/604 | abstract + metadata | δ-correctness as an expectation over keys of a max over messages: the **key-dependent** failure probability is already the central object; no distributional/asymptotic analysis of it for a concrete scheme. |
| [DGJ+19] | D'Anvers, Guo, Johansson, Nilsson, Vercauteren, Verbauwhede, *Decryption failure attacks on IND-CCA secure lattice-based schemes*, PKC 2019, LNCS 11443, pp. 565–598 | abstract/snippets | Introduces failure boosting and a **weak-key (multi-target) model**: a small fraction of keys has much larger failure probability. Qualitatively the same phenomenon as T2–T4 (heavy upper tail of DFR(e)); no exact or limit law. |
| [BS20] | Bindel, Schanck, *Decryption failure is more likely after success*, PQCrypto 2020, LNCS 12100, pp. 206–225, ePrint 2019/1392 | abstract + footnotes | Shows information leakage from successful decryptions and proposes a new δ-correctness definition; notes that one-shot failure probabilities "are averaged over all keys". Key dependence again central; no boundary-layer limit theory. |
| [DRV20] | D'Anvers, Rossi, Virdia, *(One) failure is not an option*, EUROCRYPT 2020, ePrint 2019/1399 | abstract | Directional failure boosting; secret-dependent failure geometry for Kyber/Saber-like parameters (Gaussian approximations). |
| [DVV19] | D'Anvers, Vercauteren, Verbauwhede, *The impact of error dependencies on Ring/Mod-LWE/LWR based schemes*, PQCrypto 2019 | abstract | Dependence between coefficient failures (via the secret); not per-key limit laws. |
| [DB22] | D'Anvers, Batsleer, *Multitarget decryption failure attacks and their application to Saber and Kyber*, PKC 2022 | abstract | Multi-target setting: exploits variation of failure probability across keys. |
| [HHM22] | Hövelmanns, Hülsing, Majenz, *Failing gracefully*, ASIACRYPT 2022, arXiv 2203.10182 | **Definition 5 read** (Sect. 6.1, p. 33 of the arXiv version) | Defines δ_ik = max_m Pr_{keys, r}[fail] and σ²_δik = max_m Var_r[Pr_keys(fail)]. These are moments of a *randomness-indexed* failure probability (averaged over keys), the dual of our *key-indexed* DFR(e); the paper (in the part read) computes them for no concrete scheme and gives no limit law. Closest conceptual precedent for "moments of conditional failure probabilities". |
| [HM23] | Hövelmanns, Majenz, ePrint 2023/1811 | abstract | Worst-case correctness δ_wc for explicitly rejecting FO. |
| [MS24] | Majenz, Sisinni, *Provable security against decryption failure attacks from LWE*, ePrint 2024/835 | abstract/snippets | Notes that FFP-NK "can be taken care of by characterizing mean and variance" of a failure-related distribution; studies PVW per-pair failure probabilities. Relevant precedent for moment-based treatment. |
| [Ste26] | Stehlé, *ML-KEM's Failure Probability is Tiny, Provably*, ePrint 2026/3104 | Phase 29.3 review | Provable bound for messages independent of the key; ML-KEM only. |
| [BKLSS25] | Barbosa, Kannwischer, Lim, Schwabe, Strub, ePrint 2025/1562 (ACM CCS 2025) | Phase 29.3 review | EasyCrypt-verified correctness bounds (ML-KEM, FrodoKEM). Formal-verification model for 30.17. |
| [ABB+24] | Almeida et al., *Formally verifying Kyber Episode V*, ePrint 2024/843 | abstract | EasyCrypt correctness/IND-CCA of ML-KEM. |

Classical probability used in the proofs (binomial/trinomial tails, total-variation mixture bound, uniform
integrability and convergence of moments) is textbook material (e.g. Billingsley, *Probability and Measure*,
§25 on uniform integrability; section number from memory, not re-checked); no claim of novelty is made for it.

## Findings
1. The **object** (key-dependent failure probability, its heavy tail, "weak keys") is well established in the
   cryptographic literature [HHK17, DGJ+19, BS20, DB22]. Moments of a related failure probability appear in [HHM22, MS24].
2. In the abstracts and the parts read, **no work** states (i) an exact formula for Pr[DFR(e) > 0] in Regev LWE,
   (ii) a conditional limit law for the scaled per-key DFR near the perfect-correctness boundary, (iii) the
   non-coincidence of the limit of the conditional mean with the mean of the limit law, or (iv) a moment threshold
   s = B. This is **absence of evidence from a limited search**, not evidence of absence: full texts of [DGJ+19],
   [BS20], [DB22] were not read, and the probability literature on boundary cases of lattice-path / binomial
   extremes (where such statements are routine) was not searched systematically.
3. The parameter regime (toy q, noise near mB ≈ q/4) is **far from deployed schemes**, whose failure
   probabilities are designed to be ≈ 2⁻¹⁴⁰ with Gaussian-like noise far from the boundary. Cryptographic relevance
   is therefore limited; no transfer to ML-KEM is claimed.
