/-
Phase 30.22: exact P0 (Corollary 7, generating-function form) for an i.i.d. finite noise distribution.

A one-coordinate noise distribution is a list `d` of atoms `(w, x)` with natural weight `w` and integer value `x`
(repeated values are separate atoms; zero weights are allowed). `keys d m` lists all `|d|^m` keys of length `m` with weight
the product of the atom weights; the total weight is `W^m`, `W = total d` (`keys_total`).
With `u(x) = max(cent x, 0)`, `v(x) = max(-cent x, 0)` and `G(X,Y) = Σ w X^{u(x)} Y^{v(x)}`, `coef q d m u v` is the
coefficient `[X^u Y^v] G^m`, defined by the convolution recursion; `coef_spec` proves it is the weight of the keys with
`U = u, V = v`. Main result (`exact_P0_num`): the weight of the keys with `DFRnum = 0` equals
`Σ_{u<L} Σ_{v<L₋} [X^u Y^v] G^m`, for q ≥ 4, every m ≥ 0, every rational ρ = a/b with 0 < a < b; no hypothesis mB ≤ h.
`P0 = P0num / W^m` with `0 < W^m` when `0 < W`; the rational division itself is not formalised (Lean core only).
The binomial form of Corollary 7 (sums over i + j ≤ m with binomial coefficients) is NOT formalised; see the report.
-/
import Phase30Formal.InclusionExclusion

namespace Phase30

/-! ### General list-sum lemmas -/

theorem sum_map_congr {α : Type} (l : List α) (f g : α → Nat) (h : ∀ x ∈ l, f x = g x) :
    (l.map f).sum = (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons]
    rw [h x (List.mem_cons_self x xs), ih (fun y hy => h y (List.mem_cons_of_mem x hy))]

theorem sum_map_le {α : Type} (l : List α) (f g : α → Nat) (h : ∀ x ∈ l, f x ≤ g x) :
    (l.map f).sum ≤ (l.map g).sum := by
  induction l with
  | nil => exact Nat.le_refl 0
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.add_le_add (h x (List.mem_cons_self x xs)) (ih (fun y hy => h y (List.mem_cons_of_mem x hy)))

theorem sum_map_add {α : Type} (l : List α) (f g : α → Nat) :
    (l.map (fun x => f x + g x)).sum = (l.map f).sum + (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, List.sum_cons, ih]; omega

theorem sum_map_zero {α : Type} (l : List α) : (l.map (fun _ => (0 : Nat))).sum = 0 := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, List.sum_cons, ih]

/-! ### Masks: uniqueness and the bound 0 ≤ DFRnum ≤ 2 b^m -/

/-- No mask is listed twice (`List.Nodup`), so `DFRnum` sums over the selection space without repetition. -/
theorem allMasks_nodup (n : Nat) : (allMasks n).Nodup := by
  induction n with
  | zero => exact List.Pairwise.cons (fun _ h => absurd h (List.not_mem_nil _)) List.Pairwise.nil
  | succ n ih =>
    unfold List.Nodup at *
    simp only [allMasks]
    rw [List.pairwise_append, List.pairwise_map, List.pairwise_map]
    refine ⟨ih.imp (fun h1 h2 => h1 (List.cons.inj h2).2), ih.imp (fun h1 h2 => h1 (List.cons.inj h2).2), ?_⟩
    intro x hx y hy
    simp only [List.mem_map] at hx hy
    obtain ⟨a, -, rfl⟩ := hx
    obtain ⟨b, -, rfl⟩ := hy
    intro h
    exact Bool.noConfusion (List.cons.inj h).1

theorem allMasks_mem_iff (n : Nat) (msk : List Bool) : msk ∈ allMasks n ↔ msk.length = n :=
  ⟨length_of_mem_allMasks n msk, mem_allMasks n msk⟩

theorem f2_le_two (q s : Int) : f2 q s ≤ 2 := by
  unfold f2; split <;> split <;> omega

