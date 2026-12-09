#!/usr/bin/env bash
# Phase 30.24/30.25 negative controls for the Lean acceptance pipeline (A24-01, A24-02, A24-03 and the 30.23 controls).
# Usage: scripts/negative_controls.sh <published manifest sha256> <clean tree of a3ec161> <check.sh of 3add1e6>
# Writes logs/negative_controls_30_24/NEGATIVE_CONTROLS.tsv. Every control runs in a disposable copy.
# Kinds:  OLD      = the a3ec161 (or 3add1e6) pipeline on its own tree, to reproduce a finding;
#         ANCHORED = new pipeline, published manifest hash (any edit must be caught, at the latest by the manifest);
#         ISOLATED = new pipeline, manifest regenerated in the copy and its new hash passed, so the later stages are tested
#                    on their own (as if the edit had been made before the release was anchored).
set -euo pipefail
cd "$(dirname "$0")/../.."
REPO=$(pwd); PUB=$1; OLDTREE=$2; OLD3ADD=$3
OUT="$REPO/phase30_lean/logs/negative_controls_30_24"; mkdir -p "$OUT"
WORK=$(mktemp -d /tmp/p30nc24.XXXXXX)
TABLE="$OUT/NEGATIVE_CONTROLS.tsv"
printf "control\tkind\texpected_exit\tobserved_exit\tverdict\tfailing_stage\tproof_status\ttest_status\n" > "$TABLE"
BAD='namespace Phase30X
def probeB : Bool := true
theorem hidden_native : probeB = true := Lean.ofReduceBool probeB true rfl
end Phase30X'
PROBE='namespace Phase30
def auditProbeBool : Bool := true
private theorem auditHidden : auditProbeBool = true := Lean.ofReduceBool auditProbeBool true rfl
#print axioms auditHidden
end Phase30'

newcopy() { rm -rf "$WORK/$1"; mkdir -p "$WORK/$1"; (cd "$REPO" && tar --exclude=.git --exclude=.lake --exclude=phase30_lean/logs -cf - .) | (cd "$WORK/$1" && tar -xf -); mkdir -p "$WORK/$1/phase30_lean/logs"; }
oldcopy() { rm -rf "$WORK/$1"; mkdir -p "$WORK/$1"; (cd "$OLDTREE" && tar --exclude=.git --exclude=.lake -cf - .) | (cd "$WORK/$1" && tar -xf -); }
regen() { bash "$WORK/$1/phase30_lean/scripts/make_manifest.sh"; }
record() { # name kind expected obs dir
  local name=$1 kind=$2 exp=$3 obs=$4 d=$5 stage ps ts verdict=OK
  stage=$(grep -h -m1 -E "CHECK FAILED|ALL CHECKS PASS" "$OUT/$name.out" | tr '\t' ' ' || true); [ -n "$stage" ] || stage="(no summary line)"
  ps=$(cat "$d/phase30_lean/logs/PROOF_STATUS.txt" 2>/dev/null | head -1 || true); ts=$(cat "$d/phase30_lean/logs/TEST_STATUS.txt" 2>/dev/null | head -1 || true)
  case "$exp" in nonzero) [ "$obs" -ne 0 ] || verdict=UNEXPECTED;; any) verdict=INFO;; *) [ "$obs" -eq "$exp" ] || verdict=UNEXPECTED;; esac
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" "$name" "$kind" "$exp" "$obs" "$verdict" "$stage" "${ps:--}" "${ts:--}" >> "$TABLE"
}
runnew() { # name kind expected hash [PATH-prefix]
  local name=$1 kind=$2 exp=$3 hash=$4 pre=${5:-} obs
  set +e
  if [ -n "$pre" ]; then (cd "$WORK/$name/phase30_lean" && PATH="$pre:$PATH" bash scripts/check.sh $hash > "$OUT/$name.out" 2>&1)
  else (cd "$WORK/$name/phase30_lean" && bash scripts/check.sh $hash > "$OUT/$name.out" 2>&1); fi
  obs=$?; set -e; record "$name" "$kind" "$exp" "$obs" "$WORK/$name"
}
runold() { # name script expected
  local name=$1 script=$2 exp=$3 obs
  set +e; (cd "$WORK/$name/phase30_lean" && bash "$script" > "$OUT/$name.out" 2>&1); obs=$?; set -e
  record "$name" OLD "$exp" "$obs" "$WORK/$name"
}

