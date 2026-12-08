#!/usr/bin/env bash
# Phase 30.21 addendum reproduction. Usage: run_addendum_30_21.sh <MATHCRYPT_PQC_RESEARCH_PHASE29.1 zip>
set -u; cd "$(dirname "$0")/.."; LOG=phase30_closure/REPRODUCTION_LOGS; PY=${PY:-python3}; ZIP=${1:?zip}
{ date -u; $PY --version; echo "git HEAD $(git rev-parse HEAD)"; sha256sum "$ZIP"; } > "$LOG/30_environment.txt"
step () { local n=$1; shift; echo "$*" > "$LOG/$n.cmd"; local t0=$(date +%s); "$@" > "$LOG/$n.out" 2> "$LOG/$n.err"; local ec=$?; echo "exit $ec seconds $(( $(date +%s) - t0 ))" > "$LOG/$n.exit"; echo "$n: exit $ec"; }
TMP=$(mktemp -d)
step 31_chatgpt_verify_modular_t1_p0 $PY phase30_closure/third_party/verify_modular_t1_p0.py "$ZIP" "$TMP/P0_EXACT_56_rerun.csv"
cp "$TMP/P0_EXACT_56_rerun.csv" "$LOG/31_P0_EXACT_56_rerun.csv" 2>/dev/null
cmp -s "$TMP/P0_EXACT_56_rerun.csv" phase30_closure/third_party/P0_EXACT_56.csv && echo "rerun CSV byte-identical to the supplied P0_EXACT_56.csv" >> "$LOG/31_chatgpt_verify_modular_t1_p0.exit" || echo "rerun CSV differs from the supplied P0_EXACT_56.csv" >> "$LOG/31_chatgpt_verify_modular_t1_p0.exit"
step 32_claude_addendum_T1M_P0 $PY phase30_closure/addendum_30_21.py "$ZIP" phase30_closure/third_party/P0_EXACT_56.csv
step 33_claude_certify_independent_raw $PY phase30_closure/certify_independent_raw.py
step 34_certificate_negative_control $PY phase30_closure/certify_negative_control.py
step 35_pytest_phase30 $PY -m pytest -q tests/test_phase30.py
rm -rf "$TMP"; echo done
