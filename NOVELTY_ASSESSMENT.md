# NOVELTY ASSESSMENT — Phase 2

Drafted with AI assistance, 2026-11-30. **Requires the author's approval before any further phase starts.**
The assessment is based on `literature/RESEARCH_GAP_ANALYSIS.md`. Every rating is a judgement made from abstracts and can be revised after reading the full texts.

## 1. Baseline: what does not count as novelty

These items are required parts of the project, but none of them is a scientific contribution:
- a standard toy LWE / Regev implementation;
- a plot of DFR against noise;
- an NTT implementation and its speed-up over the schoolbook method;
- 2-D lattice pictures.

## 2. Direction-by-direction assessment

Scale: none / low / low–medium / medium. "Publication fit" refers to realistic outlets for a student-led, AI-assisted study.

### Direction A — Analytical vs empirical error probability
| Criterion | Assessment |
|---|---|
| Existing results | Strong: KyberSecEst, Kyber2021spec, CK2026 (exact FFT tails vs Hoeffding/Bernstein), Cam2026, FWZ2022 |
| Potential novelty | **Low** in general; low–medium only when restricted to Regev's unstructured scheme at toy size (G1) |
| Mathematical difficulty | Low–medium (convolutions, exact rational arithmetic, rounding regions) |
| Computational feasibility | High: exact values in under 1 s up to m ≈ 512 (Phase 0 pilot) |
| Independent verifiability | High: integer arithmetic, two independent implementations (DP and brute-force enumeration at tiny m) |
| Limitations | Toy parameters only; replicates known methodology |
| Publication fit | As a component of C; not on its own |

### Direction B — Distribution-sensitive failure analysis
| Criterion | Assessment |
|---|---|
| Existing results | Partial: BGPT2019 (secret distributions), SLZ2024 (uniform vs CBD in Kyber), ADPS2016 |
| Potential novelty | **Low–medium**, limited to an exact, equal-variance, toy-scheme comparison that includes discrete vs rounded Gaussian |
| Mathematical difficulty | Medium (cumulants and kurtosis of r·e; exact normalisation of the discrete Gaussian with a rigorous truncation bound) |
| Computational feasibility | High |
| Independent verifiability | High for uniform and CBD (exact rationals). Discrete Gaussian values are irrational, so rigorous error intervals are needed |
| Limitations | Results are largely predicted by large-deviation theory |
| Publication fit | **Secondary experiment** inside C |

### Direction C — Finite-parameter corrections (accuracy of approximations)
| Criterion | Assessment |
|---|---|
| Existing results | Related: CK2026 (Kyber-like, concentration bounds), Zhou2026 (saddlepoint for encoded schemes). Toy near-threshold regime for Regev's scheme not found (G2) |
| Potential novelty | **Low–medium (methodological).** Not a new theorem; a careful, exactly validated measurement |
| Mathematical difficulty | Medium: Edgeworth/saddlepoint for lattice-valued sums, continuity correction, perfect-correctness threshold, parity of q |
| Computational feasibility | High |
| Independent verifiability | High: every approximation is compared with exact rational ground truth |
| Limitations | Toy scale; conclusions about real schemes only as *hypotheses* |
| Publication fit | Best of the five: a Zenodo/arXiv preprint, student research competitions, possibly an education-oriented venue after the author's own review |

### Direction D — Rare-event estimation
| Criterion | Assessment |
|---|---|
| Existing results | Standard theory (Siegmund1976, Sadowsky1996, AG2007); exponential tilting already used for exact DFR tails (Xiao2026) |
| Potential novelty | **Low** |
| Mathematical difficulty | Medium–high (two-sided event, mixture tilting, weight correctness, variance diagnostics) |
| Computational feasibility | Medium (validation runs take hours) |
| Independent verifiability | High where exact values exist; that is exactly the point |
| Limitations | IS validated at toy size does not certify IS at real sizes |
| Publication fit | Supporting method and educational component; no novelty claim |

### Direction E — Reproducible verification methodology
| Criterion | Assessment |
|---|---|
| Existing results | Strong: WWJ2024 (numerical precision), BKLSS2025 (formal verification, CCS 2025) |
| Potential novelty | **None to low** |
| Mathematical difficulty | Low–medium |
| Computational feasibility | High |
| Independent verifiability | n/a (it is the method) |
| Limitations | Cannot compete with formal-methods work |
| Publication fit | Applied as good practice throughout; documented, not claimed |

## 3. Recommended main direction

**Direction C, using A as its measurement method.** Working formulation:

> *How accurate are standard approximations (normal/CLT, Hoeffding, optimised Chernoff, saddlepoint), direct Monte Carlo and importance sampling for the decryption-failure probability of Regev's one-bit LWE scheme at small, exactly computable parameters? How does this accuracy depend on the distance to the perfect-correctness threshold and on the key?*

- **Secondary (one controlled experiment):** B, as an equal-variance comparison of uniform, CBD, discrete Gaussian and rounded Gaussian noise.
- **Supporting methods (no novelty claims):** D (importance sampling validated against exact values) and E (verification practice).
- **Educational components required by the brief:** E7 (2-D lattices), E8 (NTT), E9 (bridge to Module-LWE / ML-KEM).

The brief warns against artificially merging all directions into one paper. The recommendation follows that: the claims stay within C (plus the single B experiment). D, E, E7, E8 and E9 remain separately labelled methods or teaching material, not results.

## 4. Classification

**Methodological and replication study with educational components.** It is **not** a source of new cryptographic results. The candidate contributions are a reusable, exactly verified benchmark and a quantified map of where common approximations fail at small parameters. These may turn out to exist already under keywords not searched. The full texts of CK2026, Zhou2026, FWZ2022 and Xiao2026 must be read before any novelty wording is used in a manuscript.

## 5. Alternatives for the author to choose from

| Option | Description | When to prefer it |
|---|---|---|
| **1 (recommended)** | C + A, with B as a secondary experiment, as above | Aims at a preprint and competitions, with honest methodological framing |
| 2 | Purely educational: A + E7 + E8 + E9 with careful verification, explicitly no research claims | If the main goal is understanding and a strong portfolio piece |
| 3 | B as the main direction (distribution sensitivity) | If the author is more interested in probability theory (cumulants, large deviations) |
| 4 | D as the main direction (rare events) | Only if the author wants a heavier statistics component; low novelty |
