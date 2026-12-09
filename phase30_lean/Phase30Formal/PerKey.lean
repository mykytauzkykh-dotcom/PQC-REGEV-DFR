/-
Phase 30.26 (part A): fixed-bit thresholds (prop:bits), exact per-key representation (lem:perkey), the finite parts of
thm:nonzero (fixed-bit criterion, equal zero sets, branch disjointness, symmetry/exchangeability, ternary binomial mass)
and the q = 8, m = 4 overlap counterexample. Finite natural weights only: selector ρ = a/b with 0 < a < b; the key law is a
finite atom list `d` (weights `w`, values `x`). Every probability statement is a statement about numerators over the
denominators b^m (selector) and W^m (key); no real-valued probability is formalised.
No baseline definition is changed; new definitions: `fbit`, `cc`, `Lp0`, `Lm0`, `Lp1`, `Lm1`, `DFRbit`, `wmass`,
`negList`, `posMask`, `negMask`, `tern`, `pmass`.
-/
import Phase30Formal.SemanticBridge
import Phase30Formal.Threshold

namespace Phase30

/-! ### prop:bits — fixed-bit thresholds from the literal decoder (ties decode to 1) -/

/-- Failure indicator of bit μ at noise s: `[Dec_q(s + μh) ≠ μ]`. -/
def fbit (q μ s : Int) : Nat := if dec q (s + μ * h q) ≠ μ then 1 else 0

/-- `c = q − h`. -/
def cc (q : Int) : Int := q - h q
/-- `L⁰₊ = b₀ + 1 = L`. -/
def Lp0 (q : Int) : Int := L q
/-- `L⁰₋ = a₀ + 1 = ⌈c/2⌉`. -/
def Lm0 (q : Int) : Int := (cc q + 1) / 2
/-- `L¹₊ = ⌊c/2⌋ + 1`. -/
def Lp1 (q : Int) : Int := cc q / 2 + 1
/-- `L¹₋ = ⌊h/2⌋ + 1`. -/
def Lm1 (q : Int) : Int := h q / 2 + 1

theorem dec_cases (q d : Int) : dec q d = 0 ∨ dec q d = 1 := by unfold dec; split <;> simp

theorem f2_eq_fbits (q s : Int) : f2 q s = fbit q 0 s + fbit q 1 s := by
  unfold f2 fbit; simp only [Int.zero_mul, Int.add_zero, Int.one_mul]

theorem fbit_le_one (q μ s : Int) : fbit q μ s ≤ 1 := by unfold fbit; split <;> omega

/-- **prop:bits, bit 0.** For |s| ≤ h: `Dec(s) ≠ 0 ⇔ s ≥ L⁰₊ ∨ s ≤ −L⁰₋`. -/
theorem bit0_iff (q s : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s) (h2 : s ≤ h q) :
    fbit q 0 s = 1 ↔ (Lp0 q ≤ s ∨ s ≤ -Lm0 q) := by
  have hr := dec0_region q s hq h1 h2
  have hz := dec_eq_zero_iff q s
  have hc := dec_cases q s
  unfold fbit Lp0 Lm0 cc L
  simp only [Int.zero_mul, Int.add_zero]
  have hh : h q = q / 2 := rfl
  by_cases hd : dec q s = 0
  · rw [if_neg (by simpa using hd)]
    have := hz.mp hd; have := hr.mp this; omega
  · rw [if_pos hd]
    have hn : ¬ (cyc q s < cyc q (s - h q)) := fun hh' => hd (hz.mpr hh')
    have : ¬ (-((q - q / 2 + 1) / 2) < s ∧ s < (q / 2 + 1) / 2) := fun hh' => hn (hr.mpr hh')
    omega

