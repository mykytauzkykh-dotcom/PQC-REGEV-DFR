#!/usr/bin/env bash
# Phase 30.24 fail-closed acceptance run.
# Usage: scripts/check.sh <expected SHA-256 of acceptance/ACCEPTANCE_MANIFEST.sha256>
#   (the expected hash is published OUT OF BAND in the report / SHA256SUMS; it is not read from any file of the tree)
# Exit 0 only if every stage passes:
#   0. manifest hash equals the argument, and every file listed in the manifest (sources, scripts, Gate D inputs,
#      previous summaries/tables, frozen statement files) has exactly the listed SHA-256;
#   1. pinned toolchain; 2. forbidden-construct scan of every local .lean file; 3. clean `lake build`;
#   4. Acceptance.lean (verbatim statements) and FrozenSpec.lean (literal definitions) compile to .olean;
#   5. environment auditor on Phase30Formal + Acceptance + FrozenSpec (proof stage);
#   6. TEST ONLY: regression files compile (outputs = bounded #eval checks), auditor again including them, no mismatch.
# Proof and test outcomes: logs/PROOF_STATUS.txt, logs/TEST_STATUS.txt.
set -euo pipefail
cd "$(dirname "$0")/.."
LOG=logs; mkdir -p "$LOG"
: > "$LOG/CHECK_SUMMARY.txt"; echo "PROOF: NOT RUN" > "$LOG/PROOF_STATUS.txt"; echo "TEST ONLY: NOT RUN" > "$LOG/TEST_STATUS.txt"
fail() { echo "CHECK FAILED: $*" | tee -a "$LOG/CHECK_SUMMARY.txt" >&2; exit 1; }

# 0. external acceptance manifest
[ "$#" -eq 1 ] || fail "usage: scripts/check.sh <expected manifest sha256> (no argument given)"
EXP_MANIFEST="$1"
MAN=acceptance/ACCEPTANCE_MANIFEST.sha256
[ -f "$MAN" ] || fail "manifest missing"
GOT=$(sha256sum "$MAN" | cut -d' ' -f1)
[ "$GOT" = "$EXP_MANIFEST" ] || fail "manifest sha256 $GOT != expected $EXP_MANIFEST"
( cd .. && sha256sum --strict -c "phase30_lean/$MAN" ) > "$LOG/MANIFEST_CHECK.txt" 2>&1 || fail "manifest file check (see $LOG/MANIFEST_CHECK.txt)"
echo "manifest $GOT: $(grep -c ': OK$' "$LOG/MANIFEST_CHECK.txt") files OK" | tee -a "$LOG/CHECK_SUMMARY.txt"

