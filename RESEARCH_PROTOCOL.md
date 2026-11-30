# RESEARCH PROTOCOL — v1.0 (frozen 2026-11-30, before any research experiment)

Drafted with AI assistance, 2026-11-30. Once approved, this protocol is frozen as v1.0. Deviations are logged in `reports/PROTOCOL_DEVIATIONS.md` with a date and reason.

> Educational and research implementation. Not intended for production cryptographic use.

## 1. Scheme under study

The base scheme is **Regev's one-bit public-key encryption** [Regev2009]:
- **Key generation:** s ← Z_q^n, A ← Z_q^{m×n}, e ← χ^m, b = As + e (mod q).
- **Encryption** of μ ∈ {0,1}: r ← {0,1}^m uniformly, u = Aᵀr, v = bᵀr + μ·⌊q/2⌋ (mod q).
- **Decryption:** d = v − ⟨u, s⟩ = Σ rᵢeᵢ + μ⌊q/2⌋ (mod q). Output 0 iff d lies in the "near 0" region R₀(q).

The exact regions R₀ and R₁ for even and odd q, together with the tie-breaking rule, are **to be derived and proved in Phase 3** (RQ0). The pilot rule `q//4 < d < 3q//4` is provisional and must not be reused.

Consequences used in the design, to be proved in Phase 3:
1. The decryption noise S = Σ rᵢeᵢ does **not** depend on A, s or n. The DFR depends only on (χ, m, q). Dimension therefore affects the DFR only through the rule linking m to n (Regev uses m ≈ (n+1) log q).
2. DFR = 0 if m·B is below the exact margin (H0).

A second scheme (LP-style [LP2011]) appears only in E9 as a bridge to Module-LWE.

## 2. Estimands

