/-
Phase 30.26 (part B): prop:H — exact ternary per-key law via H(z), finite natural weights (ρ = a/b, 0 < a < b).

`Hco a b P N j = [zʲ] (a + (b−a)z)^P ((b−a) + az)^N` is defined independently, as an iterated Cauchy product with linear
factors (it is NOT defined from DFR). For a ternary key e (entries in {−1,0,1}) with P = #(+1), N = #(−1), Z = #0:
  * `cnt_dist`: the selector mass of masks with U = j, where U = #omitted(+1) + #selected(−1), is b^Z · Hco a b P N j
    (zero coordinates cancel: each contributes the factor a + (b−a) = b); symmetrically for the negative branch.
  * `propH_pos`, `propH_neg`, `propH_zero`: with m ≤ h and m < L + L₋ (exactly as revision 3),
      positive branch P ≥ L:  DFRnum = b^Z (2α₊ · Hco(P−L) + 2 Σ_{j<P−L} Hco(j))           (H = H_{P,N})
      negative branch N ≥ L₋: DFRnum = b^Z (2α₋ · Hco(N−L) + 2 Σ_{j<N−L} Hco(j))           (H = H_{N,P}; α₋ = 0 when q ≡ 1)
      otherwise DFRnum = 0;  DFR(e) = DFRnum / (2bᵐ).
  * `Hco_half`: at a = 1, b = 2 (ρ = ½), Hco = C(P+N, j); `propH_half_q2_pos/neg`: for q ≡ 2 (mod 4),
      Y_m = 2ᵐ·DFR(e) = DFRnum/2 = 2^Z Σ_{i=0}^{Δ−J} C(m−Z, i)  (Δ = m − L, J = m − P, resp. m − N).
  * `propH_counterexample_q8`: q = 8, m = 2, e = (1,1), ρ = ½: Y = DFRnum/2 = 1/2 (α₊ = ½), the unweighted formula gives 1.
-/
import Phase30Formal.PerKey

namespace Phase30

/-! ### H(z) coefficients -/

/-- `[zʲ] ((b−a) + az)^N` (the P = 0 column), by the product recursion. -/
def H0 (a b : Nat) : Nat → Nat → Nat
  | 0, j => if j = 0 then 1 else 0
  | N + 1, j => (b - a) * H0 a b N j + a * (if j = 0 then 0 else H0 a b N (j - 1))

/-- `[zʲ] (a + (b−a)z)^P ((b−a) + az)^N` by the product recursion (first the N factors, then the P factors). -/
def Hco (a b : Nat) : Nat → Nat → Nat → Nat
  | 0, N, j => H0 a b N j
  | P + 1, N, j => a * Hco a b P N j + (b - a) * (if j = 0 then 0 else Hco a b P N (j - 1))

/-- The N-recursion holds for every P (the two kinds of factors commute). -/
theorem Hco_N_succ (a b : Nat) (N : Nat) : ∀ P j,
    Hco a b P (N + 1) j = (b - a) * Hco a b P N j + a * (if j = 0 then 0 else Hco a b P N (j - 1)) := by
  intro P
  induction P with
  | zero => intro j; rfl
  | succ P ih =>
    intro j
    show a * Hco a b P (N + 1) j + (b - a) * (if j = 0 then 0 else Hco a b P (N + 1) (j - 1))
      = (b - a) * (a * Hco a b P N j + (b - a) * (if j = 0 then 0 else Hco a b P N (j - 1)))
        + a * (if j = 0 then 0 else (a * Hco a b P N (j - 1) + (b - a) * (if j - 1 = 0 then 0 else Hco a b P N (j - 1 - 1))))
    rw [ih j]
    cases j with
    | zero => simp; rw [Nat.mul_left_comm]
    | succ j =>
      simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]
      rw [ih j]
      generalize Hco a b P N (j + 1) = X; generalize Hco a b P N j = Y
      generalize (if j = 0 then 0 else Hco a b P N (j - 1)) = Z
      simp only [Nat.mul_add, Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
      omega

/-! ### Counting U over masks -/

/-- Contribution of one coordinate x with selector bit t to U_σ. -/
def cval (σ x : Int) (t : Bool) : Nat := (if x = σ ∧ t = false then 1 else 0) + (if x = -σ ∧ t = true then 1 else 0)

/-- `U_σ(e, r)` = #{i : e_i = σ, r_i = 0} + #{i : e_i = −σ, r_i = 1}. -/
def cntU (σ : Int) : List Int → List Bool → Nat
  | x :: xs, t :: ts => cval σ x t + cntU σ xs ts
  | _, _ => 0

def Tern (e : List Int) : Prop := ∀ x ∈ e, x = -1 ∨ x = 0 ∨ x = 1

/-- Shifting an indicator sum by one. -/
theorem sum_shift (l : List (List Bool)) (w : List Bool → Nat) (c : List Bool → Nat) (j : Nat) :
    (l.map (fun m => w m * (if 1 + c m = j then 1 else 0))).sum
      = if j = 0 then 0 else (l.map (fun m => w m * (if c m = j - 1 then 1 else 0))).sum := by
  cases j with
  | zero =>
    simp only [if_true]
    rw [sum_map_congr l _ (fun _ => 0) (fun m _ => by rw [if_neg (by omega), Nat.mul_zero]), sum_map_zero]
  | succ j =>
    simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]
    apply sum_map_congr; intro m _
    by_cases hc : c m = j
    · rw [if_pos (by omega), if_pos hc]
    · rw [if_neg (by omega), if_neg hc]