# ---------- OLD pipeline: reproduce findings
oldcopy O1_extra_lean_lib; (cd "$WORK/O1_extra_lean_lib/phase30_lean" && mkdir -p Extra && printf '%s\n' "$BAD" > Extra/Bad.lean && printf '\n[[lean_lib]]\nname = "Extra"\n' >> lakefile.toml && echo "import Extra.Bad" >> Phase30Formal.lean)
runold O1_extra_lean_lib scripts/check.sh 0
oldcopy O2_bad_thm_in_Acceptance; printf '\n%s\n' "$BAD" >> "$WORK/O2_bad_thm_in_Acceptance/phase30_lean/Acceptance.lean"; runold O2_bad_thm_in_Acceptance scripts/check.sh 0
oldcopy O3_bad_thm_in_regression; printf '\n%s\n' "$BAD" >> "$WORK/O3_bad_thm_in_regression/phase30_lean/RegressionTestsP0.lean"; runold O3_bad_thm_in_regression scripts/check.sh 0
oldcopy O4_private_thm_3add1e6_script; printf '\n%s\n' "$PROBE" >> "$WORK/O4_private_thm_3add1e6_script/phase30_lean/Phase30Formal/ExactP0.lean"
cp "$OLD3ADD" "$WORK/O4_private_thm_3add1e6_script/phase30_lean/scripts/check_3add1e6.sh"; runold O4_private_thm_3add1e6_script scripts/check_3add1e6.sh 0

# ---------- ANCHORED (published hash)
newcopy A0_unmodified; runnew A0_unmodified ANCHORED 0 "$PUB"
newcopy A1_no_manifest_hash; runnew A1_no_manifest_hash ANCHORED nonzero ""
newcopy A2_wrong_manifest_hash; runnew A2_wrong_manifest_hash ANCHORED nonzero "$(printf '0%.0s' $(seq 64))"
newcopy A3_coordinated_drift_weight_swap
D="$WORK/A3_coordinated_drift_weight_swap/phase30_lean"
sed -i 's/^  | true :: bs => a \* weight a b bs$/  | true :: bs => (b - a) * weight a b bs/; s/^  | false :: bs => (b - a) \* weight a b bs$/  | false :: bs => a * weight a b bs/' "$D/Phase30Formal/Bridge.lean"
sed -i 's/weight a b (true :: bs) = a \* weight a b bs/weight a b (true :: bs) = (b - a) * weight a b bs/; s/weight a b (false :: bs) = (b - a) \* weight a b bs/weight a b (false :: bs) = a * weight a b bs/' "$D/FrozenSpec.lean"
regen A3_coordinated_drift_weight_swap > "$OUT/A3_new_manifest_hash.txt"
runnew A3_coordinated_drift_weight_swap ANCHORED nonzero "$PUB"
# coordinated drift that keeps every proof valid (sparse law {-2,0,2} -> {-1,0,1}, FrozenSpec and manifest updated) with the
# published anchor replaced as well: documents the residual trust assumption (expected to be ACCEPTED; recorded as INFO)
newcopy A4_coordinated_drift_anchor_replaced
D="$WORK/A4_coordinated_drift_anchor_replaced/phase30_lean"
sed -i 's/^def sparse2 : List (Nat × Int) := \[(1, -2), (1, 0), (1, 2)\]$/def sparse2 : List (Nat × Int) := [(1, -1), (1, 0), (1, 1)]/' "$D/Phase30Formal/ExactP0.lean"
sed -i 's/^example : sparse2 = \[(1, -2), (1, 0), (1, 2)\] := rfl$/example : sparse2 = [(1, -1), (1, 0), (1, 1)] := rfl/' "$D/FrozenSpec.lean"
H=$(regen A4_coordinated_drift_anchor_replaced); runnew A4_coordinated_drift_anchor_replaced ANCHOR-REPLACED any "$H"
newcopy A5_coordinated_drift_published_anchor
D="$WORK/A5_coordinated_drift_published_anchor/phase30_lean"
sed -i 's/^def sparse2 : List (Nat × Int) := \[(1, -2), (1, 0), (1, 2)\]$/def sparse2 : List (Nat × Int) := [(1, -1), (1, 0), (1, 1)]/' "$D/Phase30Formal/ExactP0.lean"
sed -i 's/^example : sparse2 = \[(1, -2), (1, 0), (1, 2)\] := rfl$/example : sparse2 = [(1, -1), (1, 0), (1, 1)] := rfl/' "$D/FrozenSpec.lean"
regen A5_coordinated_drift_published_anchor > /dev/null; runnew A5_coordinated_drift_published_anchor ANCHORED nonzero "$PUB"

