#!/usr/bin/env bash
# Writes phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256 (paths relative to the repository root) and prints its SHA-256.
# The printed hash is the out-of-band acceptance anchor: publish it in the report; scripts/check.sh and the Gate D
# acceptance runner take it as an argument and never read it from the tree.
set -euo pipefail
cd "$(dirname "$0")/../.."
P=phase30_lean
FILES=(
  $P/lean-toolchain $P/lakefile.toml $P/lake-manifest.json $P/Phase30Formal.lean $P/Phase30Formal/*.lean
  $P/Acceptance.lean $P/FrozenSpec.lean $P/RegressionTests.lean $P/RegressionTestsP0.lean
  $P/scripts/check.sh $P/scripts/AxiomAudit.lean $P/scripts/negative_controls.sh $P/scripts/make_manifest.sh
  $P/gate_d/p0_gate_d.py $P/gate_d/p0_gate_d_strict.py $P/gate_d/p0_gate_d_accept.py $P/gate_d/negative_controls_gate_d.py
  $P/gate_d/launch_gate_d.py $P/gate_d/cache_control.py
  $P/gate_d/third_party_30_22_recovered/PHASE30_22_INDEPENDENT_TESTS.py $P/gate_d/third_party_30_22_recovered/PHASE30_ENV_AXIOM_AUDIT.lean
  $P/gate_d/third_party/PHASE30_LEAN_INDEPENDENT_TESTS.py $P/gate_d/third_party_30_24/PHASE30_24_NEW_ORACLE.py
  $P/gate_d/third_party_30_25/semantic_bridge_oracle.py $P/gate_d/third_party_30_25/PHASE30_25_ACCEPTANCE_AUDIT.md
  $P/gate_d/p2p3_enumeration.py
  $P/gate_d/t2t3_enumeration.py $P/gate_d/third_party_30_26/phase26_independent_oracle.py $P/gate_d/third_party_30_26/PHASE30_26_ACCEPTANCE_AUDIT.md
  $P/gate_d/t4t5_enumeration.py $P/gate_d/third_party_30_27/phase27_independent_oracle.py $P/gate_d/third_party_30_27/PHASE30_27_ACCEPTANCE_AUDIT.md
  $P/gate_d/sb_modular_product.py $P/gate_d/third_party_30_28/phase28_independent_oracle.py $P/gate_d/third_party_30_28/PHASE30_28_ACCEPTANCE_AUDIT.md
  $P/gate_d/out/GATE_D_SUMMARY.json $P/gate_d/out/P0_EXACT_56_PHASE30_22.csv
  expert_review_phase29_1/data/PERKEY_P0_CERTIFIED.csv phase30_closure/P0_EXACT_56_CLAUDE.csv
  phase30_closure/third_party/P0_EXACT_56.csv phase30_closure/proofs_body_revised.tex
)
sha256sum "${FILES[@]}" > $P/acceptance/ACCEPTANCE_MANIFEST.sha256
sha256sum $P/acceptance/ACCEPTANCE_MANIFEST.sha256 | cut -d' ' -f1
