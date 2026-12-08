# Phase30Formal — Lean 4 verification of T1-M (Phase 30, Formal Verification Gate)

Lean 4 **core only** (no Mathlib, no other dependencies). Toolchain pinned in `lean-toolchain`: `leanprover/lean4:v4.15.0`.
Tested with the official release `lean-4.15.0-linux.zip`
(SHA-256 `8eceac177fe2e2828f71add0d458e6a91187ce6d4f67d0f0364061b9e3dca59b`), Lean commit `11651562caae`, Lake 5.0.0-1165156.
There is no `lake-manifest.json` because the package has no dependencies (Lake does not create one in that case).

## Reproduce
```
# with elan:  elan toolchain install leanprover/lean4:v4.15.0   (lean-toolchain selects it)
# or put the release's bin/ on PATH
./scripts/check.sh        # clean build + acceptance module + TEST ONLY regressions; logs in logs/
```
`check.sh` deletes `.lake`, runs `lake build`, runs `lake env lean Acceptance.lean` (exact statements + `#print axioms`) and
`lake env lean RegressionTests.lean` (bounded `#eval` checks, TEST ONLY, not proofs), and scans the sources for
`sorry`, `admit`, `native_decide`, `axiom`, `implemented_by`, `extern`.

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
Plus 42 auxiliary lemmas (see `logs/LEAN_AXIOM_AUDIT.txt`).

## Not formalised (OPEN)
Cor. 7 (exact P0 with truncated polynomial coefficients), L2 (size formula), P2 (fixed bit), P3, T2–T5, P5′, P6/C7, the noise
identity F03, distributions/convolutions F05, F07, numerical bridge F08–F09. The old draft `phase30/formal/Phase30.lean`
(contains `sorry`) is superseded and not part of this build.