theorem sum_zero_shift (l : List (List Bool)) (w : List Bool → Nat) (c : List Bool → Nat) (j : Nat) :
    (l.map (fun m => w m * (if 0 + c m = j then 1 else 0))).sum = (l.map (fun m => w m * (if c m = j then 1 else 0))).sum := by
  apply sum_map_congr; intro m _; simp

theorem cnt_cons (a b : Nat) (σ x : Int) (xs : List Int) (j : Nat) :
    ((allMasks (xs.length + 1)).map (fun msk => weight a b msk * (if cntU σ (x :: xs) msk = j then 1 else 0))).sum
      = a * ((allMasks xs.length).map (fun m => weight a b m * (if cval σ x true + cntU σ xs m = j then 1 else 0))).sum
        + (b - a) * ((allMasks xs.length).map (fun m => weight a b m * (if cval σ x false + cntU σ xs m = j then 1 else 0))).sum := by
  simp only [allMasks, List.map_append, List.map_map, nat_sum_append, Function.comp_def]
  rw [← nat_sum_map_mul, ← nat_sum_map_mul]
  congr 1 <;> (apply sum_map_congr; intro m _; simp only [weight, cntU, Nat.mul_assoc])

/-- **Count distribution.** For a ternary key and σ = ±1, the selector mass of {U_σ = j} is `b^Z · Hco(#σ, #(−σ), j)`;
    zero coordinates contribute the factor b = a + (b − a) (they cancel after normalisation by bᵐ). -/