# 1. pinned toolchain
EXP_TC="leanprover/lean4:v4.15.0"; EXP_COMMIT="11651562caae"; EXP_LAKE="5.0.0-1165156"
[ "$(cat lean-toolchain)" = "$EXP_TC" ] || fail "lean-toolchain is not $EXP_TC"
LV=$(lean --version) || fail "lean --version"
KV=$(lake --version) || fail "lake --version"
case "$LV" in *"version 4.15.0"*"commit $EXP_COMMIT"*) ;; *) fail "wrong Lean: $LV";; esac
case "$KV" in *"$EXP_LAKE"*) ;; *) fail "wrong Lake: $KV";; esac
{ date -u; uname -srm; command -v lean; echo "$LV"; echo "$KV"; echo "elan: $(command -v elan || echo 'not used')"; } > "$LOG/ENVIRONMENT.txt"
LOCAL_LEAN=(Phase30Formal.lean Phase30Formal/*.lean Acceptance.lean FrozenSpec.lean RegressionTests.lean RegressionTestsP0.lean)
sha256sum lean-toolchain lakefile.toml lake-manifest.json "${LOCAL_LEAN[@]}" scripts/*.sh scripts/*.lean > "$LOG/SOURCE_SHA256.txt"

# 2. forbidden constructs in every local .lean file (grep: 1 = none -> ok; 0 = found -> fail; >1 = error -> fail)
set +e
grep -nw -e sorry -e admit -e native_decide -e axiom -e sorryAx -e implemented_by -e extern -e unsafe -e opaque \
  "${LOCAL_LEAN[@]}" > "$LOG/FORBIDDEN_SCAN.txt"
g=$?
set -e
echo "grep exit $g (1 = nothing found)" >> "$LOG/FORBIDDEN_SCAN.txt"
[ "$g" -eq 1 ] || fail "forbidden-construct scan (grep exit $g)"

# 3. clean build
rm -rf .lake
echo "\$ lake build" > "$LOG/LEAN_BUILD_LOG.txt"
lake build >> "$LOG/LEAN_BUILD_LOG.txt" 2>&1 || fail "lake build"
echo "EXIT CODE: 0" >> "$LOG/LEAN_BUILD_LOG.txt"

# 4. statements and frozen definitions, compiled as modules for the auditor
ACC=.lake/acceptance; mkdir -p "$ACC"
for F in Acceptance FrozenSpec; do
  echo "\$ lake env lean -R . -o $ACC/$F.olean $F.lean" > "$LOG/LEAN_${F}.txt"
  lake env lean -R . -o "$ACC/$F.olean" "$F.lean" >> "$LOG/LEAN_${F}.txt" 2>&1 || fail "$F.lean"
  echo "EXIT CODE: 0" >> "$LOG/LEAN_${F}.txt"
done

# 5. environment-based audit (proof stage)
echo "\$ LEAN_PATH=$ACC:\$LEAN_PATH lean --run scripts/AxiomAudit.lean Acceptance FrozenSpec" > "$LOG/LEAN_AXIOM_AUDIT.txt"
lake env bash -c "LEAN_PATH=$PWD/$ACC:\$LEAN_PATH lean --run scripts/AxiomAudit.lean Acceptance FrozenSpec" \
  >> "$LOG/LEAN_AXIOM_AUDIT.txt" 2>&1 || fail "axiom audit, proof stage (see $LOG/LEAN_AXIOM_AUDIT.txt)"
echo "EXIT CODE: 0" >> "$LOG/LEAN_AXIOM_AUDIT.txt"
echo "PROOF: PASS (manifest, toolchain, scan, build, verbatim statements, frozen definitions, environment audit)" \
  | tee "$LOG/PROOF_STATUS.txt" | tee -a "$LOG/CHECK_SUMMARY.txt"

# 6. TEST ONLY
for T in RegressionTests RegressionTestsP0; do
  echo "\$ lake env lean -R . -o $ACC/$T.olean $T.lean   # TEST ONLY" > "$LOG/${T}_TEST_ONLY.txt"
  lake env lean -R . -o "$ACC/$T.olean" "$T.lean" >> "$LOG/${T}_TEST_ONLY.txt" 2>&1 \
    || { echo "TEST ONLY: FAIL ($T)" > "$LOG/TEST_STATUS.txt"; fail "$T"; }
  set +e; grep -q "MISMATCH" "$LOG/${T}_TEST_ONLY.txt"; gm=$?; set -e
  [ "$gm" -eq 1 ] || { echo "TEST ONLY: FAIL ($T, grep $gm)" > "$LOG/TEST_STATUS.txt"; fail "$T mismatch or grep error"; }
done
echo "\$ ... lean --run scripts/AxiomAudit.lean Acceptance FrozenSpec RegressionTests RegressionTestsP0" > "$LOG/LEAN_AXIOM_AUDIT_TEST_STAGE.txt"
lake env bash -c "LEAN_PATH=$PWD/$ACC:\$LEAN_PATH lean --run scripts/AxiomAudit.lean Acceptance FrozenSpec RegressionTests RegressionTestsP0" \
  >> "$LOG/LEAN_AXIOM_AUDIT_TEST_STAGE.txt" 2>&1 || { echo "TEST ONLY: FAIL (audit of regression files)" > "$LOG/TEST_STATUS.txt"; fail "axiom audit, test stage"; }
echo "TEST ONLY: PASS (regression files: exit 0, no mismatch, audited)" | tee "$LOG/TEST_STATUS.txt" | tee -a "$LOG/CHECK_SUMMARY.txt"
echo "ALL CHECKS PASS" | tee -a "$LOG/CHECK_SUMMARY.txt"