/-- **prop:bits, bit 1.** For |s| ≤ h: `Dec(s + h) ≠ 1 ⇔ s ≥ L¹₊ ∨ s ≤ −L¹₋`. -/
theorem bit1_iff (q s : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s) (h2 : s ≤ h q) :
    fbit q 1 s = 1 ↔ (Lp1 q ≤ s ∨ s ≤ -Lm1 q) := by
  have hr := dec1_region q s hq h1 h2
  have hz := dec_eq_zero_iff q (s + h q)
  have hc := dec_cases q (s + h q)
  have e1 : s + h q - h q = s := by omega
  rw [e1] at hz
  unfold fbit Lp1 Lm1 cc
  simp only [Int.one_mul]
  have hh : h q = q / 2 := rfl
  by_cases hd : dec q (s + h q) = 0
  · rw [if_pos (by rw [hd]; decide)]
    have := hr.mp (hz.mp hd); omega
  · have h1' : dec q (s + h q) = 1 := by omega
    rw [if_neg (by simp [h1'])]
    have hn : ¬ (cyc q (s + h q) < cyc q s) := fun hh' => hd (hz.mpr hh')
    have : ¬ ((q - q / 2) / 2 + 1 ≤ s ∨ s ≤ -((q / 2) / 2) - 1) := fun hh' => hn (hr.mpr hh')
    omega

/-- **prop:bits, minima.** `min(L⁰₊, L¹₊) = L` and `min(L⁰₋, L¹₋) = L₋`. -/
theorem bit_thresholds_min (q : Int) (_hq : 4 ≤ q) : min (Lp0 q) (Lp1 q) = L q ∧ min (Lm0 q) (Lm1 q) = Lm q := by
  unfold Lp0 Lp1 Lm0 Lm1 cc Lm L h; split <;> omega

/-- **prop:bits, endpoints.** The number of failing bits at ±L is `2α₊`, `2α₋`. -/
theorem bits_at_L (q : Int) (hq : 4 ≤ q) :
    fbit q 0 (L q) + fbit q 1 (L q) = a2p q ∧ fbit q 0 (-L q) + fbit q 1 (-L q) = a2m q := by
  have h1 := L_le_h q hq; have h0 := L_pos q hq
  constructor
  · rw [← f2_eq_fbits, step_form q (L q) hq (by omega) (by omega)]; simp
  · rw [← f2_eq_fbits, step_form q (-L q) hq (by omega) (by omega)]
    rw [if_neg (by omega), if_neg (by omega), if_pos rfl]

/-! ### Fixed-bit per-key failure and zero sets -/

/-- Numerator of `DFR_μ(e) = Pr_r[Dec(S + μh) ≠ μ]` over the denominator bᵐ. -/
def DFRbit (q μ : Int) (a b : Nat) (e : List Int) : Nat :=
  ((allMasks e.length).map (fun msk => weight a b msk * fbit q μ (maskSum e msk))).sum

/-- `2·DFR = DFR₀ + DFR₁` in numerator form (DFRnum has denominator 2bᵐ, DFRbit has bᵐ). -/
theorem DFRnum_eq_bits (q : Int) (a b : Nat) (e : List Int) : DFRnum q a b e = DFRbit q 0 a b e + DFRbit q 1 a b e := by
  unfold DFRnum DFRbit
  rw [← sum_map_add]
  apply sum_map_congr; intro msk _
  rw [f2_eq_fbits, Nat.mul_add]

/-- **Equal zero sets.** Message-averaged DFR vanishes iff the max-bit DFR vanishes (no mB ≤ h needed). -/
theorem zero_sets_equal (q : Int) (a b : Nat) (e : List Int) :
    DFRnum q a b e = 0 ↔ max (DFRbit q 0 a b e) (DFRbit q 1 a b e) = 0 := by
  rw [DFRnum_eq_bits]; omega

/-- Mask selecting exactly the positive (negative) entries. -/
def posMask (e : List Int) : List Bool := e.map (fun x => decide (0 < x))
def negMask (e : List Int) : List Bool := e.map (fun x => decide (x < 0))

theorem maskSum_posMask (e : List Int) : maskSum e (posMask e) = posSum e := by
  induction e with
  | nil => rfl
  | cons x xs ih =>
    simp only [posMask, List.map_cons, maskSum, posSum] at *
    rw [ih]; by_cases hx : 0 < x <;> simp [hx] <;> omega

theorem maskSum_negMask (e : List Int) : maskSum e (negMask e) = -negSum e := by
  induction e with
  | nil => rfl
  | cons x xs ih =>
    simp only [negMask, List.map_cons, maskSum, negSum] at *
    rw [ih]; by_cases hx : x < 0 <;> simp [hx] <;> omega

theorem posSum_add_negSum_le (e : List Int) (B : Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) :
    posSum e + negSum e ≤ e.length * B := by
  induction e with
  | nil => simp [posSum, negSum]
  | cons x xs ih =>
    have hx := he x (List.mem_cons_self _ _)
    have := ih (fun y hy => he y (List.mem_cons_of_mem _ hy))
    simp only [posSum, negSum, List.length_cons, Int.natCast_add, Int.add_mul, Int.one_mul, Int.ofNat_one] at *
    omega

theorem posSum_nonneg' (e : List Int) : 0 ≤ posSum e := posSum_nonneg e
theorem negSum_nonneg' (e : List Int) : 0 ≤ negSum e := negSum_nonneg e

/-- Generic fixed-bit criterion: given the window characterisation of the bit, positivity of the weighted failure
    equals the crossing of a threshold by Σ⁺ or Σ⁻. -/
theorem DFRbit_pos_iff_core (q μ : Int) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) (tp tm : Int)
    (hwin : ∀ s, -h q ≤ s → s ≤ h q → (fbit q μ s = 1 ↔ (tp ≤ s ∨ s ≤ -tm)))
    (hbound : posSum e + negSum e ≤ h q) :
    0 < DFRbit q μ a b e ↔ (tp ≤ posSum e ∨ tm ≤ negSum e) := by
  have hp0 := posSum_nonneg e; have hn0 := negSum_nonneg e
  unfold DFRbit
  rw [sum_mul_pos_iff (allMasks e.length) (weight a b) (fun msk => fbit q μ (maskSum e msk))
        (fun x _ => weight_pos a b ha hab x)]
  constructor
  · rintro ⟨msk, _, hp⟩
    have hb := maskSum_bounds e msk
    have h1 : fbit q μ (maskSum e msk) = 1 := by have := fbit_le_one q μ (maskSum e msk); omega
    have := (hwin (maskSum e msk) (by omega) (by omega)).mp h1
    omega
  · intro hc
    rcases hc with hc | hc
    · refine ⟨posMask e, mem_allMasks _ _ (by simp [posMask]), ?_⟩
      rw [maskSum_posMask, (hwin (posSum e) (by omega) (by omega)).mpr (Or.inl hc)]; decide
    · refine ⟨negMask e, mem_allMasks _ _ (by simp [negMask]), ?_⟩
      rw [maskSum_negMask, (hwin (-negSum e) (by omega) (by omega)).mpr (Or.inr (by omega))]; decide

