/-
B5: combinatorial core of Theorem T1-M (Theorem 6 of RIGOROUS_PROOFS_REVISED, revision 3), for every finite integer key.
B6: corollary for |e_i| ≤ B ≤ h without mB ≤ h, and the counterexample q = 4, e = (4) for the unreduced criterion.
-/
import Phase30Formal.Masks

namespace Phase30

/-- U and V of the centred representatives. -/
def U (q : Int) (e : List Int) : Int := posSum (e.map (cent q))
def V (q : Int) (e : List Int) : Int := negSum (e.map (cent q))

theorem mem_le_posSum (c : List Int) (x : Int) (hx : x ∈ c) : max x 0 ≤ posSum c := by
  induction c with
  | nil => simp at hx
  | cons y ys ih =>
    have h0 : 0 ≤ posSum ys := by
      clear ih hx; induction ys with
      | nil => simp [posSum]
      | cons z zs ihz => simp only [posSum]; omega
    rcases List.mem_cons.mp hx with h | h
    · subst h; simp only [posSum]; omega
    · have := ih h; simp only [posSum]; omega

theorem mem_le_negSum (c : List Int) (x : Int) (hx : x ∈ c) : max (-x) 0 ≤ negSum c := by
  have := mem_le_posSum (c.map (fun x => -x)) (-x) (List.mem_map_of_mem _ hx)
  rwa [posSum_neg] at this

/-- **B5 (main combinatorial theorem).** For every `q ≥ 4` and every finite integer vector `e`
    (a list, so coordinates with multiplicity), some selection of coordinates (a mask of exact length)
    has `f2 q (selected sum) > 0` iff `U ≥ L` or `V ≥ L₋`. -/
theorem T1M_core (q : Int) (hq : 4 ≤ q) (e : List Int) :
    (∃ b : List Bool, b.length = e.length ∧ 0 < f2 q (maskSum e b)) ↔ (L q ≤ U q e ∨ Lm q ≤ V q e) := by
  have hq0 : 0 < q := by omega
  have hL1 := L_pos q hq
  have hLh := two_L_sub_two q hq
  have hLmh := two_Lm_sub_two q hq
  have hLLm := L_le_Lm q
  -- the selected sums of e and of its centred representatives agree modulo q
  have key : ∀ b, f2 q (maskSum e b) = f2 q (maskSum (e.map (cent q)) b) :=
    fun b => f2_congr q _ _ (maskSum_congr q e b hq0).symm
  have crange : ∀ y ∈ e.map (cent q), -h q ≤ y ∧ y ≤ h q := by
    intro y hy
    obtain ⟨x, _, rfl⟩ := List.mem_map.mp hy
    exact ⟨(cent_range q x hq).1, (cent_range q x hq).2.1⟩
  constructor
  · rintro ⟨b, -, hb⟩
    rw [key] at hb
    have bd := maskSum_bounds (e.map (cent q)) b
    unfold U V
    by_cases hU : L q ≤ posSum (e.map (cent q))
    · exact Or.inl hU
    by_cases hV : Lm q ≤ negSum (e.map (cent q))
    · exact Or.inr hV
    have := f2_zero_window q (maskSum (e.map (cent q)) b) hq (by omega) (by omega)
    omega
  · intro hc
    suffices ∃ b : List Bool, 0 < f2 q (maskSum (e.map (cent q)) b) by
      obtain ⟨b, hb⟩ := this
      obtain ⟨b', hl, hs⟩ := exists_full_mask (e.map (cent q)) b
      refine ⟨b', by simpa using hl, ?_⟩
      rw [key, hs]; exact hb
    rcases hc with hU | hV
    · -- positive branch
      by_cases big : ∃ y ∈ e.map (cent q), L q ≤ y
      · obtain ⟨y, hy, hLy⟩ := big
        obtain ⟨b, hb⟩ := exists_single _ y hy
        exact ⟨b, by rw [hb]; exact f2_pos_right q y hq hLy (crange y hy).2⟩
      · have hsmall : ∀ y ∈ e.map (cent q), y ≤ L q - 1 := by
          intro y hy
          by_cases hn : L q ≤ y
          · exact absurd ⟨y, hy, hn⟩ big
          · omega
        obtain ⟨b, h1, h2⟩ := window _ (L q) (L q - 1) hL1 hsmall hU
        exact ⟨b, f2_pos_right q _ hq h1 (by omega)⟩
    · -- negative branch, via the negated list
      have hV' : Lm q ≤ posSum ((e.map (cent q)).map (fun x => -x)) := by rw [posSum_neg]; exact hV
      by_cases big : ∃ y ∈ (e.map (cent q)).map (fun x => -x), Lm q ≤ y
      · obtain ⟨y, hy, hLy⟩ := big
        obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
        obtain ⟨b, hb⟩ := exists_single _ x hx
        exact ⟨b, by rw [hb]; exact f2_pos_left q x hq (crange x hx).1 (by omega)⟩
      · have hsmall : ∀ y ∈ (e.map (cent q)).map (fun x => -x), y ≤ Lm q - 1 := by
          intro y hy
          by_cases hn : Lm q ≤ y
          · exact absurd ⟨y, hy, hn⟩ big
          · omega
        obtain ⟨b, h1, h2⟩ := window _ (Lm q) (Lm q - 1) (by omega) hsmall hV'
        rw [maskSum_neg] at h1 h2
        exact ⟨b, f2_pos_left q _ hq (by omega) (by omega)⟩

