/-
B3: selections of coordinates (masks over positions, so multiplicities are kept), bounds, single elements,
the first-crossing ("window") lemma, negation, and congruence modulo q.
-/
import Phase30Formal.Step

namespace Phase30

theorem maskSum_nil (c : List Int) : maskSum c [] = 0 := by
  induction c with
  | nil => rfl
  | cons z zs ih => simp [maskSum, ih]

theorem maskSum_bounds (c : List Int) (b : List Bool) : -negSum c ≤ maskSum c b ∧ maskSum c b ≤ posSum c := by
  induction c generalizing b with
  | nil => cases b <;> simp [maskSum, posSum, negSum]
  | cons x xs ih =>
    cases b with
    | nil => have := ih []; simp only [maskSum, posSum, negSum]; omega
    | cons bb bs =>
      have := ih bs; simp only [maskSum, posSum, negSum]
      cases bb <;> simp <;> omega

theorem exists_single (c : List Int) (x : Int) (hx : x ∈ c) : ∃ b : List Bool, maskSum c b = x := by
  induction c with
  | nil => simp at hx
  | cons y ys ih =>
    rcases List.mem_cons.mp hx with h | h
    · refine ⟨[true], ?_⟩
      simp [maskSum, maskSum_nil, h]
    · obtain ⟨b, hb⟩ := ih h
      exact ⟨false :: b, by simp [maskSum, hb]⟩

/-- First-crossing lemma: if every entry is at most `M` and the positive parts sum to at least `t ≥ 1`,
    some selection has sum in `[t, t + M - 1]`. -/
theorem window (c : List Int) (t M : Int) (ht : 1 ≤ t) (hM : ∀ x ∈ c, x ≤ M) (hs : t ≤ posSum c) :
    ∃ b : List Bool, t ≤ maskSum c b ∧ maskSum c b ≤ t + M - 1 := by
  induction c generalizing t with
  | nil => simp [posSum] at hs; omega
  | cons x xs ih =>
    have hMx : x ≤ M := hM x (List.mem_cons_self _ _)
    have hMxs : ∀ y ∈ xs, y ≤ M := fun y hy => hM y (List.mem_cons_of_mem _ hy)
    have z : maskSum xs [] = 0 := maskSum_nil xs
    simp only [posSum] at hs
    by_cases hx : 0 < x
    · by_cases hxt : t ≤ x
      · exact ⟨[true], by simp [maskSum, z]; omega⟩
      · have hs' : t - x ≤ posSum xs := by omega
        obtain ⟨b, hb1, hb2⟩ := ih (t - x) (by omega) hMxs hs'
        exact ⟨true :: b, by simp [maskSum]; omega⟩
    · have hs' : t ≤ posSum xs := by omega
      obtain ⟨b, hb1, hb2⟩ := ih t ht hMxs hs'
      exact ⟨false :: b, by simp [maskSum]; omega⟩

theorem maskSum_neg (c : List Int) (b : List Bool) : maskSum (c.map (fun x => -x)) b = -maskSum c b := by
  induction c generalizing b with
  | nil => cases b <;> rfl
  | cons x xs ih => cases b with
    | nil => simp [maskSum, ih]
    | cons bb bs => cases bb <;> simp [maskSum, ih] <;> omega

theorem posSum_neg (c : List Int) : posSum (c.map (fun x => -x)) = negSum c := by
  induction c with
  | nil => rfl
  | cons x xs ih => simp [posSum, negSum, ih]

/-- Every mask can be replaced by one of exact length `c.length` with the same sum. -/
theorem exists_full_mask (c : List Int) (b : List Bool) :
    ∃ b' : List Bool, b'.length = c.length ∧ maskSum c b' = maskSum c b := by
  induction c generalizing b with
  | nil => exact ⟨[], rfl, by cases b <;> rfl⟩
  | cons x xs ih => cases b with
    | nil => obtain ⟨b', h1, h2⟩ := ih []; exact ⟨false :: b', by simp [h1], by simp [maskSum, h2]⟩
    | cons bb bs => obtain ⟨b', h1, h2⟩ := ih bs; exact ⟨bb :: b', by simp [h1], by simp [maskSum, h2]⟩

/-- Centred representatives: congruence and range. -/
theorem cent_emod (q x : Int) (hq : 0 < q) : cent q x % q = x % q := by
  unfold cent; split
  · exact Int.emod_emod_of_dvd _ (Int.dvd_refl q)
  · rw [Int.sub_emod, Int.emod_self, Int.sub_zero, Int.emod_emod_of_dvd _ (Int.dvd_refl q),
        Int.emod_emod_of_dvd _ (Int.dvd_refl q)]

theorem cent_range (q x : Int) (hq : 4 ≤ q) : -h q ≤ cent q x ∧ cent q x ≤ h q ∧ (q % 2 = 0 → cent q x ≠ -h q) := by
  have h0 : 0 ≤ x % q := Int.emod_nonneg x (by omega)
  have h1 : x % q < q := Int.emod_lt_of_pos x (by omega)
  have hh : h q = q / 2 := rfl
  unfold cent; split <;> omega

theorem maskSum_congr (q : Int) (e : List Int) (b : List Bool) (hq : 0 < q) :
    maskSum (e.map (cent q)) b % q = maskSum e b % q := by
  induction e generalizing b with
  | nil => cases b <;> rfl
  | cons x xs ih => cases b with
    | nil => simp only [List.map, maskSum]; rw [Int.add_emod, ih, ← Int.add_emod]
    | cons bb bs =>
      simp only [List.map, maskSum]
      rw [Int.add_emod, ih bs, Int.add_emod (if bb = true then x else 0)]
      cases bb <;> simp [cent_emod q x hq]

end Phase30
