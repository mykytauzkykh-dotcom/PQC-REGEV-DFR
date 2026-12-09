/-
Phase 30.28 (part B): T5 = thm:generalB and P5' = prop:weak of revision 3, finite parts (natural weights).
General bounded noise: key entries in [−B, B], B ≥ 2, mB = L + Δ, W_m = DFR/ρ^m (scaling differs from T4).
Nothing here uses the ternary law; the atom law is an arbitrary weight list (absent support = zero weight), so every
statement below also holds under the weaker support hypothesis of P5' (only χ(B), χ(B−1) > 0 are used for positivity).

  * Patterns: `nonB B k` (coordinates ≠ B), t = its length, deficit δ = `defi B k` = Σ (B − max(x,0)).
    `deficit_ge_one`, `deficit_eq_one_iff`: every non-B coordinate has deficit ≥ 1, = 1 iff it equals B−1 (B ≥ 2);
    `t_le_defi`; `posSum_add_defi`: Σ⁺ + δ = mB; `posD_iff`: Σ⁺ ≥ L ⇔ δ ≤ Δ; `D_iff_budget`: D ⇔ δ⁺ ≤ Δ ∨ δ⁻ + (L₋ − L) ≤ Δ
    (negative budget Δ−1 when α₋ = 0, written without Nat underflow).
  * Correction A2 (`a2_le`, `a2_eq_iff`, `a2_counterexample`) and the exponent analysis for integer orders j
    (`expo_le`, `expo_lt_max_iff` (j < B), `expo_crit_max_iff` (j = B), `expo_super_max_iff` (j > B), `expo_mirror_lt`).
  * Block decomposition of the selector sum by the number of unselected copies of a value (`selSum_block`), the positive-branch
    part DFRpos and its decomposition by the number k of omitted B coordinates (`DFRpos_decomp`), vanishing above
    ⌊(Δ−δ)/B⌋ (`gk_vanish`) and positivity of the top coefficient (`gk_top_pos`), with endpoint weight 0 (α₋ = 0 mirror)
    handled by the reduced budget (`gk_vanish0`, `gk_top_pos0`).
  * Dominant keys: all coordinates in {B−1, B} with exactly Δ equal to B−1 have DFRnum = 2α₊ r^m, i.e. W_m = α₊ (`dominant_exact`).
  * Pattern mass: W[#B = m−t, pattern ∈ ·] = C(m,t)·χ(B)^{m−t}·(mass of the ordered pattern under the non-B law) (`pattern_mass`).
-/
import Phase30Formal.Moments

namespace Phase30

/-! ### Patterns and deficits -/

def nonB (B : Int) (k : List Int) : List Int := k.filter (fun x => x != B)
def defi (B : Int) : List Int → Int
  | [] => 0
  | x :: xs => (B - max x 0) + defi B xs

theorem deficit_ge_one (B x : Int) (hB : 2 ≤ B) (hx : -B ≤ x ∧ x ≤ B) (hne : x ≠ B) : 1 ≤ B - max x 0 := by omega
theorem deficit_eq_one_iff (B x : Int) (hB : 2 ≤ B) (_hx : -B ≤ x ∧ x ≤ B) (_hne : x ≠ B) : B - max x 0 = 1 ↔ x = B - 1 := by
  omega

theorem posSum_add_defi (B : Int) (k : List Int) : posSum k + defi B k = (k.length : Int) * B := by
  induction k with
  | nil => simp [posSum, defi]
  | cons x xs ih => simp only [posSum, defi, List.length_cons]; push_cast; rw [Int.add_mul]; omega

theorem t_le_defi (B : Int) (hB : 2 ≤ B) (k : List Int) (hk : ∀ x ∈ k, -B ≤ x ∧ x ≤ B) :
    ((nonB B k).length : Int) ≤ defi B k := by
  induction k with
  | nil => simp [nonB, defi]
  | cons x xs ih =>
    have hx := hk x (List.mem_cons_self _ _)
    have ih' := ih (fun y hy => hk y (List.mem_cons_of_mem _ hy))
    unfold nonB at ih' ⊢
    simp only [defi, List.filter_cons]
    by_cases h : x = B
    · subst h; simp; omega
    · have : (x != B) = true := by simp [h]
      rw [if_pos this, List.length_cons]; push_cast
      have := deficit_ge_one B x hB hx h; omega

/-- Positive event: with mB = L + Δ and entries ≤ B: Σ⁺ ≥ L ⇔ δ ≤ Δ. -/
theorem posD_iff (q B Δ : Int) (e : List Int) (hm : (e.length : Int) * B = L q + Δ) :
    L q ≤ posSum e ↔ defi B e ≤ Δ := by
  have := posSum_add_defi B e; omega

theorem posSum_negList (c : List Int) : posSum (negList c) = negSum c := by
  induction c with
  | nil => rfl
  | cons x xs ih => simp only [negList, List.map_cons, posSum, negSum] at ih ⊢; rw [ih]

/-- **D in terms of budgets**: DFR(e) > 0 ⇔ δ⁺ ≤ Δ ∨ δ⁻ + (L₋ − L) ≤ Δ, where δ⁻ is the deficit of −e
    (L₋ − L = 1 exactly when α₋ = 0: negative budget Δ − 1). -/
theorem D_iff_budget (q B Δ : Int) (hq : 4 ≤ q) (hBh : B ≤ h q) (r s : Nat) (hr : 0 < r) (hrs : r < s) (e : List Int)
    (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : (e.length : Int) * B = L q + Δ) :
    0 < DFRnum q r s e ↔ (defi B e ≤ Δ ∨ defi B (negList e) + (Lm q - L q) ≤ Δ) := by
  rw [T1M_small q B hq hBh r s hr hrs e he, posD_iff q B Δ e hm]
  have h2 := posSum_add_defi B (negList e)
  rw [posSum_negList, negList_length] at h2
  constructor <;> (intro h; rcases h with h | h) <;> first | exact Or.inl h | (right; omega)

/-! ### Correction A2 and the exponent analysis (pure arithmetic) -/

theorem div_mono {a b k : Nat} (h : a ≤ b) : a / k ≤ b / k := by
  by_cases hk : k = 0
  · subst hk; simp
  · rw [Nat.le_div_iff_mul_le (by omega)]; exact Nat.le_trans (Nat.div_mul_le_self a k) h

theorem a2_le (B d u : Nat) (h : u ≤ d) : (d - u) / B ≤ d / B := div_mono (by omega)

/-- **A2**: ⌊(d−u)/B⌋ = ⌊d/B⌋ iff u ≤ d mod B (not iff u = 0). -/
theorem a2_eq_iff (B d u : Nat) (hB : 0 < B) (h : u ≤ d) : (d - u) / B = d / B ↔ u ≤ d % B := by
  have hdm := Nat.div_add_mod d B
  have hle := a2_le B d u h
  constructor
  · intro heq
    have h1 : d / B * B ≤ d - u := by rw [← heq]; exact Nat.div_mul_le_self _ _
    rw [Nat.mul_comm] at h1; omega
  · intro hu
    have h1 : d / B ≤ (d - u) / B := by
      rw [Nat.le_div_iff_mul_le hB, Nat.mul_comm]; omega
    omega

/-- The counterexample to the first version ("equality iff δ = t"): B = 2, Δ = 2, π = (0): t = 1, δ = 2,
    d = Δ − t = 1, u = δ − t = 1, both floors 0. -/
theorem a2_counterexample :
    (nonB 2 [0]).length = 1 ∧ defi 2 [0] = 2 ∧ (1 - 1) / 2 = 1 / 2 ∧ (2 - 2) / 2 = (2 - 1) / 2 := by decide

/-- Exponent of a pattern (t, δ) for integer order j: t + j·⌊(Δ−δ)/B⌋. -/
def expo (B Δ j t δ : Nat) : Nat := t + j * ((Δ - δ) / B)

/-- Universal bound: expo ≤ Δ + (j − B)·⌊Δ/B⌋ (for j ≤ B: ≤ Δ). -/
theorem expo_le (B Δ j t δ : Nat) (_hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ) :
    expo B Δ j t δ ≤ Δ + (j - B) * (Δ / B) := by
  unfold expo
  have hk : (Δ - δ) / B * B ≤ Δ - δ := Nat.div_mul_le_self _ _
  have hkk : (Δ - δ) / B ≤ Δ / B := div_mono (by omega)
  generalize (Δ - δ) / B = k at hk hkk
  by_cases hj : j ≤ B
  · have : j * k ≤ B * k := Nat.mul_le_mul_right _ hj
    rw [Nat.mul_comm] at hk; rw [show j - B = 0 by omega, Nat.zero_mul]; omega
  · have e : j * k = B * k + (j - B) * k := by rw [← Nat.add_mul]; congr 1; omega
    have : (j - B) * k ≤ (j - B) * (Δ / B) := Nat.mul_le_mul_left _ hkk
    rw [e]; rw [Nat.mul_comm] at hk; omega

/-- j < B: maximal exponent Δ, attained only at t = Δ (all-(B−1) patterns). -/
theorem expo_lt_max_iff (B Δ j t δ : Nat) (hjB : j < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ) :
    expo B Δ j t δ ≤ Δ ∧ (expo B Δ j t δ = Δ ↔ t = Δ) := by
  unfold expo
  have hB : 0 < B := by omega
  have hk : (Δ - δ) / B * B ≤ Δ - δ := Nat.div_mul_le_self _ _
  generalize hkd : (Δ - δ) / B = k at hk
  by_cases hk0 : k = 0
  · subst hk0; simp; omega
  · have : j * k < B * k := Nat.mul_lt_mul_of_lt_of_le hjB (Nat.le_refl _) (by omega)
    rw [Nat.mul_comm] at hk
    refine ⟨by omega, ⟨fun h => by omega, fun h => ?_⟩⟩
    have : δ = Δ := by omega
    subst this; simp at hkd; omega

/-- j = B (critical): maximal exponent Δ, attained iff δ = t and B ∣ (Δ − t). -/
theorem expo_crit_max_iff (B Δ t δ : Nat) (_hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ) :
    expo B Δ B t δ ≤ Δ ∧ (expo B Δ B t δ = Δ ↔ (δ = t ∧ (Δ - t) % B = 0)) := by
  unfold expo
  have hk : B * ((Δ - δ) / B) ≤ Δ - δ := Nat.mul_div_le _ _
  have hdm := Nat.div_add_mod (Δ - δ) B
  generalize B * ((Δ - δ) / B) = X at hk hdm ⊢
  refine ⟨by omega, ⟨fun h => ?_, fun ⟨h1, h2⟩ => ?_⟩⟩
  · have e : δ = t := by omega
    subst e
    generalize (Δ - δ) % B = ρ at hdm ⊢
    omega
  · subst h1
    generalize (Δ - δ) % B = ρ at hdm h2 ⊢
    omega

/-- j > B (supercritical): maximal exponent Δ + (j−B)·⌊Δ/B⌋, attained uniquely at δ = t = Δ − B·⌊Δ/B⌋. -/
theorem expo_super_max_iff (B Δ j t δ : Nat) (hB : 0 < B) (hjB : B < j) (htd : t ≤ δ) (hdΔ : δ ≤ Δ) :
    expo B Δ j t δ ≤ Δ + (j - B) * (Δ / B)
    ∧ (expo B Δ j t δ = Δ + (j - B) * (Δ / B) ↔ (δ = t ∧ t = Δ - B * (Δ / B))) := by
  refine ⟨expo_le B Δ j t δ hB htd hdΔ, ?_⟩
  unfold expo
  have hk : B * ((Δ - δ) / B) ≤ Δ - δ := Nat.mul_div_le _ _
  have hkk : (Δ - δ) / B ≤ Δ / B := div_mono (by omega)
  have hΔB : B * (Δ / B) ≤ Δ := Nat.mul_div_le _ _
  generalize hkd : (Δ - δ) / B = k at hk hkk
  have e : j * k = B * k + (j - B) * k := by rw [← Nat.add_mul]; congr 1; omega
  have hmono : (j - B) * k ≤ (j - B) * (Δ / B) := Nat.mul_le_mul_left _ hkk
  have hdm := Nat.div_add_mod Δ B
  have hcancel : B * (Δ / B) / B = Δ / B := Nat.mul_div_cancel_left _ hB
  generalize Δ / B = Q at hkk hΔB hmono hdm hcancel ⊢
  generalize hBk : B * k = X at hk e
  generalize hJk : (j - B) * k = Y at e hmono
  have hjpos : 0 < j - B := by omega
  constructor
  · intro h
    rw [e] at h
    have h1 : Y = (j - B) * Q := by omega
    have h2 : k = Q := Nat.eq_of_mul_eq_mul_left hjpos (by rw [hJk, h1])
    subst h2
    exact ⟨by omega, by omega⟩
  · intro ⟨h1, h2⟩
    subst h1
    have h3 : Δ - δ = B * Q := by omega
    rw [h3, hcancel] at hkd
    subst hkd
    rw [e]; omega

/-- α₋ = 0 mirror: with the reduced budget Δ − 1 (δ + 1 ≤ Δ) every exponent is strictly below the maximum. -/
theorem expo_mirror_lt (B Δ j t δ : Nat) (hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ + 1 ≤ Δ) :
    expo B (Δ - 1) j t δ < Δ + (j - B) * (Δ / B) := by
  have h := expo_le B (Δ - 1) j t δ hB htd (by omega)
  have : (j - B) * ((Δ - 1) / B) ≤ (j - B) * (Δ / B) := Nat.mul_le_mul_left _ (div_mono (by omega))
  omega


/-! ### Block decomposition of the selector sum -/

theorem selSum_congr (r s : Nat) (k : List Int) (G G' : Int → Nat) (h : ∀ y, G y = G' y) : selSum r s k G = selSum r s k G' := by
  have : G = G' := funext h
  rw [this]

theorem selSum_nil (r s : Nat) (G : Int → Nat) : selSum r s [] G = G 0 := by
  simp [selSum, allMasks, weight, maskSum]

/-- Pascal sum: Σ_{K≤c+1} C(c+1,K) a^{c+1−K} b^K F(c+1−K) = a·Σ_{K≤c} C(c,K) a^{c−K} b^K F(c+1−K) + b·Σ_{K≤c} C(c,K) a^{c−K} b^K F(c−K). -/
theorem pascal_sum (a b c : Nat) (F : Nat → Nat) :
    rsum (c + 2) (fun K => binom (c + 1) K * a ^ (c + 1 - K) * b ^ K * F (c + 1 - K))
      = a * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c + 1 - K))
        + b * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c - K)) := by
  rw [rsum_shift]
  rw [rsum_congr (c + 1) _ (fun K => binom c K * a ^ (c - K) * b ^ (K + 1) * F (c - K)
      + binom c (K + 1) * a ^ (c - K) * b ^ (K + 1) * F (c - K)) (fun K hK => by
    dsimp only
    rw [binom_succ_succ, show c + 1 - (K + 1) = c - K by omega]; simp only [Nat.add_mul])]
  rw [rsum_add]
  have e1 : rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ (K + 1) * F (c - K))
      = b * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c - K)) := by
    rw [← rsum_mul_left]; apply rsum_congr; intro K _; rw [Nat.pow_succ]; ac_rfl
  have e2 : binom (c + 1) 0 * a ^ (c + 1 - 0) * b ^ 0 * F (c + 1 - 0)
        + rsum (c + 1) (fun K => binom c (K + 1) * a ^ (c - K) * b ^ (K + 1) * F (c - K))
      = a * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c + 1 - K)) := by
    have step : ∀ (n : Nat) (f : Nat → Nat), rsum (n + 1) f = rsum n f + f n := fun _ _ => rfl
    rw [step c (fun K => binom c (K + 1) * a ^ (c - K) * b ^ (K + 1) * F (c - K)), binom_eq_zero c (c + 1) (by omega)]
    rw [← rsum_mul_left, rsum_shift]
    simp only [binom_zero_right, Nat.sub_zero, Nat.pow_zero, Nat.mul_one, Nat.one_mul, Nat.zero_mul, Nat.add_zero]
    rw [Nat.pow_succ]
    congr 1
    · ac_rfl
    · apply rsum_congr; intro K hK
      rw [show c - K = (c - (K + 1)) + 1 by omega, Nat.pow_succ, show c + 1 - (K + 1) = c - K by omega,
        show c - (K + 1) + 1 = c - K by omega]; ac_rfl
  omega

