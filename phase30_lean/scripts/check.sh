#!/usr/bin/env bash
# Phase 30 Lean verification — fail-closed acceptance run. Requires Lean 4.15.0 (lean-toolchain) on PATH (or elan).
# Any failing command, any forbidden construct, any scan error, any axiom outside {propext, Classical.choice, Quot.sound},
# or any theorem without an axiom report makes the script exit non-zero. TEST ONLY modules run last and are reported separately.
set -euo pipefail
cd "$(dirname "$0")/.."
LOG=logs; mkdir -p "$LOG"
fail() { echo "CHECK FAILED: $*" | tee -a "$LOG/CHECK_SUMMARY.txt" >&2; exit 1; }
: > "$LOG/CHECK_SUMMARY.txt"

# 1. environment and source hashes
{ date -u; uname -srm; command -v lean; lean --version; lake --version; echo "elan: $(command -v elan || echo 'not used')"; } > "$LOG/ENVIRONMENT.txt" 2>&1 || fail "environment probe"
SRC=(lean-toolchain lakefile.toml lake-manifest.json Phase30Formal.lean Phase30Formal/*.lean Acceptance.lean RegressionTests.lean RegressionTestsP0.lean scripts/check.sh)
sha256sum "${SRC[@]}" > "$LOG/SOURCE_SHA256.txt" || fail "hashing sources"

# 2. forbidden constructs in proof sources (grep: 0 = found -> fail, 1 = none -> ok, >1 = error -> fail)
set +e
grep -rnw -e sorry -e admit -e native_decide -e axiom -e sorryAx -e implemented_by -e extern -e unsafe -e opaque \
  Phase30Formal Phase30Formal.lean Acceptance.lean > "$LOG/FORBIDDEN_SCAN.txt"
g=$?
set -e
echo "grep exit $g (1 = nothing found)" >> "$LOG/FORBIDDEN_SCAN.txt"
[ "$g" -eq 1 ] || fail "forbidden-construct scan (grep exit $g)"

# 3. clean build (warnings are recorded; errors fail)
rm -rf .lake
echo "\$ lake build" > "$LOG/LEAN_BUILD_LOG.txt"
lake build >> "$LOG/LEAN_BUILD_LOG.txt" 2>&1 || fail "lake build"
echo "EXIT CODE: 0" >> "$LOG/LEAN_BUILD_LOG.txt"
echo "warnings: $(grep -c '^warning' "$LOG/LEAN_BUILD_LOG.txt" || true)" >> "$LOG/LEAN_BUILD_LOG.txt"

# 4. acceptance statements
echo "\$ lake env lean Acceptance.lean" > "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt"
lake env lean Acceptance.lean >> "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt" 2>&1 || fail "Acceptance.lean"
grep -q "error" "$LOG/LEAN_ACCEPTANCE_STATEMENTS.txt" && fail "error in Acceptance output"

# 5. axioms of every theorem in the library (list generated from the sources)
GEN="$LOG/AxiomAuditAll.lean"
{ echo "import Phase30Formal"; grep -h -o '^theorem [A-Za-z0-9_]*' Phase30Formal/*.lean | awk '{print "#print axioms Phase30." $2}'; } > "$GEN"
NTH=$(grep -c '^#print axioms' "$GEN")
echo "\$ lake env lean $GEN   ($NTH theorems)" > "$LOG/LEAN_AXIOM_AUDIT.txt"
lake env lean "$GEN" >> "$LOG/LEAN_AXIOM_AUDIT.txt" 2>&1 || fail "axiom audit run"
NREP=$(grep -c -E "depends on axioms|does not depend on any axioms" "$LOG/LEAN_AXIOM_AUDIT.txt" || true)
[ "$NREP" -eq "$NTH" ] || fail "axiom reports $NREP != theorems $NTH"
BAD=$(grep -o "depends on axioms: \[[^]]*\]" "$LOG/LEAN_AXIOM_AUDIT.txt" | sed 's/.*\[//; s/\]//' | tr ',' '\n' | sed 's/^ *//' \
      | grep -v -x -E "propext|Classical.choice|Quot.sound" || true)
[ -z "$BAD" ] || fail "non-standard axioms: $BAD"
echo "RESULT: $NTH theorems, $NREP axiom reports, only {propext, Classical.choice, Quot.sound}; sorryAx: $(grep -c sorryAx "$LOG/LEAN_AXIOM_AUDIT.txt" || true)" | tee -a "$LOG/LEAN_AXIOM_AUDIT.txt"

echo "PROOF CHECK PASS: build, acceptance, axioms ($NTH theorems)" | tee -a "$LOG/CHECK_SUMMARY.txt"

# 6. TEST ONLY: bounded evaluations, not proofs
for T in RegressionTests RegressionTestsP0; do
  echo "\$ lake env lean $T.lean   # TEST ONLY" > "$LOG/${T}_TEST_ONLY.txt"
  lake env lean "$T.lean" >> "$LOG/${T}_TEST_ONLY.txt" 2>&1 || fail "$T"
  grep -q "MISMATCH" "$LOG/${T}_TEST_ONLY.txt" && fail "$T reported a mismatch"
  echo "TEST ONLY $T: exit 0, no mismatch" | tee -a "$LOG/CHECK_SUMMARY.txt"
done
echo "ALL CHECKS PASS" | tee -a "$LOG/CHECK_SUMMARY.txt"
