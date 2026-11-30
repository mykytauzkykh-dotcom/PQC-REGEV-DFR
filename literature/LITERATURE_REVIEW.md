# LITERATURE REVIEW — Phase 1

Project: *Computational Investigation of Noise-Induced Decryption Failures in Lattice-Based PQC* (working title).
Drafted with AI assistance on 2026-11-29/30. Keys in brackets refer to `REFERENCES.bib`.
For recent and specialised papers only the abstract or landing page was read (see `SOURCE_VERIFICATION.md`).
Statements below describe those papers at that depth and no further.

> This review describes what the literature does. It makes no claims about the security of any scheme.

---

## 1. Scope and search method

- **Period:** foundational works (1927–2013) plus everything relevant found up to November 2026.
- **Sources consulted:** IACR ePrint, IACR conference archives, publisher pages (ACM, Springer, IEEE, AMS, Project Euclid, IOPscience, Wiley), dblp, Crossref, NIST CSRC.
- **Queries:** names of the core papers; "decryption failure" combined with probability, estimation, importance sampling, exponential tilting, centred binomial, Gaussian, verification and accuracy; NTT; binomial confidence intervals; rare-event simulation.
- **Result:** 50 sources, grouped into five themes (A–E below).
- **Limitation:** one search session by an AI assistant is not a systematic review in the PRISMA sense. It may have missed relevant work, especially non-English publications and theses. The absence of a result is **not** evidence that no such work exists.

## 2. Theme A — LWE and its structured variants

**LWE.** [Regev2009] defines Learning with Errors. It proves a quantum reduction from worst-case lattice problems and gives a public-key cryptosystem that encrypts one bit by summing a random subset of LWE samples. In this scheme, decryption succeeds when the accumulated noise is small relative to q. That noise is the central object of this project. [Regev2010survey] is the standard introduction. [BLPRS2013] shows classical hardness, even with a polynomial modulus, and explains the trade-off between dimension and modulus.

**Discrete Gaussians.** [GPV2008] and [MR2007] establish the discrete Gaussian distribution and the smoothing parameter as tools of lattice cryptography. [Banaszczyk1993] supplies the classical Gaussian-mass tail bounds that later analyses rely on. [MW2017] treats correct and constant-time sampling of discrete Gaussians. It is relevant here because a *discrete* Gaussian is a different distribution from a *rounded continuous* Gaussian, and the brief requires keeping the two apart.

**Ring- and Module-LWE.** [LPR2010] introduces Ring-LWE over cyclotomic rings. [LS2015] defines Module-LWE (and Module-SIS) and proves worst-case hardness for module lattices. [BGV2012] formulates a "General LWE" that covers both settings and is an early module-style formulation. [Peikert2016] surveys the whole area.

**Encryption variants.** [PVW2008] gives a multi-bit amortised version of Regev's scheme. [LP2011] gives the compact "LP" encryption scheme, whose structure (secret, error and message hidden in a second component) underlies the CPA scheme inside Kyber. [LP2011] also bounds decryption error with Gaussian tail estimates. [APS2015] surveys concrete attacks. It is cited here only to support the statement that toy parameters are insecure.

**Relevance.** These works define the objects (A, s, e, q, n, m), the encryption schemes, and the noise distributions. They analyse correctness asymptotically or with tail bounds. None of them reports exact DFR values for small parameters, and none needed to.

## 3. Theme B — Practical schemes and the role of the DFR

**Distribution choice in practice.** [ADPS2016] (NewHope) replaces Gaussian noise with a **centred binomial distribution (CBD)**, because CBD is simple to sample. [BLLSSS2018] gives the general theoretical tool, the Rényi divergence, under which such distribution substitutions remain acceptable for *security*. [Frodo2016] uses plain LWE with carefully chosen discrete approximations to rounded Gaussians.

**Kyber / ML-KEM.** [Kyber2018] builds a Module-LWE CPA scheme plus an FO-variant KEM, and computes its failure probability numerically. [Kyber2021spec] reports round-3 DFRs; for example, the noise for Kyber512 was increased and compression adjusted, giving a DFR of about 2⁻¹³⁹. The computation is carried out by a published script ([KyberSecEst], referenced by an IETF draft). [FIPS203] is the standard. It is the only authority for statements about ML-KEM, and this project will not claim conformance with it.

**Why DFR is a security quantity.** [HHK2017] shows how a correctness error δ enters the IND-CCA security bound of FO-type transforms. The DFR is therefore not merely a reliability figure. [MS2025] studies a newer security notion about *finding* failing plaintexts. It uses sub-Gaussian tail bounds that also cover CBD noise.

## 4. Theme C — Estimating and attacking decryption failures

**Failures leak information.** [DGJNVV2019] introduces *failure boosting* and treats the failure probability of a ciphertext or key as a **random variable**, with weak keys and weak ciphertexts. [DRV2020] shows that after one failure is found, further failures become much cheaper ("directional failure boosting", a geometric argument). [BS2020] shows that even *successful* decryptions leak information, and proposes a refined definition of δ-correctness.

