/-
F04 (Lean equivalent, deterministic part): the perfect-correctness threshold of Phase 29.3 Theorem 4 for keys with
entries in [-B, B], B ≤ h: if m·B < L then DFR(e) = 0 for every such key of length m; if m·B ≥ L there is a key
(all entries equal to B) with DFR(e) > 0. The probabilistic converse (positive probability of such a key) is not stated here.
-/
import Phase30Formal.Bridge

namespace Phase30

theorem posSum_le (e : List Int) (B : Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) : posSum e ≤ e.length * B := by
  induction e with
  | nil => simp [posSum]
  | cons x xs ih =>
    have hx := he x (List.mem_cons_self _ _)
    have := ih (fun y hy => he y (List.mem_cons_of_mem _ hy))
    simp only [posSum, List.length_cons, Int.natCast_add, Int.add_mul, Int.one_mul, Int.ofNat_one] at *
    omega

theorem negSum_le (e : List Int) (B : Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) : negSum e ≤ e.length * B := by
  induction e with
  | nil => simp [negSum]
  | cons x xs ih =>
    have hx := he x (List.mem_cons_self _ _)
    have := ih (fun y hy => he y (List.mem_cons_of_mem _ hy))
    simp only [negSum, List.length_cons, Int.natCast_add, Int.add_mul, Int.one_mul, Int.ofNat_one] at *
    omega

/-- Below the threshold (`m·B < L`, i.e. `m·B ≤ M*`) every key with entries in `[-B, B]`, `B ≤ h`, has `DFR(e) = 0`. -/
theorem threshold_zero (q B : Int) (hq : 4 ≤ q) (hB : B ≤ h q) (a b : Nat) (ha : 0 < a) (hab : a < b)
    (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : e.length * B < L q) : DFRnum q a b e = 0 := by
  have h1 := posSum_le e B he
  have h2 := negSum_le e B he
  have h3 := L_le_Lm q
  have hT := T1M_small q B hq hB a b ha hab e he
  have hn : ¬ (0 < DFRnum q a b e) := fun hp => by
    rcases hT.mp hp with h4 | h4 <;> omega
  omega

theorem posSum_replicate (n : Nat) (B : Int) (hB : 0 ≤ B) : posSum (List.replicate n B) = n * B := by
  induction n with
  | zero => simp [posSum]
  | succ n ih => simp only [List.replicate_succ, posSum, ih, Int.natCast_add, Int.add_mul, Int.one_mul, Int.ofNat_one]; omega

/-- At or above the threshold (`m·B ≥ L`), the key with all entries `B` has `DFR(e) > 0`. -/
theorem threshold_attained (q B : Int) (hq : 4 ≤ q) (hB0 : 0 ≤ B) (hB : B ≤ h q) (a b : Nat) (ha : 0 < a) (hab : a < b)
    (m : Nat) (hm : L q ≤ m * B) : 0 < DFRnum q a b (List.replicate m B) := by
  have he : ∀ x ∈ List.replicate m B, -B ≤ x ∧ x ≤ B := by
    intro x hx; rw [(List.eq_of_mem_replicate hx)]; omega
  rw [T1M_small q B hq hB a b ha hab _ he, posSum_replicate m B hB0]
  exact Or.inl hm

end Phase30