/-- `0 ≤ DFRnum ≤ 2 b^m` (the lower bound is the type `Nat`), i.e. `0 ≤ DFR(e) ≤ 1`. -/
theorem DFRnum_le (q : Int) (a b : Nat) (hab : a ≤ b) (e : List Int) : DFRnum q a b e ≤ 2 * b ^ e.length := by
  unfold DFRnum
  have h1 := nat_sum_map_mul (allMasks e.length) (weight a b) 2
  rw [weight_total a b hab] at h1
  rw [← h1]
  apply sum_map_le
  intro msk _
  have := Nat.mul_le_mul_left (weight a b msk) (f2_le_two q (maskSum e msk))
  rw [Nat.mul_comm 2]; exact this

/-- T1-M in zero form: `DFR(e) = 0 ↔ U < L ∧ V < L₋`. -/
theorem T1M_zero_iff (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) :
    DFRnum q a b e = 0 ↔ (U q e < L q ∧ V q e < Lm q) := by
  have hT := T1M q hq a b ha hab e
  constructor
  · intro h0
    have hn : ¬ (L q ≤ U q e ∨ Lm q ≤ V q e) := fun h => by have := hT.mpr h; omega
    omega
  · intro h
    have hn : ¬ (0 < DFRnum q a b e) := fun hp => by rcases hT.mp hp with h' | h' <;> omega
    omega

/-! ### i.i.d. weighted keys -/

/-- Append one more i.i.d. coordinate to every key (the new coordinate is put in front). -/
def extend (d : List (Nat × Int)) : List (Nat × List Int) → List (Nat × List Int)
  | [] => []
  | (w, k) :: rest => d.map (fun p => (w * p.1, p.2 :: k)) ++ extend d rest

/-- All keys of length `m` with their weights; `m = 0`: the empty key with weight 1. -/
def keys (d : List (Nat × Int)) : Nat → List (Nat × List Int)
  | 0 => [(1, [])]
  | m + 1 => extend d (keys d m)

/-- Total atom weight `W`. -/
def total (d : List (Nat × Int)) : Nat := (d.map Prod.fst).sum

/-- Weighted sum `Σ_{(w,k) ∈ K} w · g(k)`. -/
def sumK (K : List (Nat × List Int)) (g : List Int → Nat) : Nat := (K.map (fun p => p.1 * g p.2)).sum

theorem keys_zero (d : List (Nat × Int)) : keys d 0 = [(1, [])] := rfl

theorem keys_length (d : List (Nat × Int)) (m : Nat) : ∀ p ∈ keys d m, p.2.length = m := by
  induction m with
  | zero => intro p hp; simp [keys] at hp; simp [hp]
  | succ m ih =>
    have gen : ∀ K : List (Nat × List Int), (∀ p ∈ K, p.2.length = m) → ∀ p ∈ extend d K, p.2.length = m + 1 := by
      intro K
      induction K with
      | nil => intro _ p hp; simp [extend] at hp
      | cons k rest ihK =>
        obtain ⟨w, kk⟩ := k
        intro hK p hp
        simp only [extend, List.mem_append, List.mem_map] at hp
        rcases hp with ⟨x, -, rfl⟩ | hp
        · simp [hK (w, kk) (List.mem_cons_self _ _)]
        · exact ihK (fun p hp => hK p (List.mem_cons_of_mem _ hp)) p hp
    exact gen (keys d m) ih

theorem sumK_append (K1 K2 : List (Nat × List Int)) (g : List Int → Nat) :
    sumK (K1 ++ K2) g = sumK K1 g + sumK K2 g := by
  unfold sumK; rw [List.map_append, nat_sum_append]

theorem sumK_zero (K : List (Nat × List Int)) : sumK K (fun _ => 0) = 0 := by
  unfold sumK
  rw [sum_map_congr K _ (fun _ => 0) (fun p _ => Nat.mul_zero p.1), sum_map_zero]

theorem sumK_add (K : List (Nat × List Int)) (f g : List Int → Nat) :
    sumK K (fun k => f k + g k) = sumK K f + sumK K g := by
  unfold sumK
  rw [← sum_map_add]
  exact sum_map_congr K _ _ (fun p _ => Nat.mul_add p.1 _ _)

