# REMAINING_BLOCKERS — after Phase 30.25 (branch research/phase30-25-bridge, 2026-12-09)

Changes against 7b430c1 are marked **[Lean gate]** (commit 46ce23d), **[30.22]** (3add1e6), **[30.23]** (a3ec161) and **[30.24]** (this branch).

Individual status of the original closure issues (C01–C10) and formal obligations (F01–F10); details in FORMAL_PROOF_STATUS.md.

| ID | Status | What is still missing |
|---|---|---|
| C01 | PARTIAL | External provenance of the standalone Phase 29.2 bundle (hash against an independently kept original). |
| C02 | DONE (scope: 180 configurations) | — Raw exact endpoints now stored (CERTIFICATE_COMPARISON_RAW.csv: exact DFR numerator/denominator, Arb dyadic mantissa/exponent, archived binary64 hex) and re-checked with fractions only (step 36). Arb remains a trusted runtime (C04/F08). |
| C03 | BLOCKED (EasyCrypt) | **[Lean gate]** Lean 4.15.0 core is now installed and runs; the EasyCrypt-specific obligations are not discharged by the Lean equivalent. EasyCrypt itself is still not installed. |
| C04 | OPEN | Machine proof of F08–F10 or a formally delimited trusted checker. |
| C05 | DONE (180 configurations, Arb/MPFR) | — |
| C06 | PARTIAL | Stehlé 2026/3104 full text (inaccessible here); D'Anvers et al. PKC 2019 full text (server error here). |
| C07 | DONE (latent-noise/full-key conditioning) | Exact P0 for all 56/56 archived rows (35 with mB ≤ h, 21 with mB > h) inside the archived exact rational bounds, via T1-M/Cor. P0; identical to ChatGPT's P0_EXACT_56.csv. Public-key-only conditioning deliberately not studied and not claimed. |
| C08 | OPEN | Human mathematical review; the author's own understanding (cannot be supplied by an AI). |
| C09 | PARTIAL | Rerun in a freshly installed OS image (current rerun: separate clone, recorded versions/exit codes). |
| C10 | DONE as a record | Author's own statement of contribution. |
| F01–F07 | **[Lean gate]** F04a CHECKED (Lean equivalent, scope B ≤ h); F01, F02a/b, F04b, F06 PARTIAL; F03, F04c, F07 OPEN. **[30.22]** F05 PARTIAL+ (finite i.i.d. key distribution, normalisation W^m, convolution of G^m proved; no link to a sampling procedure) | See FORMAL_OBLIGATIONS_MATRIX.csv. |
| F08–F09 | OPEN | Verified numerical bridge. |
| F10 | **[Lean gate]** DONE for Lean core (pinned v4.15.0, exit codes, hashes in logs/) | EasyCrypt run not done. |

## Mathematical items
| # | Item | Status |
|---|---|---|
| M0 | **[Lean gate]** T1-M (Thm 6), Lemma 1, inclusion–exclusion. **[30.23]** Cor. 7 exactly as printed (binomial form) and normalised P0 in ℚ≥0 CHECKED; A4 fail-closed audit hardened. **[30.22]** Cor. 7 in generating-function form (exact P0 numerator = truncated coefficient sum of G^m, also via the truncated DP) | Kernel-checked in Lean 4.15.0 core (19 main theorems, 79 auxiliary lemmas, axioms of all 98 machine-checked: only propext, Classical.choice, Quot.sound). [30.23: the binomial form and the rational value are now kernel-checked; see PHASE30_23_FORMAL_REPORT_UK.md.] L2, P2, P3, T2–T5 OPEN in Lean. |
| M1 | P5′ (weaker support) | Proof written (by inspection), kept separate from T5; needs human confirmation. |
| M2 | T5 with correction A2 | Proof revised; needs human confirmation. |
| M3 | Regime Δ ∝ m; rescaled limit for Δ → ∞ | Open; no claim. |
| M4 | Is mB ≤ h needed for the positivity criterion of T1? | **Resolved: no** (T1-M, for B ≤ h; after centred reduction for any integer key). **[30.22, synchronised with E1]** mB ≤ h is not needed for T1-M, for the inclusion–exclusion identity, nor for exact P0 (Cor. 7); it is a sufficient condition for the absence of wrap-around in the size formula of L2. Whether the other probability formulas of T1 need it is to be checked separately. T1-M needs human review like the rest. |
| M5 | Fuller probability-literature search for T5 analogues | Open (needed before any priority statement). |

