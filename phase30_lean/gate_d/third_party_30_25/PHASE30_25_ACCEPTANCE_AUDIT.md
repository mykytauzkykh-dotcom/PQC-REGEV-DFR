# Phase 30.25 — independent AI acceptance audit
2026-12-09 | ChatGPT | Baseline 1983309b724c7592c1a0d5c6bbf651f877a26241

## Decision
Accept Phase 30.25 as a **scoped engineering and finite-model gate**, conditional on the archived Lean build (Lean is unavailable in this execution environment). A24-R1 is closed for the tested stale-bytecode vector under the stated trusted-interpreter/launcher/manifest assumptions. Authorize the next research step, not publication. A24-03 remains partial; no claim of independent human review or full formal verification.

## Independent integrity checks
- Bundle SHA-256 99735b863d00f3dbca6319b5b5b25c50cadf1f613a4709230999cb0ef8bbd76f; ZIP SHA-256 f36c5a77693f0dd78ad61b9464db09bab40e8e17f00343996a4578f7bfe5d773: matches.
- git bundle verify and git fsck --full passed; explicit branch clone HEAD b3fd3c63be810c9fd2b6cf6d1cc31905a8e54691, 60 commits. All 207 ZIP files identical to checkout phase30_lean.
- 39/39 manifest entries verified. New anchor ce7e4f2764b62746a13ac8c94d4f4ddee8684bcbde7208030d2641eb22997391. Launcher SHA-256 2b170033803e049fb597597ba7ced22dbd930deabe7a7428bfd24d5b1ac58395. Independently retained earlier anchor 0e9d4c78992aed88a14f0aeec6ac84913357399b10f177ed99c4f3b1fe309162 matches the historical 1983309 tree.
- External SHA256SUMS: 29/32 matched available bytes; three external-only log files absent (BUNDLE_VERIFICATION.txt, COMMITS_AND_DIFF.txt, GATE_D_FROM_BUNDLE_CLONE.txt). Their central claims were directly tested instead. All manifest-covered sources verified.
- No prior Phase30Formal proof files changed; SemanticBridge new, Acceptance/FrozenSpec only additions, no files outside phase30_lean changed.
- Both recovered 30.22 inputs byte-identical to the previously preserved independent copies.

## Executed checks
1. Verified launcher, new anchor, clean checkout: exit 0; 56/56 exact P0 rows (21 mB>h), 1215/1215 direct checks, 1000/1000 reachable-residue oracle; 32.2 s.
2. Independently planted benign timestamp .pyc containing a marker next to authentic p0_gate_d_strict.py, hash unchanged. New launcher/full Gate D: exit 0, marker absent, same 56/1215/1000 counts, 31.5 s. The source is read once and the same verified bytes compiled/executed; CSV/JSON parsed from verified bytes. Prior cache defect resolved.
3. Original 30.22 and new 30.24 oracles replayed unchanged: 1000/1000 each.
4. New independent Python semantic oracle, seed 3025: 10,000 modular Regev encryption/decryption cases; 2,000 arbitrary positive mask-weight T1-M cases; 1,000 Bernoulli weight/marginal cases; 9,997 threshold/empty-key cases. Zero mismatches (22,997 case groups). This is finite TEST ONLY, not a proof.
5. Archived Lean audit reviewed: 384/399 safe constants in proof/test stages, 253 theorem constants (including generated/private), 47 designated main names, 14/16 local modules, axiom whitelist only propext, Quot.sound, Classical.choice. There is no fresh local Lean run. Archived negative-control outcomes consistent with claims.

## SB1–SB6
SB1: natural arbitrary strictly positive weights criterion is stronger combinatorially than a single rational Bernoulli law. For real 0<rho<1, each mask probability rho^k(1-rho)^(m-k)>0. A finite sum of nonnegative reals with these weights is positive iff one f2 term is positive. By T1M_core this is equivalent to U>=L or V>=Lminus. This is a short mathematical derivation, not a machine proof over R.
SB2: product weight/first-coordinate marginals fit finite rational selector model. Scheme's sampler and independence are assumptions; the algebra is not a verified sampler.
SB3: integer dot product, selection and noise equality agree with the manuscript model on well-formed fixed-length rows, secret, mask; modular replay confirms the relationship. The model also defines behavior on unmatched list lengths; restrict correspondence to valid dimensions. Formal link to an explicit modular public-key/ciphertext/sampler specification remains open.
SB4: threshold identity matches revision 3, SB5 q=4,s=3 genuine counterexample, SB6 valid m=0 extension. Reviewed source and tested arithmetic; Lean claims supported by archived logs.
No new critical mathematical inconsistency identified. Keep limits documented; do not relabel remaining blockers as DONE.

## Next research priority
Phase 30.26: finite exact per-key law (Lemma 2, Proposition 2, finite parts of T1, Proposition 3/H polynomial) as prerequisites to formal T2–T5. Freeze the acceptance baseline. Do not introduce new cryptographic security claims. Human author understanding/review, verified numerical bridge, real-valued probability, EasyCrypt and asymptotic formal proofs remain open. Do not submit to a journal yet.
