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
`check.sh` (Phase 30.23, `set -euo pipefail`, fail-closed) in this order:
1. verifies the toolchain: `lean-toolchain` = `leanprover/lean4:v4.15.0`, `lean --version` contains `version 4.15.0` and
   `commit 11651562caae`, `lake --version` contains `5.0.0-1165156`;
2. scans the proof sources for `sorry`, `admit`, `native_decide`, `axiom`, `sorryAx`, `implemented_by`, `extern`, `unsafe`,
   `opaque` (grep exit 1 = none; 0 or >1 fails);
3. clean `lake build`;
4. elaborates `Acceptance.lean`, which restates every main theorem verbatim as the type of an `example`;
5. runs the environment auditor `lake env lean --run scripts/AxiomAudit.lean`: it imports `Phase30Formal`, checks the
   compiler githash, compares the module files on disk with a registered manifest (and that all are imported), and runs
   `Lean.CollectAxioms` on **every safe constant defined in a project module** (public, private, attributed, indented,
   elaborator-generated), rejecting anything outside {propext, Classical.choice, Quot.sound}, any project axiom/opaque/
   `extern`/`implemented_by`, and any unsafe constant that is not a code-generator auxiliary; missing main theorems fail;
6. only then the TEST ONLY modules. Proof and test outcomes: `logs/PROOF_STATUS.txt`, `logs/TEST_STATUS.txt`.
`scripts/negative_controls.sh` runs 11 controls (planted `sorry`; `Lean.ofReduceBool` in an ordinary, a private, and an
indented attributed theorem; unimported and unregistered modules; fake toolchain; build failure; renamed main theorem;
test mismatch; and the old 3add1e6 script on the private-theorem bypass): `logs/negative_controls/NEGATIVE_CONTROLS.tsv`.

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
Plus 42 auxiliary lemmas (46ce23d). With Phase 30.22: 19 main theorems + 79 auxiliary = 98 theorems. With Phase 30.23: 149 source-level `theorem` declarations (36 main); the environment audit checks all 224 theorem constants (incl. elaborator-generated) and every other safe project constant (`logs/LEAN_AXIOM_AUDIT.txt`).

## Phase 30.22: exact P0 (`Phase30Formal/ExactP0.lean`)
| Lean name | Statement |
|---|---|
| `exact_P0_num` | P0num = Σ_{u<L} Σ_{v<L₋} [XᵘYᵛ] Gᵐ for q ≥ 4, any m, 0 < a < b, any finite atom list (duplicates, zero weights) |
| `exact_P0_trunc` | the same through the truncated DP `tcoef` (states with u ≥ L or v ≥ L₋ dropped each step) |
| `coef_spec`, `tcoef_eq` | [XᵘYᵛ] Gᵐ = weight of keys with U = u, V = v; truncation loses nothing inside the rectangle |
| `T1M_zero_iff` | DFRnum = 0 ⇔ U < L ∧ V < L₋ |
| `keys_total`, `P0num_le_total`, `P0_complement` | Σ key weights = Wᵐ (m = 0: one empty key of weight 1); P0num ≤ Wᵐ; mass(D) + P0num = Wᵐ |
| `allMasks_nodup`, `DFRnum_le` | every mask listed once; 0 ≤ DFRnum ≤ 2bᵐ |
P0 = P0num / Wᵐ with Wᵐ > 0 (`denom_pos`); rational division is not formalised. The binomial form of Cor. 7 was checked
numerically only in 30.22 (TEST ONLY, `gate_d/`); since 30.23 it is a Lean theorem (`cor7_printed`, `cor7_P0`).

## Phase 30.23: normalised P0 and printed Corollary 7
* `Rational.lean`: `NNQ`, the nonnegative rationals as a quotient of fractions with positive denominator (no library);
  `P0 = P0num / W^m`, `P0_eq_rect`, `0 ≤ P0 ≤ 1`, `Pr[D] + P0 = 1`, `P0_selector_indep`, `DFR(e) ∈ [0,1]`,
  `denom_pow_pos` (W>0 ⇒ W^m>0), `dfr_den_pos` (b>0 ⇒ 2b^m>0).
* `Cor7.lean`: `G_split` (G = w(0) + A(X) + C(Y), aggregating duplicate/zero atoms), `coef_eq_T` (trinomial closed form
  by induction with Pascal's rule), `cor7_printed` (rectangle sum = printed binomial double sum, every m incl. 0,
  0^0 = 1), `cor7_P0num`, `cor7_P0` (normalised, in `NNQ`); `tcoef_outside`, `thresholds_pos` (scope of the DP).

