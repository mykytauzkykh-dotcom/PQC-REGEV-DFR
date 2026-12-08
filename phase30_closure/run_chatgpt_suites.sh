#!/usr/bin/env bash
# Re-run the recovered ChatGPT Phase 30.3-30.10 / initial / Riepel suites on fresh copies (originals untouched).
set -u
IN=${1:?path to unpacked inputs (work/)}
LOG="$(cd "$(dirname "$0")" && pwd)/REPRODUCTION_LOGS"; PY=${PY:-python3}
for spec in "20_chatgpt_initial:PQC_PHASE30_INITIAL:check.py" "21_chatgpt_3_5:PQC_PHASE30_3_5:verify.py" "22_chatgpt_6_8:PQC_PHASE30_6_8:verify.py" \
            "23_chatgpt_9_10:PQC_PHASE30_9_10:verify.py" "24_chatgpt_riepel:PQC_PHASE30_RIEPEL_LITERATURE_ADDENDUM:verify_tie_identity.py"; do
  IFS=: read n d s <<< "$spec"
  T=$(mktemp -d); cp -r "$IN/$d/." "$T/"
  ( cd "$T" && sha256sum -c SHA256SUMS.txt > "$LOG/$n.sha_before" 2>&1 )
  echo "cd <copy of $d> && $PY $s" > "$LOG/$n.cmd"
  t0=$(date +%s); ( cd "$T" && $PY "$s" ) > "$LOG/$n.out" 2> "$LOG/$n.err"; ec=$?
  echo "exit $ec seconds $(( $(date +%s) - t0 ))" > "$LOG/$n.exit"
  [ -f "$T/results.json" ] && { cmp -s "$T/results.json" "$IN/$d/results.json" && echo "results.json identical to archived" || echo "results.json differs from archived"; } >> "$LOG/$n.exit"
  echo "$n: $(head -1 $LOG/$n.exit)"; rm -rf "$T"
done
