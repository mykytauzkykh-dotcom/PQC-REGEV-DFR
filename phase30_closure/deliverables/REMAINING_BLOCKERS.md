# REMAINING_BLOCKERS — Phase 30 closure (2026-12-08)

Individual status of the original closure issues (C01–C10) and formal obligations (F01–F10); details in FORMAL_PROOF_STATUS.md.

| ID | Status | What is still missing |
|---|---|---|
| C01 | PARTIAL | External provenance of the standalone Phase 29.2 bundle (hash against an independently kept original). |
| C02 | DONE (scope: 180 configurations) | — (Arb remains a trusted runtime; see C04/F08). |
| C03 | BLOCKED | Pinned EasyCrypt (or Lean) install and run; toolchain install refused in this session. |
| C04 | OPEN | Machine proof of F08–F10 or a formally delimited trusted checker. |
| C05 | DONE (180 configurations, Arb/MPFR) | — |
| C06 | PARTIAL | Stehlé 2026/3104 full text (inaccessible here); D'Anvers et al. PKC 2019 full text (server error here). |
| C07 | DONE (latent-noise/full-key conditioning) | Public-key-only conditioning deliberately not studied. |
| C08 | OPEN | Human mathematical review; the author's own understanding (cannot be supplied by an AI). |
| C09 | PARTIAL | Rerun in a freshly installed OS image (current rerun: separate clone, recorded versions/exit codes). |
| C10 | DONE as a record | Author's own statement of contribution. |
| F01–F07 | BLOCKED | Proof checker. |
| F08–F09 | OPEN | Verified numerical bridge. |
| F10 | BLOCKED | Pinned toolchain run. |

## Mathematical items
| # | Item | Status |
|---|---|---|
| M1 | P5′ (weaker support) | Proof written (by inspection), kept separate from T5; needs human confirmation. |
| M2 | T5 with correction A2 | Proof revised; needs human confirmation. |
| M3 | Regime Δ ∝ m; rescaled limit for Δ → ∞ | Open; no claim. |
| M4 | Is the T1 hypothesis mB ≤ h needed for the criterion? | Open; no counterexample found (CE4). |
| M5 | Fuller probability-literature search for T5 analogues | Open (needed before any priority statement). |

## Not blockers but limits
Toy one-bit Regev model; correctness only; no statement about LWE hardness, IND-CCA security or ML-KEM.
