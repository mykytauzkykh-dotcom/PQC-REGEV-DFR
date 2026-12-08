#!/usr/bin/env bash
# Phase 30.23 fail-closed acceptance run. Requires the pinned Lean 4.15.0 release (lean-toolchain) on PATH (or elan).
# Exit 0 only if: pinned toolchain verified; no forbidden construct in the proof sources; clean build; Acceptance.lean
# (verbatim main statements) elaborates; the environment auditor scripts/AxiomAudit.lean exits 0; and the TEST ONLY
# modules run without mismatch. Proof and test outcomes are written separately (logs/PROOF_STATUS.txt, logs/TEST_STATUS.txt).
set -euo pipefail
cd "$(dirname "$0")/.."
LOG=logs; mkdir -p "$LOG"
: > "$LOG/CHECK_SUMMARY.txt"; echo "PROOF: NOT RUN" > "$LOG/PROOF_STATUS.txt"; echo "TEST ONLY: NOT RUN" > "$LOG/TEST_STATUS.txt"
fail() { echo "CHECK FAILED: $*" | tee -a "$LOG/CHECK_SUMMARY.txt" >&2; exit 1; }
trap 'rc=$?; if [ $rc -ne 0 ]; then echo "CHECK FAILED (exit $rc) at line $LINENO" >> "$LOG/CHECK_SUMMARY.txt"; fi' EXIT

# 1. pinned toolchain (version, commit, Lake) and environment record
EXP_TC="leanprover/lean4:v4.15.0"; EXP_COMMIT="11651562caae"; EXP_LAKE="5.0.0-1165156"
[ "$(cat lean-toolchain)" = "$EXP_TC" ] || fail "lean-toolchain is not $EXP_TC"
LV=$(lean --version) || fail "lean --version"
KV=$(lake --version) || fail "lake --version"
case "$LV" in *"version 4.15.0"*"commit $EXP_COMMIT"*) ;; *) fail "wrong Lean: $LV";; esac
case "$KV" in *"$EXP_LAKE"*) ;; *) fail "wrong Lake: $KV";; esac
{ date -u; uname -srm; command -v lean; echo "$LV"; echo "$KV"; echo "elan: $(command -v elan || echo 'not used')"; } > "$LOG/ENVIRONMENT.txt"

SRC=(lean-toolchain lakefile.toml lake-manifest.json Phase30Formal.lean Phase30Formal/*.lean Acceptance.lean \
     RegressionTests.lean RegressionTestsP0.lean scripts/check.sh scripts/AxiomAudit.lean scripts/negative_controls.sh)
sha256sum "${SRC[@]}" > "$LOG/SOURCE_SHA256.txt"

# 2. forbidden constructs in the proof sources (grep: 1 = none found -> ok; 0 = found -> fail; >1 = error -> fail)
set +e
grep -rnw -e sorry -e admit -e native_decide -e axiom -e sorryAx -e implemented_by -e extern -e unsafe -e opaque \
  Phase30Formal Phase30Formal.lean Acceptance.lean > "$LOG/FORBIDDEN_SCAN.txt"
g=$?
set -e
echo "grep exit $g (1 = nothing found)" >> "$LOG/FORBIDDEN_SCAN.txt"
[ "$g" -eq 1 ] || fail "forbidden-construct scan (grep exit $g)"

# 3. clean build
rm -rf .lake
echo "\$ lake build" > "$LOG/LEAN_BUILD_LOG.txt"
lake build >> "$LOG/LEAN_BUILD_LOG.txt" 2>&1 || fail "lake build"
echo "EXIT CODE: 0" >> "$LOG/LEAN_BUILD_LOG.txt"

# 4. verbatim main statements
echo "\$ lake env lean Acceptance.lean" > "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt"
lake env lean Acceptance.lean >> "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt" 2>&1 || fail "Acceptance.lean (main statements)"
echo "EXIT CODE: 0" >> "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt"

# 5. environment-based axiom audit of every project constant (exit code is the verdict)
echo "\$ lake env lean --run scripts/AxiomAudit.lean" > "$LOG/LEAN_AXIOM_AUDIT.txt"
lake env lean --run scripts/AxiomAudit.lean >> "$LOG/LEAN_AXIOM_AUDIT.txt" 2>&1 || fail "axiom audit (see $LOG/LEAN_AXIOM_AUDIT.txt)"
echo "EXIT CODE: 0" >> "$LOG/LEAN_AXIOM_AUDIT.txt"
echo "PROOF: PASS (toolchain pinned, scan clean, build, verbatim statements, environment axiom audit)" | tee "$LOG/PROOF_STATUS.txt" | tee -a "$LOG/CHECK_SUMMARY.txt"

# 6. TEST ONLY: bounded evaluations, not proofs
for T in RegressionTests RegressionTestsP0; do
  echo "\$ lake env lean $T.lean   # TEST ONLY" > "$LOG/${T}_TEST_ONLY.txt"
  lake env lean "$T.lean" >> "$LOG/${T}_TEST_ONLY.txt" 2>&1 || { echo "TEST ONLY: FAIL ($T)" > "$LOG/TEST_STATUS.txt"; fail "$T"; }
  set +e; grep -q "MISMATCH" "$LOG/${T}_TEST_ONLY.txt"; gm=$?; set -e
  [ "$gm" -eq 1 ] || { echo "TEST ONLY: FAIL ($T, grep $gm)" > "$LOG/TEST_STATUS.txt"; fail "$T mismatch or grep error"; }
done
echo "TEST ONLY: PASS (RegressionTests, RegressionTestsP0: exit 0, no mismatch)" | tee "$LOG/TEST_STATUS.txt" | tee -a "$LOG/CHECK_SUMMARY.txt"
echo "ALL CHECKS PASS" | tee -a "$LOG/CHECK_SUMMARY.txt"