theorem cnt_dist (a b : Nat) (hab : a ≤ b) (σ : Int) (hσ : σ = 1 ∨ σ = -1) (e : List Int) (he : Tern e) :
    ∀ j, ((allMasks e.length).map (fun msk => weight a b msk * (if cntU σ e msk = j then 1 else 0))).sum
      = b ^ (e.count 0) * Hco a b (e.count σ) (e.count (-σ)) j := by
  induction e with
  | nil => intro j; cases j <;> simp [allMasks, weight, cntU, Hco, H0]
  | cons x xs ih =>
    have hxs : Tern xs := fun y hy => he y (List.mem_cons_of_mem _ hy)
    have hx := he x (List.mem_cons_self _ _)
    have IH := ih hxs
    intro j
    rw [List.length_cons, cnt_cons]
    -- the three possible kinds of coordinate
    have selfcase : cval σ σ true = 0 ∧ cval σ σ false = 1 := by rcases hσ with rfl | rfl <;> decide
    have oppcase : cval σ (-σ) true = 1 ∧ cval σ (-σ) false = 0 := by rcases hσ with rfl | rfl <;> decide
    have zerocase : cval σ 0 true = 0 ∧ cval σ 0 false = 0 := by rcases hσ with rfl | rfl <;> decide
    have hne : σ ≠ -σ := by rcases hσ with rfl | rfl <;> decide
    have hs0 : σ ≠ 0 := by rcases hσ with rfl | rfl <;> decide
    have hx' : x = σ ∨ x = -σ ∨ x = 0 := by rcases hσ with rfl | rfl <;> omega
    rcases hx' with rfl | rfl | rfl
    · -- x = σ : omitted adds 1
      rw [selfcase.1, selfcase.2, sum_zero_shift, sum_shift, IH j]
      have c1 : List.count x (x :: xs) = List.count x xs + 1 := by simp
      have c2 : List.count (-x) (x :: xs) = List.count (-x) xs := by simp [List.count_cons]; intro h; exact hne (by omega)
      have c3 : List.count 0 (x :: xs) = List.count 0 xs := by simp [List.count_cons]; intro h; exact hs0 (by omega)
      rw [c1, c2, c3]
      show _ = b ^ List.count 0 xs * (a * Hco a b (List.count x xs) (List.count (-x) xs) j
        + (b - a) * (if j = 0 then 0 else Hco a b (List.count x xs) (List.count (-x) xs) (j - 1)))
      cases j with
      | zero => simp <;> ac_rfl
      | succ j => simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]; rw [IH j]; simp only [Nat.mul_add, Nat.mul_left_comm]
    · -- x = −σ : selected adds 1
      rw [oppcase.1, oppcase.2, sum_shift, sum_zero_shift, IH j]
      have c1 : List.count σ (-σ :: xs) = List.count σ xs := by simp [List.count_cons]; intro h; exact hne (by omega)
      have c2 : List.count (-σ) (-σ :: xs) = List.count (-σ) xs + 1 := by simp
      have c3 : List.count 0 (-σ :: xs) = List.count 0 xs := by
        simp [List.count_cons]; intro h; exact hs0 (by omega)
      rw [c1, c2, c3, Hco_N_succ]
      cases j with
      | zero => simp; rw [Nat.mul_left_comm]
      | succ j =>
        simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]; rw [IH j]
        simp only [Nat.mul_add, Nat.mul_left_comm]; omega
    · -- x = 0 : factor b
      rw [zerocase.1, zerocase.2, sum_zero_shift, IH j]
      have c1 : List.count σ (0 :: xs) = List.count σ xs := by simp [List.count_cons]; intro h; exact hs0 (by omega)
      have c2 : List.count (-σ) (0 :: xs) = List.count (-σ) xs := by
        simp [List.count_cons]; intro h; exact hs0 (by omega)
      have c3 : List.count 0 (0 :: xs) = List.count 0 xs + 1 := by simp
      rw [c1, c2, c3, Nat.pow_succ, ← Nat.add_mul, Nat.add_sub_cancel' hab]
      simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]

/-! ### S in terms of the counts -/

theorem maskSum_tern (σ : Int) (hσ : σ = 1 ∨ σ = -1) (e : List Int) (he : Tern e) :
    ∀ msk : List Bool, msk.length = e.length → maskSum e msk = σ * ((e.count σ : Int) - cntU σ e msk) := by
  induction e with
  | nil => intro msk _; simp [maskSum, cntU]
  | cons x xs ih =>
    intro msk hl
    cases msk with
    | nil => simp at hl
    | cons t ts =>
      have hxs : Tern xs := fun y hy => he y (List.mem_cons_of_mem _ hy)
      have hx := he x (List.mem_cons_self _ _)
      have IH := ih hxs ts (by simpa using hl)
      simp only [maskSum, cntU, List.count_cons]
      rw [IH]
      rcases hσ with rfl | rfl <;> rcases hx with rfl | rfl | rfl <;> cases t <;>
        simp [cval] <;> omega

theorem posSum_tern (e : List Int) (he : Tern e) : posSum e = e.count 1 ∧ negSum e = e.count (-1) := by
  induction e with
  | nil => simp [posSum, negSum]
  | cons x xs ih =>
    have IH := ih (fun y hy => he y (List.mem_cons_of_mem _ hy))
    have hx := he x (List.mem_cons_self _ _)
    simp only [posSum, negSum, List.count_cons]
    rcases hx with rfl | rfl | rfl <;> simp <;> omega