/-- **thm:nonzero, fixed bit 0.** With entries in [−B, B] and mB ≤ h: `DFR₀(e) > 0 ⇔ Σ⁺ ≥ L⁰₊ ∨ Σ⁻ ≥ L⁰₋`. -/
theorem DFRbit0_pos_iff (q B : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int)
    (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : e.length * B ≤ h q) :
    0 < DFRbit q 0 a b e ↔ (Lp0 q ≤ posSum e ∨ Lm0 q ≤ negSum e) :=
  DFRbit_pos_iff_core q 0 a b ha hab e _ _ (fun s h1 h2 => bit0_iff q s hq h1 h2)
    (Int.le_trans (posSum_add_negSum_le e B he) hm)

/-- **thm:nonzero, fixed bit 1.** With entries in [−B, B] and mB ≤ h: `DFR₁(e) > 0 ⇔ Σ⁺ ≥ L¹₊ ∨ Σ⁻ ≥ L¹₋`. -/
theorem DFRbit1_pos_iff (q B : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int)
    (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : e.length * B ≤ h q) :
    0 < DFRbit q 1 a b e ↔ (Lp1 q ≤ posSum e ∨ Lm1 q ≤ negSum e) :=
  DFRbit_pos_iff_core q 1 a b ha hab e _ _ (fun s h1 h2 => bit1_iff q s hq h1 h2)
    (Int.le_trans (posSum_add_negSum_le e B he) hm)

/-- **Branch disjointness.** With entries in [−B, B] and mB < L + L₋, the two branches cannot both hold. -/
theorem branch_disjoint (q B : Int) (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : e.length * B < L q + Lm q) :
    ¬ (L q ≤ posSum e ∧ Lm q ≤ negSum e) := by
  have := posSum_add_negSum_le e B he; omega

/-! ### lem:perkey — exact per-key representation -/

/-- Selector mass (numerator over bᵐ) of the event `P(S)` for the fixed key e. -/
def wmass (a b : Nat) (e : List Int) (P : Int → Bool) : Nat :=
  ((allMasks e.length).map (fun msk => weight a b msk * (if P (maskSum e msk) then 1 else 0))).sum

/-- Pointwise step form written as four indicators (|s| ≤ h). -/
theorem f2_four (q s : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s) (h2 : s ≤ h q) :
    f2 q s = a2p q * (if s = L q then 1 else 0) + 2 * (if L q < s then 1 else 0)
      + a2m q * (if s = -L q then 1 else 0) + 2 * (if s < -L q then 1 else 0) := by
  have h0 := L_pos q hq
  rw [step_form q s hq h1 h2]
  by_cases c1 : -L q < s ∧ s < L q
  · rw [if_pos c1, if_neg (by omega), if_neg (by omega), if_neg (by omega), if_neg (by omega)]; simp
  · rw [if_neg c1]
    by_cases c2 : s = L q
    · rw [if_pos c2, if_pos c2, if_neg (by omega), if_neg (by omega), if_neg (by omega)]; simp
    · rw [if_neg c2, if_neg c2]
      by_cases c3 : s = -L q
      · rw [if_pos c3, if_pos c3, if_neg (by omega), if_neg (by omega)]; simp
      · rw [if_neg c3, if_neg c3]
        by_cases c4 : L q < s
        · rw [if_pos c4, if_neg (by omega)]; simp
        · rw [if_neg c4, if_pos (by omega)]; simp