theorem sumK_congr (K : List (Nat × List Int)) (f g : List Int → Nat) (h : ∀ k, f k = g k) :
    sumK K f = sumK K g := by
  have : f = g := funext h
  rw [this]

theorem sumK_le (K : List (Nat × List Int)) (f g : List Int → Nat) (h : ∀ k, f k ≤ g k) :
    sumK K f ≤ sumK K g := by
  unfold sumK
  exact sum_map_le K _ _ (fun p _ => Nat.mul_le_mul_left p.1 (h p.2))

theorem sumK_ite (K : List (Nat × List Int)) (c : Prop) [Decidable c] (f : List Int → Nat) :
    sumK K (fun k => if c then f k else 0) = if c then sumK K f else 0 := by
  by_cases hc : c
  · simp only [hc, if_true]
  · simp only [hc, if_false]; exact sumK_zero K

/-- Adding one coordinate: `Σ_{extend} g = Σ_{(w,x) ∈ d} w · Σ_K g(x :: ·)`. -/
theorem sumK_extend (d : List (Nat × Int)) (K : List (Nat × List Int)) (g : List Int → Nat) :
    sumK (extend d K) g = (d.map (fun p => p.1 * sumK K (fun k => g (p.2 :: k)))).sum := by
  induction K with
  | nil =>
    simp only [extend]
    rw [sum_map_congr d _ (fun _ => 0) (fun p _ => by simp [sumK])]
    rw [sum_map_zero]; rfl
  | cons k rest ih =>
    obtain ⟨w, kk⟩ := k
    simp only [extend]
    rw [sumK_append, ih]
    have h1 : sumK (d.map (fun p => (w * p.1, p.2 :: kk))) g = (d.map (fun p => p.1 * (w * g (p.2 :: kk)))).sum := by
      unfold sumK; rw [List.map_map]
      exact sum_map_congr d _ _ (fun p _ => by simp only [Function.comp]; rw [Nat.mul_assoc, Nat.mul_left_comm])
    rw [h1, ← sum_map_add]
    apply sum_map_congr
    intro p _
    simp only [sumK, List.map_cons, List.sum_cons]
    rw [Nat.mul_add]

/-- Normalisation of the i.i.d. key distribution: `Σ weights = W^m` (the empty key has weight 1). -/
theorem keys_total (d : List (Nat × Int)) (m : Nat) : sumK (keys d m) (fun _ => 1) = total d ^ m := by
  induction m with
  | zero => rfl
  | succ m ih =>
    simp only [keys]
    rw [sumK_extend]
    rw [sum_map_congr d _ (fun p => total d ^ m * p.1) (fun p _ => by rw [ih, Nat.mul_comm])]
    rw [nat_sum_map_mul, Nat.pow_succ]
    rfl

theorem denom_pos (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) : 0 < total d ^ m :=
  Nat.pos_pow_of_pos m hW

/-- The key list is a finite weighted distribution in the sense of `InclusionExclusion.mass`. -/
theorem mass_eq_sumK (P : List Int → Bool) (K : List (Nat × List Int)) :
    mass P K = sumK K (fun k => if P k then 1 else 0) := by
  induction K with
  | nil => rfl
  | cons k rest ih =>
    obtain ⟨w, kk⟩ := k
    simp only [mass, sumK, List.map_cons, List.sum_cons] at *
    rw [ih]; split <;> simp

/-! ### Coefficients of G^m -/

def up (q x : Int) : Nat := (max (cent q x) 0).toNat
def vp (q x : Int) : Nat := (max (-cent q x) 0).toNat

theorem up_cast (q x : Int) : (up q x : Int) = max (cent q x) 0 := Int.toNat_of_nonneg (by omega)
theorem vp_cast (q x : Int) : (vp q x : Int) = max (-cent q x) 0 := Int.toNat_of_nonneg (by omega)

theorem posSum_nonneg (c : List Int) : 0 ≤ posSum c := by
  induction c with
  | nil => simp [posSum]
  | cons x xs ih => simp only [posSum]; omega

