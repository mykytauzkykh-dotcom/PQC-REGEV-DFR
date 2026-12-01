# MATHEMATICAL AUDIT — Phase 13.2

Auditor: the AI assistant (same system that wrote Phases 0–12). Method: re-derivation from first principles, then
an exhaustive / exact-arithmetic counterexample search written independently of `src/`
(`verification/counterexample_search.py`; output `COUNTEREXAMPLE_SEARCH.json`). **Not a human verification.**

## Summary
| Item | Result |
|---|---|
| Regev equations, noise identity | Confirmed |
| Decoding regions, odd/even q | Confirmed for 2 ≤ q ≤ 3000 (exhaustive); tie pattern made explicit: ties iff q ≢ 2 mod 4 |
| Perfect-correctness threshold (sufficiency, identity, sharpness) | Confirmed for 2 ≤ q ≤ 3000 |
| Converse threshold statement | Phase 3 version correct; **generalised**: contiguity not needed, but χ(B) > 0 and no wrap-around (mB ≤ q − a₀ − 1) are; naive converse refuted by degenerate noise multiple of q |
| Exact key-averaged DFR | Confirmed by exact enumeration (90 configurations incl. wrap-around and asymmetric noise) |
| Exact per-key DFR | Confirmed (formula); new structural fact: depends only on the value histogram |
| Moments / kurtosis | Formulas confirmed exactly; **interpretation corrected** (kurtosis ≠ tail ordering; see R7) |
| IS likelihood ratio, unbiasedness, finite variance | Confirmed by enumeration |
| Chernoff / Hoeffding | Confirmed (no violation at 315 exact tail points) |
| Periodic failure regions | Confirmed |
| Independence assumptions | Necessary: correlated errors give 1/16 vs 7/2048 |
| Small moduli | q ≤ 5 gives M* = 0; noted as a scope limit |
| Real vs integer parameters | DG width σ is real; variance of D_{Z,σ} ≠ σ² for small σ (0.9999998 at σ = 1) — already handled by solving for exact variances |

## Findings requiring changes in the manuscript
| ID | Severity | Finding | Change |
|---|---|---|---|
| MA-1 | Major | "S is leptokurtic, i.e. heavier-tailed than the normal law" — invalid inference from kurtosis to tails | Reworded in v0.2: kurtosis stated as a moment fact; underestimation reported as empirical on the grid; Edgeworth mentioned as heuristic |
| MA-2 | Major | The normal approximation's underestimation could be read as general | v0.2 states it held at 1259/1260 tested tail points below mB, fails at t = mB and beyond |
| MA-3 | Minor | Converse of the threshold theorem stated only with contiguity | v0.2 gives (b′) with χ(B) > 0 and the no-wrap condition |
| MA-4 | Minor | Tie behaviour not characterised | v0.2 states ties occur iff q ≢ 2 mod 4 |
| MA-5 | Minor | "Theorem/Lemma" numbering in the manuscript differs from THEOREMS_AND_PROOFS.md (the manuscript auto-numbers: Definition 1, Lemma 2, …) | v0.2 uses named results and consistent numbering |
| MA-6 | Minor | Lemma 3.10 bound described for "float convolutions"; the FFT path is not covered | v0.2 restricts the bound to direct convolution; E3b recomputed with the direct path (Phase 13.8) |
| MA-7 | Informational | Saddlepoint method was described as "first continuity correction"; it is the Lugannani–Rice formula evaluated at a − ½ with the continuous-case u = θ̂√(mK″) — not one of the standard lattice corrections | Terminology corrected; standard lattice corrections evaluated in Phase 13.5 |

## What remains unverified
- No human has checked the proofs. No formal (Lean) proof was compiled (Lean is not installed; see FORMAL_VERIFICATION_STATUS.md).
- Exhaustive checks cover finite ranges (q ≤ 3000; small m); the general proofs are pen-and-paper arguments written by the AI.