/-- **Block decomposition** by the number K of unselected copies of a value v:
    selSum(k) G = Σ_{K ≤ c} C(c,K)·r^{c−K}·(s−r)^K·selSum(k without v)(y ↦ G(v·(c−K) + y)), c = #v in k. -/
theorem selSum_block (r s : Nat) (v : Int) (k : List Int) : ∀ G : Int → Nat,
    selSum r s k G = rsum (k.count v + 1) (fun K => binom (k.count v) K * r ^ (k.count v - K) * (s - r) ^ K
      * selSum r s (k.filter (fun x => x != v)) (fun y => G (v * ((k.count v - K : Nat) : Int) + y))) := by
  induction k with
  | nil => intro G; simp [rsum, selSum_nil, binom_zero_right]
  | cons x xs ih =>
    intro G
    rw [selSum_cons, ih (fun y => G (x + y)), ih G]
    by_cases hx : x = v
    · subst hx
      have hc : (x :: xs).count x = xs.count x + 1 := by simp [List.count_cons]
      have hf : (x :: xs).filter (fun y => y != x) = xs.filter (fun y => y != x) := by simp [List.filter_cons]
      rw [hc, hf]
      have P := pascal_sum r (s - r) (xs.count x)
        (fun n => selSum r s (xs.filter (fun y => y != x)) (fun y => G (x * (n : Int) + y)))
      simp only at P
      rw [show xs.count x + 1 + 1 = xs.count x + 2 by omega, P]
      have hA : rsum (xs.count x + 1) (fun K => binom (xs.count x) K * r ^ (xs.count x - K) * (s - r) ^ K
            * selSum r s (xs.filter (fun y => y != x)) (fun y => G (x + (x * ((xs.count x - K : Nat) : Int) + y))))
          = rsum (xs.count x + 1) (fun K => binom (xs.count x) K * r ^ (xs.count x - K) * (s - r) ^ K
            * selSum r s (xs.filter (fun y => y != x)) (fun y => G (x * ((xs.count x + 1 - K : Nat) : Int) + y))) := by
        apply rsum_congr; intro K hK
        have hsel : selSum r s (xs.filter (fun y => y != x)) (fun y => G (x + (x * ((xs.count x - K : Nat) : Int) + y)))
            = selSum r s (xs.filter (fun y => y != x)) (fun y => G (x * ((xs.count x + 1 - K : Nat) : Int) + y)) := by
          apply selSum_congr; intro y
          congr 1; rw [show xs.count x + 1 - K = (xs.count x - K) + 1 by omega]; push_cast; rw [Int.mul_add]; omega
        rw [hsel]
      rw [hA]
    · have hc : (x :: xs).count v = xs.count v := by simp [List.count_cons, hx]
      have hf : (x :: xs).filter (fun y => y != v) = x :: xs.filter (fun y => y != v) := by
        simp [List.filter_cons, hx]
      rw [hc, hf, ← rsum_mul_left, ← rsum_mul_left, ← rsum_add]
      apply rsum_congr; intro K hK
      rw [selSum_cons, Nat.mul_add]
      have : selSum r s (xs.filter (fun y => y != v)) (fun y => G (x + (v * ((xs.count v - K : Nat) : Int) + y)))
          = selSum r s (xs.filter (fun y => y != v)) (fun y => G (v * ((xs.count v - K : Nat) : Int) + (x + y))) :=
        selSum_congr _ _ _ _ _ (fun y => by congr 1; omega)
      rw [this]; ac_rfl