/-- **lem:perkey, fixed key.** If mB ≤ h and e ∈ [−B,B]ᵐ, then (numerators over 2bᵐ):
    `DFRnum = 2α₊·W[S=L] + 2·W[S>L] + 2α₋·W[S=−L] + 2·W[S<−L]`, i.e. `DFR(e) = α₊Pr[S=L] + Pr[S>L] + α₋Pr[S=−L] + Pr[S<−L]`. -/
theorem perkey_fixed (q B : Int) (hq : 4 ≤ q) (a b : Nat) (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B)
    (hm : e.length * B ≤ h q) :
    DFRnum q a b e = a2p q * wmass a b e (fun s => decide (s = L q)) + 2 * wmass a b e (fun s => decide (L q < s))
      + a2m q * wmass a b e (fun s => decide (s = -L q)) + 2 * wmass a b e (fun s => decide (s < -L q)) := by
  have hbound := Int.le_trans (posSum_add_negSum_le e B he) hm
  have hp0 := posSum_nonneg e; have hn0 := negSum_nonneg e
  unfold DFRnum wmass
  simp only [← nat_sum_map_mul, ← sum_map_add]
  apply sum_map_congr; intro msk _
  have hb := maskSum_bounds e msk
  rw [f2_four q _ hq (by omega) (by omega)]
  simp only [decide_eq_true_eq]
  simp only [Nat.mul_add, Nat.mul_left_comm]

/-! ### Unconditional key law, symmetry, exchangeability -/

def negList (k : List Int) : List Int := k.map (fun x => -x)

theorem negList_length (k : List Int) : (negList k).length = k.length := by simp [negList]

theorem negSum_neg (c : List Int) : negSum (negList c) = posSum c := by
  induction c with
  | nil => rfl
  | cons x xs ih => simp only [negList, List.map_cons, negSum, posSum] at *; rw [ih]; omega

/-- Symmetry of a finite atom law: equal integrals of every test function under `x ↦ −x`. -/
def SymLaw (d : List (Nat × Int)) : Prop :=
  ∀ G : Int → Nat, (d.map (fun p => p.1 * G p.2)).sum = (d.map (fun p => p.1 * G (-p.2))).sum

/-- Under a symmetric atom law, the i.i.d. key law is invariant under `e ↦ −e`. -/
theorem keys_sym (d : List (Nat × Int)) (hs : SymLaw d) (m : Nat) :
    ∀ F : List Int → Nat, sumK (keys d m) F = sumK (keys d m) (fun k => F (negList k)) := by
  induction m with
  | zero => intro F; rfl
  | succ m ih =>
    intro F
    simp only [keys]
    rw [sumK_extend, sumK_extend]
    -- RHS terms: F (−x :: negList k)
    have hr : (d.map (fun p => p.1 * sumK (keys d m) (fun k => F (negList (p.2 :: k)))))
        = d.map (fun p => p.1 * sumK (keys d m) (fun k => F (-p.2 :: k))) := by
      apply List.map_congr_left; intro p _
      congr 1
      have := ih (fun k => F (-p.2 :: k))
      rw [this]; rfl
    rw [hr]
    exact hs (fun y => sumK (keys d m) (fun k => F (y :: k)))

/-- Every key of `keys d m` has entries among the atom values. -/
theorem keys_values (d : List (Nat × Int)) (m : Nat) : ∀ p ∈ keys d m, ∀ x ∈ p.2, ∃ w, (w, x) ∈ d := by
  induction m with
  | zero => intro p hp; simp [keys] at hp; simp [hp]
  | succ m ih =>
    have gen : ∀ K : List (Nat × List Int), (∀ p ∈ K, ∀ x ∈ p.2, ∃ w, (w, x) ∈ d) →
        ∀ p ∈ extend d K, ∀ x ∈ p.2, ∃ w, (w, x) ∈ d := by
      intro K
      induction K with
      | nil => intro _ p hp; simp [extend] at hp
      | cons k rest ihK =>
        obtain ⟨w, kk⟩ := k
        intro hK p hp
        simp only [extend, List.mem_append, List.mem_map] at hp
        rcases hp with ⟨y, hy, rfl⟩ | hp
        · intro x hx
          simp only [List.mem_cons] at hx
          rcases hx with rfl | hx
          · exact ⟨y.1, hy⟩
          · exact hK (w, kk) (List.mem_cons_self _ _) x hx
        · exact ihK (fun p hp => hK p (List.mem_cons_of_mem _ hp)) p hp
    exact gen (keys d m) ih