| Symbol | Definition | Estimated by |
|---|---|---|
| DFR_avg(χ, m, q) | P[Dec ≠ μ], with probability over key generation, r and μ | exact convolution (primary); MC with one encryption per freshly generated key |
| DFR(e) | P[Dec ≠ μ given the key's e], with probability over r and μ | exact subset-sum DP per key; MC with many encryptions under one key |
| F(DFR(e)) | distribution of DFR(e) over keys | exact per-key DP for K keys (K = 1000 planned) |

Binomial confidence intervals are applied only to i.i.d. trials:
- one encryption per fresh key for DFR_avg; or
- many encryptions under one fixed key for DFR(e).

Mixed designs (many encryptions under each of several keys) are analysed as clustered data. Each key contributes one estimate, and the between-key spread is reported. Multiple encryptions under one key are **never** pooled into a single binomial interval for DFR_avg.

## 3. Noise distributions (E4 and others)

- uniform on {−a, …, a};
- centred binomial CBD(η);
- discrete Gaussian D_{Z,σ} (normalised over Z, truncated with a proved tail bound);
- rounded continuous Gaussian ⌊N(0, s²)⌉ as a **separate** model.

For equal-variance comparisons, variances are matched **exactly**, using the distributions' own variances and not their parameters.

## 4. Experiment grid (provisional; to be finalised after Phase 3)

| Exp | Fixed | Varied | Notes |
|---|---|---|---|
| E1 | q = 257, m = 256 | χ = CBD(η), η = 1…8; discrete Gaussian with σ on a matching grid | Covers DFR from very small (η = 1) to large (η = 8). Here m·η ≥ 256 > q/4 for every η, so all DFRs are non-zero; which ones are MC-feasible is decided from the exact values. The zero-DFR / threshold regime is covered in E2 through the m grid |
| E2 | q = 257, χ = CBD(2) | n ∈ {8, 16, 32, 64, 128, 256}, with m = m(n) under Regev's rule, and separately m on a direct grid | Reports that n acts only through m |
| E3a | m = 256, χ = CBD(4) (fixed absolute noise) | q ∈ primes from ~97 to ~4093 | Separate figure |
| E3b | m = 256, noise scaled so that sd(S)/q is constant | same q values | Kept strictly separate from E3a |
| E4 | m, q fixed; Var(e) ∈ {1/2, 1, 2} | the four distributions above | Secondary experiment (H5) |
| E5 | union of the E1–E4 grids | exact vs normal (with and without continuity correction), Hoeffding, Chernoff, saddlepoint, MC | Plus per-key DFR for K = 1000 keys (H4) |
| E6 | configurations with exact DFR in [10⁻¹², 10⁻⁴] | IS vs direct MC | Coverage and variance-reduction study (H6) |
| E7 | — | 2-D lattices Z² and hexagonal; Voronoi cells; noisy rounding | Illustration only, labelled as such |
| E8 | n ∈ {16, …, 1024}; q ∈ {7681, 12289} for full NTT, q = 3329 for incomplete NTT | schoolbook vs NTT (cyclic and negacyclic) | Correctness plus timing scaling |
| E9 | — | scalar → polynomial → module toy demo | Educational; no ML-KEM conformance claim |
| E10 | key configurations from E1, E5, E6 | independent seeds, an alternative implementation, sample sizes, boundary cases | Negative results kept |

## 5. Sample sizes and stopping rules

- **Pilot:** 10 000 trials per configuration (as required by the brief), used only to check the pipeline.
- **Main MC:** because exact DFR_avg is known before simulation, N is fixed in advance so that the expected number of failures is ≥ 400. That gives a Wilson relative half-width of about 10 % at 95 %. Configurations needing more than 4·10⁸ trials (about 40 min each) are not simulated directly; only exact values and IS are reported for them.
- **No optional stopping:** N is never changed after looking at results.
- **IS:** M = 10⁵ weighted samples per configuration. Report the estimate, the standard error, the relative error and the Kish effective sample size.
- **Zero failures:** report the one-sided 95 % Clopper–Pearson upper bound, 1 − 0.05^{1/N} (≈ 3/N).

## 6. Statistical analysis

- **CIs:** Wilson (primary) and Clopper–Pearson (conservative check); never Wald [BCD2001].
- **Accuracy metrics:** absolute error, relative error and log₁₀ ratio between approximation and exact value; sign of the error.
- **Coverage:** the proportion of configurations whose interval contains the exact value, tested against 0.95 with an exact binomial test.
- **Multiple comparisons:** pre-registered hypothesis tests (H1–H6) use a Holm correction at family-wise α = 0.05.
- **Effect sizes:** ratios on a log scale.

## 7. Exact computation and numerical safety

- Uniform and CBD noise: exact integer counts with a common denominator, and `fractions.Fraction` for the final probabilities.
- Discrete Gaussian: `decimal` at ≥ 60 digits, with a proved truncation bound; results reported as rigorous intervals.
- Two independent exact implementations:
  - (i) convolution/DP;
  - (ii) brute-force enumeration over r ∈ {0,1}^m and e for tiny m (≤ 16).
  They must agree **exactly** where both apply.
- Tails are never computed as 1 − (something close to 1) in floating point. Log-domain arithmetic is used where floats are needed.

## 8. Reproducibility

- **RNG:** `numpy.random.Generator(PCG64)`, with seeds derived from `SeedSequence(root=20261130)` by spawning one child per (experiment, configuration, replicate). The root seed is recorded in `data/metadata/`. This RNG is not cryptographically secure.
- Every run writes a JSON metadata file containing parameters, seeds, code version (git commit), library versions, start/end time and machine info.
- Raw data in `data/raw/` is write-once. Processed data in `data/processed/` is regenerated by scripts. Figures are generated only from processed data.
- SHA-256 sums for all data files are stored at the end of each experiment batch.

## 9. Criteria for reporting

- Each hypothesis is reported as *supported*, *refuted* or *inconclusive*, with the evidence.
- Negative and unexpected results are reported in the main text, not only in an appendix.
- Every figure caption states (χ, m, q), the estimand, the number of trials and the seed set.

## 10. Ethics and attribution

- The suggestions of an external researcher received in private correspondence are acknowledged without naming him until he gives explicit permission.
- No claim of endorsement by any person or institution.
- AI use is logged in `AI_CONTRIBUTION_LOG.md`.

---

## 11. Changes from v0.1 to v1.0 (made after Phase 3, before any research experiment)

The author approved the recommended options on 2026-11-30 ("do everything to the end"). The following
changes were made **before** running E1–E10, for the reasons stated:

| # | Change | Reason |
|---|---|---|
| A1 | Decoder fixed exactly: Dec = 0 iff \|d\|_q < \|d−h\|_q, ties → 1 (Definition 3.2) | Phase 3 showed the "q/4" rule is only approximate and that regions are asymmetric for odd q |
| A2 | Discrete/rounded Gaussian computed in float64 with the rigorous bounds of Lemmas 3.9–3.10 instead of 60-digit `decimal` | `decimal` convolution was too slow (≈10⁸ operations per configuration); the float bounds are proved and checked against the exact path |
| A3 | Direct-MC cap lowered from 4·10⁸ to **2·10⁷ trials per configuration** (≈2 min) | Total compute budget on a 2-core machine. MC is therefore run only where the exact DFR ≥ ~2·10⁻⁵ (≥ 400 expected failures) |
| A4 | E1 Gaussian grid: discrete Gaussian variance-matched to CBD(η), η = 1…8 | Makes E1 a paired comparison |
| A5 | E2 "dimension": m(n) = ⌈1.1 (n+1) log₂ q⌉ (Regev-style rule); exact path for m ≤ 512, float path beyond | Theorem 3.4 (DFR depends on n only through m) |
| A6 | E4 variances {2, 4, 10}: uniform a ∈ {2, 3, 5} and CBD η ∈ {4, 8, 20} match exactly; Gaussians solved to 10⁻¹⁰ | Only these variances are shared exactly by uniform and CBD |
| A7 | Hypothesis tests with Holm correction apply to the stochastic tests only (MC/IS coverage, H6). H0–H5 are evaluated on deterministic exact values | H0–H5 involve no sampling error |

No hypothesis in HYPOTHESES.md was changed.