theorem count_tern (e : List Int) (he : Tern e) : e.count 1 + e.count (-1) + e.count 0 = e.length := by
  induction e with
  | nil => rfl
  | cons x xs ih =>
    have IH := ih (fun y hy => he y (List.mem_cons_of_mem _ hy))
    have hx := he x (List.mem_cons_self _ _)
    simp only [List.count_cons, List.length_cons]
    rcases hx with rfl | rfl | rfl <;> simp <;> omega

theorem Tern_bound (e : List Int) (he : Tern e) : ∀ x ∈ e, -1 ≤ x ∧ x ≤ 1 := by
  intro x hx; rcases he x hx with h | h | h <;> omega

theorem a2m_zero_of_Lm (q : Int) (h1 : Lm q = L q + 1) : a2m q = 0 := by
  have := Lm_spec q; unfold a2m; rcases this with ⟨h2, _⟩ | ⟨_, h3⟩
  · rw [if_neg (by omega), if_pos h2]
  · omega

/-- Swap a finite list sum and an `rsum`. -/
theorem list_rsum_swap {α : Type} (l : List α) (n : Nat) (f : Nat → α → Nat) :
    (l.map (fun x => rsum n (fun j => f j x))).sum = rsum n (fun j => (l.map (f j)).sum) := by
  induction n with
  | zero => simp only [rsum]; exact sum_map_zero l
  | succ n ih => simp only [rsum]; rw [sum_map_add, ih]

theorem ind_lt_rsum (c T : Nat) : (if c < T then 1 else 0) = rsum T (fun j => if c = j then 1 else 0) := by
  rw [rsum_congr T _ (fun j => if j = c then 1 else 0) (fun j _ => by by_cases h : c = j <;> simp [h, eq_comm])]
  rw [rsum_ind]

/-- Shared final step: from a pointwise endpoint/tail form to the H-coefficient formula. -/
theorem branch_sum (a b : Nat) (hab : a ≤ b) (σ : Int) (hσ : σ = 1 ∨ σ = -1) (e : List Int) (he : Tern e)
    (α T : Nat) (F : List Bool → Nat)
    (hpt : ∀ msk ∈ allMasks e.length, F msk = α * (if cntU σ e msk = T then 1 else 0) + 2 * (if cntU σ e msk < T then 1 else 0)) :
    ((allMasks e.length).map (fun msk => weight a b msk * F msk)).sum
      = b ^ (e.count 0) * (α * Hco a b (e.count σ) (e.count (-σ)) T + 2 * rsum T (Hco a b (e.count σ) (e.count (-σ)))) := by
  rw [sum_map_congr _ _ (fun msk => α * (weight a b msk * (if cntU σ e msk = T then 1 else 0))
        + 2 * rsum T (fun j => weight a b msk * (if cntU σ e msk = j then 1 else 0)))]
  · rw [sum_map_add, nat_sum_map_mul, nat_sum_map_mul, list_rsum_swap, cnt_dist a b hab σ hσ e he T]
    rw [rsum_congr T _ (fun j => b ^ (e.count 0) * Hco a b (e.count σ) (e.count (-σ)) j)
          (fun j _ => cnt_dist a b hab σ hσ e he j), rsum_mul_left]
    simp only [Nat.mul_add, Nat.mul_left_comm]
  · intro msk hm
    rw [hpt msk hm, ind_lt_rsum, rsum_mul_left T (weight a b msk) (fun j => if cntU σ e msk = j then 1 else 0)]
    simp only [Nat.mul_add, Nat.mul_left_comm]

/-! ### prop:H — the three branches -/

/-- **prop:H, positive branch.** q ≥ 4, 0 < a < b, ternary e, m ≤ h, m < L + L₋, P ≥ L:
    `DFRnum = b^Z · (2α₊·[z^{P−L}]H_{P,N} + 2·Σ_{j<P−L}[zʲ]H_{P,N})`. -/
