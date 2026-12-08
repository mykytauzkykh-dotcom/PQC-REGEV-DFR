#!/usr/bin/env bash
# Steps 10b and 11 of the closure reproduction (step 10 was cancelled; see 10_*.exit).
set -u; cd "$(dirname "$0")/.."; LOG=phase30_closure/REPRODUCTION_LOGS; PY=${PY:-python3}
step () { local n=$1; shift; echo "$*" > "$LOG/$n.cmd"; local t0=$(date +%s); "$@" > "$LOG/$n.out" 2> "$LOG/$n.err"; local ec=$?; echo "exit $ec seconds $(( $(date +%s) - t0 ))" > "$LOG/$n.exit"; echo "$n: exit $ec"; }
step 10b_perkey_zero_mass_T1_fast $PY phase30_closure/perkey_zero_mass_T1_fast.py
step 11_claude_mutation $PY phase30/mutation_phase30.py
cp phase30/MUTATION_RESULTS_PHASE30.json "$LOG/rerun_MUTATION_RESULTS_PHASE30.json"
git checkout -- phase30/MUTATION_RESULTS_PHASE30.json phase30/INDEPENDENT_VERIFICATION_RESULTS_quick.json 2>/dev/null
git status --short
