/-
B1, B2, B4: remainders, periodicity, the full step form (Lemma 1) for every q ≥ 4, and threshold arithmetic.
-/
import Phase30Formal.Defs

namespace Phase30

/-- B1: remainder of `x` for `-q ≤ x < 2q`, in three explicit cases. -/
theorem emod_cases (q x : Int) (hq : 0 < q) (h1 : -q ≤ x) (h2 : x < 2 * q) :
    (x % q = x ∧ 0 ≤ x ∧ x < q) ∨ (x % q = x + q ∧ x < 0) ∨ (x % q = x - q ∧ q ≤ x) := by
  by_cases a : x < 0
  · right; left
    refine ⟨?_, a⟩
    rw [← Int.add_emod_self]
    exact Int.emod_eq_of_lt (by omega) (by omega)
  · by_cases b : x < q
    · left; exact ⟨Int.emod_eq_of_lt (by omega) b, by omega, b⟩
    · right; right
      refine ⟨?_, by omega⟩
      have e : x % q = (x - q) % q := by
        rw [Int.sub_emod, Int.emod_self, Int.sub_zero, Int.emod_emod]
      rw [e]; exact Int.emod_eq_of_lt (by omega) (by omega)

/-- B1: the decoder outcome, written without `if`. -/
theorem dec_eq_zero_iff (q d : Int) : dec q d = 0 ↔ cyc q d < cyc q (d - h q) := by
  unfold dec; split <;> simp_all

theorem f2_eq (q s : Int) :
    f2 q s = (if cyc q s < cyc q (s - h q) then 0 else 1) +
             (if cyc q (s + h q) < cyc q (s + h q - h q) then 1 else 0) := by
  unfold f2 dec
  by_cases a : cyc q s < cyc q (s - h q) <;> by_cases b : cyc q (s + h q) < cyc q (s + h q - h q) <;> simp [a, b]

/-- B1: periodicity — `f2` depends only on `s mod q`. -/
theorem cyc_congr (q x y : Int) (e : x % q = y % q) : cyc q x = cyc q y := by
  unfold cyc; rw [e]

theorem f2_congr (q s t : Int) (e : s % q = t % q) : f2 q s = f2 q t := by
  have e1 : (s - h q) % q = (t - h q) % q := by rw [Int.sub_emod, e, ← Int.sub_emod]
  have e2 : (s + h q) % q = (t + h q) % q := by rw [Int.add_emod, e, ← Int.add_emod]
  have e3 : (s + h q - h q) % q = (t + h q - h q) % q := by
    rw [Int.sub_emod, e2, ← Int.sub_emod]
  rw [f2_eq, f2_eq, cyc_congr q s t e, cyc_congr q _ _ e1, cyc_congr q _ _ e2, cyc_congr q _ _ e3]

/-- B4: threshold arithmetic. -/
theorem L_pos (q : Int) (hq : 4 ≤ q) : 1 ≤ L q := by unfold L; omega
theorem L_le_h (q : Int) (hq : 4 ≤ q) : L q ≤ h q := by unfold L h; omega
theorem Lm_le_h (q : Int) (hq : 4 ≤ q) : Lm q ≤ h q := by unfold Lm L h; split <;> omega
theorem two_L_sub_two (q : Int) (hq : 4 ≤ q) : 2 * L q - 2 ≤ h q - 1 := by unfold L h; omega
theorem two_Lm_sub_two (q : Int) (hq : 4 ≤ q) : 2 * Lm q - 2 ≤ h q := by unfold Lm L h; split <;> omega
theorem L_le_Lm (q : Int) : L q ≤ Lm q ∧ Lm q ≤ L q + 1 := by unfold Lm; split <;> omega
theorem Lm_spec (q : Int) : (q % 4 = 1 ∧ Lm q = L q + 1) ∨ (q % 4 ≠ 1 ∧ Lm q = L q) := by
  unfold Lm; split <;> simp_all

