/-
B8a: inclusion–exclusion for Pr[D] from T1-M, without the hypothesis mB ≤ h.
A finite key distribution is a list of (weight, key) pairs with natural-number weights (any finite distribution with
rational probabilities, after clearing denominators). Pr[D] = Pr[U ≥ L] + Pr[V ≥ L₋] − Pr[both], in the additive form
  mass(D) + mass(both) = mass(U ≥ L) + mass(V ≥ L₋).
The exact zero-mass formula (Cor. 7, truncated polynomial coefficients) is NOT formalised here.
-/
import Phase30Formal.Bridge

namespace Phase30

/-- Total weight of the keys satisfying a decidable predicate. -/
def mass (P : List Int → Bool) : List (Nat × List Int) → Nat
  | [] => 0
  | (w, e) :: rest => (if P e then w else 0) + mass P rest

theorem inclusion_exclusion (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b)
    (keys : List (Nat × List Int)) :
    mass (fun e => decide (0 < DFRnum q a b e)) keys
      + mass (fun e => decide (L q ≤ U q e ∧ Lm q ≤ V q e)) keys
    = mass (fun e => decide (L q ≤ U q e)) keys + mass (fun e => decide (Lm q ≤ V q e)) keys := by
  induction keys with
  | nil => rfl
  | cons k rest ih =>
    obtain ⟨w, e⟩ := k
    simp only [mass]
    have hT := T1M q hq a b ha hab e
    by_cases h1 : L q ≤ U q e <;> by_cases h2 : Lm q ≤ V q e <;>
      simp only [decide_eq_true_eq, h1, h2, hT, true_or, or_true, or_self, and_self, and_true, true_and,
        decide_True, decide_False, if_true, if_false] <;> omega

end Phase30
