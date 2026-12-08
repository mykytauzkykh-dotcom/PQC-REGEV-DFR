#!/usr/bin/env bash
# Phase 30.23 negative controls for scripts/check.sh. Each control modifies a disposable copy of the project and runs
# the acceptance script; the table records expected and observed exit codes and the failing stage.
# Usage: scripts/negative_controls.sh <old_check_sh_from_3add1e6>   (writes logs/negative_controls/)
set -euo pipefail
cd "$(dirname "$0")/.."
SRC=$(pwd); OUT="$SRC/logs/negative_controls"; mkdir -p "$OUT"
OLD_CHECK="$1"
WORK=$(mktemp -d /tmp/p30negctl.XXXXXX)
TABLE="$OUT/NEGATIVE_CONTROLS.tsv"
printf "control\tscript\texpected_exit\tobserved_exit\tverdict\tfailing_stage\n" > "$TABLE"

fresh() { rm -rf "$WORK/$1"; mkdir -p "$WORK/$1"; (cd "$SRC" && tar --exclude=.lake --exclude=logs -cf - .) | (cd "$WORK/$1" && tar -xf -); }
run() { # name script expected
  local name=$1 script=$2 expected=$3 obs stage
  set +e; (cd "$WORK/$name" && bash "$script" > "$OUT/$name.out" 2>&1); obs=$?; set -e
  stage=$(grep -h -m1 -E "CHECK FAILED|ALL CHECKS PASS" "$OUT/$name.out" | tr '\t' ' ' || true)
  [ -n "$stage" ] || stage="(no summary line)"
  local verdict=OK
  if [ "$expected" = "nonzero" ]; then [ "$obs" -ne 0 ] || verdict=UNEXPECTED; else [ "$obs" -eq "$expected" ] || verdict=UNEXPECTED; fi
  printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$name" "$script" "$expected" "$obs" "$verdict" "$stage" >> "$TABLE"
}
PROBE='namespace Phase30
def auditProbeBool : Bool := true
private theorem auditHidden : auditProbeBool = true := Lean.ofReduceBool auditProbeBool true rfl
#print axioms auditHidden
end Phase30'

# C0 baseline: unmodified copy passes
fresh C0_unmodified; run C0_unmodified scripts/check.sh 0
# C1 sorry
fresh C1_sorry; printf '\ntheorem planted_bad : (1 : Nat) = 2 := by sorry\n' >> "$WORK/C1_sorry/Phase30Formal/Cor7.lean"
run C1_sorry scripts/check.sh nonzero
# C2 ordinary theorem using Lean.ofReduceBool (no forbidden word)
fresh C2_ofReduceBool; printf '\nnamespace Phase30\ndef probeB : Bool := true\ntheorem planted_native : probeB = true := Lean.ofReduceBool probeB true rfl\nend Phase30\n' >> "$WORK/C2_ofReduceBool/Phase30Formal/Cor7.lean"
run C2_ofReduceBool scripts/check.sh nonzero
# C3 private theorem bypass of A4-R1, exactly as in the audit (appended to ExactP0.lean); old and new scripts
fresh C3_private_old; printf '\n%s\n' "$PROBE" >> "$WORK/C3_private_old/Phase30Formal/ExactP0.lean"; cp "$OLD_CHECK" "$WORK/C3_private_old/scripts/check_3add1e6.sh"
run C3_private_old scripts/check_3add1e6.sh 0
fresh C3_private_new; printf '\n%s\n' "$PROBE" >> "$WORK/C3_private_new/Phase30Formal/ExactP0.lean"
run C3_private_new scripts/check.sh nonzero
# C4 indented, attributed theorem inside a section
fresh C4_indented_attr; printf '\nnamespace Phase30\nsection probe\n  def probeC : Bool := true\n    @[simp] protected theorem planted_attr : probeC = true :=\n      Lean.ofReduceBool probeC true rfl\nend probe\nend Phase30\n' >> "$WORK/C4_indented_attr/Phase30Formal/Cor7.lean"
run C4_indented_attr scripts/check.sh nonzero
# C5 new module file not imported (could escape a build-based audit)
fresh C5_module_not_imported; printf 'namespace Phase30\ntheorem extra_ok : (1 : Nat) = 1 := rfl\nend Phase30\n' > "$WORK/C5_module_not_imported/Phase30Formal/Extra.lean"
run C5_module_not_imported scripts/check.sh nonzero
# C6 new module imported but not registered in the auditor manifest
fresh C6_module_unregistered; printf 'namespace Phase30\ntheorem extra_ok : (1 : Nat) = 1 := rfl\nend Phase30\n' > "$WORK/C6_module_unregistered/Phase30Formal/Extra.lean"
echo "import Phase30Formal.Extra" >> "$WORK/C6_module_unregistered/Phase30Formal.lean"
run C6_module_unregistered scripts/check.sh nonzero
# C7 wrong toolchain (a fake `lean` first on PATH)
fresh C7_wrong_toolchain; mkdir -p "$WORK/C7_wrong_toolchain/fakebin"
printf '#!/bin/sh\necho "Lean (version 4.14.0, x86_64-unknown-linux-gnu, commit 0000000000aa, Release)"\n' > "$WORK/C7_wrong_toolchain/fakebin/lean"; chmod +x "$WORK/C7_wrong_toolchain/fakebin/lean"
set +e; (cd "$WORK/C7_wrong_toolchain" && PATH="$WORK/C7_wrong_toolchain/fakebin:$PATH" bash scripts/check.sh > "$OUT/C7_wrong_toolchain.out" 2>&1); o=$?; set -e
st=$(grep -h -m1 -E "CHECK FAILED|ALL CHECKS PASS" "$OUT/C7_wrong_toolchain.out" || true)
printf "C7_wrong_toolchain\tscripts/check.sh\tnonzero\t%s\t%s\t%s\n" "$o" "$([ $o -ne 0 ] && echo OK || echo UNEXPECTED)" "$st" >> "$TABLE"
# C8 command failure (syntax error -> lake build fails)
fresh C8_build_failure; printf '\ntheorem broken : (1 : Nat) = := rfl\n' >> "$WORK/C8_build_failure/Phase30Formal/Cor7.lean"
run C8_build_failure scripts/check.sh nonzero
# C9 main theorem renamed (statement no longer present)
fresh C9_main_renamed; sed -i 's/^theorem cor7_P0 /theorem cor7_P0_renamed /' "$WORK/C9_main_renamed/Phase30Formal/Cor7.lean"
run C9_main_renamed scripts/check.sh nonzero
# C10 a TEST ONLY mismatch (proof part passes, tests fail)
fresh C10_test_mismatch; printf '\n#eval "MISMATCH (planted)"\n' >> "$WORK/C10_test_mismatch/RegressionTestsP0.lean"
run C10_test_mismatch scripts/check.sh nonzero
cp "$WORK"/C10_test_mismatch/logs/PROOF_STATUS.txt "$OUT/C10_PROOF_STATUS.txt" 2>/dev/null || true
cp "$WORK"/C10_test_mismatch/logs/TEST_STATUS.txt "$OUT/C10_TEST_STATUS.txt" 2>/dev/null || true
grep -h "auditHidden\|planted_native\|planted_attr\|AUDIT FAILURE" "$WORK"/C*/logs/LEAN_AXIOM_AUDIT.txt > "$OUT/audit_failure_lines.txt" 2>/dev/null || true
cat "$TABLE"
if grep -q UNEXPECTED "$TABLE"; then echo "NEGATIVE CONTROLS: UNEXPECTED RESULT"; exit 1; fi
echo "NEGATIVE CONTROLS: all as expected"
