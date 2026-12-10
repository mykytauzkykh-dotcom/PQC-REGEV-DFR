# FINAL SCOPED STATUS — Phase 30.29 (2026-12-10)

This is the planned last technical reconciliation. It does **not** say that the research is fully formalised, correct,
new or ready to publish. It does not estimate a percentage of completion. Per-statement detail: `CURRENT_STATUS_CROSSWALK.md`.

## 1. Lean, archive-checked (FINITE-FORMAL)
Lean 4.15.0 core, no Mathlib. Pinned clean build and `scripts/check.sh` with an external manifest anchor. The environment
axiom audit covers every safe local constant (axioms ⊆ {propext, Classical.choice, Quot.sound}); there is no sorry or admit.
Scope: integers and natural weights, i.e. rational ρ and rational atom probabilities with positive denominators.

* **Decoder, keys, positivity, zero mass and per-key law.** L1, P2, L2, the finite parts of T1, T1-M (any m), and Cor. P0. P3 (prop:H).
* **T2/T3 and prop:finite.** The T2/T3 finite parts: exact law on G, finite TV bounds, exact mean, R > 1. prop:finite (a)(b)(c).
* **T4 finite parts.** Integer moments and class expansions; the mirror remainder is 0 at i = 1.
* **T5/P5′ finite cores.** Patterns, decomposition, A2, maximisers, dominant keys and mass, and the corrected setting with mB ≤ h.
* **Scheme and sampler model.** The modular one-bit Regev model with enforced dimensions (SB3(i)) and the finite product sampler space (SB2).
* **F-list analogues.** Lean analogues of F03, F04a/b/c, F05, F06, and the finite parts of F07.

## 2. Ordinary (AI-written, not reviewed by a human)
* **Real parameters.** Every statement for real ρ, real χ or real moment order s.
* **Limits.** All m → ∞ limits and rates: Θ(1/m) in T2, the mean limit in T3, cor:growing, T4 for s ≠ 1, T5 (a)(b)(c), and P5′.
* **Bridge argument.** Exact identities are polynomial; finite scalar inequalities extend by continuity; TV comes from a
  mixture/event argument, not from continuity.
* **Where the proofs are.** `PHASE30_27_ASYMPTOTICS.md`, `PHASE30_28_ORDINARY_PROOFS.md` (with the errata in
  `PHASE30_29_ERRATA_AND_REAL_BRIDGE.md`), and the manuscript proofs.

## 3. Tested (never counted as proof)
* **Own exact enumerations with mutations.** `p2p3`, `t2t3`, `t4t5` and `sb_modular_product`; the last detects 8 of 8 mutations.
* **Gate D (56 archived P0 rows).** Run with its negative controls and the cache control.
* **Independent oracles from 30.22–30.28.** Supplied by ChatGPT and run unchanged; this includes `phase28_independent_oracle.py`.
* **Certificate re-check.** A fractions-only re-check of the 180 certificates.
* **What "independent" means here.** A different program or a different AI system, not a human.

## 4. OPEN, and why
| Item | Why open |
|---|---|
| Lean real analysis (real ρ/χ/s, limits) | needs Mathlib; cache hosts blocked here; not retried |
| RNG/sampler/runtime ↔ idealised product law | modelling assumption; not provable inside the model; no implementation studied |
| public-key-only conditioning E[DFR(e) \| A, b] | not studied by design |
| EasyCrypt F01–F07 (C03) | EasyCrypt not installed; Lean analogues are not the EasyCrypt statements |
| F08/F09 verified numerical bridge (C04) | Arb, gmpy2 and Python are trusted, not verified; trust boundary in `PHASE30_29_CERTIFICATE_TRUST_BOUNDARY.md` |
| C01 provenance of the Phase 29.2 bundle; C09 fresh-OS rerun | no new evidence |
| verified implementation; practical security | out of scope; no claim |
| model = manuscript scheme (SB3) | AI comparison only; human comparison pending |
| literature and novelty | no new reading in 30.29; questions and access gaps in `RESEARCH_HANDOFF.md` §5; no claim of absence of prior art |
| human review (C08, H0–H5) and the author's own understanding | not done; checklist in `AUTHOR_LEARNING_PACKET_UK.md`, nothing marked done |

## 5. No concrete mathematical blocker was found
The setting error found in 30.28 (m ≤ h instead of mB ≤ h in the T5 ordinary text) is corrected. It does not change any
conclusion: the corrected conditions hold eventually for fixed Δ (`T5_setting`). This phase therefore stops. Whether further
technical repair is needed is for the independent audit to decide. Publication is a separate, later human decision.