/-! ### Positive-branch part of the per-key DFR and its decomposition by omitted B coordinates -/

/-- Positive-side failure weight relative to the threshold T: endpoint weight w at x = T, 2 above, 0 below. -/
def fpos (T : Int) (w : Nat) (x : Int) : Nat := if x = T then w else if T < x then 2 else 0
/-- Same relative to 0. -/
def fposz (w : Nat) (z : Int) : Nat := if z = 0 then w else if 0 < z then 2 else 0

theorem f2_split (q s0 : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s0) (h2 : s0 ≤ h q) :
    f2 q s0 = fpos (L q) (a2p q) s0 + fpos (L q) (a2m q) (-s0) := by
  rw [step_form q s0 hq h1 h2]
  have hL := L_ge_one q hq
  unfold fpos
  (repeat' split) <;> omega

/-- Positive-branch part: DFRpos = Σ_masks weight · fpos(L, 2α₊)(S). -/
def DFRpos (q : Int) (r s : Nat) (e : List Int) : Nat := selSum r s e (fpos (L q) (a2p q))
/-- Negative-branch part: Σ_masks weight · fpos(L, 2α₋)(−S) (for α₋ = 0: threshold L+1 with weight 2, i.e. α = 1). -/
def DFRneg (q : Int) (r s : Nat) (e : List Int) : Nat := selSum r s e (fun y => fpos (L q) (a2m q) (-y))

theorem selSum_add (r s : Nat) (k : List Int) (G H : Int → Nat) :
    selSum r s k (fun y => G y + H y) = selSum r s k G + selSum r s k H := by
  unfold selSum; rw [← sum_map_add]; apply sum_map_congr; intro msk _; rw [Nat.mul_add]

/-- DFRnum = DFRpos + DFRneg (no failure is counted twice: |S| ≤ mB ≤ h on every mask). -/
theorem DFRnum_split (q B : Int) (hq : 4 ≤ q) (r s : Nat) (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B)
    (hmh : (e.length : Int) * B ≤ h q) : DFRnum q r s e = DFRpos q r s e + DFRneg q r s e := by
  unfold DFRpos DFRneg
  rw [← selSum_add]
  unfold selSum DFRnum
  apply sum_map_congr; intro msk _
  have hb := maskSum_bounds e msk
  have hp := posSum_le e B he
  have hn := negSum_le e B he
  rw [f2_split q _ hq (by omega) (by omega)]

/-- Branch disjointness: if Σ⁻ < L₋ there is no negative-side failure (DFRneg = 0). -/
theorem DFRneg_zero (q : Int) (_hq : 4 ≤ q) (r s : Nat) (e : List Int) (hn : negSum e < Lm q) : DFRneg q r s e = 0 := by
  unfold DFRneg selSum
  rw [sum_map_congr _ _ (fun _ => 0) (fun msk _ => by
    dsimp only
    have hb := maskSum_bounds e msk
    unfold fpos
    rcases Lm_cases q with ⟨hE, _⟩ | ⟨hE, ha⟩
    · rw [if_neg (by omega), if_neg (by omega), Nat.mul_zero]
    · by_cases h1 : -maskSum e msk = L q
      · rw [if_pos h1, ha, Nat.mul_zero]
      · rw [if_neg h1, if_neg (by omega), Nat.mul_zero])]
  exact sum_map_zero _

/-- g_K(π): the coefficient of the K-th term (K B-coordinates unselected); depends on π, Δ, B, K only (not on m). -/
def gk (B Δ : Int) (π : List Int) (w : Nat) (r s K : Nat) : Nat :=
  selSum r s π (fun y => fposz w (Δ - B * (π.length : Int) - B * (K : Int) + y))

/-- **Decomposition by the number K of omitted B coordinates** (mB = L + Δ, π = coordinates ≠ B, t = |π|):
    DFRpos = Σ_{K ≤ m−t} C(m−t,K)·r^{m−t−K}·(s−r)^K·g_K(π);  i.e. W_m = DFR/ρ^m = Σ C(m−t,K) ((1−ρ)/ρ)^K ρ^{−t} g_K/(2 s^t). -/
theorem nonB_len (B : Int) (e : List Int) : (e.filter (fun x => x != B)).length + e.count B = e.length := by
  induction e with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.filter_cons, List.count_cons, List.length_cons]
    by_cases h : x = B
    · subst h; simp; omega
    · have : (x != B) = true := by simp [h]
      rw [if_pos this, List.length_cons]; simp [h]; omega