theorem negSum_nonneg (c : List Int) : 0 ≤ negSum c := by
  induction c with
  | nil => simp [negSum]
  | cons x xs ih => simp only [negSum]; omega

theorem U_nonneg (q : Int) (k : List Int) : 0 ≤ U q k := posSum_nonneg _
theorem V_nonneg (q : Int) (k : List Int) : 0 ≤ V q k := negSum_nonneg _
theorem U_cons (q x : Int) (k : List Int) : U q (x :: k) = up q x + U q k := by
  rw [up_cast]; rfl
theorem V_cons (q x : Int) (k : List Int) : V q (x :: k) = vp q x + V q k := by
  rw [vp_cast]; rfl

/-- `coef q d m u v = [X^u Y^v] G(X,Y)^m` by the convolution recursion (`G^0 = 1`). -/
def coef (q : Int) (d : List (Nat × Int)) : Nat → Nat → Nat → Nat
  | 0, u, v => if u = 0 ∧ v = 0 then 1 else 0
  | m + 1, u, v => (d.map (fun p => if up q p.2 ≤ u ∧ vp q p.2 ≤ v
                                     then p.1 * coef q d m (u - up q p.2) (v - vp q p.2) else 0)).sum

/-- Indicator of `U = u ∧ V = v`. -/
def indUV (q : Int) (u v : Nat) (k : List Int) : Nat := if U q k = u ∧ V q k = v then 1 else 0

theorem indUV_cons (q x : Int) (u v : Nat) (k : List Int) :
    indUV q u v (x :: k) = if up q x ≤ u ∧ vp q x ≤ v then indUV q (u - up q x) (v - vp q x) k else 0 := by
  unfold indUV
  rw [U_cons, V_cons]
  have h1 := U_nonneg q k
  have h2 := V_nonneg q k
  by_cases c : up q x ≤ u ∧ vp q x ≤ v
  · rw [if_pos c]
    have e1 : ((u - up q x : Nat) : Int) = (u : Int) - up q x := by omega
    have e2 : ((v - vp q x : Nat) : Int) = (v : Int) - vp q x := by omega
    rw [e1, e2]
    by_cases d1 : U q k = ↑u - ↑(up q x) ∧ V q k = ↑v - ↑(vp q x)
    · rw [if_pos d1, if_pos (by omega)]
    · rw [if_neg d1, if_neg (by omega)]
  · rw [if_neg c, if_neg (by omega)]

/-- Specification of the coefficients: `[X^u Y^v] G^m` is the weight of the keys of length m with `U = u, V = v`. -/
theorem coef_spec (q : Int) (d : List (Nat × Int)) (m : Nat) :
    ∀ u v, coef q d m u v = sumK (keys d m) (indUV q u v) := by
  induction m with
  | zero =>
    intro u v
    show (if u = 0 ∧ v = 0 then 1 else 0) = 1 * (if U q [] = u ∧ V q [] = v then 1 else 0) + 0
    have hU : U q [] = 0 := rfl
    have hV : V q [] = 0 := rfl
    rw [hU, hV]
    by_cases c : u = 0 ∧ v = 0
    · rw [if_pos c, if_pos (by omega)]; rfl
    · rw [if_neg c, if_neg (by omega)]; rfl
  | succ m ih =>
    intro u v
    simp only [coef, keys]
    rw [sumK_extend]
    apply sum_map_congr
    intro p _
    rw [sumK_congr _ _ (fun k => if up q p.2 ≤ u ∧ vp q p.2 ≤ v then indUV q (u - up q p.2) (v - vp q p.2) k else 0)
          (fun k => indUV_cons q p.2 u v k)]
    rw [sumK_ite, ← ih]
    split <;> simp

/-! ### Exact zero mass -/

/-- Double sum `Σ_{u<A} Σ_{v<B} f u v`. -/
def rect (f : Nat → Nat → Nat) (A B : Nat) : Nat :=
  ((List.range A).map (fun u => ((List.range B).map (fun v => f u v)).sum)).sum

