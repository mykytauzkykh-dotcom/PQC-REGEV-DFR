# Phase 30.26 — independent AI acceptance audit
2026-12-09 | ChatGPT | Baseline b3fd3c63be810c9fd2b6cf6d1cc31905a8e54691

## Decision
**Accepted within the finite/rational-weight scope, conditional on archived Lean kernel results.** Advance to T2/T3. This is not a human review or a claim of formal completeness of the research. Lean is not installed in this audit environment.

## Independently verified
- All 8 package checksums match; separately received report and checksum list are byte-identical to package versions.
- Git bundle verify and fsck --full passed; HEAD ab564e1aa475d26872b52ae83e2085f79c66757a; 61 commits. Entire tree ZIP: 1329/1329 tracked files byte-identical, no extras or omissions.
- All 44 manifest entries verified, anchor 85ed54f72ceb490e0f7dbee52497813685ee489fae1f5cca5d56393813dce60e. Independently retained previous anchor ce7e4f2764b62746a13ac8c94d4f4ddee8684bcbde7208030d2641eb22997391 matches historical commit. Launcher unchanged (2b170033803e049fb597597ba7ced22dbd930deabe7a7428bfd24d5b1ac58395).
- Prior proof sources unchanged; only PerKey.lean and PropH.lean are new; Acceptance/FrozenSpec appended. No changed files outside phase30_lean.
- Gate D executed through verified launcher in clean clone: exit 0, 56 rows (21 mB>h), 1215 small-domain cases, 1000 oracle cases, 33.8s.
- Prior oracles 30.22 and 30.24 replayed 1000/1000 each. 30.25 semantic oracle byte-identical to retained original and all 22,997 groups passed.
- Archived Lean proof and test audits: 503/518 safe declarations, 340 theorem constants, 75 designated main theorems, 16/18 local modules. Standard axiom whitelist only: propext, Classical.choice, Quot.sound. No local rebuild. Reviewed archived controls and P2/P3 report; the supplied full >600k enumeration was not rerun; instead an independently implemented finite oracle was executed.
- New oracle phase26_independent_oracle.py seed 3026 used literal nearest-codeword decoding, integer convolution, closed binomial convolution coefficients independent of Lean/Claude code: 62,986 literal threshold checks, 5,000 bounded fixed-key groups, 5,000 H-coefficient groups; zero mismatches.
- Additional preliminary T2/T3 oracle: 400 groups using exact conditional distributions over ternary count pairs and integer-weight selector convolution, exact TV bounds, finite conditional mean and finite-m ratio bounds whenever hypotheses hold. Outside-D pairs skipped using accepted T1 threshold. No mismatches; 73,386 groups/checks in the new oracle. TEST ONLY, not theorem proof.

## Mathematical correspondence
PerKey: literal bit thresholds and four-term weighted average agree with rev. 3. SymLaw is equality of weighted expectations over all integer tests, not merely list symmetry and not a sampler specification. Unconditional identities are weighted sums; divide by positive normalizing constants only. The max-bit zero-set equivalence holds independently of the bound.
PropH: independent Cauchy recurrence, multiplicative factor b^Z, endpoint coefficient a2p/a2m and strict-tail factor 2 are correct under stated conditions; alpha-=0 uses strict tail N-L, equivalent to threshold L+1. Half-rate q=2 mod 4 binomial formula agrees after dividing DFRnum by 2, with zero branch separate. No new critical mathematical inconsistency found.
T2/T3: tested exact reference mixture (including p=1 and repeated alpha values), exact TV upper/lower bounds with their hypotheses, and conditional expectation formula plus Proposition finite(c) bounds. This does not establish asymptotics.

## Remaining
Real-valued rho in Lean, sampler/modular scheme link, L2 not covered, T2–T5 formal asymptotics, F08/F09 numerical proof obligations, EasyCrypt, literature novelty and human understanding/review outstanding. Recommend finite T2/T3 identities and bounds as next goal, then isolated Mathlib for limit proofs, or a documented ordinary proof route. No publication yet.