**Dependence.** [DVV2019] shows that treating failures of individual bits as independent is not exact. The assumption is adequate without error correction but can underestimate the DFR by a large factor when error-correcting codes are used.

**Key-conditional analysis.** [FWZ2022] computes failure probabilities **for concrete public keys** of Kyber without independence assumptions. They report that some Kyber-1024 keys are worse than the average claim. This is the closest prior art to studying *how the DFR varies from key to key*.

**Exact versus bounds.** [CK2026] computes exact tails of centred-binomial noise and its aggregates by FFT convolution, compares them with Hoeffding and Bernstein bounds, and lifts them to per-ciphertext failure with a union bound, for Kyber-like parameters. [Zhou2026] refines analytic DFR bounds for schemes with lattice message encodings, using noncentral and weighted chi-squared models with a **saddlepoint approximation**. [FLZ2026] builds a unified DFR framework for multidimensional lattice decoders. [Xiao2026] recomputes DFRs of several Chinese NGCC first-round candidates. It evaluates tails **exactly by exponentially tilted FFTs**, checks the noise model on scaled-down instances, and reports discrepancies of many bits from claimed values. [Cam2026] presents a faster estimator in C/CUDA that generalises the Kyber script to other structured-LWE schemes.

**Distribution shape.** [BGPT2019] compares Gaussian, binomial, ternary and fixed-weight secret distributions for security, DFR and CCA resistance. [SLZ2024] compares uniform and centred binomial noise in Kyber and finds that uniform noise over the same range raises the DFR.

**Relevance.** Exact or near-exact DFR computation for *real* parameter sets is a mature and **currently very active** area: four relevant ePrints appeared in 2026 alone. Several directions proposed in the brief (A, B, D) are already being studied at research level.

## 5. Theme D — Correctness of DFR computations themselves

[WWJ2024] analyses how floating-point arithmetic and discarding small probabilities affect the precision of DFR computations, and proposes a test with guaranteed precision. [BKLSS2025] (ACM CCS 2025) gives **machine-checked (EasyCrypt) verification** of statistical decryption-failure bounds, motivated by the PKE inside ML-KEM. [Xiao2026] validates its model against observable failure rates on reduced instances.

**Relevance.** Direction E (independent verification of DFR estimates) is already a research topic with strong tools, including formal methods. A student project cannot claim methodological novelty here. It can, however, *apply* the same principles and document them carefully.

## 6. Theme E — Supporting mathematics: NTT, statistics, rare events

**NTT.** The FFT [CT1965] and its finite-field version [Pollard1971] are the mathematical basis. [LN2016] and [Seiler2018] cover fast negacyclic NTTs for lattice cryptography. [LS2019] (NTTRU) shows how the choice of ring is tied to whether an NTT applies. A fact checked numerically in Phase 0 matters here: for q = 3329 only 256-th roots of unity exist (17 has order 256). A *full* negacyclic NTT of length 256 is therefore impossible, and ML-KEM's transform stops at degree-1 factors. Details must be taken from [FIPS203].

**Binomial confidence intervals.** [Wilson1927] (score interval), [CP1934] (exact interval) and [BCD2001] (coverage study recommending Wilson or Jeffreys over the Wald interval) cover the estimation of empirical DFRs. [HLH1983] gives the "rule of three": zero observed failures in N trials bounds the rate at about 3/N with 95 % confidence. It is not evidence of a zero rate.

**Concentration and rare events.** [Hoeffding1963] provides the standard exponential tail bound for comparison. [Siegmund1976] introduces exponentially tilted importance sampling. [Sadowsky1996] analyses its efficiency and pitfalls for large-deviation probabilities, which matters because the failure event |noise| ≥ threshold is **two-sided**. [AG2007] is the reference for IS diagnostics (relative error, effective sample size).

## 7. Synthesis

1. The mathematics of LWE correctness is classical. Exact DFR computation by convolution is routine for real schemes under stated independence assumptions [Kyber2021spec, KyberSecEst, CK2026].
2. Current research (2022–2026) concentrates on (a) dependence and key-conditional effects [DVV2019, FWZ2022], (b) better approximations and faster tools [Zhou2026, Cam2026, FLZ2026, Xiao2026], and (c) trustworthy computation, including formal verification [WWJ2024, BKLSS2025].
3. No source found reports a systematic, exact-ground-truth comparison of approximations (CLT, Hoeffding, Chernoff, saddlepoint), plain MC and IS **for Regev's original unstructured one-bit scheme at toy parameters**, including the perfect-correctness threshold and the distribution of per-key DFR. Such a study would be modest. It is most plausibly of methodological and educational value, and could still turn out to exist under keywords not searched. See `RESEARCH_GAP_ANALYSIS.md`.
