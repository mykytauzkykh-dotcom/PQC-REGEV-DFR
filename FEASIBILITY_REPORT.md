# FEASIBILITY REPORT — Phase 0

Date: 2026-11-29. Prepared with AI assistance (Claude); to be checked by the author.

> Educational and research implementation. Not intended for production cryptographic use.

## 1. Summary

The planned project is computationally feasible on a laptop-class machine **as long as the
probabilities to be confirmed empirically are not smaller than about 10⁻⁶**.
Exact computation (convolution / dynamic programming with Python integers) is cheap at
toy parameters and gives ground truth far below that level. Rare-event methods
(importance sampling) are the only route to *simulation-based* estimates below ~10⁻⁷, and
they must be validated against exact values where these exist.

A pilot timing benchmark was run (timing only, not a research experiment). Script and raw output:
`reproducibility/feasibility/pilot_benchmark.py`, `reproducibility/feasibility/pilot_benchmark_results.json`.

## 2. Pilot measurements (single process, 2-core Xeon @ 2.3 GHz)

| Task | Parameters | Measured |
|---|---|---|
| Vectorised MC of accumulated noise Σ rᵢeᵢ, eᵢ ~ CBD(2), rᵢ ~ U{0,1} | m = 64 / 256 / 1024 | 6.9·10⁵ / 1.7·10⁵ / 3.6·10⁴ trials/s |
| End-to-end toy Regev encryption + decryption, fixed key | n = 32, m = 256, q = 4093 | 1.2·10⁵ enc+dec/s |
| Exact distribution of Σ rᵢeᵢ (key-averaged) by integer convolution | m = 64 / 256 / 512 | 0.003 s / 0.07 s / 0.35 s |
| Negacyclic polynomial product, schoolbook vs radix-2 NTT (pure Python) | n = 256, q = 7681 | 5.4 ms vs 0.9 ms; results identical |

## 3. Consequences for the design

### 3.1 Direct Monte Carlo budget
For relative half-width 10 % at 95 % confidence a Wilson interval needs about
N ≈ 1.96² / (0.01·p) trials:

| True p | Trials N | Time at 1.6·10⁵ trials/s |
|---|---|---|
| 10⁻² | 3.8·10⁴ | < 1 s |
| 10⁻⁴ | 3.8·10⁶ | ~ 25 s |
| 10⁻⁶ | 3.8·10⁸ | ~ 40 min |
| 10⁻⁸ | 3.8·10¹⁰ | ~ 67 h |
| 10⁻¹⁰ | 3.8·10¹² | ~ 280 days |

So direct MC is limited to p ≳ 10⁻⁶ per configuration (a handful of such configurations is
affordable; a full grid at that level is not). Claims about smaller probabilities must rest on
exact computation, proven bounds, or validated importance sampling — never on "0 failures observed".

### 3.2 Exact computation is cheap at toy size
The key-averaged noise distribution has support of size O(m·B) for per-term bound B, and
m-fold convolution costs O(m²B²) integer operations — under a second up to m = 512.
Per-key failure probabilities (fixed error vector e, randomness r over {0,1}^m) are subset-sum
distributions and are computable by the same DP in O(m · Σ|eᵢ|).

### 3.3 Discovered design constraint (deterministic correctness)
In the pilot configuration (m = 256, CBD(2), q = 4093) the exact failure probability is
**exactly zero**: |Σ rᵢeᵢ| ≤ m·η = 512, which is below the decision margin ≈ q/4 ≈ 1023.
Any useful parameter grid must therefore cross the *perfect-correctness threshold*
m·η ≈ q/4 (exact boundary to be derived in Phase 3, including parity of q).
Approximate thresholds: q = 257 → m·η ≳ 65; q = 1031 → m·η ≳ 258; q = 4093 → m·η ≳ 1024.
This is a trivial but important observation: a normal approximation reports a non-zero DFR
in a regime where the true DFR is exactly zero — a first concrete instance of approximation error.

### 3.4 NTT root-of-unity conditions (checked numerically)
- q = 7681: q − 1 = 2⁹·15, so primitive 512-th roots of unity exist → full negacyclic NTT for n = 256 works (pilot confirms).
- q = 12289: q − 1 = 2¹²·3 → full negacyclic NTT for n up to 2048.
- q = 3329 (ML-KEM): q − 1 = 2⁸·13, so only 256-th roots exist; 17 has multiplicative order 256.
  A *full* negacyclic NTT of length 256 is impossible; ML-KEM's transform stops at degree-1
  factors (pairs of coefficients). E8 must implement and explain this distinction.
- q = 4093 is prime but q − 1 has 2-adic valuation 2 — suitable for toy LWE, not for NTT.

## 4. Estimated effort (wall-clock compute, this hardware)

| Phase | Compute | Human/AI work |
|---|---|---|
| 3 Mathematics | none | high (proofs, derivations) |
| 4 Software | tests < 5 min | high |
| 5 E1–E5 | < 2 h total with exact methods + MC to 10⁻⁵ | medium |
| 5 E6 rare events | 1–4 h (IS validation runs) | medium–high |
| 5 E7–E9 | minutes | medium |
| 5 E10 robustness | 2–6 h (repetitions with independent seeds) | low |
| 7 Verification | < 1 h (exhaustive tests at small q) | high |

Total compute ≈ 0.5–1.5 days on 2 cores. The bottleneck is mathematical and verification work, not CPU.

## 5. Risks and limitations

| Risk | Severity | Mitigation |
|---|---|---|
| Little or no genuine novelty: DFR computation for Kyber/ML-KEM is mature (see literature review) | High | Classify honestly as methodological / replication / educational study; claim only what is checked (see NOVELTY_ASSESSMENT.md). |
| Toy results mistaken for statements about ML-KEM | High | Every figure and table carries the parameter set; separate section on non-transferability. |
| Fixed-key dependence makes binomial CIs invalid for key-averaged DFR | Medium | Separate per-key and key-averaged estimands; use one encryption per key, or cluster-aware analysis. |
| Discrete Gaussian probabilities are irrational → no exact rational ground truth | Medium | High-precision `decimal` with a proved truncation-tail bound; report the rigorous error interval. |
| Floating-point underflow / cancellation in tails | Medium | Integer or log-domain arithmetic; cross-check with `Fraction` at small sizes. |
| Missing tools here (SymPy, Hypothesis, Lean, SageMath) | Low–Medium | Use stdlib for exact work; install Hypothesis on the author's machine for Phase 7. |
| Pure-Python NTT timings say little about optimised implementations | Low | Report asymptotic scaling and ratios only; no performance claims about real implementations. |
| AI-generated content not understood by the author | High (for a student project) | Phase 12 package; AI contribution log from the start; author re-derives key results. |

## 6. Feasibility verdict

Feasible as a **methodological and educational computational study** with exact ground truth
at toy parameters. Not feasible (and not intended): empirical confirmation of
cryptographically small failure probabilities (≈ 2⁻¹²⁸), or any claim about ML-KEM security.