/-- Centred representative of an entry already in `[-h, h]`. -/
theorem cent_small (q x : Int) (hq : 4 ≤ q) (h1 : -h q ≤ x) (h2 : x ≤ h q) :
    cent q x = x ∨ (q % 2 = 0 ∧ x = -h q ∧ cent q x = h q) := by
  have hh : h q = q / 2 := rfl
  unfold cent
  rcases emod_cases q x (by omega) (by omega) (by omega) with ⟨r, _, _⟩ | ⟨r, _⟩ | ⟨r, _⟩ <;>
    rw [r] <;> split <;> omega

theorem map_cent_eq (q : Int) (hq : 4 ≤ q) (e : List Int)
    (hb : ∀ x ∈ e, -h q ≤ x ∧ x ≤ h q) (hno : ∀ x ∈ e, ¬ (q % 2 = 0 ∧ x = -h q)) : e.map (cent q) = e := by
  induction e with
  | nil => rfl
  | cons x xs ih =>
    have hx := hb x (List.mem_cons_self _ _)
    rcases cent_small q x hq hx.1 hx.2 with hc | hc
    · simp [hc, ih (fun y hy => hb y (List.mem_cons_of_mem _ hy)) (fun y hy => hno y (List.mem_cons_of_mem _ hy))]
    · exact absurd ⟨hc.1, hc.2.1⟩ (hno x (List.mem_cons_self _ _))

/-- **B6.** If every `|e_i| ≤ B ≤ h`, the unreduced criterion (positive and negative part sums of `e` itself)
    is equivalent, for every length `m` (no hypothesis `mB ≤ h`). -/
theorem T1M_small_entries (q B : Int) (hq : 4 ≤ q) (hB : B ≤ h q) (e : List Int)
    (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) :
    (∃ b : List Bool, b.length = e.length ∧ 0 < f2 q (maskSum e b)) ↔ (L q ≤ posSum e ∨ Lm q ≤ negSum e) := by
  rw [T1M_core q hq e]
  have hb : ∀ x ∈ e, -h q ≤ x ∧ x ≤ h q := fun x hx => ⟨by have := he x hx; omega, by have := he x hx; omega⟩
  by_cases hspecial : ∃ x ∈ e, q % 2 = 0 ∧ x = -h q
  · -- a coordinate equal to -h (q even): both criteria hold
    obtain ⟨x, hx, hq2, rfl⟩ := hspecial
    have hLh := L_le_h q hq; have hLmh := Lm_le_h q hq
    have c1 : cent q (-h q) = h q := by
      rcases cent_small q (-h q) hq (by omega) (by have := L_pos q hq; omega) with hc | hc
      · have := cent_range q (-h q) hq; exact absurd hc (this.2.2 hq2)
      · exact hc.2.2
    have hmem : h q ∈ e.map (cent q) := by rw [← c1]; exact List.mem_map_of_mem _ hx
    have u1 := mem_le_posSum _ _ hmem
    have v1 := mem_le_negSum e (-h q) hx
    unfold U
    constructor
    · intro _; right; omega
    · intro _; left; omega
  · have hno : ∀ x ∈ e, ¬ (q % 2 = 0 ∧ x = -h q) := fun x hx hc => hspecial ⟨x, hx, hc⟩
    unfold U V; rw [map_cent_eq q hq e hb hno]

/-- **B6 counterexample** (unreduced criterion with `B > h`): for `q = 4`, `e = (4)` no selection fails,
    although the positive-part sum `4` exceeds `L = 1`. -/
theorem counterexample_q4 :
    ¬ (∃ b : List Bool, b.length = [(4 : Int)].length ∧ 0 < f2 4 (maskSum [4] b)) ∧ L 4 ≤ posSum [4] := by
  refine ⟨?_, by decide⟩
  rw [T1M_core 4 (by decide) [4]]
  decide

end Phase30
