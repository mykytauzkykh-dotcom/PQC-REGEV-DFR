#!/usr/bin/env bash
# Phase 30 closure: complete logged reproduction (one command). Writes phase30_closure/REPRODUCTION_LOGS/<step>.{cmd,out,err,exit}.
set -u
cd "$(dirname "$0")/.."
LOG=phase30_closure/REPRODUCTION_LOGS; mkdir -p "$LOG"
PY=${PY:-python3}
{
  date -u; uname -srm; $PY --version
  $PY -c "import sys;import gmpy2,flint,mpmath;print('gmpy2',gmpy2.version(),gmpy2.mpfr_version());print('python-flint',flint.__version__);print('mpmath',mpmath.__version__)" 2>&1
  $PY -c "import pytest;print('pytest',pytest.__version__)" 2>&1
  echo "git HEAD $(git rev-parse HEAD) branch $(git rev-parse --abbrev-ref HEAD)"
  echo "baseline phase30 commit 57b6070d1a49649df53197122de53ec0b2e3fada"
  git diff --quiet 57b6070d1a49649df53197122de53ec0b2e3fada -- phase30 tests src && echo "phase30/, tests/, src/ identical to baseline" || echo "WARNING: tracked code differs from baseline"
  for t in lean lake elan easycrypt coqc isabelle why3 z3 cvc5 alt-ergo opam; do printf '%s: ' $t; command -v $t || echo 'not found'; done
} > "$LOG/00_environment.txt" 2>&1
step () {  # name, command...
  local n=$1; shift
  echo "$*" > "$LOG/$n.cmd"
  local t0=$(date +%s)
  "$@" > "$LOG/$n.out" 2> "$LOG/$n.err"; local ec=$?
  echo "exit $ec seconds $(( $(date +%s) - t0 ))" > "$LOG/$n.exit"
  echo "$n: exit $ec"
}
TP=phase30_closure/third_party; TMPB=$(mktemp -d); cp $TP/verify_boundary.py $TMPB/
step 01_claude_full_verifier_baseline $PY phase30/verify_phase30.py
step 02_pytest_phase30 $PY -m pytest -q tests/test_phase30.py
step 03_chatgpt_verify_boundary bash -c "cd $TMPB && $PY verify_boundary.py && cp boundary_convergence.csv verification_results.json $OLDPWD/$LOG/ 2>/dev/null; true"
step 04_chatgpt_check_T5_leading $PY $TP/check_T5_leading.py
step 05_chatgpt_check_exact_certificates $PY $TP/check_exact_certificates.py phase29_2/recert/CERTIFIED_DFR_RESULTS.json
step 06_claude_verify_closure $PY phase30_closure/verify_closure.py
step 07_claude_r7_followup $PY phase30_closure/r7_followup.py
step 08_claude_certify_independent_arb $PY phase30_closure/certify_independent.py
step 09_certificate_negative_control $PY phase30_closure/certify_negative_control.py
step 10_perkey_zero_mass_T1 $PY phase30_closure/perkey_zero_mass_T1.py
step 11_claude_mutation $PY phase30/mutation_phase30.py
for f in INDEPENDENT_VERIFICATION_RESULTS.json MUTATION_RESULTS_PHASE30.json; do cp phase30/$f "$LOG/rerun_$f"; done
git checkout -- phase30/INDEPENDENT_VERIFICATION_RESULTS.json phase30/MUTATION_RESULTS_PHASE30.json
echo done
