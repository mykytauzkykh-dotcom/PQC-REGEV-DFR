/-
Phase 30 -- Lean 4 formalisation SKETCH (NOT COMPILED).
No Lean, EasyCrypt, Coq, Isabelle or SMT tool was available in either execution environment on 2026-12-07
(cloud container and the VM on the author's computer; both without network). This file has never been
type-checked. It records the intended statements so that a future session with Lean 4 + Mathlib can
attempt them. Nothing here may be cited as machine-checked.
-/
import Mathlib

namespace Phase30

/-- cyclic distance |x|_q -/
def cyc (q : ℕ) (x : ℤ) : ℕ :=
  let r := (x % q).toNat
  min r (q - r)

/-- Definition 1 decoder: 0 iff strictly closer to 0 than to h = ⌊q/2⌋ (ties decode to 1). -/
def dec (q : ℕ) (d : ℤ) : ℕ :=
  if cyc q d < cyc q (d - (q / 2 : ℕ)) then 0 else 1

/-- μ-averaged failure weight, multiplied by 2 to stay in ℕ. -/
def f2 (q : ℕ) (s : ℤ) : ℕ :=
  (if dec q s ≠ 0 then 1 else 0) + (if dec q (s + (q / 2 : ℕ)) ≠ 1 then 1 else 0)

def L (q : ℕ) : ℤ := ((q - 2) / 4 : ℕ) + 1

/-- 2·α₊ and 2·α₋ by residue class (Lemma 1). -/
def alpha2 (q : ℕ) : ℕ × ℕ :=
  match q % 4 with
  | 0 => (1, 1) | 1 => (1, 0) | 2 => (2, 2) | _ => (1, 2)

/-- Lemma 1 (step form), stated for |s| ≤ ⌊q/2⌋. Intended proof: case split on q mod 4, then `omega`
    after unfolding `cyc` on the two representative ranges used in the written proof. -/
theorem step_form (q : ℕ) (hq : 4 ≤ q) (s : ℤ) (hs : |s| ≤ (q / 2 : ℕ)) :
    f2 q s =
      if |s| < L q then 0
      else if s = L q then (alpha2 q).1
      else if s = -L q then (alpha2 q).2
      else 2 := by
  sorry

/-- Finite instances of Lemma 1 that `decide` should close (bounded check, q ≤ 40). -/
theorem step_form_small : ∀ q ∈ Finset.Icc 4 40, ∀ s ∈ Finset.Icc (-(q / 2 : ℤ)) (q / 2 : ℤ),
    f2 q s = (if |s| < L q then 0 else if s = L q then (alpha2 q).1
              else if s = -L q then (alpha2 q).2 else 2) := by
  sorry -- intended: `decide` (may need `native_decide`)

/-- Theorem 1 (positivity criterion), combinatorial core: a nonempty family of subset sums of `e`
    reaches level `t` iff the sum of the positive parts does. -/
theorem max_subset_sum (e : List ℤ) (t : ℤ) :
    (∃ I : List ℤ, I.Sublist e ∧ t ≤ I.sum) ↔ t ≤ (e.map (fun x => max x 0)).sum := by
  sorry

end Phase30
