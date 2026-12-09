# Phase 30.24 — independent AI acceptance audit
Date: 2026-12-09. Auditor: ChatGPT. Scope: source integrity, exact P0 computation, acceptance hardening. Not human peer review.

## Verdict
**PASS (clean checkout, source integrity and numerical Gate D); CONDITIONAL (Lean acceptance, not independently rebuilt here); PARTIAL (semantic bridge, publication readiness).**

- All 9 supplied items covered by SHA256SUMS match; the checksum list itself is not self-listed.
- Archive, bundle and specification comparison match the supplied SHA256SUMS.
- Bundle verified, cloned using the explicit branch, HEAD 1983309b724c7592c1a0d5c6bbf651f877a26241, 59 commits, git fsck --full passed. 148 ZIP files identical to the checkout's phase30_lean directory.
- All 34 manifest-listed repository files verified; all 22 source hashes agree with the manifest. No changes to Phase30Formal/*.lean or Acceptance.lean against a3ec161.
- Anchor: 0e9d4c78992aed88a14f0aeec6ac84913357399b10f177ed99c4f3b1fe309162. Record independently with the received package. A checksum establishes integrity relative to an independently retained anchor, not scientific validity.
- Re-executed Gate D in an isolated clean checkout, Python -I: exit 0; 56 exact rows (21 mB > h), 1215 small-domain checks, 1000 oracle cases, 30.7s.
- Ran PHASE30_24_NEW_ORACLE.py unchanged: 1000/1000 seed 3024, zero mismatches.
- Recovered the exact old PHASE30_22_INDEPENDENT_TESTS.py and PHASE30_ENV_AXIOM_AUDIT.lean from PHASE30_22_INDEPENDENT_AUDIT.zip; all 20 entries of its checksum list verified. Replayed the old Python oracle unchanged against the 30.24 copy: 1000/1000 seed 3022, zero mismatches. It targets the old p0_gate_d.py module, not the strict module.
- Archived proof and test audit logs contain 341 and 356 safe declarations respectively (224 theorem constants each), with only propext, Quot.sound and Classical.choice. 207/335 unsafe declarations are reported as not dependencies of safe declarations. These are recorded results, not a new local Lean run. Lean/Lake not installed in the current execution environment.
- Archived negative controls support hardening A24-01/02 for the tested vectors. The 19 main + 79 auxiliary mathematical results are not the same count as 224 environment theorem constants or the 36 designated audit main names.
- A24-03 remains partial, including the real-rho extension and Regev noise/sampling bridge. The original Lean auditor is recovered for historical comparison; its namespace filtering is weaker than the current location-based auditor and must not replace it.

## A24-R1: residual Python import cache integrity (reproduced)
The Gate D runner hashes p0_gate_d_strict.py, then uses importlib.util.spec_from_file_location / exec_module. Python may execute an existing timestamp-based .pyc instead of the authenticated source. A harmless marker probe in a temporary directory showed a source with the exact pinned SHA-256 be002f5bdecb02d716edfa42763889a2c0f61197d98bedc126f65a4ad546ec18, while import under python3 -I printed CACHE_PROBE_EXECUTED from cached bytecode. This does not invalidate the clean-checkout result or establish an incorrect numerical output. It limits acceptance against a contaminated directory. The runner itself, interpreter, manifest anchor and environment are trusted. Fix by compiling and executing the exact source bytes whose hash was verified (no importlib bytecode lookup), or strictly enforce a validated pristine checkout; add a stale-cache negative control. -B alone does not prevent reading existing caches.

## Remaining research limits
Lean proof coverage is finite rational-weight model; no full proof of T2–T5, no verified numerical bridge F08/F09, no complete scheme-level probability/sampling link. EasyCrypt remains unrun. Fresh OS reproduction, literature gaps, external provenance of 29.2 and human review remain pending. No priority claim, production security claim, or submission-ready verdict.