theorem sum_sumK {α : Type} (l : List α) (K : List (Nat × List Int)) (g : α → List Int → Nat) :
    (l.map (fun i => sumK K (g i))).sum = sumK K (fun k => (l.map (fun i => g i k)).sum) := by
  induction l with
  | nil => simp only [List.map_nil, List.sum_nil]; exact (sumK_zero K).symm
  | cons i rest ih =>
    simp only [List.map_cons, List.sum_cons]
    rw [ih, ← sumK_add]

theorem range_ind_v (Uk Vk u : Int) (hV : 0 ≤ Vk) (B : Nat) :
    ((List.range B).map (fun v : Nat => if Uk = u ∧ Vk = v then 1 else 0)).sum = if Uk = u ∧ Vk < B then 1 else 0 := by
  induction B with
  | zero => simp only [List.range_zero, List.map_nil, List.sum_nil]; rw [if_neg (by omega)]
  | succ B ih =>
    rw [List.range_succ, List.map_append, nat_sum_append, ih]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]
    split <;> split <;> split <;> omega

theorem range_ind_u (Uk Vk : Int) (B : Nat) (hU : 0 ≤ Uk) (A : Nat) :
    ((List.range A).map (fun u : Nat => if Uk = u ∧ Vk < B then 1 else 0)).sum = if Uk < A ∧ Vk < B then 1 else 0 := by
  induction A with
  | zero => simp only [List.range_zero, List.map_nil, List.sum_nil]; rw [if_neg (by omega)]
  | succ A ih =>
    rw [List.range_succ, List.map_append, nat_sum_append, ih]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]
    split <;> split <;> split <;> omega

theorem rect_sumK (q : Int) (K : List (Nat × List Int)) (A B : Nat) :
    rect (fun u v => sumK K (indUV q u v)) A B = sumK K (fun k => if U q k < A ∧ V q k < B then 1 else 0) := by
  unfold rect
  rw [sum_map_congr (List.range A) _ (fun u => sumK K (fun k => if U q k = u ∧ V q k < B then 1 else 0))]
  · rw [sum_sumK]
    apply sumK_congr
    intro k
    exact range_ind_u (U q k) (V q k) B (U_nonneg q k) A
  · intro u _
    rw [sum_sumK]
    apply sumK_congr
    intro k
    exact range_ind_v (U q k) (V q k) u (V_nonneg q k) B

/-- Numerator of `P0 = Pr_e[DFR(e) = 0]`: the weight of the keys of length `m` with `DFRnum = 0`. -/
def P0num (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) : Nat :=
  sumK (keys d m) (fun k => if DFRnum q a b k = 0 then 1 else 0)

/-- **Exact P0 (Corollary 7, generating-function form).** For q ≥ 4, 0 < a < b, any finite atom list `d` and any m:
    `P0num = Σ_{u<L} Σ_{v<L₋} [X^u Y^v] G^m`. -/