/-- **Exchangeability** (thm:nonzero): under a symmetric atom law, `W[Σ⁻ ≥ t] = W[Σ⁺ ≥ t]` over i.i.d. keys. -/
theorem exchangeable (d : List (Nat × Int)) (hs : SymLaw d) (m : Nat) (t : Int) :
    sumK (keys d m) (fun k => if t ≤ negSum k then 1 else 0) = sumK (keys d m) (fun k => if t ≤ posSum k then 1 else 0) := by
  rw [keys_sym d hs m]
  apply sumK_congr; intro k; rw [negSum_neg]

theorem wmass_neg (a b : Nat) (e : List Int) (P : Int → Bool) :
    wmass a b (negList e) P = wmass a b e (fun s => P (-s)) := by
  unfold wmass; rw [negList_length]
  apply sum_map_congr; intro msk _
  simp only [negList, maskSum_neg]

/-- Joint (key × selector) mass of an event on S (numerator over Wᵐ·bᵐ). -/
def jmass (a b : Nat) (d : List (Nat × Int)) (m : Nat) (P : Int → Bool) : Nat :=
  sumK (keys d m) (fun k => wmass a b k P)

/-- Under a symmetric atom law the unconditional S is symmetric: `J[P(S)] = J[P(−S)]`. -/
theorem jmass_sym (a b : Nat) (d : List (Nat × Int)) (hs : SymLaw d) (m : Nat) (P : Int → Bool) :
    jmass a b d m P = jmass a b d m (fun s => P (-s)) := by
  unfold jmass
  rw [keys_sym d hs m]
  apply sumK_congr; intro k; rw [wmass_neg]

/-- **lem:perkey, unconditional key law** (no symmetry): averaging the fixed-key identity over i.i.d. keys whose atoms lie
    in [−B, B], mB ≤ h. Numerator over 2·bᵐ·Wᵐ. -/
theorem perkey_uncond (q B : Int) (hq : 4 ≤ q) (a b : Nat) (d : List (Nat × Int)) (m : Nat)
    (hd : ∀ p ∈ d, -B ≤ p.2 ∧ p.2 ≤ B) (hm : (m : Int) * B ≤ h q) :
    sumK (keys d m) (fun k => DFRnum q a b k)
      = a2p q * jmass a b d m (fun s => decide (s = L q)) + 2 * jmass a b d m (fun s => decide (L q < s))
        + a2m q * jmass a b d m (fun s => decide (s = -L q)) + 2 * jmass a b d m (fun s => decide (s < -L q)) := by
  unfold jmass sumK
  simp only [← nat_sum_map_mul, ← sum_map_add]
  apply sum_map_congr; intro p hp
  have hlen := keys_length d m p hp
  have hval := keys_values d m p hp
  rw [perkey_fixed q B hq a b p.2 (fun x hx => by obtain ⟨w, hw⟩ := hval x hx; exact hd (w, x) hw) (by rw [hlen]; exact hm)]
  simp only [Nat.mul_add, Nat.mul_left_comm]

/-- **lem:perkey, unconditional, symmetric law**: `E_e DFR = (α₊+α₋)·Pr[S=L] + 2·Pr[S>L]` (numerators over 2·bᵐ·Wᵐ). -/
theorem perkey_uncond_sym (q B : Int) (hq : 4 ≤ q) (a b : Nat) (d : List (Nat × Int)) (m : Nat)
    (hd : ∀ p ∈ d, -B ≤ p.2 ∧ p.2 ≤ B) (hm : (m : Int) * B ≤ h q) (hs : SymLaw d) :
    sumK (keys d m) (fun k => DFRnum q a b k)
      = (a2p q + a2m q) * jmass a b d m (fun s => decide (s = L q)) + 4 * jmass a b d m (fun s => decide (L q < s)) := by
  rw [perkey_uncond q B hq a b d m hd hm]
  have e1 : jmass a b d m (fun s => decide (s = -L q)) = jmass a b d m (fun s => decide (s = L q)) := by
    rw [jmass_sym a b d hs m]; congr; funext s; simp only [decide_eq_decide]; omega
  have e2 : jmass a b d m (fun s => decide (s < -L q)) = jmass a b d m (fun s => decide (L q < s)) := by
    rw [jmass_sym a b d hs m]; congr; funext s; simp only [decide_eq_decide]; omega
  rw [e1, e2, Nat.add_mul]; omega

