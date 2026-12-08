# FORMAL_PROOF_STATUS — Phase 30 closure (30.18)

**Machine-checked theorems: 0. Status of every formal obligation: BLOCKED or OPEN.** (Revision 3, addendum 30.21: no proof checker was run in the addendum either; the phase is not formally complete.)

## Attempt on 2026-12-08 (actual)
| Step | Result |
|---|---|
| `command -v lean lake elan easycrypt coqc isabelle why3 z3 cvc5 alt-ergo opam agda` (cloud container) | all "not found" (also recorded in REPRODUCTION_LOGS/00_environment.txt) |
| same check, VM on the author's computer (2026-12-07) | all "not found", network off |
| GitHub reachability from the container | reachable (`elan-init.sh` downloaded; `lean-4.15.0-linux.zip`, 427,590,493 bytes, downloaded to /tmp) |
| Unpacking/installing the pinned toolchain | **refused by this session's automated safety check** (the session's rules say not to install packages/toolchains). The downloaded files were deleted; nothing was installed or run. |

Therefore no checker command was executed and there is no stdout/stderr/exit code of a proof checker to report. The
Lean draft `phase30/formal/Phase30.lean` (baseline) still contains `sorry` and has never been type-checked. The
ChatGPT EasyCrypt files `RegevSpec.ec`, `RegevProbability.ec` (inputs 30.3–30.8) are sketches that were never run.

**What would unblock it:** the author allows a toolchain install in a session (or runs it locally):
`elan toolchain install leanprover/lean4:v4.15.0` (pinned) or EasyCrypt with pinned Why3/Z3/Alt-Ergo; then check, in order,
(1) L1 step form for bounded q by `decide`, then generally by residue cases and `omega`; (2) the extreme-subset-sum lemma
`max_subset_sum` by list induction; (3) T1 from (1)+(2); (4) finite probability identities (L2, P3) over `Finset`;
(5) asymptotics (T2–T5) — substantially harder (Mathlib `Filter.Tendsto`, binomial asymptotics).

## Four kinds of evidence (kept separate)
| Kind | What exists |
|---|---|
| Mathematical proof | Written proofs of L1–L2, P2–P3, T1–T5, P5′, P6, C7 (RIGOROUS_PROOFS_REVISED). AI-written; no human review. |
| Formalized theorem | None. |
| Verified numerical bridge | None. Exact rational checks and Arb/MPFR ball arithmetic are *computations*, not verified bridges. |
| Trusted runtime | CPython 3.13 `fractions`, gmpy2 2.3.2 / MPFR 4.2.2, python-flint 0.9.0 (Arb). Trusted, not verified. |

## Original closure obligations, individually
| ID | Obligation (from PQC_PHASE30_FINAL_REVIEW/ISSUES.md, 30.3–30.10 OBLIGATIONS.md) | Status after this closure |
|---|---|---|
| C01 | Original Phase 29.2 bundle, hashes, branch; Phase 29.3 status | **PARTIAL.** The repository contains branch `research/phase29.2-rigorous-certification` at 69d2755 and the stored file `phase29_2/recert/CERTIFIED_DFR_RESULTS.json` (180 rows); `MATHCRYPT_PQC_RESEARCH_phase29.2_full.bundle` exists in the workspace. Phase 29.3 = `research/phase29.3` 488d118 (unchanged). Provenance of the *standalone* bundle against an external original was not re-established. |
| C02 | Reproduce 180 certificates (100 exact, 80 interval); exclude 595 obsolete | **DONE for the stated scope** (see CERTIFICATE_COMPARISON.csv): 100/100 exact values inside the archived outward binary64 endpoints (two independent programs: Claude gmpy2 Kronecker, ChatGPT check_exact_certificates.py); 80/80 interval rows independently enclosed with Arb balls (python-flint 0.9.0) and the independent enclosure lies inside the archived interval in 80/80. Addendum 30.21: raw exact endpoints stored and the comparison repeated without binary64 rounding (100/100, 80/80, 180/180 hex strings equal to the archive). Negative control: 66/66 perturbed widths fall outside. The 595 obsolete records were not read. Arb is trusted, not verified. |
| C03 | EasyCrypt F01–F07 without placeholders | **BLOCKED** (no checker; install refused). |
| C04 | F08–F10 or delimit trusted numerical checker | **OPEN.** Trusted components delimited above; not discharged. |
| C05 | Independent Arb/MPFR enclosure comparisons | **DONE** for the 180 configurations (see C02); mpmath was not used as an oracle. |
| C06 | Full Stehlé and Barbosa papers; saddlepoint/conditional-DFR literature | **PARTIAL.** Barbosa et al. author PDF read (§§2.1, 3.2, 4.2, 5.1–5.4, 6). Stehlé 2026/3104 full text **not accessible** (PDF fetch refused by robots.txt); abstract only. |
| C07 | Per-key zero mass; latent vs full key vs public-key conditioning | **DONE / scoped**: zero mass P0 recomputed exactly for 56/56 rows (T1-M, Cor. P0; REPRODUCTION_LOGS/32_*), inside the archived exact bounds; conditioning defined in CORRECTED_THEOREMS §0; public-key-only conditioning explicitly not studied. |
| C08 | Human review of proofs and author understanding | **OPEN** (cannot be done by an AI). |
| C09 | Clean-environment rerun with exit codes | **PARTIAL**: full rerun with recorded versions and exit codes in a separate clone (REPRODUCTION_LOGS); not a fresh OS image. |
| C10 | AI disclosure and author contribution record | **DONE as a record** (AI_CONTRIBUTION_LOG.md); the author's own contribution must be stated by the author. |
| F01–F02b | Euclidean division, arc lemmas, decoder regions | BLOCKED (draft only) |
| F03 | Noise identity lifted to sums | BLOCKED |
| F04a–c | Threshold theorem and its probabilistic converse | BLOCKED |
| F05 | Normalised residue distributions, convolution | BLOCKED |
| F06 | Decoder equivalence, message-weighted failure identity | BLOCKED |
| F07 | Fixed-noise convolution, sign flip, Markov; full-key vs public-key conditioning | BLOCKED |
| F08a–f | Interval convolution monotonicity, rounding, truncation, Gaussian tail, certified exp/π/√/erfc | OPEN (computational evidence only, C02/C05) |
| F09 | Checker refines specification | OPEN |
| F10 | Pinned toolchain, checker run, exit codes | BLOCKED (see attempt above) |