theorem fpos_eq (T : Int) (w : Nat) (x : Int) : fpos T w x = fposz w (x - T) := by
  unfold fpos fposz; (repeat' split) <;> omega

theorem DFRpos_decomp (q B Δ : Int) (r s : Nat) (e : List Int) (hm : (e.length : Int) * B = L q + Δ) :
    DFRpos q r s e = rsum (e.count B + 1) (fun K => binom (e.count B) K * r ^ (e.count B - K) * (s - r) ^ K
      * gk B Δ (nonB B e) (a2p q) r s K) := by
  unfold DFRpos
  rw [selSum_block r s B e]
  apply rsum_congr; intro K hK
  congr 1
  unfold gk nonB
  apply selSum_congr; intro y
  rw [fpos_eq]
  have hlen := nonB_len B e
  congr 1
  have hK' : K ≤ e.count B := by omega
  push_cast [hK']
  have hl : (e.length : Int) = ((e.filter (fun x => x != B)).length : Int) + (e.count B : Int) := by exact_mod_cast hlen.symm
  rw [hl, Int.add_mul] at hm
  rw [Int.mul_sub, Int.mul_comm B (e.count B : Int), Int.mul_comm B ((e.filter (fun x => x != B)).length : Int)]
  omega

theorem defi_nonB (B : Int) (hB : 0 ≤ B) (k : List Int) : defi B (nonB B k) = defi B k := by
  induction k with
  | nil => rfl
  | cons x xs ih =>
    unfold nonB at ih ⊢
    simp only [List.filter_cons, defi]
    by_cases h : x = B
    · subst h; simp [ih]; omega
    · have : (x != B) = true := by simp [h]
      rw [if_pos this, defi, ih]

/-- Every mask of π has selected sum ≤ Σ⁺(π) = Bt − δ. -/
theorem maskSum_le_budget (B : Int) (π : List Int) (msk : List Bool) :
    maskSum π msk ≤ (π.length : Int) * B - defi B π := by
  have := posSum_add_defi B π; have := (maskSum_bounds π msk).2; omega

/-- **Vanishing**: g_K = 0 when B·K > Δ − δ (so g_K = 0 for K > κ_π = ⌊(Δ−δ)/B⌋). -/
theorem gk_vanish (B Δ : Int) (π : List Int) (w r s K : Nat) (hK : Δ - defi B π < B * (K : Int)) :
    gk B Δ π w r s K = 0 := by
  unfold gk selSum
  rw [sum_map_congr _ _ (fun _ => 0) (fun msk _ => by
    dsimp only
    have := maskSum_le_budget B π msk
    rw [Int.mul_comm B (π.length : Int)] at *
    unfold fposz; rw [if_neg (by omega), if_neg (by omega), Nat.mul_zero])]
  exact sum_map_zero _

/-- Endpoint weight 0 (the α₋ = 0 mirror, strict threshold): g_K = 0 already when B·K ≥ Δ − δ (budget Δ − 1). -/
theorem gk_vanish0 (B Δ : Int) (π : List Int) (r s K : Nat) (hK : Δ - defi B π ≤ B * (K : Int)) :
    gk B Δ π 0 r s K = 0 := by
  unfold gk selSum
  rw [sum_map_congr _ _ (fun _ => 0) (fun msk _ => by
    dsimp only
    have := maskSum_le_budget B π msk
    rw [Int.mul_comm B (π.length : Int)] at *
    unfold fposz
    by_cases h0 : Δ - (π.length : Int) * B - B * (K : Int) + maskSum π msk = 0
    · rw [if_pos h0, Nat.mul_zero]
    · rw [if_neg h0, if_neg (by omega), Nat.mul_zero])]
  exact sum_map_zero _

theorem le_sum_of_mem {α : Type} (l : List α) (f : α → Nat) (x : α) (hx : x ∈ l) : f x ≤ (l.map f).sum := by
  induction l with
  | nil => simp at hx
  | cons y ys ih =>
    simp only [List.map_cons, List.sum_cons]
    rcases List.mem_cons.mp hx with h | h
    · subst h; omega
    · have := ih h; omega

theorem posMask_length (e : List Int) : (posMask e).length = e.length := by simp [posMask]

/-- **Top coefficient positive**: if B·K ≤ Δ − δ (e.g. K = κ_π) and the endpoint weight is ≥ 1, then g_K ≥ weight(posMask) ≥ 1:
    the event "all positive coordinates of π selected, no negative one, exactly K B-coordinates omitted" fails. -/
theorem gk_top_pos (B Δ : Int) (π : List Int) (w r s K : Nat) (hw : 1 ≤ w) (hr : 0 < r) (hrs : r < s)
    (hK : B * (K : Int) ≤ Δ - defi B π) : 0 < gk B Δ π w r s K := by
  unfold gk selSum
  have hm := mem_allMasks π.length (posMask π) (posMask_length π)
  refine Nat.lt_of_lt_of_le ?_ (le_sum_of_mem _ (fun msk => weight r s msk *
      fposz w (Δ - B * (π.length : Int) - B * (K : Int) + maskSum π msk)) _ hm)
  apply Nat.mul_pos (weight_pos r s hr hrs _)
  rw [maskSum_posMask]
  have := posSum_add_defi B π
  rw [Int.mul_comm B (π.length : Int)]
  unfold fposz
  by_cases h0 : Δ - (π.length : Int) * B - B * (K : Int) + posSum π = 0
  · rw [if_pos h0]; omega
  · rw [if_neg h0, if_pos (by omega)]; decide

/-- Endpoint weight 0: positivity needs the strict budget B·K + 1 ≤ Δ − δ. -/
theorem gk_top_pos0 (B Δ : Int) (π : List Int) (r s K : Nat) (hr : 0 < r) (hrs : r < s)
    (hK : B * (K : Int) + 1 ≤ Δ - defi B π) : 0 < gk B Δ π 0 r s K := by
  unfold gk selSum
  have hm := mem_allMasks π.length (posMask π) (posMask_length π)
  refine Nat.lt_of_lt_of_le ?_ (le_sum_of_mem _ (fun msk => weight r s msk *
      fposz 0 (Δ - B * (π.length : Int) - B * (K : Int) + maskSum π msk)) _ hm)
  apply Nat.mul_pos (weight_pos r s hr hrs _)
  rw [maskSum_posMask]
  have := posSum_add_defi B π
  rw [Int.mul_comm B (π.length : Int)]
  unfold fposz
  rw [if_neg (by omega), if_pos (by omega)]; decide


/-! ### Dominant keys: W_m = α₊ exactly -/

theorem defi_all_Bm1 (B : Int) (π : List Int) (h : ∀ x ∈ π, x = B - 1) (hB : 2 ≤ B) : defi B π = π.length := by
  induction π with
  | nil => rfl
  | cons x xs ih =>
    have hx := h x (List.mem_cons_self _ _)
    simp only [defi, List.length_cons]; push_cast
    rw [ih (fun y hy => h y (List.mem_cons_of_mem _ hy))]; omega

theorem nonB_mem (B : Int) (k : List Int) (h : ∀ x ∈ k, x = B - 1 ∨ x = B) : ∀ x ∈ nonB B k, x = B - 1 := by
  intro x hx
  unfold nonB at hx
  rw [List.mem_filter] at hx
  rcases h x hx.1 with h1 | h1
  · exact h1
  · subst h1; simp at hx

theorem count_all (v : Int) (π : List Int) (h : ∀ x ∈ π, x = v) : π.count v = π.length ∧ π.filter (fun x => x != v) = [] := by
  induction π with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (List.mem_cons_self _ _)
    have ih' := ih (fun y hy => h y (List.mem_cons_of_mem _ hy))
    subst hx
    simp [List.count_cons, List.filter_cons, ih'.1, ih'.2]

/-- **Dominant keys** (all coordinates in {B−1, B}, exactly Δ of them equal to B−1): DFRnum = 2α₊·r^m, i.e. W_m = α₊
    exactly (only "everything selected" fails, at S = L). -/
theorem dominant_exact (q B Δ : Int) (hq : 4 ≤ q) (hB : 2 ≤ B) (r s : Nat) (_hr : 0 < r) (_hrs : r < s) (e : List Int)
    (he : ∀ x ∈ e, x = B - 1 ∨ x = B) (hΔ : ((nonB B e).length : Int) = Δ)
    (hm : (e.length : Int) * B = L q + Δ) (hmh : (e.length : Int) * B ≤ h q) :
    DFRnum q r s e = a2p q * r ^ e.length := by
  have hL := L_ge_one q hq
  have hbd : ∀ x ∈ e, -B ≤ x ∧ x ≤ B := fun x hx => by rcases he x hx with h | h <;> omega
  rw [DFRnum_split q B hq r s e hbd hmh]
  have hneg : negSum e = 0 := by
    clear hm hmh hΔ hbd
    induction e with
    | nil => rfl
    | cons x xs ih =>
      have hx := he x (List.mem_cons_self _ _)
      simp only [negSum]; rw [ih (fun y hy => he y (List.mem_cons_of_mem _ hy))]; omega
  rw [DFRneg_zero q hq r s e (by rcases Lm_cases q with ⟨h1, _⟩ | ⟨h1, _⟩ <;> omega), Nat.add_zero]
  rw [DFRpos_decomp q B Δ r s e hm, rsum_shift]
  have hπ := nonB_mem B e he
  have hdef : defi B (nonB B e) = Δ := by rw [defi_all_Bm1 B _ hπ hB, hΔ]
  rw [rsum_congr _ _ (fun _ => 0) (fun K hK => by
    dsimp only
    rw [gk_vanish B Δ (nonB B e) (a2p q) r s (K + 1) (by rw [hdef]; push_cast; rw [Int.mul_add, Int.mul_one]; have : 0 ≤ B * (K : Int) := Int.mul_nonneg (by omega) (by omega); omega), Nat.mul_zero])]
  rw [rsum_zero, Nat.add_zero]
  simp only [binom_zero_right, Nat.sub_zero, Nat.pow_zero, Nat.mul_one, Nat.one_mul]
  -- g_0 = r^Δ · 2α₊ via the block decomposition of π by the value B − 1
  have hc := count_all (B - 1) (nonB B e) hπ
  unfold gk
  rw [selSum_block r s (B - 1) (nonB B e), hc.1, hc.2, rsum_shift]
  rw [rsum_congr _ _ (fun _ => 0) (fun K hK => by
    dsimp only
    rw [selSum_nil]
    unfold fposz
    have h2K : 2 * ((K + 1 : Nat) : Int) ≤ B * ((K + 1 : Nat) : Int) := Int.mul_le_mul_of_nonneg_right hB (by omega)
    have hsub : ((nonB B e).length - (K + 1) : Nat) + (K + 1) = (nonB B e).length := by omega
    have hcast : (((nonB B e).length - (K + 1) : Nat) : Int) = ((nonB B e).length : Int) - ((K + 1 : Nat) : Int) := by omega
    rw [hcast, Int.mul_sub, Int.sub_mul, Int.sub_mul, Int.one_mul]
    rw [if_neg (by rw [← hΔ]; push_cast at h2K ⊢; omega), if_neg (by rw [← hΔ]; push_cast at h2K ⊢; omega), Nat.mul_zero])]
  rw [rsum_zero, Nat.add_zero, selSum_nil]
  simp only [binom_zero_right, Nat.sub_zero, Nat.pow_zero, Nat.mul_one, Nat.one_mul]
  unfold fposz
  rw [if_pos (by rw [← hΔ]; simp only [Nat.sub_zero, Int.natCast_zero, Int.mul_zero, Int.sub_zero, Int.add_zero]; rw [Int.sub_mul, Int.one_mul]; omega)]
  have hlen := nonB_len B e
  have hcB : e.count B + (nonB B e).length = e.length := by unfold nonB at *; omega
  rw [← hcB, Nat.pow_add]; ac_rfl

/-! ### Pattern masses: W[#(non-B) = t, pattern ∈ ·] = C(m,t)·χ(B)^{m−t}·(mass of the ordered t-tuple under the non-B law) -/

/-- Weight of the value B, and the law without the value B. -/
def wAt (d : List (Nat × Int)) (v : Int) : Nat := (d.map (fun p => if p.2 = v then p.1 else 0)).sum
def lawNot (d : List (Nat × Int)) (v : Int) : List (Nat × Int) := d.filter (fun p => p.2 != v)

theorem split_law (d : List (Nat × Int)) (v : Int) (H : Int → Nat) :
    (d.map (fun p => p.1 * H p.2)).sum = wAt d v * H v + ((lawNot d v).map (fun p => p.1 * H p.2)).sum := by
  unfold wAt lawNot
  induction d with
  | nil => simp
  | cons p ps ih =>
    simp only [List.map_cons, List.sum_cons, List.filter_cons]
    by_cases h : p.2 = v
    · have : (p.2 != v) = false := by simp [h]
      rw [if_pos h, this]; simp only [Bool.false_eq_true, if_false]; rw [ih, Nat.add_mul, h]; omega
    · have : (p.2 != v) = true := by simp [h]
      rw [if_neg h, if_pos this, List.map_cons, List.sum_cons, ih]; simp only [Nat.zero_add]; omega

/-- **Pattern mass factorisation** (any atom law with support in any set; absent values simply have weight 0):
    Σ_keys [#(coordinates ≠ B) = t]·g(pattern) = C(m,t)·χ(B)^{m−t}·Σ_{t-tuples of the non-B law} g. -/
theorem pattern_mass (d : List (Nat × Int)) (B : Int) (m : Nat) :
    ∀ (t : Nat) (g : List Int → Nat),
      sumK (keys d m) (fun k => if (nonB B k).length = t then g (nonB B k) else 0)
        = binom m t * wAt d B ^ (m - t) * sumK (keys (lawNot d B) t) g := by
  induction m with
  | zero =>
    intro t g
    cases t with
    | zero => simp [keys, sumK, nonB, binom_zero_right]
    | succ t => simp [keys, sumK, nonB, binom]
  | succ m ih =>
    intro t g
    simp only [keys]
    rw [sumK_extend]
    have hx : ∀ x : Int, sumK (keys d m) (fun k => if (nonB B (x :: k)).length = t then g (nonB B (x :: k)) else 0)
        = if x = B then sumK (keys d m) (fun k => if (nonB B k).length = t then g (nonB B k) else 0)
          else (if t = 0 then 0 else sumK (keys d m) (fun k => if (nonB B k).length = t - 1 then g (x :: nonB B k) else 0)) := by
      intro x
      by_cases hxB : x = B
      · rw [if_pos hxB]; apply sumK_congr; intro k; subst hxB; simp [nonB, List.filter_cons]
      · rw [if_neg hxB]
        have hnb : ∀ k, nonB B (x :: k) = x :: nonB B k := by intro k; simp [nonB, List.filter_cons, hxB]
        by_cases ht : t = 0
        · rw [if_pos ht]
          rw [sumK_congr _ _ (fun _ => 0) (fun k => by rw [hnb, List.length_cons, if_neg (by omega)])]
          exact sumK_zero _
        · rw [if_neg ht]; apply sumK_congr; intro k
          rw [hnb, List.length_cons]
          by_cases h' : (nonB B k).length = t - 1
          · rw [if_pos (by omega), if_pos h']
          · rw [if_neg (by omega), if_neg h']
    rw [sum_map_congr d _ (fun p => p.1 * (if p.2 = B then sumK (keys d m) (fun k => if (nonB B k).length = t then g (nonB B k) else 0)
        else (if t = 0 then 0 else sumK (keys d m) (fun k => if (nonB B k).length = t - 1 then g (p.2 :: nonB B k) else 0))))
      (fun p _ => by rw [hx])]
    rw [split_law d B (fun x => if x = B then sumK (keys d m) (fun k => if (nonB B k).length = t then g (nonB B k) else 0)
        else (if t = 0 then 0 else sumK (keys d m) (fun k => if (nonB B k).length = t - 1 then g (x :: nonB B k) else 0)))]
    rw [if_pos rfl, ih t g]
    have hnot : ∀ p ∈ lawNot d B, p.2 ≠ B := by intro p hp; unfold lawNot at hp; rw [List.mem_filter] at hp; simpa using hp.2
    rw [sum_map_congr (lawNot d B) _ (fun p => p.1 * (if t = 0 then 0 else sumK (keys d m) (fun k => if (nonB B k).length = t - 1 then g (p.2 :: nonB B k) else 0)))
      (fun p hp => by dsimp only; rw [if_neg (hnot p hp)])]
    cases t with
    | zero =>
      simp only [ite_true, Nat.mul_zero]
      rw [sum_map_zero, Nat.add_zero, binom_zero_right, binom_zero_right]
      simp only [Nat.sub_zero, Nat.pow_succ]; ac_rfl
    | succ t =>
      simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]
      rw [sum_map_congr (lawNot d B) _ (fun p => p.1 * (binom m t * wAt d B ^ (m - t) * sumK (keys (lawNot d B) t) (fun k => g (p.2 :: k))))
        (fun p _ => by rw [ih t (fun k => g (p.2 :: k))])]
      have hS : sumK (keys (lawNot d B) (t + 1)) g = ((lawNot d B).map (fun p => p.1 * sumK (keys (lawNot d B) t) (fun k => g (p.2 :: k)))).sum := by
        simp only [keys]; rw [sumK_extend]
      rw [sum_map_congr (lawNot d B) _ (fun p => binom m t * wAt d B ^ (m - t) * (p.1 * sumK (keys (lawNot d B) t) (fun k => g (p.2 :: k))))
        (fun p _ => by ac_rfl), nat_sum_map_mul, ← hS, binom_succ_succ]
      by_cases hm : t + 1 ≤ m
      · rw [show m + 1 - (t + 1) = (m - (t + 1)) + 1 by omega, show m - t = (m - (t + 1)) + 1 by omega, Nat.pow_succ]
        simp only [Nat.add_mul]; ac_rfl
      · rw [binom_eq_zero m (t + 1) (by omega), show m + 1 - (t + 1) = m - t by omega]
        simp only [Nat.zero_mul, Nat.mul_zero, Nat.zero_add, Nat.add_zero]

/-- The dominant pattern mass: Σ over t-tuples of the non-B law of [all coordinates = B−1] = χ(B−1)^t. -/
theorem all_value_mass (d : List (Nat × Int)) (v : Int) (t : Nat) :
    sumK (keys d t) (fun k => if k.all (fun x => x == v) then 1 else 0) = wAt d v ^ t := by
  induction t with
  | zero => simp [keys, sumK]
  | succ t ih =>
    simp only [keys]; rw [sumK_extend]
    rw [sum_map_congr d _ (fun p => wAt d v ^ t * (if p.2 = v then p.1 else 0)) (fun p _ => by
      dsimp only
      by_cases h : p.2 = v
      · rw [if_pos h, ← ih]
        rw [sumK_congr _ (fun k => if (p.2 :: k).all (fun x => x == v) then 1 else 0)
          (fun k => if k.all (fun x => x == v) then 1 else 0) (fun k => by simp [List.all_cons, h])]
        ac_rfl
      · rw [if_neg h, Nat.mul_zero, sumK_congr _ _ (fun _ => 0) (fun k => by simp [List.all_cons, h]), sumK_zero, Nat.mul_zero])]
    rw [nat_sum_map_mul, Nat.pow_succ]; unfold wAt; ac_rfl


/-! ### Leading coefficients of the critical / supercritical patterns and the dominant mass -/

/-- **Top coefficient of an all-(B−1) pattern** with t = Δ − kB: g_k = w·r^t exactly — the only failing event leaves all
    π coordinates selected (omitting any B−1 coordinate makes S < L) and exactly k B-coordinates unselected, at S = L.
    Hence the top term of W_m is C(m−t,k)·((1−ρ)/ρ)^k·α₊ (k = 0: W_m = α₊ for the dominant keys). -/
theorem gk_allBm1 (B Δ : Int) (hB : 2 ≤ B) (π : List Int) (hπ : ∀ x ∈ π, x = B - 1) (w r s k : Nat)
    (hΔ : Δ = (π.length : Int) + B * (k : Int)) : gk B Δ π w r s k = w * r ^ π.length := by
  have hc := count_all (B - 1) π hπ
  unfold gk
  rw [selSum_block r s (B - 1) π, hc.1, hc.2, rsum_shift]
  rw [rsum_congr _ _ (fun _ => 0) (fun K hK => by
    dsimp only
    rw [selSum_nil]
    unfold fposz
    have h2K : 2 * ((K + 1 : Nat) : Int) ≤ B * ((K + 1 : Nat) : Int) := Int.mul_le_mul_of_nonneg_right hB (by omega)
    have hcast : ((π.length - (K + 1) : Nat) : Int) = (π.length : Int) - ((K + 1 : Nat) : Int) := by omega
    rw [hcast, Int.mul_sub, Int.sub_mul, Int.sub_mul, Int.one_mul, hΔ]
    push_cast at h2K ⊢
    rw [if_neg (by omega), if_neg (by omega), Nat.mul_zero])]
  rw [rsum_zero, Nat.add_zero, selSum_nil]
  simp only [binom_zero_right, Nat.sub_zero, Nat.pow_zero, Nat.mul_one, Nat.one_mul]
  unfold fposz
  rw [if_pos (by rw [hΔ]; simp only [Int.natCast_zero, Int.mul_zero, Int.sub_zero, Int.add_zero]; rw [Int.sub_mul, Int.one_mul]; omega)]
  ac_rfl

/-- **Dominant mass**: W[exactly Δ coordinates ≠ B, all equal to B−1] = C(m,Δ)·χ(B)^{m−Δ}·χ(B−1)^Δ
    (positive iff χ(B), χ(B−1) > 0 — the only support used, as in P5'). -/
theorem dominant_mass (d : List (Nat × Int)) (B : Int) (m Δ : Nat) :
    sumK (keys d m) (fun k => if (nonB B k).length = Δ then (if (nonB B k).all (fun x => x == B - 1) then 1 else 0) else 0)
      = binom m Δ * wAt d B ^ (m - Δ) * wAt (lawNot d B) (B - 1) ^ Δ := by
  rw [pattern_mass d B m Δ (fun k => if k.all (fun x => x == B - 1) then 1 else 0), all_value_mass]

end Phase30