theorem propH_pos (q : Int) (hq : 4 ≤ q) (a b : Nat) (_ha : 0 < a) (hab : a < b) (e : List Int) (he : Tern e)
    (hmh : (e.length : Int) ≤ h q) (hdis : (e.length : Int) < L q + Lm q) (hP : L q ≤ (e.count 1 : Int)) :
    DFRnum q a b e = b ^ (e.count 0) * (a2p q * Hco a b (e.count 1) (e.count (-1)) (e.count 1 - (L q).toNat)
      + 2 * rsum (e.count 1 - (L q).toNat) (Hco a b (e.count 1) (e.count (-1)))) := by
  have hL := L_pos q hq; have hLm := L_le_Lm q
  have hLc : ((L q).toNat : Int) = L q := Int.toNat_of_nonneg (by omega)
  have hps := posSum_tern e he
  have hct := count_tern e he
  unfold DFRnum
  apply branch_sum a b (by omega) 1 (Or.inl rfl) e he (a2p q) (e.count 1 - (L q).toNat)
  intro msk hm
  have hl := length_of_mem_allMasks _ _ hm
  have hS := maskSum_tern 1 (Or.inl rfl) e he msk hl
  have hb := maskSum_bounds e msk
  rw [hps.1, hps.2] at hb
  rw [f2_four q _ hq (by omega) (by omega)]
  rw [hS]
  generalize cntU 1 e msk = c at *
  have hneg : a2m q * (if (1 : Int) * ((e.count 1 : Int) - c) = -L q then 1 else 0) = 0 := by
    by_cases hc : (1 : Int) * ((e.count 1 : Int) - c) = -L q
    · rw [if_pos hc, a2m_zero_of_Lm q (by have := Lm_spec q; omega)]
    · rw [if_neg hc, Nat.mul_zero]
  rw [hneg, if_neg (show ¬ ((1 : Int) * ((e.count 1 : Int) - c) < -L q) by omega)]
  by_cases c1 : c = e.count 1 - (L q).toNat
  · rw [if_pos (show (1 : Int) * ((e.count 1 : Int) - c) = L q by omega), if_neg (by omega), if_pos c1, if_neg (by omega)]
  · rw [if_neg (show ¬ ((1 : Int) * ((e.count 1 : Int) - c) = L q) by omega), if_neg c1]
    by_cases c2 : c < e.count 1 - (L q).toNat
    · rw [if_pos (by omega), if_pos c2]
    · rw [if_neg (by omega), if_neg c2]

/-- **prop:H, negative branch.** Same hypotheses with N ≥ L₋: `DFRnum = b^Z · (2α₋·[z^{N−L}]H_{N,P} + 2·Σ_{j<N−L}[zʲ]H_{N,P})`;
    for q ≡ 1 (mod 4), 2α₋ = 0, the threshold is L + 1 = L₋ with weight 1, as in revision 3. -/
theorem propH_neg (q : Int) (hq : 4 ≤ q) (a b : Nat) (_ha : 0 < a) (hab : a < b) (e : List Int) (he : Tern e)
    (hmh : (e.length : Int) ≤ h q) (hdis : (e.length : Int) < L q + Lm q) (hN : Lm q ≤ (e.count (-1) : Int)) :
    DFRnum q a b e = b ^ (e.count 0) * (a2m q * Hco a b (e.count (-1)) (e.count 1) (e.count (-1) - (L q).toNat)
      + 2 * rsum (e.count (-1) - (L q).toNat) (Hco a b (e.count (-1)) (e.count 1))) := by
  have hL := L_pos q hq; have hLm := L_le_Lm q
  have hLc : ((L q).toNat : Int) = L q := Int.toNat_of_nonneg (by omega)
  have hps := posSum_tern e he
  have hct := count_tern e he
  have hnn : (-(-1) : Int) = 1 := by decide
  unfold DFRnum
  have := branch_sum a b (by omega) (-1) (Or.inr rfl) e he (a2m q) (e.count (-1) - (L q).toNat)
    (fun msk => f2 q (maskSum e msk)) ?_
  · rw [hnn] at this; exact this
  intro msk hm
  dsimp only
  have hl := length_of_mem_allMasks _ _ hm
  have hS := maskSum_tern (-1) (Or.inr rfl) e he msk hl
  have hb := maskSum_bounds e msk
  rw [hps.1, hps.2] at hb
  rw [f2_four q _ hq (by omega) (by omega)]
  rw [hS]
  generalize cntU (-1) e msk = c at *
  rw [if_neg (show ¬ ((-1 : Int) * ((e.count (-1) : Int) - c) = L q) by omega),
      if_neg (show ¬ (L q < (-1 : Int) * ((e.count (-1) : Int) - c)) by omega)]
  by_cases c1 : c = e.count (-1) - (L q).toNat
  · rw [if_pos (show (-1 : Int) * ((e.count (-1) : Int) - c) = -L q by omega),
        if_neg (show ¬ ((-1 : Int) * ((e.count (-1) : Int) - c) < -L q) by omega), if_pos c1, if_neg (by omega)]
    simp
  · rw [if_neg (show ¬ ((-1 : Int) * ((e.count (-1) : Int) - c) = -L q) by omega), if_neg c1]
    by_cases c2 : c < e.count (-1) - (L q).toNat
    · rw [if_pos (show (-1 : Int) * ((e.count (-1) : Int) - c) < -L q by omega), if_pos c2]; simp
    · rw [if_neg (show ¬ ((-1 : Int) * ((e.count (-1) : Int) - c) < -L q) by omega), if_neg c2]; simp