theorem exact_P0_num (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (m : Nat) :
    P0num q a b d m = rect (coef q d m) (L q).toNat (Lm q).toNat := by
  have hL : ((L q).toNat : Int) = L q := Int.toNat_of_nonneg (by have := L_pos q hq; omega)
  have hLm : ((Lm q).toNat : Int) = Lm q := Int.toNat_of_nonneg (by have := L_pos q hq; have := L_le_Lm q; omega)
  have e1 : coef q d m = fun u v => sumK (keys d m) (indUV q u v) := funext (fun u => funext (fun v => coef_spec q d m u v))
  rw [e1, rect_sumK]
  unfold P0num
  apply sumK_congr
  intro k
  have hz := T1M_zero_iff q hq a b ha hab k
  rw [hL, hLm]
  by_cases c : DFRnum q a b k = 0
  · rw [if_pos c, if_pos (hz.mp c)]
  · rw [if_neg c, if_neg (fun h => c (hz.mpr h))]

/-- `P0num ≤ W^m`, i.e. `P0 ≤ 1`. -/
theorem P0num_le_total (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) : P0num q a b d m ≤ total d ^ m := by
  rw [← keys_total d m]
  apply sumK_le
  intro k; split <;> omega

/-! ### Truncated dynamic programme -/

/-- The same recursion, but every state with `u ≥ A` or `v ≥ B` is dropped (set to 0) at each step. -/
def tcoef (q : Int) (d : List (Nat × Int)) (A B : Nat) : Nat → Nat → Nat → Nat
  | 0, u, v => if u = 0 ∧ v = 0 then 1 else 0
  | m + 1, u, v => if u < A ∧ v < B then
      (d.map (fun p => if up q p.2 ≤ u ∧ vp q p.2 ≤ v
                       then p.1 * tcoef q d A B m (u - up q p.2) (v - vp q p.2) else 0)).sum else 0

/-- Dropping states outside the rectangle loses nothing inside it: increments `u(x), v(x)` are nonnegative, so every
    predecessor of a state in `[0,A) × [0,B)` is again in the rectangle. -/
theorem tcoef_eq (q : Int) (d : List (Nat × Int)) (A B m : Nat) :
    ∀ u v, u < A → v < B → tcoef q d A B m u v = coef q d m u v := by
  induction m with
  | zero => intro u v _ _; rfl
  | succ m ih =>
    intro u v hu hv
    simp only [tcoef, coef]
    rw [if_pos ⟨hu, hv⟩]
    apply sum_map_congr
    intro p _
    by_cases c : up q p.2 ≤ u ∧ vp q p.2 ≤ v
    · rw [if_pos c, if_pos c, ih _ _ (by omega) (by omega)]
    · rw [if_neg c, if_neg c]

theorem rect_congr (f g : Nat → Nat → Nat) (A B : Nat) (h : ∀ u v, u < A → v < B → f u v = g u v) :
    rect f A B = rect g A B := by
  unfold rect
  apply sum_map_congr
  intro u hu
  apply sum_map_congr
  intro v hv
  exact h u v (List.mem_range.mp hu) (List.mem_range.mp hv)

/-- **Exact P0 via the truncated DP** on the rectangle `[0, L) × [0, L₋)`. -/
theorem exact_P0_trunc (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (m : Nat) :
    P0num q a b d m = rect (tcoef q d (L q).toNat (Lm q).toNat m) (L q).toNat (Lm q).toNat := by
  rw [exact_P0_num q hq a b ha hab d m]
  exact rect_congr _ _ _ _ (fun u v hu hv => (tcoef_eq q d _ _ m u v hu hv).symm)

/-- `Pr[D] = 1 − P0`: in numerator form, `mass(D) + P0num = W^m`. -/
theorem P0_complement (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) :
    sumK (keys d m) (fun k => if DFRnum q a b k = 0 then 0 else 1) + P0num q a b d m = total d ^ m := by
  rw [← keys_total d m]
  unfold P0num
  rw [← sumK_add]
  apply sumK_congr
  intro k; split <;> rfl

/-! ### The noise laws of the archived tables (integer weights, common denominator `W`) -/

/-- CBD(η) with weights `C(2η, η+k)`, total `4^η`. -/
def binom : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => binom n k + binom n (k + 1)

def cbd (η : Nat) : List (Nat × Int) :=
  (List.range (2 * η + 1)).map (fun i => (binom (2 * η) i, (i : Int) - η))

/-- Uniform on `[-B, B]`, weight 1 each, total `2B + 1`. -/
def unif (B : Nat) : List (Nat × Int) := (List.range (2 * B + 1)).map (fun i : Nat => ((1 : Nat), (i : Int) - (B : Int)))

/-- The sparse law `{-2, 0, 2}` with weight 1 each, total 3. -/
def sparse2 : List (Nat × Int) := [(1, -2), (1, 0), (1, 2)]

theorem cbd1_total : total (cbd 1) = 4 := by decide
theorem cbd2_total : total (cbd 2) = 16 := by decide
theorem cbd3_total : total (cbd 3) = 64 := by decide
theorem unif1_total : total (unif 1) = 3 := by decide
theorem unif2_total : total (unif 2) = 5 := by decide
theorem sparse2_total : total sparse2 = 3 := by decide

end Phase30
