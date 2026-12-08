# Phase30Formal — Lean 4 verification of T1-M (Phase 30, Formal Verification Gate)

Lean 4 **core only** (no Mathlib, no other dependencies). Toolchain pinned in `lean-toolchain`: `leanprover/lean4:v4.15.0`.
Tested with the official release `lean-4.15.0-linux.zip`
(SHA-256 `8eceac177fe2e2828f71add0d458e6a91187ce6d4f67d0f0364061b9e3dca59b`), Lean commit `11651562caae`, Lake 5.0.0-1165156.
`lake-manifest.json` is present and lists no packages (`"packages": []`): the project has no dependencies.
*(Correction in 30.22: the README of 46ce23d wrongly said there was no manifest.)*

## Reproduce
```
# with elan:  elan toolchain install leanprover/lean4:v4.15.0   (lean-toolchain selects it)
# or put the release's bin/ on PATH
./scripts/check.sh        # fail-closed: scan, clean build, statements, axioms of EVERY theorem, then TEST ONLY; logs in logs/
```
`check.sh` (`set -euo pipefail`) fails on any command error. It scans the proof sources for `sorry`, `admit`,
`native_decide`, `axiom`, `sorryAx`, `implemented_by`, `extern`, `unsafe`, `opaque` (grep exit 1 = none found; 0 or >1 fails),
deletes `.lake`, runs `lake build`, prints the main statements (`Acceptance.lean`), generates `#print axioms` for every
`theorem` in `Phase30Formal/` (98) and fails unless every report lists only `propext`, `Classical.choice`, `Quot.sound`.
Only then it runs the TEST ONLY modules `RegressionTests.lean` and `RegressionTestsP0.lean` (bounded `#eval`, not proofs).
Negative controls (a planted `sorry`; a planted `Lean.ofReduceBool` proof without forbidden words) make it fail:
`logs/negative_controls/`.

## Model (literal, revision 3)
`Phase30Formal/Defs.lean`: `h = q/2`; `cyc q x = min (x % q) (q - x % q)` (Euclidean `%`); `dec` outputs 0 iff `cyc d < cyc (d-h)`
(ties → 1); `f2 q s = [dec s ≠ 0] + [dec (s+h) ≠ 1]`; `L = (q-2)/4 + 1`; `Lm = L+1` iff `q % 4 = 1`; centred representative `cent`
(+h for the even tie); `posSum`/`negSum`; selections are Boolean masks over **positions** (multiplicities kept).
Probability bridge (`Bridge.lean`): ρ = a/b with natural numbers 0 < a < b; mask weight = ∏ (a if selected, b−a otherwise);
`DFRnum q a b e = Σ_masks weight · f2`, so that DFR(e) = DFRnum / (2 b^m). The rational number DFR itself is not formalised
(core Lean has no ℚ library used here); `weight_total` proves the mask weights sum to b^m.

## Accepted theorems (kernel-checked, axioms: only `propext`, `Classical.choice`, `Quot.sound`)
| Lean name | Statement |
|---|---|
| `step_form` | Lemma 1, full step form for every q ≥ 4, \|s\| ≤ h, with (2α₊, 2α₋) = (1,1),(1,0),(2,2),(1,2) |
| `T1M_core` | B5: ∃ mask of length m with f2(selected sum) > 0 ⇔ U ≥ L ∨ V ≥ L₋, every finite integer key |
| `T1M` | B7: 0 < DFRnum ⇔ U ≥ L ∨ V ≥ L₋ for rational ρ ∈ (0,1) (full T1-M, Theorem 6) |
| `T1M_small_entries`, `T1M_small` | B6: for \|e_i\| ≤ B ≤ h the unreduced criterion, every m (no mB ≤ h) |
| `counterexample_q4` | B6: q = 4, e = (4): no failing selection although posSum = 4 ≥ L = 1 |
| `inclusion_exclusion` | B8a: mass(D) + mass(both) = mass(U ≥ L) + mass(V ≥ L₋) for any finite weighted key list |
| `threshold_zero`, `threshold_attained` | F04 (deterministic part): m·B < L ⇒ DFR = 0; m·B ≥ L ⇒ the all-B key has DFR > 0 |
Plus 42 auxiliary lemmas (46ce23d). With Phase 30.22: 19 main theorems + 79 auxiliary = 98 theorems, axioms of each in `logs/LEAN_AXIOM_AUDIT.txt`.

## Phase 30.22: exact P0 (`Phase30Formal/ExactP0.lean`)
| Lean name | Statement |
|---|---|
| `exact_P0_num` | P0num = Σ_{u<L} Σ_{v<L₋} [XᵘYᵛ] Gᵐ for q ≥ 4, any m, 0 < a < b, any finite atom list (duplicates, zero weights) |
| `exact_P0_trunc` | the same through the truncated DP `tcoef` (states with u ≥ L or v ≥ L₋ dropped each step) |
| `coef_spec`, `tcoef_eq` | [XᵘYᵛ] Gᵐ = weight of keys with U = u, V = v; truncation loses nothing inside the rectangle |
| `T1M_zero_iff` | DFRnum = 0 ⇔ U < L ∧ V < L₋ |
| `keys_total`, `P0num_le_total`, `P0_complement` | Σ key weights = Wᵐ (m = 0: one empty key of weight 1); P0num ≤ Wᵐ; mass(D) + P0num = Wᵐ |
| `allMasks_nodup`, `DFRnum_le` | every mask listed once; 0 ≤ DFRnum ≤ 2bᵐ |
P0 = P0num / Wᵐ with Wᵐ > 0 (`denom_pos`); rational division is not formalised. The binomial form of Cor. 7 is checked
numerically only (TEST ONLY, `gate_d/`).

## Not formalised (OPEN)
Binomial form of Cor. 7 (TEST ONLY), the rational P0 value, L2 (size formula), P2 (fixed bit), P3, T2–T5, P5′, P6/C7, the noise
identity F03, distributions/convolutions F05, F07, numerical bridge F08–F09. The old draft `phase30/formal/Phase30.lean`
(contains `sorry`) is superseded and not part of this build.
