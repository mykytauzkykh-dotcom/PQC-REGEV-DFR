# Theorem-level literature and priority comparison
**Date:** 2026-12-11. **Status:** targeted independent literature audit, not a comprehensive priority determination. No firstness claim.

## New findings and limits of access
The strongest newly located overlap is Fang, Wang and Zhao, *Tight Analysis of Decrypton Failure Probability of Kyber in Reality* (ePrint 2022/212). Read abstract, §3.2, §3.3 (their Theorem 1 restates a Kyber correctness estimate), §4, and Table 2 from the mirrored PDF. Section 4 explicitly investigates the distribution of estimated failure rates for concrete keys using kernel density estimation, and motivates higher-order moments. It therefore rules out claims of novelty for the general idea of studying key-dependent failure-rate distributions or their moments. It studies Kyber, not the precise bounded one-bit Regev fixed-deficit sequence; the inspected passages do not give the T2–T5 results below.

Stehlé, ePrint 2026/3104, was previously abstract-only; this review accessed the extracted full text and located Theorems 1–2 and Section 5. Theorem 2 bounds fixed-message failure over both KeyGen and Enc and gives δ-correctness for K-PKE under its random-oracle model. It is not a conditional distribution across latent noise keys with DFR>0. Because its numerical bounds are themselves Lean-formalised, formal verification alone is not a novelty claim. The extraction is machine generated; the PDF is authoritative. No numeric cross-scheme comparison is implied.

## Sources and access depth
| Source and link | Locus actually checked | Relevant comparison |
|---|---|---|
| [Regev, JACM 2009](https://arxiv.org/abs/2401.03703) | §5 and Lemma 5.1, direct publication PDF excerpt; previous archive §5 | Uniform random subsets, modular cancellation, average correctness |
| [Bindel–Schanck, PQCrypto 2020](https://jmschanck.info/papers/20200207-decfail.pdf) | pp. 1–3, 6, incl. §3 description and Eq. (1); deeper prior archive reading | Key-conditioned correctness vs adaptive query success; change in posterior |
| [D'Anvers et al., PKC 2019](https://iacr.org/archive/pkc2019/114420193/114420193.pdf) | §4.3/§5 excerpt, p. 18; prior archive incomplete | Secret estimation and ciphertext dependence; weak-key discussion |
| [D'Anvers–Rossi–Virdia, EUROCRYPT 2020](https://eprint.iacr.org/2019/1399) | abstract | Directional failure boosting after failures; not a latent-key boundary law |
| [D'Anvers–Batsleer, PKC 2022](https://eprint.iacr.org/2021/193) | §5.1 p.13, Eq. (28); abstract | Posterior norm distribution after first failure in multitarget attack; weak-key effect |
| [Fang–Wang–Zhao, ePrint 2022/212](https://eprint.iacr.org/2022/212), [PDF mirror](https://opencryptology.org/2022/212/versions/20240114T061334Z.pdf) | abstract, §§3.2–4, Table 2 | Concrete-key DFR, KDE-based distribution, mentions higher moments |
| [Hövelmanns–Hülsing–Majenz, ASIACRYPT 2022](https://arxiv.org/abs/2203.10182) | prior archive §6.1 Definition 5; new direct find failed | Variance over encryption randomness of key-averaged failure; dual conditioning, not our variable |
| [Majenz–Sisinni, ePrint 2024/835](https://eprint.iacr.org/2024/835) | abstract/intro p.1 | PVW, discrete Gaussian conditional distributions for FFP-NG security |
| [Barbosa et al., ePrint 2025/1562](https://eprint.iacr.org/2025/1562) | current abstract; prior archive §§2.1,3.2,4.2,5.1–5.4,6 | Verified statistical bounds, ML-KEM heuristic event and FrodoKEM nonheuristic bound |
| [Stehlé, ePrint 2026/3104](https://eprint.iacr.org/2026/3104), [searchable text](https://opencryptology.org/2026/3104/text) | Theorems 1–2, §§3,4,5 excerpts | Lean verification and averaged fixed-message correctness with compression; not key-law moments |
| [Cam, ePrint 2026/2751](https://eprint.iacr.org/2026/2751) | abstract | Efficient DFR estimator for LWE/IBE; needs full text |
| Billingsley, Probability and Measure, 3rd ed., Thm. 25.12 | inherited reference; not re-read | Uniform integrability and expectation convergence, standard concept |
| [Flajolet–Sedgewick, Analytic Combinatorics](https://www.cs.auckland.ac.nz/~mcw/Teaching/refs/analytic-combinatorics/analytic-combinatorics.pdf) | generating-function excerpt | Product coefficient method is standard |
| [Borovkov, 1960](https://doi.org/10.1137/1105014) | abstract only | Boundary-of-support first-passage probabilities for bounded lattice walks; different conditioning; follow up for endpoint literature |
| [On Accuracy of Testing Decryption Failure Rate for Encryption Schemes under the LWE Assumption, 2024](https://doi.org/10.1049/2024/2786399) | abstract | Precision/truncation testing for DFR; not a proof of key-conditioned asymptotics |

## Assessment rules
- STANDARD: derivation uses known machinery; do not market as novel.
- MODEL-SPECIFIC: explicit result in the stated model; priority remains open.
- CANDIDATE: precise potentially distinctive result worth comparing with prior art; not a confirmed first result.
- OPEN: no adequate literature or human review, or no corresponding mathematical claim.

The CSV is the detailed result-level matrix. Scientific weight should focus on the precise conditional positive-DFR law and the asymptotic moment threshold, not on generic dependence, algorithms, or verifier counts. In particular T5 concerns positive mass on B and B-1, fixed B, fixed Δ, fixed ρ and fixed residue class, with scaling ρ^m; it is not a general theorem about ML-KEM or all rare-event distributions. T4 uses scaling ρ^L for B=1. The difference in scalings matters.

## Further targeted review before any submission
1. Read FWZ22 §§3–4 in full, including definitions of fixed public-key probability versus fixed full-key or latent noise probability, and its references.
2. Review complete DB22, DGJ19, BS20, HHM22 and MS24, recording exact definitions and theorem statements, especially whether any result treats distributions conditioned on positive DFR and moments of that conditioned quantity.
3. Search probability/analytic combinatorics for endpoint asymptotics of bounded lattice sums at a fixed deficit, weighted Bernoulli subset sums, conditional moments and non-uniform integrability with rare polynomially large atoms. The retrieved Borovkov abstract is a lead, not evidence of overlap with the specific constants.
4. Obtain independent human review of the real proofs and the P5′ support relaxation, then re-evaluate each candidate. No publication or submission has occurred.

Search strings used 2026-12-11: "Regev encryption decryption failure probability fixed secret key conditional distribution key dependent decryption failure LWE"; "decryption failure weak keys lattice"; "decryption failure key-dependent lattice correctness probability"; "conditional limit theorem bounded lattice random variables sum near maximum fixed deficit endpoint asymptotics coefficients large powers"; "Tight Analysis of Decrypton Failure Probability of Kyber in Reality"; "Failing gracefully variance Definition 5"; "2026/3104"; "2025/1562". Search coverage is limited, including inaccessible primary pages and abstracts-only sources. The results do not establish absence of prior art.