/-- **prop:H, zero branch.** If P < L and N < L₋, DFR(e) = 0 (any m; m = 0 included). -/
theorem propH_zero (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) (he : Tern e)
    (hP : (e.count 1 : Int) < L q) (hN : (e.count (-1) : Int) < Lm q) : DFRnum q a b e = 0 := by
  have hps := posSum_tern e he
  have hT := T1M_small q 1 hq (by unfold h; omega) a b ha hab e (Tern_bound e he)
  have : ¬ (0 < DFRnum q a b e) := fun h' => by rcases hT.mp h' with h'' | h'' <;> omega
  omega

/-! ### ρ = ½ and the printed binomial formula (q ≡ 2 mod 4) -/

theorem H0_half (N : Nat) : ∀ j, H0 1 2 N j = binom N j := by
  induction N with
  | zero => intro j; cases j <;> rfl
  | succ N ih =>
    intro j
    show (2 - 1) * H0 1 2 N j + 1 * (if j = 0 then 0 else H0 1 2 N (j - 1)) = binom (N + 1) j
    cases j with
    | zero => simp [ih, binom_zero_right]
    | succ j => simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel, ih, binom_succ_succ]; omega

/-- At ρ = ½ (a = 1, b = 2): `[zʲ](1+z)^{P+N} = C(P+N, j)`. -/
theorem Hco_half (P N : Nat) : ∀ j, Hco 1 2 P N j = binom (P + N) j := by
  induction P with
  | zero => intro j; show H0 1 2 N j = _; rw [H0_half, Nat.zero_add]
  | succ P ih =>
    intro j
    show 1 * Hco 1 2 P N j + (2 - 1) * (if j = 0 then 0 else Hco 1 2 P N (j - 1)) = binom (P + 1 + N) j
    rw [show P + 1 + N = (P + N) + 1 by omega]
    cases j with
    | zero => simp [ih, binom_zero_right]
    | succ j => simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel, ih, binom_succ_succ]; omega

/-- `P − L = Δ − J` with Δ = m − L and J = m − P (for L ≤ P ≤ m). -/
theorem delta_minus_J (m P Lnat : Nat) (h1 : Lnat ≤ P) (h2 : P ≤ m) : P - Lnat = (m - Lnat) - (m - P) := by omega

/-- **Printed formula, positive branch** (ρ = ½, q ≡ 2 mod 4, m ≤ h, m < L + L₋, P ≥ L):
    `Y_m = 2ᵐ·DFR(e) = DFRnum/2 = 2^Z · Σ_{i=0}^{P−L} C(m−Z, i)`, and P − L = Δ − J. -/