# ---------- ISOLATED (manifest regenerated): each later stage on its own
iso() { # name expected [PATH-prefix]
  local H; H=$(regen "$1"); runnew "$1" ISOLATED "$2" "$H" "${3:-}"
}
newcopy I0_unmodified; iso I0_unmodified 0
newcopy C1_sorry; printf '\ntheorem planted_bad : (1 : Nat) = 2 := by sorry\n' >> "$WORK/C1_sorry/phase30_lean/Phase30Formal/Cor7.lean"; iso C1_sorry nonzero
newcopy C2_ofReduceBool; printf '\nnamespace Phase30\ndef probeB : Bool := true\ntheorem planted_native : probeB = true := Lean.ofReduceBool probeB true rfl\nend Phase30\n' >> "$WORK/C2_ofReduceBool/phase30_lean/Phase30Formal/Cor7.lean"; iso C2_ofReduceBool nonzero
newcopy C3_private_audit_probe; printf '\n%s\n' "$PROBE" >> "$WORK/C3_private_audit_probe/phase30_lean/Phase30Formal/ExactP0.lean"; iso C3_private_audit_probe nonzero
newcopy C4_indented_attr; printf '\nnamespace Phase30\nsection probe\n  def probeC : Bool := true\n    @[simp] protected theorem planted_attr : probeC = true :=\n      Lean.ofReduceBool probeC true rfl\nend probe\nend Phase30\n' >> "$WORK/C4_indented_attr/phase30_lean/Phase30Formal/Cor7.lean"; iso C4_indented_attr nonzero
newcopy C5_module_not_imported; printf 'namespace Phase30\ntheorem extra_ok : (1 : Nat) = 1 := rfl\nend Phase30\n' > "$WORK/C5_module_not_imported/phase30_lean/Phase30Formal/Extra.lean"; iso C5_module_not_imported nonzero
newcopy C6_module_unregistered; printf 'namespace Phase30\ntheorem extra_ok : (1 : Nat) = 1 := rfl\nend Phase30\n' > "$WORK/C6_module_unregistered/phase30_lean/Phase30Formal/Extra.lean"; echo "import Phase30Formal.Extra" >> "$WORK/C6_module_unregistered/phase30_lean/Phase30Formal.lean"; iso C6_module_unregistered nonzero
newcopy C7_wrong_toolchain; mkdir -p "$WORK/C7_wrong_toolchain/fakebin"; printf '#!/bin/sh\necho "Lean (version 4.14.0, x86_64-unknown-linux-gnu, commit 0000000000aa, Release)"\n' > "$WORK/C7_wrong_toolchain/fakebin/lean"; chmod +x "$WORK/C7_wrong_toolchain/fakebin/lean"; iso C7_wrong_toolchain nonzero "$WORK/C7_wrong_toolchain/fakebin"
newcopy C8_build_failure; printf '\ntheorem broken : (1 : Nat) = := rfl\n' >> "$WORK/C8_build_failure/phase30_lean/Phase30Formal/Cor7.lean"; iso C8_build_failure nonzero
newcopy C9_main_renamed; sed -i 's/^theorem cor7_P0 /theorem cor7_P0_renamed /' "$WORK/C9_main_renamed/phase30_lean/Phase30Formal/Cor7.lean"; iso C9_main_renamed nonzero
newcopy C11_def_with_native; printf '\nnamespace Phase30\ndef probeD : Bool := true\ndef usesNative : probeD = true := Lean.ofReduceBool probeD true rfl\nend Phase30\n' >> "$WORK/C11_def_with_native/phase30_lean/Phase30Formal/Cor7.lean"; iso C11_def_with_native nonzero
newcopy C10_test_mismatch; printf '\n#eval "MISMATCH (planted)"\n' >> "$WORK/C10_test_mismatch/phase30_lean/RegressionTestsP0.lean"; iso C10_test_mismatch nonzero
# A24-01
newcopy N1_extra_lean_lib; (cd "$WORK/N1_extra_lean_lib/phase30_lean" && mkdir -p Extra && printf '%s\n' "$BAD" > Extra/Bad.lean && printf '\n[[lean_lib]]\nname = "Extra"\n' >> lakefile.toml && echo "import Extra.Bad" >> Phase30Formal.lean); iso N1_extra_lean_lib nonzero
newcopy N2_root_module_no_lib; (cd "$WORK/N2_root_module_no_lib/phase30_lean" && printf '%s\n' "$BAD" > Evil.lean && echo "import Evil" >> Phase30Formal.lean); iso N2_root_module_no_lib nonzero
newcopy N3_bad_thm_in_Acceptance; printf '\n%s\n' "$BAD" >> "$WORK/N3_bad_thm_in_Acceptance/phase30_lean/Acceptance.lean"; iso N3_bad_thm_in_Acceptance nonzero
newcopy N4_bad_thm_in_regression; printf '\n%s\n' "$BAD" >> "$WORK/N4_bad_thm_in_regression/phase30_lean/RegressionTestsP0.lean"; iso N4_bad_thm_in_regression nonzero
newcopy N5_stray_unimported_file; printf '%s\n' "$BAD" > "$WORK/N5_stray_unimported_file/phase30_lean/Scratch.lean"; iso N5_stray_unimported_file nonzero
newcopy N6_bad_thm_in_FrozenSpec; printf '\n%s\n' "$BAD" >> "$WORK/N6_bad_thm_in_FrozenSpec/phase30_lean/FrozenSpec.lean"; iso N6_bad_thm_in_FrozenSpec nonzero
# A24-03 semantic drift (definition body changed, statements untouched)
newcopy S1_weight_swap; D="$WORK/S1_weight_swap/phase30_lean"
sed -i 's/^  | true :: bs => a \* weight a b bs$/  | true :: bs => (b - a) * weight a b bs/; s/^  | false :: bs => (b - a) \* weight a b bs$/  | false :: bs => a * weight a b bs/' "$D/Phase30Formal/Bridge.lean"; iso S1_weight_swap nonzero
newcopy S2_decoder_tie; sed -i 's/^def dec (q d : Int) : Int := if cyc q d < cyc q (d - h q) then 0 else 1$/def dec (q d : Int) : Int := if cyc q d ≤ cyc q (d - h q) then 0 else 1/' "$WORK/S2_decoder_tie/phase30_lean/Phase30Formal/Defs.lean"; iso S2_decoder_tie nonzero
newcopy S3_cent_tie; sed -i 's/^def cent (q x : Int) : Int := if x % q ≤ h q then x % q else x % q - q$/def cent (q x : Int) : Int := if x % q < h q then x % q else x % q - q/' "$WORK/S3_cent_tie/phase30_lean/Phase30Formal/Defs.lean"; iso S3_cent_tie nonzero
newcopy S4_threshold_L; sed -i 's/^def L (q : Int) : Int := (q - 2) \/ 4 + 1$/def L (q : Int) : Int := (q - 1) \/ 4 + 1/' "$WORK/S4_threshold_L/phase30_lean/Phase30Formal/Defs.lean"; iso S4_threshold_L nonzero
newcopy S6_sparse_law; sed -i 's/^def sparse2 : List (Nat × Int) := \[(1, -2), (1, 0), (1, 2)\]$/def sparse2 : List (Nat × Int) := [(1, -1), (1, 0), (1, 1)]/' "$WORK/S6_sparse_law/phase30_lean/Phase30Formal/ExactP0.lean"; iso S6_sparse_law nonzero
newcopy S5_keys_m0_weight; sed -i 's/^  | 0 => \[(1, \[\])\]$/  | 0 => [(2, [])]/' "$WORK/S5_keys_m0_weight/phase30_lean/Phase30Formal/ExactP0.lean"; iso S5_keys_m0_weight nonzero
# check that every sed above actually changed something (an unchanged copy would make a control meaningless)
for n in S1_weight_swap S2_decoder_tie S3_cent_tie S4_threshold_L S5_keys_m0_weight S6_sparse_law A3_coordinated_drift_weight_swap A4_coordinated_drift_anchor_replaced A5_coordinated_drift_published_anchor; do
  if diff -rq "$REPO/phase30_lean/Phase30Formal" "$WORK/$n/phase30_lean/Phase30Formal" > /dev/null; then echo "control $n did not modify the sources" >> "$TABLE"; fi
done
cat "$TABLE"
if grep -q -e UNEXPECTED -e "did not modify" "$TABLE"; then echo "NEGATIVE CONTROLS: UNEXPECTED RESULT"; exit 1; fi
echo "NEGATIVE CONTROLS: all as expected"