## Phase 30.24: acceptance hardening (A24-01..03)
Acceptance anchor (publish out of band): SHA-256 of `acceptance/ACCEPTANCE_MANIFEST.sha256` =
`0e9d4c78992aed88a14f0aeec6ac84913357399b10f177ed99c4f3b1fe309162` (34 pinned files incl. Gate D inputs and the rev. 3 TeX).
Run `scripts/check.sh <anchor>`; Gate D: `gate_d/p0_gate_d_accept.py --mode acceptance --manifest-sha256 <anchor>`.
The auditor decides module provenance by `.olean` location, audits library and check files (`Acceptance`, `FrozenSpec`,
regressions), requires every `.lean` file to be registered, and traverses dependencies to show that no safe constant uses an
unsafe one. `FrozenSpec.lean` freezes every definition body by `rfl`. `SPEC_COMPARISON_REV3.md` compares Lean with revision 3
(AI comparison; human review pending). Controls: `scripts/negative_controls.sh` (33) and `gate_d/negative_controls_gate_d.py` (20 runs).
The `check.sh` description above (Phase 30.23) is superseded by the header of `scripts/check.sh`.

## Phase 30.25: A24-R1 and the scoped semantic bridge
New anchor (SHA-256 of `acceptance/ACCEPTANCE_MANIFEST.sha256`, 39 files):
`ce7e4f2764b62746a13ac8c94d4f4ddee8684bcbde7208030d2641eb22997391` (the 30.24 anchor `0e9d4c78…9162` belongs to the
30.24 tree and stays valid for it). Gate D acceptance: `python3 -I gate_d/launch_gate_d.py --root <repo> --out <dir>
--manifest-sha256 <anchor>`; the launcher and the runner execute only verified bytes (no `.pyc`). Semantic bridge:
`Phase30Formal/SemanticBridge.lean`, `SEMANTIC_BRIDGE_OBLIGATIONS.md`. Recovered 30.22 files:
`gate_d/third_party_30_22_recovered/` (with `AUDITOR_COMPARISON.md`).

## Phase 30.26: per-key law, prop:bits, prop:H
New anchor (44 files): `85ed54f72ceb490e0f7dbee52497813685ee489fae1f5cca5d56393813dce60e` (older anchors stay valid for
their own trees). New modules `Phase30Formal/PerKey.lean` (prop:bits, lem:perkey, finite parts of thm:nonzero) and
`Phase30Formal/PropH.lean` (prop:H with an independently defined coefficient array). Matrix: `PHASE30_26_OBLIGATIONS.md`.
TEST ONLY enumeration: `gate_d/p2p3_enumeration.py` (results in `gate_d/out30_26/`). Real ρ, the sampler and the
modular Regev correspondence remain OPEN.

## Phase 30.27: T2/T3 finite (conditional law, TV, mean, finite bounds)
New modules `Phase30Formal/CountLaw.lean`, `CondLaw.lean`, `CondMean.lean`; anchor `2941c0cc2d2da15e99f52836a451c9ae4040324f56cffcab4941c746a5ea4b1c` (50 files). Matrix:
`PHASE30_27_OBLIGATIONS.md`; ordinary asymptotic proofs and Mathlib assessment: `PHASE30_27_ASYMPTOTICS.md`.
TEST ONLY: `gate_d/t2t3_enumeration.py`, supplied `gate_d/third_party_30_26/phase26_independent_oracle.py`.

## Phase 30.28: T4/T5 finite cores
New modules `Phase30Formal/Moments.lean` (T4) and `Phase30Formal/GeneralB.lean` (T5/P5'); anchor `b25be6992dabf45424c2352ad8e8eed81d1a2b7c5660a8827cf45c9980c8d8d0` (55 files).
Matrix: `PHASE30_28_OBLIGATIONS.md`; ordinary proofs of the real-exponent/limit parts: `PHASE30_28_ORDINARY_PROOFS.md`.
TEST ONLY: `gate_d/t4t5_enumeration.py`, supplied `gate_d/third_party_30_27/phase27_independent_oracle.py`.

## Phase 30.29: final scoped reconciliation (current status)
New modules `Phase30Formal/ModRegev.lean` (SB3(i)) and `Phase30Formal/Reconcile.lean` (L2 normalisation, SB2 product space,
F04c, Markov, T5 setting). **Current status of every statement: `CURRENT_STATUS_CROSSWALK.md`** (supersedes the paragraph
below, kept as history). Also: `PHASE30_29_ERRATA_AND_REAL_BRIDGE.md`, `PHASE30_29_SCHEME_BRIDGE.md`,
`PHASE30_29_CERTIFICATE_TRUST_BOUNDARY.md`, `RESEARCH_HANDOFF.md`, `AUTHOR_LEARNING_PACKET_UK.md`, `FINAL_SCOPED_STATUS.md`.
TEST ONLY: `gate_d/sb_modular_product.py`, supplied `gate_d/third_party_30_28/phase28_independent_oracle.py`.

## Not formalised (OPEN) — historical paragraph (30.22), superseded by CURRENT_STATUS_CROSSWALK.md
L2 (size formula), P2 (fixed bit) and P3 [30.26: now CHECKED for rational ρ, see above], T2–T5, P5′, P6/C7, the noise
identity F03, distributions/convolutions F05, F07, numerical bridge F08–F09. The old draft `phase30/formal/Phase30.lean`
(contains `sorry`) is superseded and not part of this build.