theorem propH_half_q2_pos (q : Int) (hq : 4 ≤ q) (hq2 : q % 4 = 2) (e : List Int) (he : Tern e)
    (hmh : (e.length : Int) ≤ h q) (hdis : (e.length : Int) < L q + Lm q) (hP : L q ≤ (e.count 1 : Int)) :
    DFRnum q 1 2 e = 2 * (2 ^ (e.count 0) * rsum (e.count 1 - (L q).toNat + 1) (fun i => binom (e.length - e.count 0) i)) := by
  rw [propH_pos q hq 1 2 (by decide) (by decide) e he hmh hdis hP]
  have hct := count_tern e he
  have ha2 : a2p q = 2 := by unfold a2p; rw [if_pos hq2]
  rw [ha2]
  have hPN : e.count 1 + e.count (-1) = e.length - e.count 0 := by omega
  have hr : rsum (e.count 1 - (L q).toNat) (Hco 1 2 (e.count 1) (e.count (-1)))
      = rsum (e.count 1 - (L q).toNat) (fun i => binom (e.length - e.count 0) i) :=
    rsum_congr _ _ _ (fun j _ => by rw [Hco_half, hPN])
  rw [hr, Hco_half, hPN]
  show _ = 2 * (2 ^ (e.count 0) * (rsum (e.count 1 - (L q).toNat) (fun i => binom (e.length - e.count 0) i)
    + binom (e.length - e.count 0) (e.count 1 - (L q).toNat)))
  generalize rsum (List.count 1 e - (L q).toNat) (fun i => binom (e.length - List.count 0 e) i) = R
  generalize binom (e.length - List.count 0 e) (List.count 1 e - (L q).toNat) = C
  generalize 2 ^ List.count 0 e = X
  rw [Nat.mul_add, Nat.mul_add, Nat.mul_add, Nat.mul_left_comm X 2 C, Nat.mul_left_comm X 2 R, Nat.add_comm]

/-- **Printed formula, negative branch** (ρ = ½, q ≡ 2 mod 4): `Y_m = 2^Z · Σ_{i=0}^{N−L} C(m−Z, i)`. -/
theorem propH_half_q2_neg (q : Int) (hq : 4 ≤ q) (hq2 : q % 4 = 2) (e : List Int) (he : Tern e)
    (hmh : (e.length : Int) ≤ h q) (hdis : (e.length : Int) < L q + Lm q) (hN : Lm q ≤ (e.count (-1) : Int)) :
    DFRnum q 1 2 e = 2 * (2 ^ (e.count 0) * rsum (e.count (-1) - (L q).toNat + 1) (fun i => binom (e.length - e.count 0) i)) := by
  rw [propH_neg q hq 1 2 (by decide) (by decide) e he hmh hdis hN]
  have hct := count_tern e he
  have ha2 : a2m q = 2 := by unfold a2m; rw [if_neg (by omega), if_neg (by omega)]
  rw [ha2]
  have hPN : e.count (-1) + e.count 1 = e.length - e.count 0 := by omega
  have hr : rsum (e.count (-1) - (L q).toNat) (Hco 1 2 (e.count (-1)) (e.count 1))
      = rsum (e.count (-1) - (L q).toNat) (fun i => binom (e.length - e.count 0) i) :=
    rsum_congr _ _ _ (fun j _ => by rw [Hco_half, hPN])
  rw [hr, Hco_half, hPN]
  show _ = 2 * (2 ^ (e.count 0) * (rsum (e.count (-1) - (L q).toNat) (fun i => binom (e.length - e.count 0) i)
    + binom (e.length - e.count 0) (e.count (-1) - (L q).toNat)))
  generalize rsum (List.count (-1) e - (L q).toNat) (fun i => binom (e.length - List.count 0 e) i) = R
  generalize binom (e.length - List.count 0 e) (List.count (-1) e - (L q).toNat) = C
  generalize 2 ^ List.count 0 e = X
  rw [Nat.mul_add, Nat.mul_add, Nat.mul_add, Nat.mul_left_comm X 2 C, Nat.mul_left_comm X 2 R, Nat.add_comm]

/-- **Counterexample** q = 8 (α₊ = ½), m = 2, e = (1,1), ρ = ½, Δ = 0: the exact Y = DFRnum/2 = 1/2 (DFRnum = 1), as given by
    `propH_pos` with the endpoint weight 2α₊ = 1, whereas the unweighted printed formula gives Y = 1 (numerator 2). -/
theorem propH_counterexample_q8 :
    DFRnum 8 1 2 [1, 1] = 1 ∧ a2p 8 = 1 ∧ L 8 = 2 ∧ h 8 = 4 ∧ Lm 8 = 2
      ∧ 2 ^ 0 * (a2p 8 * Hco 1 2 2 0 0 + 2 * rsum 0 (Hco 1 2 2 0)) = 1
      ∧ 2 * (2 ^ 0 * rsum (2 - 2 + 1) (fun i => binom 2 i)) = 2 := by decide

end Phase30
