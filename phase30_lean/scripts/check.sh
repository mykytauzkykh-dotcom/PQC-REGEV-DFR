#!/usr/bin/env bash
# Reproduce the Phase 30 Lean verification. Requires Lean 4.15.0 (lean-toolchain) on PATH (or elan).
set -u
cd "$(dirname "$0")/.."
LOG=logs; mkdir -p $LOG
{ date -u; uname -srm; command -v lean; lean --version; lake --version; command -v elan || echo "elan: not used"; } > $LOG/ENVIRONMENT.txt 2>&1
sha256sum lean-toolchain lakefile.toml Phase30Formal.lean Phase30Formal/*.lean Acceptance.lean RegressionTests.lean > $LOG/SOURCE_SHA256.txt
grep -rnw -e sorry -e admit -e native_decide -e axiom -e sorryAx -e implemented_by -e extern Phase30Formal Phase30Formal.lean Acceptance.lean > $LOG/FORBIDDEN_SCAN.txt; echo "grep exit $? (1 = nothing found)" >> $LOG/FORBIDDEN_SCAN.txt
rm -rf .lake
echo "\$ lake build" > $LOG/LEAN_BUILD_LOG.txt
lake build >> $LOG/LEAN_BUILD_LOG.txt 2>&1; ec=$?; echo "EXIT CODE: $ec" >> $LOG/LEAN_BUILD_LOG.txt; echo "lake build exit $ec"
echo "\$ lake env lean Acceptance.lean" > $LOG/LEAN_AXIOM_AUDIT.txt
lake env lean Acceptance.lean >> $LOG/LEAN_AXIOM_AUDIT.txt 2>&1; ec2=$?; echo "EXIT CODE: $ec2" >> $LOG/LEAN_AXIOM_AUDIT.txt; echo "acceptance exit $ec2"
echo "\$ lake env lean RegressionTests.lean   # TEST ONLY" > $LOG/REGRESSION_TESTS_TEST_ONLY.txt
lake env lean RegressionTests.lean >> $LOG/REGRESSION_TESTS_TEST_ONLY.txt 2>&1; ec3=$?; echo "EXIT CODE: $ec3" >> $LOG/REGRESSION_TESTS_TEST_ONLY.txt; echo "regression exit $ec3"
exit $(( ec || ec2 || ec3 ))