/-! ### Ternary noise: binomial mass -/

/-- Ternary atom law with weights `wn, w0, wp` on −1, 0, +1 (χ_p: wn = wp). -/
def tern (wn w0 wp : Nat) : List (Nat × Int) := [(wn, -1), (w0, 0), (wp, 1)]

theorem tern_sym (w w0 : Nat) : SymLaw (tern w w0 w) := by
  intro G; simp only [tern, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]
  simp only [Int.neg_neg, Int.neg_zero]; omega

/-- Key mass with Σ⁺ = j. -/
def pmass (d : List (Nat × Int)) (m j : Nat) : Nat := sumK (keys d m) (fun k => if posSum k = j then 1 else 0)

theorem pmass_tern_succ (wn w0 wp m j : Nat) :
    pmass (tern wn w0 wp) (m + 1) j
      = (wn + w0) * pmass (tern wn w0 wp) m j + wp * (if j = 0 then 0 else pmass (tern wn w0 wp) m (j - 1)) := by
  unfold pmass
  simp only [keys]
  rw [sumK_extend]
  generalize keys (tern wn w0 wp) m = K
  simp only [tern, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Nat.add_zero, posSum]
  have e1 : sumK K (fun k => if max (-1) 0 + posSum k = (j : Int) then 1 else 0)
      = sumK K (fun k => if posSum k = (j : Int) then 1 else 0) := by
    apply sumK_congr; intro k
    have h1 : max (-1 : Int) 0 + posSum k = posSum k := by omega
    rw [h1]
  have e2 : sumK K (fun k => if max 0 0 + posSum k = (j : Int) then 1 else 0)
      = sumK K (fun k => if posSum k = (j : Int) then 1 else 0) := by
    apply sumK_congr; intro k
    have h1 : max (0 : Int) 0 + posSum k = posSum k := by omega
    rw [h1]
  have e3 : sumK K (fun k => if max 1 0 + posSum k = (j : Int) then 1 else 0)
      = (if j = 0 then 0 else sumK K (fun k => if posSum k = ((j - 1 : Nat) : Int) then 1 else 0)) := by
    by_cases hj : j = 0
    · rw [if_pos hj]
      rw [sumK_congr _ _ (fun _ => 0) (fun k => by have := posSum_nonneg k; rw [if_neg (by omega)])]
      exact sumK_zero _
    · rw [if_neg hj]; apply sumK_congr; intro k
      have : (max 1 0 + posSum k = (j : Int)) ↔ (posSum k = ((j - 1 : Nat) : Int)) := by omega
      by_cases hc : posSum k = ((j - 1 : Nat) : Int)
      · rw [if_pos (this.mpr hc), if_pos hc]
      · rw [if_neg (fun h' => hc (this.mp h')), if_neg hc]
  rw [e1, e2, e3, Nat.add_mul]
  omega