/-- B2a: region where bit 0 is decoded correctly (`|d|_q < |d-h|_q`), for `|s| ≤ h`. -/
theorem dec0_region (q s : Int) (hq : 4 ≤ q) (hs1 : -h q ≤ s) (hs2 : s ≤ h q) :
    cyc q s < cyc q (s - h q) ↔ (-((q - q/2 + 1)/2) < s ∧ s < (q/2 + 1)/2) := by
  have hq0 : 0 < q := by omega
  have hh : h q = q / 2 := rfl
  unfold cyc
  rcases emod_cases q s hq0 (by omega) (by omega) with ⟨r1, _, _⟩ | ⟨r1, _⟩ | ⟨r1, _⟩ <;>
  rcases emod_cases q (s - h q) hq0 (by omega) (by omega) with ⟨r2, _, _⟩ | ⟨r2, _⟩ | ⟨r2, _⟩ <;>
  rw [r1, r2] <;> omega

/-- B2b: region where bit 1 is decoded wrongly (`|s+h|_q < |s|_q`), for `|s| ≤ h`. -/
theorem dec1_region (q s : Int) (hq : 4 ≤ q) (hs1 : -h q ≤ s) (hs2 : s ≤ h q) :
    cyc q (s + h q) < cyc q s ↔ ((q - q/2)/2 + 1 ≤ s ∨ s ≤ -((q/2)/2) - 1) := by
  have hq0 : 0 < q := by omega
  have hh : h q = q / 2 := rfl
  unfold cyc
  rcases emod_cases q s hq0 (by omega) (by omega) with ⟨r1, _, _⟩ | ⟨r1, _⟩ | ⟨r1, _⟩ <;>
  rcases emod_cases q (s + h q) hq0 (by omega) (by omega) with ⟨r3, _, _⟩ | ⟨r3, _⟩ | ⟨r3, _⟩ <;>
  rw [r1, r3] <;> omega

/-- B2: full step form of `f2` (Lemma 1) for every `q ≥ 4` and `|s| ≤ h`. -/
theorem step_form (q s : Int) (hq : 4 ≤ q) (hs1 : -h q ≤ s) (hs2 : s ≤ h q) :
    f2 q s = (if -L q < s ∧ s < L q then 0 else if s = L q then a2p q
              else if s = -L q then a2m q else 2) := by
  have hh : h q = q / 2 := rfl
  have hL : L q = (q - 2) / 4 + 1 := rfl
  have e4 : s + h q - h q = s := by omega
  have A := dec0_region q s hq hs1 hs2
  have B := dec1_region q s hq hs1 hs2
  rw [f2_eq, e4]
  by_cases a : cyc q s < cyc q (s - h q) <;> by_cases b : cyc q (s + h q) < cyc q s <;>
    simp only [a, b, if_true, if_false] <;> unfold a2p a2m <;> (repeat' split) <;> omega

/-- Consequences used for T1-M. -/
theorem f2_zero_window (q s : Int) (hq : 4 ≤ q) (h1 : -Lm q < s) (h2 : s < L q) : f2 q s = 0 := by
  have := L_le_h q hq; have := L_le_Lm q
  rw [step_form q s hq (by omega) (by omega)]
  have := Lm_spec q
  unfold a2m
  (repeat' split) <;> omega

theorem f2_pos_right (q s : Int) (hq : 4 ≤ q) (h1 : L q ≤ s) (h2 : s ≤ h q) : 0 < f2 q s := by
  have := L_pos q hq
  rw [step_form q s hq (by omega) h2]
  unfold a2p
  (repeat' split) <;> omega

theorem f2_pos_left (q s : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s) (h2 : s ≤ -Lm q) : 0 < f2 q s := by
  have := L_pos q hq; have := L_le_Lm q
  rw [step_form q s hq h1 (by omega)]
  have := Lm_spec q
  unfold a2m
  (repeat' split) <;> omega

end Phase30