## Not blockers but limits
Toy one-bit Regev model; correctness only; no statement about LWE hardness, IND-CCA security or ML-KEM.

## [30.23] Open inputs
- PHASE30_ENV_AXIOM_AUDIT.lean and PHASE30_22_INDEPENDENT_TESTS.py (ChatGPT) were not supplied to Claude: the supplied auditor could not be integrated or compared (Claude's own environment auditor implements the described method), and the 1000-case ChatGPT oracle could not be run unchanged (BLOCKED). Claude ran its own seeded reachable-residue oracle instead (1000/1000, TEST ONLY).

## [30.24]
- A24-01 closed for the demonstrated vector (extra lean_lib); provenance is now decided by .olean location; check files are audited. Residual: the auditor itself, check.sh and the manifest are trusted code; their integrity rests on the out-of-band manifest hash.
- A24-02 closed: Gate D inputs pinned by the external manifest; the 30.23 runner's coordinated-edit and environment-switch gaps are documented as demonstrated.
- A24-03 PARTIAL: AI comparison of Lean vs revision 3 (SPEC_COMPARISON_REV3.md) with 5 residual differences (rational rho/chi only; finite-expectation modelling step and noise identity outside Lean; L = ceil(h/2) and the |s|>h example not Lean lemmas; m = 0 extension). Human review pending.
- [30.25 update] The original PHASE30_22_INDEPENDENT_TESTS.py and PHASE30_ENV_AXIOM_AUDIT.lean were recovered and integrated byte-for-byte; no longer BLOCKED.
- Not started (by instruction): T2–T5, Phase 30.25.

## [30.25]
- A24-R1 closed: Gate D executes only verified bytes; stale-cache control added. Trust root: interpreter + stdlib + numpy + launch_gate_d.py (hash published with the anchor); clean checkout recommended, but a planted .pyc can no longer be executed by the acceptance path. The ChatGPT oracles (TEST ONLY) still import via importlib and must be run on a checkout without __pycache__ (verified: 0 .pyc before the runs).
- Semantic bridge (SEMANTIC_BRIDGE_OBLIGATIONS.md): SB4, SB5, SB6 CHECKED; SB1, SB2, SB3 PARTIAL (real rho, sampler modelling and the match of the integer Regev model with the manuscript scheme OPEN). F03 OPEN -> PARTIAL.
- Unchanged: T2–T5, P2, P3, L2, F04c, F07, F08–F09 OPEN; C03 BLOCKED; human review (H0–H5, C08) pending; no submission.

## [30.26]
- Kernel-checked (Lean 4.15.0 core, rational/natural weights, explicit hypotheses): prop:bits (P2: four fixed-bit thresholds, all q mod 4, endpoints, zero sets; T1-M unchanged without mB<=h), lem:perkey (fixed key, unconditional i.i.d. key law, symmetric law), finite parts of thm:nonzero (fixed-bit criterion, branch disjointness for mB < L+L-, exchangeability, ternary binomial mass identity, q=8 m=4 overlap counterexample), prop:H (P3: independent Cauchy-product coefficients, count distribution, zero-coordinate cancellation, positive/negative/zero branches with m<=h and m<L+L-, rho=1/2 printed formula for q = 2 mod 4, q=8 m=2 counterexample with alpha=1/2). See PHASE30_26_OBLIGATIONS.md.
- Still OPEN: real-rho statements in Lean (P26-R1; ordinary proof recorded in SEMANTIC_BRIDGE_OBLIGATIONS.md; optional isolated Mathlib prototype proposed, not added); sampler modelling (SB2); modular Regev correspondence on well-formed dimensions (SB3(i)); L2, T2–T5 (not started, by instruction); F04c, F07, F08–F09 OPEN; C03 BLOCKED.
- Human understanding and independent mathematical review: pending (H0–H5, C08). No submission, no publication.

## [30.27]
- Kernel-checked (Lean 4.15.0 core, rational weights, explicit hypotheses, cross-multiplied): T2(a) exact conditional law on G (branch-indexed reference mixture), T2(b) finite TV with mixture inequality and c_q eps/(1-eps), T2(c) lower bound eps(1-eps)/2, Delta = 0, T3 exact conditional mean from unconditional S with trinomial point masses (binomial-product form), tau_Delta/(rho^L t_Delta) = kappa^Delta, E W = alpha-bar (1-theta rho)^Delta, R > 1, prop:finite (a)(b)(c), and fixed-Delta TV convergence in eps-N form with rational tolerance. See PHASE30_27_OBLIGATIONS.md.
- OPEN: formal real limits (Theta(1/m), mean limit, cor:growing) - ordinary proofs only (PHASE30_27_ASYMPTOTICS.md); isolated Mathlib project not feasible here (cache hosts blocked, 2-core machine); printed factorial form of the trinomial (core has no factorial; binomial-product form is checked).
- Unchanged: real rho in Lean, SB2, SB3(i), L2 (not solved), T4/T5 deferred, F08/F09, EasyCrypt, literature/originality, human understanding and independent review pending.

## [30.28]
- Kernel-checked (finite, integer orders, rational weights): T4 moment numerators, pushforward, scaling identity, G-moments = reference moments, Delta = 0 branch law, reference moment closed form, H as explicit binomial convolution, class expansions (positive branch and alpha- = 0 mirror) with leading term, remainder bound, lower/upper bounds; factorial identities incl. printed trinomial form. T5/P5' finite core: patterns, deficits, budgets, pattern mass factorisation, decomposition by omitted B coordinates, vanishing and top coefficient (both endpoint weights), A2 and exponent maximisers for integer orders, dominant keys exact, dominant mass, all-(B-1) top coefficient. See PHASE30_28_OBLIGATIONS.md.
- OPEN: real powers and limits (T4 nu < 1, nu > 1; T5 (a)(b)(c) as limits; real-nu exponent analysis) - ordinary proofs only (PHASE30_28_ORDINARY_PROOFS.md). The mathematical project is NOT complete; stop for audit.
- Unchanged: real rho in Lean, SB1-SB3, L2 (not solved), F08/F09, EasyCrypt, literature/novelty, human understanding and independent review pending.

## [30.29] (final scoped reconciliation; current status: CURRENT_STATUS_CROSSWALK.md, FINAL_SCOPED_STATUS.md)
- Kernel-checked (finite): L2 normalisation (L2 row closed for rational rho by exact mapping to perkey_*), T4 mirror remainder 0 at i = 1, T5 setting with mB <= h and the four residue moduli, SB3(i) modular one-bit Regev with enforced dimensions (both bits, fixed full key, DFRnum via the modular scheme), SB2 finite product space (normalisation, factorisation, failure expectation, finite law of (A, s), rho = 1/2), F04c finite bound and positivity, F07 Markov and sign flip. See PHASE30_29_SCHEME_BRIDGE.md.
- Ordinary only: real rho/chi bridge and asymptotics (PHASE30_29_ERRATA_AND_REAL_BRIDGE.md); errata to PHASE30_28_ORDINARY_PROOFS.md (m <= h -> mB <= h; chi = wAt/total).
- Still OPEN: Lean real analysis (no Mathlib); RNG/sampler correspondence (modelling assumption); public-key-only conditioning (not studied); EasyCrypt F01-F07 (C03 BLOCKED); F08/F09 (trust boundary in PHASE30_29_CERTIFICATE_TRUST_BOUNDARY.md); C01 provenance; C09 fresh OS; literature/novelty audit; human review and author understanding (H0-H5, C08). No submission, no publication.

