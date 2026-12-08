/-
B7: probabilistic bridge for rational selection probability `ρ = a / b`, `0 < a < b` (a, b natural numbers).
Domain: the selectors r_1..r_m are independent Bernoulli(ρ); a selection mask of length m has probability
`weight a b mask / b^m` with `weight` the product of `a` (selected) and `b - a` (not selected). The message bit is uniform,
so `DFR(e) = DFRnum q a b e / (2 * b^m)` with the natural-number numerator below. The statements are about `DFRnum`;
since the denominator `2 * b^m` is positive, `DFR(e) > 0 ↔ DFRnum > 0`.
-/
import Phase30Formal.T1M

namespace Phase30

/-- All masks of length `n` (each exactly once). -/
def allMasks : Nat → List (List Bool)
  | 0 => [[]]
  | n + 1 => (allMasks n).map (fun m => true :: m) ++ (allMasks n).map (fun m => false :: m)

/-- Unnormalised probability of a mask: `a` per selected position, `b - a` per unselected position. -/
def weight (a b : Nat) : List Bool → Nat
  | [] => 1
  | true :: bs => a * weight a b bs
  | false :: bs => (b - a) * weight a b bs

/-- Numerator of DFR(e): `DFR(e) = DFRnum / (2 b^m)`. -/
def DFRnum (q : Int) (a b : Nat) (e : List Int) : Nat :=
  ((allMasks e.length).map (fun msk => weight a b msk * f2 q (maskSum e msk))).sum

theorem mem_allMasks (n : Nat) (msk : List Bool) (hl : msk.length = n) : msk ∈ allMasks n := by
  induction n generalizing msk with
  | zero => cases msk with
    | nil => simp [allMasks]
    | cons _ _ => simp at hl
  | succ n ih => cases msk with
    | nil => simp at hl
    | cons x xs =>
      have := ih xs (by simpa using hl)
      cases x <;> simp [allMasks, this]

theorem length_of_mem_allMasks (n : Nat) (msk : List Bool) (h : msk ∈ allMasks n) : msk.length = n := by
  induction n generalizing msk with
  | zero => simp [allMasks] at h; simp [h]
  | succ n ih =>
    simp [allMasks] at h
    rcases h with ⟨m, hm, rfl⟩ | ⟨m, hm, rfl⟩ <;> simp [ih m hm]

theorem weight_pos (a b : Nat) (ha : 0 < a) (hab : a < b) (msk : List Bool) : 0 < weight a b msk := by
  induction msk with
  | nil => simp [weight]
  | cons x xs ih => cases x <;> simp [weight] <;> exact Nat.mul_pos (by omega) ih

theorem nat_sum_append (l1 l2 : List Nat) : (l1 ++ l2).sum = l1.sum + l2.sum := by
  induction l1 with
  | nil => simp
  | cons x xs ih => simp only [List.cons_append, List.sum_cons, ih]; omega

theorem nat_sum_map_mul {α : Type} (l : List α) (f : α → Nat) (c : Nat) :
    (l.map (fun x => c * f x)).sum = c * (l.map f).sum := by
  induction l with
  | nil => simp
  | cons x xs ih => simp only [List.map_cons, List.sum_cons, ih, Nat.mul_add]

/-- Normalisation: the mask weights of length `n` sum to `b^n`, i.e. they form a probability distribution. -/
theorem weight_total (a b : Nat) (hab : a ≤ b) (n : Nat) :
    ((allMasks n).map (weight a b)).sum = b ^ n := by
  induction n with
  | zero => simp [allMasks, weight]
  | succ n ih =>
    have e1 : (allMasks n).map (fun m => weight a b (true :: m)) = (allMasks n).map (fun m => a * weight a b m) := rfl
    have e2 : (allMasks n).map (fun m => weight a b (false :: m)) = (allMasks n).map (fun m => (b - a) * weight a b m) := rfl
    simp only [allMasks, List.map_append, List.map_map]
    rw [nat_sum_append]
    show ((allMasks n).map (fun m => weight a b (true :: m))).sum + ((allMasks n).map (fun m => weight a b (false :: m))).sum = b ^ (n + 1)
    rw [e1, e2, nat_sum_map_mul, nat_sum_map_mul, ih, ← Nat.add_mul, Nat.add_sub_cancel' hab, Nat.pow_succ, Nat.mul_comm]

theorem sum_pos_iff (l : List Nat) : 0 < l.sum ↔ ∃ x ∈ l, 0 < x := by
  induction l with
  | nil => simp
  | cons x xs ih => simp only [List.sum_cons, List.mem_cons]; constructor
                    · intro hpos
                      by_cases hx : 0 < x
                      · exact ⟨x, Or.inl rfl, hx⟩
                      · obtain ⟨y, hy, hy0⟩ := ih.mp (by omega); exact ⟨y, Or.inr hy, hy0⟩
                    · rintro ⟨y, hy | hy, hy0⟩
                      · subst hy; omega
                      · have := ih.mpr ⟨y, hy, hy0⟩; omega

/-- B7a: `DFR(e) > 0` iff some selection has positive failure weight (every selection has positive probability). -/
theorem DFRnum_pos_iff (q : Int) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) :
    0 < DFRnum q a b e ↔ ∃ msk : List Bool, msk.length = e.length ∧ 0 < f2 q (maskSum e msk) := by
  unfold DFRnum
  rw [sum_pos_iff]
  constructor
  · rintro ⟨x, hx, hx0⟩
    obtain ⟨msk, hm, rfl⟩ := List.mem_map.mp hx
    refine ⟨msk, length_of_mem_allMasks _ _ hm, ?_⟩
    exact Nat.pos_of_ne_zero (fun h0 => by rw [h0, Nat.mul_zero] at hx0; exact Nat.lt_irrefl 0 hx0)
  · rintro ⟨msk, hl, hpos⟩
    exact ⟨_, List.mem_map_of_mem _ (mem_allMasks _ msk hl), Nat.mul_pos (weight_pos a b ha hab msk) hpos⟩

/-- **B7 = full T1-M (Theorem 6) for rational ρ = a/b ∈ (0,1):**
    `DFR(e) > 0` iff `U ≥ L` or `V ≥ L₋`, for every `q ≥ 4` and every finite integer key `e`. -/
theorem T1M (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) :
    0 < DFRnum q a b e ↔ (L q ≤ U q e ∨ Lm q ≤ V q e) := by
  rw [DFRnum_pos_iff q a b ha hab e, T1M_core q hq e]

/-- B7 + B6: for entries with `|e_i| ≤ B ≤ h`, the unreduced criterion, for every `m`. -/
theorem T1M_small (q B : Int) (hq : 4 ≤ q) (hB : B ≤ h q) (a b : Nat) (ha : 0 < a) (hab : a < b)
    (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) :
    0 < DFRnum q a b e ↔ (L q ≤ posSum e ∨ Lm q ≤ negSum e) := by
  rw [DFRnum_pos_iff q a b ha hab e, T1M_small_entries q B hq hB e he]

end Phase30
