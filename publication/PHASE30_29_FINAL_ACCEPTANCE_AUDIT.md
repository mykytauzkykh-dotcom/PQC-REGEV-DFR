# Phase 30.29 — Independent final scoped acceptance audit
Date: 2026-12-11

**Decision: ACCEPTED within the stated finite rational model scope.** No concrete mathematical blocker was found during this review. This is an independent AI-assisted technical audit, not human peer review, a published result, a practical cryptographic security claim, or a complete real-analysis Lean formalization. No further numbered engineering phase is necessary merely to repeat these checks.

## 1. Identity and integrity
- Head: a3969442c196855324828853bed9cf3b0ee60b23, research/phase30-29-final, based on b11f38c8f63d72a7250a00fb2f8f2be1680b508b.
- New manifest anchor: f105eefba419f8217005718b32f983e6d8a60ed926f389a7bfad4f0e31775b4d.
- Incoming ZIP SHA-256: 1012d7c1fe171a3909e3fcc9c3d0bf94f5ad1b5f51c7aa61f8927a3d4a99a606.
- 73/73 package checksum entries verified; separate supplied Markdown documents match packaged copies; 60/60 manifest records verified; Git bundle verification and fsck passed; complete tree ZIP matches 1504/1504 tracked Git files byte-for-byte.
- Previous anchor 30.28 and previous Lean modules and launcher remain unchanged.

## 2. Evidence ledger
| Item | Evidence | Result |
|---|---|---|
| Clean Lean check, axiom audit, controls | Inspected supplied logs; local Lean compiler absent | Reported PASS; 33 OK + A4 INFO; standard axioms only |
| Gate D | Independently run on fresh clone | PASS; 56 rows, 1215 small cases, 1000 oracle cases |
| Prior six independent oracles | Independently rerun | PASS |
| Modular ciphertext arithmetic, both bits | New exact Fraction/mask oracle | 1100/1100 full-key groups |
| Ideal finite product law, averaging, Markov | New exact oracle | 120/120 groups |
| Saved certificates | Exact comparison of 180 records; independently reran raw-certificate comparator | 100 exact + 80 interval matches |
| New Lean theorem bodies | Source inspection of ModRegev and Reconcile; 12 + 21 public theorem declarations | No specific mathematical counterexample found |

The archived Lean audit records 601 theorem constants (including private/helpers), 845 safe constants, 226 main-designated constants and 23 local modules. These counts are not counts of novel research results. Tests and code inspection are not kernel proofs. The audit does not independently rerun Lean, rebuild Arb bounds, establish historical provenance or reproduce a clean OS installation.

## 3. Scope and semantic reconciliation

- L2: the previously established per-key identities and normalization supply the finite rational claim, without a redundant duplicate theorem.
- SB3(i): explicit modular Regev encryption/decryption, indexing and shape hypotheses, both bits and an arbitrary fixed well-formed **full key**. The modular residual reduces to the finite DFR model. This does not prove a posterior conditioned only on the public key.
- SB2: the ideal finite, independent product law; normalization, factorization, expectation and averaging for A and secret s. It is not a theorem about a hardware RNG or implementation. A and s should not jointly be described as public.
- F04c: the lower bound and positivity within the stated hypotheses (including positive mass at +1 and L <= m for the positivity witness). This is not an unrestricted positivity result for all B; avoid dropping these hypotheses.
- F07: finite Markov bound under positive normalization and sign reversal.
- T5: residue-level characterization and eventual inequalities for fixed deficit; corrected condition mB <= h. T4: exact vanishing of the i=1 mirror remainder.
- Prior finite T1–T5 and related rows retain their scoped status. Rational epsilon–N TV convergence for T2 is kernel-checked; do not confuse it with an all-real formal limit theorem.
- Real rho/chi, real powers and asymptotic limits remain ordinary mathematical arguments, not Lean theorems over the reals.

## 4. Nonblocking manuscript and teaching edits
1. Merge E1–E8 into a single corrected manuscript for review; the revision-3 manuscript plus separate errata is not yet a self-contained corrected article. Preserve the provenance and cite corrected hypotheses.
2. In the real bridge, distinguish polynomial event-mass identities on fixed finite spaces from parameter-dependent pushforwards: the location of an atom W can change with rho. Establish the T2(a) class identity by matching atoms and their weights; use the direct mixture/event TV bounds, not an inference that arbitrary fixed-v pushforward probabilities are polynomial or that TV follows by continuity in general. The existing direct argument is the relevant one; this is clarification of the blanket wording, not a counterexample to T2.
3. In the author example q=9, e=(1,1,-1,-1,-1), rho=1/3, the verified value is 8/243. Here mB=5>h=4, so explicitly note that the standard sufficient mB<=h hypothesis does not hold. The actual subset sums range from -3 to 2 and lie in the relevant no-wrap window. This is not a theorem failure.
4. Retain explicit normalization chi=wAt/total and the positive-mass assumptions. Mark finite integer-order/rational conclusions independently of real asymptotic statements.

## 5. Certificate and outstanding trust boundaries
The 180 matches verify supplied exact values or supplied dyadic interval endpoints against the saved records. They do not establish that the supplied raw intervals enclose the intended mathematical DFR. F08/F09 stay OPEN; no change to provenance C01 or clean-OS C09, EasyCrypt C03, verified implementation or sampler/RNG correspondence. F01/F02 remain partial as recorded. A4 remains a documented informational residual risk. No inference of ML-KEM or other deployed-system security is justified.

## 6. Final handoff
Freeze the accepted Git commit and manifest. Do not start Phase 30.30 solely to obtain more PASS logs. The remaining work is genuinely different:
1. Independent literature and priority review (not yet performed here): compare exact fixed-key DFR, conditional rare-event count laws and moments, and the general-B pattern/phase-transition asymptotics against the closest existing results. Record definitions, assumptions, theorem numbers and overlap; do not assume novelty.
2. Human understanding and mathematical review: work through q=8, q=9 and B=2 examples, independently derive the threshold/conditional-law/general-B arguments, complete H0–H5 honestly, and arrange independent human review including the real bridge and limits.
3. Produce one corrected manuscript with the errata incorporated and complete transparent AI/proof-scope disclosure. Submission is a separate decision after review, not implied by this acceptance.

The finite model is accepted for its demonstrated scope; scientific novelty, correctness of all real arguments under human review, authorship understanding, and publication readiness are unestablished.
