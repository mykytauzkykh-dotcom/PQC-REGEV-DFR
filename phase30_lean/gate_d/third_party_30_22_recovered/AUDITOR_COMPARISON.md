# Recovered Phase 30.22 Lean auditor vs current auditor (Phase 30.25)

Recovered file: `PHASE30_ENV_AXIOM_AUDIT.lean`, SHA-256 4db9da9e7f763c7ab7af090505e1be33955a8f96e0ff862050f786d86ab7bb40
(byte-for-byte from PHASE30_24_INDEPENDENT_AUDIT.zip; its SHA256SUMS verified). It is kept for history only: it is
registered as a non-module script in `scripts/AxiomAudit.lean` (so the "every .lean file registered" rule still holds) and
is NOT used for acceptance. The current auditor is not weakened.

| Property | Recovered (30.22) | Current (`scripts/AxiomAudit.lean`, 30.24/30.25) |
|---|---|---|
| Which modules are "project" | name prefix `Phase30Formal` | location of the `.olean` (everything outside the toolchain's `lib/lean`), compared with a registered list |
| Constants checked | theorem declarations only (`thmInfo`) | every safe constant (theorems, definitions, generated declarations) |
| Check files (`Acceptance`, `FrozenSpec`, regressions) | not imported | imported and audited (proof stage / test stage) |
| Unregistered `.lean` files, extra `lean_lib` | not detected | rejected |
| Unsafe constants | not considered | explicit dependency traversal: no safe constant reaches an unsafe one |
| Toolchain identity | not checked | githash and version checked |
| Main theorems present | count ≥ 98 | named list (47) |

Runs of the recovered auditor, unchanged (`lake env lean PHASE30_ENV_AXIOM_AUDIT.lean`) on disposable copies of the
1983309 tree (`comparison/OLD_AUDITOR_RUNS.tsv`, raw outputs `comparison/old_auditor_*.txt`):

| Case | Recovered auditor | Current pipeline (logs/negative_controls_30_24/) |
|---|---|---|
| unmodified | exit 0 (548 decls, 224 theorems, 0 bad) | exit 0 |
| extra `lean_lib` with an unused `Lean.ofReduceBool` theorem (A24-01) | **exit 0 (not detected)** | exit 1 (N1) |
| private theorem with `Lean.ofReduceBool` in the library | exit 1 (detected) | exit 1 (C3) |
| `def` whose body is a `Lean.ofReduceBool` proof | **exit 0 (not detected: only theorems are checked)** | exit 1 (C11, new in 30.25) |