/-- **Ternary binomial mass.** `W[Σ⁺ = j] = C(m,j)·wpʲ·(wn+w0)^{m−j}` for j ≤ m, and 0 for j > m. -/
theorem pmass_tern (wn w0 wp : Nat) (m : Nat) :
    ∀ j, pmass (tern wn w0 wp) m j = if j ≤ m then binom m j * wp ^ j * (wn + w0) ^ (m - j) else 0 := by
  induction m with
  | zero =>
    intro j
    show 1 * (if posSum [] = (j : Int) then 1 else 0) + 0 = _
    cases j with
    | zero => simp [posSum, binom_zero_right]
    | succ j => simp [posSum]; omega
  | succ m ih =>
    intro j
    rw [pmass_tern_succ, ih j]
    cases j with
    | zero =>
      simp only [Nat.zero_le, if_true, binom_zero_right, Nat.pow_zero, Nat.sub_zero, if_pos rfl, Nat.mul_zero, Nat.add_zero,
        Nat.one_mul, Nat.pow_succ]
      rw [Nat.mul_comm]
    | succ j =>
      simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel, ih j]
      rw [binom_succ_succ]
      by_cases h1 : j + 1 ≤ m
      · rw [if_pos h1, if_pos (by omega), if_pos (by omega)]
        have e : m + 1 - (j + 1) = (m - (j + 1)) + 1 := by omega
        have e' : m - j = (m - (j + 1)) + 1 := by omega
        rw [e, e']
        generalize binom m j = C0
        generalize binom m (j + 1) = C1
        generalize wn + w0 = R
        generalize m - (j + 1) = t
        simp only [Nat.pow_succ, Nat.add_mul, Nat.mul_add, Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
        omega
      · by_cases h2 : j = m
        · subst h2
          rw [if_neg (by omega), if_pos (Nat.le_refl _), if_pos (by omega), binom_eq_zero j (j + 1) (by omega)]
          simp [Nat.pow_succ, Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
        · rw [if_neg h1, if_neg (by omega), if_neg (by omega)]; simp

theorem posSum_le_length_tern (wn w0 wp m : Nat) : ∀ p ∈ keys (tern wn w0 wp) m, posSum p.2 ≤ m ∧ negSum p.2 ≤ m := by
  intro p hp
  have hv := keys_values _ m p hp
  have hl := keys_length _ m p hp
  have he : ∀ x ∈ p.2, -1 ≤ x ∧ x ≤ 1 := by
    intro x hx; obtain ⟨w, hw⟩ := hv x hx
    simp only [tern, List.mem_cons, List.mem_singleton, Prod.mk.injEq, List.not_mem_nil, or_false] at hw
    omega
  have h1 := posSum_le p.2 1 he; have h2 := negSum_le p.2 1 he
  rw [hl] at h1 h2; omega

/-- Splitting a tail event by the value of Σ⁺ (keys with Σ⁺ ≤ m). -/
theorem tail_eq_sum (wn w0 wp m : Nat) (t : Nat) :
    sumK (keys (tern wn w0 wp) m) (fun k => if (t : Int) ≤ posSum k then 1 else 0)
      = rsum (m + 1) (fun j => if t ≤ j then pmass (tern wn w0 wp) m j else 0) := by
  unfold pmass
  have key : ∀ k : List Int, 0 ≤ posSum k → posSum k ≤ m →
      (if (t : Int) ≤ posSum k then 1 else 0) = rsum (m + 1) (fun j => if t ≤ j then (if posSum k = (j : Int) then 1 else 0) else 0) := by
    intro k h0 hm
    have hsv : ((posSum k).toNat : Int) = posSum k := Int.toNat_of_nonneg h0
    rw [rsum_congr (m + 1) _ (fun j => if j = (posSum k).toNat then (if t ≤ j then 1 else 0) else 0)]
    · rw [rsum_ind]
      rw [if_pos (show (posSum k).toNat < m + 1 by omega)]
      by_cases c : t ≤ (posSum k).toNat
      · have c' : (t : Int) ≤ posSum k := by omega
        simp only [c, c', if_true]
      · have c' : ¬ ((t : Int) ≤ posSum k) := by omega
        simp only [c, c', if_false]
    · intro j _
      by_cases c1 : j = (posSum k).toNat
      · rw [if_pos c1]; by_cases c2 : t ≤ j
        · rw [if_pos c2, if_pos c2, if_pos (by omega)]
        · rw [if_neg c2, if_neg c2]
      · rw [if_neg c1]; by_cases c2 : t ≤ j
        · rw [if_pos c2, if_neg (by omega)]
        · rw [if_neg c2]
  -- move the finite sum outside
  have hs : sumK (keys (tern wn w0 wp) m) (fun k => if (t : Int) ≤ posSum k then 1 else 0)
      = sumK (keys (tern wn w0 wp) m) (fun k => rsum (m + 1) (fun j => if t ≤ j then (if posSum k = (j : Int) then 1 else 0) else 0)) := by
    unfold sumK; apply sum_map_congr; intro p hp
    have := posSum_le_length_tern wn w0 wp m p hp
    dsimp only
    rw [key p.2 (posSum_nonneg _) this.1]
  rw [hs]
  have swap : ∀ (K : List (Nat × List Int)) (n : Nat) (g : Nat → List Int → Nat),
      sumK K (fun k => rsum n (fun j => g j k)) = rsum n (fun j => sumK K (g j)) := by
    intro K n g; induction n with
    | zero => simp only [rsum]; exact sumK_zero K
    | succ n ihn => simp only [rsum]; rw [sumK_add, ihn]
  rw [swap]
  apply rsum_congr; intro j _
  by_cases hj : t ≤ j
  · simp only [hj, if_true]
  · simp only [hj, if_false]; exact sumK_zero _

/-- **thm:nonzero, ternary law** (χ with wn = wp): for q ≥ 4, 0 < a < b and m < L + L₋ (branch disjointness),
    `W[D] = Σ_{j≥L} C(m,j)wpʲ(wp+w0)^{m−j} + Σ_{j≥L₋} C(m,j)wpʲ(wp+w0)^{m−j}`, i.e.
    `Pr[D] = Pr[Bin(m,p/2) ≥ L] + Pr[Bin(m,p/2) ≥ L₋]`. -/
theorem nonzero_ternary (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (w w0 m : Nat)
    (hdis : (m : Int) < L q + Lm q) :
    sumK (keys (tern w w0 w) m) (fun k => if 0 < DFRnum q a b k then 1 else 0)
      = rsum (m + 1) (fun j => if (L q).toNat ≤ j then binom m j * w ^ j * (w + w0) ^ (m - j) else 0)
        + rsum (m + 1) (fun j => if (Lm q).toNat ≤ j then binom m j * w ^ j * (w + w0) ^ (m - j) else 0) := by
  have hL := L_pos q hq; have hLm := L_le_Lm q; have hh := L_le_h q hq
  have hLc : ((L q).toNat : Int) = L q := Int.toNat_of_nonneg (by omega)
  have hLmc : ((Lm q).toNat : Int) = Lm q := Int.toNat_of_nonneg (by omega)
  -- per key: D ⇔ Σ⁺ ≥ L or Σ⁻ ≥ L₋ (raw = centred for entries in {−1,0,1}), and not both
  have perkey : ∀ p ∈ keys (tern w w0 w) m, (if 0 < DFRnum q a b p.2 then 1 else 0)
      = (if (((L q).toNat : Nat) : Int) ≤ posSum p.2 then 1 else 0) + (if (((Lm q).toNat : Nat) : Int) ≤ negSum p.2 then 1 else 0) := by
    intro p hp
    have hv := keys_values _ m p hp
    have hl := keys_length _ m p hp
    have he : ∀ x ∈ p.2, -1 ≤ x ∧ x ≤ 1 := by
      intro x hx; obtain ⟨w', hw⟩ := hv x hx
      simp only [tern, List.mem_cons, List.mem_singleton, Prod.mk.injEq, List.not_mem_nil, or_false] at hw
      omega
    have hT := T1M_small q 1 hq (by unfold h; omega) a b ha hab p.2 he
    have hd := branch_disjoint q 1 p.2 he (by rw [hl]; omega)
    rw [hLc, hLmc]
    by_cases c1 : L q ≤ posSum p.2
    · rw [if_pos (hT.mpr (Or.inl c1)), if_pos c1, if_neg (fun h' => hd ⟨c1, h'⟩)]
    · by_cases c2 : Lm q ≤ negSum p.2
      · rw [if_pos (hT.mpr (Or.inr c2)), if_neg c1, if_pos c2]
      · rw [if_neg (fun h' => by rcases hT.mp h' with h'' | h'' <;> contradiction), if_neg c1, if_neg c2]
  have hs : sumK (keys (tern w w0 w) m) (fun k => if 0 < DFRnum q a b k then 1 else 0)
      = sumK (keys (tern w w0 w) m) (fun k => (if (((L q).toNat : Nat) : Int) ≤ posSum k then 1 else 0)
          + (if (((Lm q).toNat : Nat) : Int) ≤ negSum k then 1 else 0)) := by
    unfold sumK; apply sum_map_congr; intro p hp; dsimp only; rw [perkey p hp]
  rw [hs, sumK_add, exchangeable (tern w w0 w) (tern_sym w w0) m, tail_eq_sum, tail_eq_sum]
  congr 1 <;> (apply rsum_congr; intro j hj; split <;> simp [pmass_tern w w0 w m j, show j ≤ m by omega, Nat.add_comm])

/-- **q = 8, m = 4 overlap counterexample** (χ uniform on {±1}): every key fails (W[D] = 2⁴ = Wᵐ), while the disjoint-sum
    formula gives 11 + 11 = 22, i.e. Pr = 22/16 = 11/8. Here mB = 4 = L + L₋, so branch disjointness fails. -/
theorem overlap_counterexample_q8 :
    sumK (keys (tern 1 0 1) 4) (fun k => if 0 < DFRnum 8 1 2 k then 1 else 0) = 16
      ∧ sumK (keys (tern 1 0 1) 4) (fun k => if L 8 ≤ posSum k then 1 else 0) = 11
      ∧ sumK (keys (tern 1 0 1) 4) (fun k => if Lm 8 ≤ negSum k then 1 else 0) = 11
      ∧ total (tern 1 0 1) ^ 4 = 16 ∧ L 8 + Lm 8 = 4 := by decide

end Phase30
