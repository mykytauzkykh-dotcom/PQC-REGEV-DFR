# Formal verification status (Phase 20)

**No statement of this project is formally verified.**

* Lean 4 / Lake / elan: not installed in this workspace; installation is impossible (no network access for the shell).
  Therefore no Lean file was written and none was compiled. Writing uncompiled Lean code and presenting it as a
  formalisation would be misleading, so this was deliberately not done.
* Coq, Isabelle, EasyCrypt: not available.
* What exists instead: exhaustive and exact-arithmetic computational checks (`COUNTEREXAMPLES.json`,
  `THEOREM_BY_THEOREM_AUDIT.md`) and written proofs (`theory/THEOREMS_AND_PROOFS.md`, `RIGOROUS_NUMERICAL_PROOFS.md`).
  These are evidence, not formal proofs.

## Best candidates for a first formalisation (for the author or a reviewer with Lean 4 + Mathlib)
| Statement | Why it is a good first target | Expected difficulty |
|---|---|---|
| Lemma 3.3 (decoding region by q mod 4) | statements about `Int.emod` and `Int.natAbs` only; finite case split on q % 4 | low (`omega`, `decide` for small q) |
| Theorem 3.5 (a) sufficiency of mB ≤ ⌊(q−2)/4⌋ | follows from Lemma 3.3 and a bound on |Σ rᵢeᵢ| | low–medium |
| Theorem 3.4 (noise identity) | ring arithmetic in `ZMod q` | low |
| Per-key lemma (S = T/2 + ½Σεᵢ|eᵢ| in law) | needs a measure-preserving bijection on {0,1}^m; finite probability spaces | medium |
| Theorem 3.6 (exact DFR formula) | finite sums over product spaces | medium |
| Certified-interval soundness (RIGOROUS_NUMERICAL_PROOFS §1–4) | monotonicity of sums of products of non-negatives; floor/ceil | medium; the *implementation* would additionally need a verified extraction |

A formalisation counts as done only when the file compiles with a stated Lean/Mathlib version and its axioms
(`#print axioms`) are audited.

## Phase 25 update (2026-12-02)
Lean 4 / Mathlib: not installed, no network installation possible — **no formal verification was performed**. Formalisation plan
(unchanged priority order): (1) noise identity d − μh ≡ ⟨r,e⟩ in ZMod q; (2) decoding region C₀ by residue class (decidable, `decide`
per class after reducing to q = 4k + r); (3) threshold Theorem 4(a) and (b), including the corrected remark (+(M*+1) attainable);
(4) per-key formula S = T/2 + ½Σεᵢ|eᵢ| and the reflection for even q; (5) per-key moment identities. Interval/numerical certificates
are not candidates for Lean; they would need Arb or a verified interval library.
