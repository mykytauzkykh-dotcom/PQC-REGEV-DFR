/-
Phase 30.27 (part C): T3 = thm:mean (finite parts) and prop:finite of revision 3, natural weights.

Notation (weights, not probabilities): key atoms wa at ±1, w0 at 0 (W = 2wa + w0, a = wa/W, b = (wa+w0)/W);
selector ρ = r/s. Thinned coordinate S_i = r_i e_i has weights U = r·wa at ±1 and V0 = r·w0 + (s−r)·W at 0
(total s·W; u = U/(sW), 1 − 2u = V0/(sW)).

  * `EN = Σ_keys DFRnum` is the numerator of E[DFR(e)] (E[DFR] = EN/(2·W^m·s^m)); E[W_m | D] = EN/(2·s^Δ·r^L·ZD).
  * `EN_pushforward`: EN = Σ_v v·MD(v) — the same mean computed from the pushforward law used for T2.
  * `T3_exact`: EN = (2α₊+2α₋)·J[S = L] + 4·J[S > L] with the unconditional S (J = joint key×selector mass).
  * `J_thin`: J[S ∈ ·] is the key mass of the thinned ternary law (U, V0, U).
  * `J_point`: J[S = m−d] = Σ_{b ≤ ⌊d/2⌋} C(m, m−d+b)·C(d−b, b)·U^{m−d+2b}·V0^{d−2b} (trinomial; d ≤ m).
  * `tau_kappa`: τ_Δ·(wa+w0)^Δ = W^m t_Δ·r^L·V0^Δ, i.e. τ_Δ/(ρ^L t_Δ) = κ^Δ exactly.
  * `EW_closed`, `R_gt_one`: E[W] = ᾱ(1−θρ)^Δ and R > 1; `ratio_pow`: R^Δ > 1 ⇔ Δ ≥ 1.
  * `finite_a`, `finite_b`, `finite_c`: Proposition prop:finite (a), (b), (c), cross-multiplied.
-/
import Phase30Formal.CondLaw

namespace Phase30

theorem pow_lt_pow_of_lt (a b : Nat) (h : a < b) : ∀ n, 0 < n → a ^ n < b ^ n := by
  intro n hn
  induction n with
  | zero => omega
  | succ n ih =>
    cases n with
    | zero => simp; exact h
    | succ n =>
      rw [Nat.pow_succ, Nat.pow_succ]
      exact Nat.mul_lt_mul_of_lt_of_le (ih (by omega)) (Nat.le_of_lt h) (by omega)

/-! ### The joint key × selector mass through the thinned law -/

/-- Weight of 0 in the thinned law. -/
def V0w (r s wa w0 : Nat) : Nat := r * w0 + (s - r) * (wa + w0 + wa)

theorem wmass_selSum (r s : Nat) (k : List Int) (P : Int → Bool) :
    wmass r s k P = selSum r s k (fun y => if P y then 1 else 0) := rfl

/-- J[S ∈ P] equals the mass of the thinned ternary law (U, V0, U) on {Σ ∈ P}. -/
theorem J_thin (r s wa w0 m : Nat) (P : Int → Bool) :
    jmass r s (tern wa w0 wa) m P
      = sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if P k.sum then 1 else 0) := by
  unfold jmass
  simp only [wmass_selSum]
  rw [thin_sum r s (tern wa w0 wa) m (fun y => if P y then 1 else 0)]
  exact law_equiv_sum _ _ (thin_tern r s wa w0) m (fun y => if P y then 1 else 0)

/-- Trinomial point mass: J[S = m−d] = Σ_{b=0}^{⌊d/2⌋} C(m,m−d+b)·C(d−b,b)·U^{m−d+b}·U^b·V0^{d−2b} (d ≤ m). -/
def Jpt (r s wa w0 m d : Nat) : Nat :=
  sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if k.sum = (m : Int) - (d : Int) then 1 else 0)

def trterm (U V0 m d b : Nat) : Nat := tri m (m - d + b) b * U ^ (m - d + b) * U ^ b * V0 ^ (d - 2 * b)

theorem J_point (r s wa w0 m d : Nat) (hd : d ≤ m) :
    Jpt r s wa w0 m d = rsum (d / 2 + 1) (trterm (r * wa) (V0w r s wa w0) m d) := by
  unfold Jpt
  rw [sumK_congr_mem _ _ (fun k => (fun (A B : Nat) => if (A : Int) - (B : Int) = (m : Int) - (d : Int) then 1 else 0)
      (k.count 1) (k.count (-1))) (fun p hp => by
    dsimp only
    rw [sum_tern p.2 (keys_tern _ _ _ m p hp)])]
  rw [sumK_counts (r * wa) (V0w r s wa w0) (r * wa) m (fun (A B : Nat) => if (A : Int) - (B : Int) = (m : Int) - (d : Int) then 1 else 0)]
  rw [rsum_swap]
  -- for each B, the A-sum picks A = m - d + B
  rw [rsum_congr _ _ (fun B => if m - d + B < m + 1 then cmass (r * wa) (V0w r s wa w0) (r * wa) m (m - d + B) B else 0)
    (fun B _ => by
      dsimp only
      rw [rsum_congr _ _ (fun A => if A = m - d + B then cmass (r * wa) (V0w r s wa w0) (r * wa) m A B else 0) (fun A _ => by
        dsimp only
        by_cases h : A = m - d + B
        · rw [if_pos (by omega), if_pos h, Nat.mul_one]
        · rw [if_neg (by omega), if_neg h, Nat.mul_zero])]
      rw [rsum_ind])]
  rw [show m + 1 = (d / 2 + 1) + (m - d / 2) by omega, rsum_extend_zero]
  · apply rsum_congr; intro b hb
    rw [if_pos (by omega), cmass_closed]
    unfold trterm
    rw [show m - (m - d + b) - b = d - 2 * b by omega]
  · intro b hb
    by_cases h : m - d + b < d / 2 + 1 + (m - d / 2)
    · rw [if_pos h, cmass_closed, tri_zero m _ _ (by omega)]; simp
    · rw [if_neg h]

theorem trterm_zero (U V0 m d : Nat) (hd : d ≤ m) : trterm U V0 m d 0 = binom m d * U ^ (m - d) * V0 ^ d := by
  unfold trterm tri
  simp only [Nat.add_zero, binom_zero_right, Nat.mul_one, Nat.pow_zero, Nat.mul_zero, Nat.sub_zero]
  rw [← binom_symm m d hd]

/-- τ_d = C(m,d)·U^{m−d}·V0^d (the b = 0 term). -/
def tau (r s wa w0 m d : Nat) : Nat := binom m d * (r * wa) ^ (m - d) * V0w r s wa w0 ^ d

/-! ### Thinned keys: |Σ| ≤ m, and the event S > L -/

theorem sum_abs_le (k : List Int) (hk : Tern k) : -(k.length : Int) ≤ k.sum ∧ k.sum ≤ k.length := by
  induction k with
  | nil => simp
  | cons x xs ih =>
    have hx := hk x (List.mem_cons_self _ _)
    have ih' := ih (fun y hy => hk y (List.mem_cons_of_mem _ hy))
    simp only [List.sum_cons, List.length_cons]
    push_cast
    rcases hx with rfl | rfl | rfl <;> omega

/-- J[S > L] = Σ_{d<Δ} J[S = m−d]. -/
theorem J_gt (r s wa w0 m Lq : Nat) (hLm : Lq ≤ m) :
    sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if (Lq : Int) < k.sum then 1 else 0)
      = rsum (m - Lq) (fun d => Jpt r s wa w0 m d) := by
  unfold Jpt
  rw [← sumK_rsum]
  apply sumK_congr_mem; intro p hp
  have hb := sum_abs_le p.2 (keys_tern _ _ _ m p hp)
  have hl := keys_length (tern (r * wa) (V0w r s wa w0) (r * wa)) m p hp
  rw [hl] at hb
  by_cases h : (Lq : Int) < p.2.sum
  · rw [if_pos h]
    rw [rsum_congr _ _ (fun d => if d = (m - p.2.sum).toNat then 1 else 0) (fun d _ => by
      dsimp only
      by_cases h' : p.2.sum = (m : Int) - (d : Int)
      · rw [if_pos h', if_pos (by omega)]
      · rw [if_neg h', if_neg (by omega)])]
    rw [rsum_ind, if_pos (by omega)]
  · rw [if_neg h]
    rw [rsum_congr _ _ (fun _ => 0) (fun d hd => by dsimp only; rw [if_neg (by omega)]), rsum_zero]

/-! ### T3: exact conditional mean -/

/-- Numerator of E[DFR(e)]: E[DFR] = EN / (2 W^m s^m); E[W_m | D] = EN / (2 s^Δ r^L ZD). -/
def EN (q : Int) (r s wa w0 m : Nat) : Nat := sumK (KT wa w0 m) (fun k => DFRnum q r s k)

/-- The conditional mean computed from the pushforward law of T2: EN = Σ_v v·MD(v). -/
theorem EN_pushforward (q : Int) (r s wa w0 m : Nat) (hrs : r ≤ s) :
    EN q r s wa w0 m = rsum (2 * s ^ m + 1) (fun v => v * MD q r s wa w0 m v) := by
  unfold EN MD
  rw [rsum_congr _ _ (fun v => sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ DFRnum q r s k = v then v else 0))
    (fun v _ => by
      dsimp only
      rw [← sumK_mul_left]; apply sumK_congr; intro k; split <;> simp)]
  rw [← sumK_rsum]
  apply sumK_congr_mem; intro p hp
  have hb := DFRnum_le q r s hrs p.2
  rw [keys_length (tern wa w0 wa) m p hp] at hb
  rw [rsum_congr _ _ (fun v => if v = DFRnum q r s p.2 then DFRnum q r s p.2 else 0) (fun v _ => by
    dsimp only
    by_cases h : DFRnum q r s p.2 = v
    · by_cases h0 : 0 < DFRnum q r s p.2
      · rw [if_pos ⟨h0, h⟩, if_pos h.symm, h]
      · rw [if_neg (fun h' => h0 h'.1), if_pos h.symm]; omega
    · rw [if_neg (fun h' => h h'.2), if_neg (fun h' => h h'.symm)])]
  rw [rsum_ind, if_pos (by omega)]

/-- **T3 (exact, every m).** EN = (2α₊ + 2α₋)·J[S = L] + 4·J[S > L], with S = Σ r_i e_i unconditional
    (i.e. E[W_m | D] = ((α₊+α₋) Pr[S=L] + 2 Pr[S>L]) / (ρ^L Pr[D])), and J given by the thinned trinomial law. -/
theorem T3_exact (q : Int) (r s wa w0 m : Nat) (hq : 4 ≤ q) (hmh : (m : Int) ≤ h q) (hLm : L q ≤ (m : Int)) :
    EN q r s wa w0 m = (a2p q + a2m q) * Jpt r s wa w0 m (m - (L q).toNat)
      + 4 * rsum (m - (L q).toNat) (fun d => Jpt r s wa w0 m d) := by
  have hLc := Lq_cast q hq
  unfold EN KT
  rw [perkey_uncond_sym q 1 hq r s (tern wa w0 wa) m (fun p hp => by
      simp only [tern, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hp
      rcases hp with rfl | rfl | rfl <;> simp) (by omega) (tern_sym wa w0)]
  rw [J_thin, J_thin, ← J_gt r s wa w0 m (L q).toNat (by omega)]
  unfold Jpt
  congr 2
  · apply sumK_congr; intro k
    have : ((m : Int) - ((m - (L q).toNat : Nat) : Int)) = L q := by omega
    rw [this]; simp
  · apply sumK_congr; intro k
    rw [hLc]; simp


/-! ### prop:finite (a): trinomial point mass between τ_d and τ_d/(1−λ) -/

/-- Ratio of consecutive trinomial terms, with any D ≥ d: T_{b+1}·(m−D+1)·V0² ≤ T_b·D²·U². -/
theorem trterm_ratio (U V0 m d D : Nat) (hdD : d ≤ D) (hDm : D ≤ m) (b : Nat) :
    trterm U V0 m d (b + 1) * ((m - D + 1) * V0 ^ 2) ≤ trterm U V0 m d b * (D ^ 2 * U ^ 2) := by
  unfold trterm
  by_cases hb : 2 * (b + 1) ≤ d
  · have R := tri_ratio m (m - d + b) b
    have eA : m - d + (b + 1) = m - d + b + 1 := by omega
    rw [eA]
    have eC : m - (m - d + b) - b = d - 2 * b := by omega
    rw [eC] at R
    have eV : d - 2 * b = (d - 2 * (b + 1)) + 2 := by omega
    -- T_{b+1}·(A+1)(B+1)·V0² = T_b·C(C−1)·U²
    have key : tri m (m - d + b + 1) (b + 1) * U ^ (m - d + b + 1) * U ^ (b + 1) * V0 ^ (d - 2 * (b + 1))
          * (((m - d + b) + 1) * (b + 1)) * V0 ^ 2
        = tri m (m - d + b) b * U ^ (m - d + b) * U ^ b * V0 ^ (d - 2 * b) * ((d - 2 * b) * (d - 2 * b - 1)) * U ^ 2 := by
      calc tri m (m - d + b + 1) (b + 1) * U ^ (m - d + b + 1) * U ^ (b + 1) * V0 ^ (d - 2 * (b + 1))
            * (((m - d + b) + 1) * (b + 1)) * V0 ^ 2
          = (tri m (m - d + b + 1) (b + 1) * (((m - d + b) + 1) * (b + 1)))
            * (U ^ (m - d + b + 1) * U ^ (b + 1) * (V0 ^ (d - 2 * (b + 1)) * V0 ^ 2)) := by ac_rfl
        _ = (tri m (m - d + b) b * ((d - 2 * b) * (d - 2 * b - 1)))
            * (U ^ (m - d + b + 1) * U ^ (b + 1) * (V0 ^ (d - 2 * (b + 1)) * V0 ^ 2)) := by rw [R]
        _ = _ := by
            rw [← Nat.pow_add V0, ← eV, Nat.pow_succ, Nat.pow_succ, Nat.pow_two]; ac_rfl
    -- (m−D+1) ≤ (A+1)(B+1) and C(C−1) ≤ D²
    have h1 : m - D + 1 ≤ ((m - d + b) + 1) * (b + 1) :=
      Nat.le_trans (by omega : m - D + 1 ≤ (m - d + b) + 1) (Nat.le_mul_of_pos_right _ (by omega))
    have h2 : (d - 2 * b) * (d - 2 * b - 1) ≤ D ^ 2 := by
      rw [Nat.pow_two]; exact Nat.mul_le_mul (by omega) (by omega)
    calc tri m (m - d + b + 1) (b + 1) * U ^ (m - d + b + 1) * U ^ (b + 1) * V0 ^ (d - 2 * (b + 1)) * ((m - D + 1) * V0 ^ 2)
        ≤ tri m (m - d + b + 1) (b + 1) * U ^ (m - d + b + 1) * U ^ (b + 1) * V0 ^ (d - 2 * (b + 1))
            * ((((m - d + b) + 1) * (b + 1)) * V0 ^ 2) := Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ h1)
      _ = tri m (m - d + b) b * U ^ (m - d + b) * U ^ b * V0 ^ (d - 2 * b) * ((d - 2 * b) * (d - 2 * b - 1)) * U ^ 2 := by
          rw [← key]; ac_rfl
      _ ≤ tri m (m - d + b) b * U ^ (m - d + b) * U ^ b * V0 ^ (d - 2 * b) * D ^ 2 * U ^ 2 :=
          Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ h2)
      _ = _ := by ac_rfl
  · rw [tri_zero m _ _ (by omega)]; simp

/-- **prop:finite (a)**: τ_d ≤ J[S = m−d] ≤ τ_d/(1−λ), λ = D²U²/((m−D+1)V0²) for any D with d ≤ D ≤ m
    (D = d is the printed λ_d); additive form J·Λd ≤ τ·Λd + J·Λn, no hypothesis on λ needed. -/
theorem finite_a (r s wa w0 m d D : Nat) (hdD : d ≤ D) (hDm : D ≤ m) :
    tau r s wa w0 m d ≤ Jpt r s wa w0 m d
    ∧ Jpt r s wa w0 m d * ((m - D + 1) * V0w r s wa w0 ^ 2)
        ≤ tau r s wa w0 m d * ((m - D + 1) * V0w r s wa w0 ^ 2) + Jpt r s wa w0 m d * (D ^ 2 * (r * wa) ^ 2) := by
  have hd : d ≤ m := by omega
  rw [J_point r s wa w0 m d hd]
  have t0 : tau r s wa w0 m d = trterm (r * wa) (V0w r s wa w0) m d 0 := by
    rw [trterm_zero _ _ m d hd]; rfl
  rw [t0, rsum_shift]
  constructor
  · omega
  · have G := geom_tail (trterm (r * wa) (V0w r s wa w0) m d) _ _ (trterm_ratio (r * wa) (V0w r s wa w0) m d D hdD hDm) (d / 2)
    rw [Nat.add_mul, Nat.add_mul]
    rw [Nat.add_mul] at G
    omega

/-! ### τ ratio (ε') and κ -/

/-- τ_{d−1}·(m−d+1)·V0 = τ_d·d·U. -/
theorem tau_step (r s wa w0 m d : Nat) (hd : d + 1 ≤ m) :
    tau r s wa w0 m d * ((m - d) * V0w r s wa w0) = tau r s wa w0 m (d + 1) * ((d + 1) * (r * wa)) := by
  unfold tau
  have I1 := binom_succ_mul m d
  have e : m - d = (m - (d + 1)) + 1 := by omega
  rw [e, Nat.pow_succ (r * wa), Nat.pow_succ (V0w r s wa w0)]
  calc binom m d * ((r * wa) ^ (m - (d + 1)) * (r * wa)) * V0w r s wa w0 ^ d * ((m - (d + 1) + 1) * V0w r s wa w0)
      = (binom m d * (m - (d + 1) + 1)) * ((r * wa) ^ (m - (d + 1)) * (r * wa) * (V0w r s wa w0 ^ d * V0w r s wa w0)) := by ac_rfl
    _ = (binom m (d + 1) * (d + 1)) * ((r * wa) ^ (m - (d + 1)) * (r * wa) * (V0w r s wa w0 ^ d * V0w r s wa w0)) := by
        rw [I1, ← e]
    _ = _ := by ac_rfl

/-- Downward geometric bound: Σ_{d<Δ} τ_d·E'd ≤ (τ_Δ + Σ_{d<Δ} τ_d)·E'n, E'n = Δ·U, E'd = (m−Δ+1)·V0
    (Σ_{d<Δ} τ_d ≤ τ_Δ·ε'/(1−ε')). -/
theorem tau_tail (r s wa w0 m Δ : Nat) (hΔ : Δ ≤ m) :
    rsum Δ (fun d => tau r s wa w0 m d) * ((m - Δ + 1) * V0w r s wa w0)
      ≤ (tau r s wa w0 m Δ + rsum Δ (fun d => tau r s wa w0 m d)) * (Δ * (r * wa)) := by
  let f : Nat → Nat := fun i => if i ≤ Δ then tau r s wa w0 m (Δ - i) else 0
  have hf : ∀ i, f (i + 1) * ((m - Δ + 1) * V0w r s wa w0) ≤ f i * (Δ * (r * wa)) := by
    intro i
    simp only [f]
    by_cases hi : i + 1 ≤ Δ
    · rw [if_pos hi, if_pos (by omega)]
      have st := tau_step r s wa w0 m (Δ - (i + 1)) (by omega)
      rw [show Δ - (i + 1) + 1 = Δ - i by omega] at st
      -- τ_{d−1}(L+1)V0 ≤ τ_{d−1}(m−d+1)V0 = τ_d·d·U ≤ τ_d·Δ·U, d = Δ − i
      calc tau r s wa w0 m (Δ - (i + 1)) * ((m - Δ + 1) * V0w r s wa w0)
          ≤ tau r s wa w0 m (Δ - (i + 1)) * ((m - (Δ - (i + 1))) * V0w r s wa w0) :=
            Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ (by omega))
        _ = tau r s wa w0 m (Δ - i) * ((Δ - i) * (r * wa)) := st
        _ ≤ tau r s wa w0 m (Δ - i) * (Δ * (r * wa)) := Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ (by omega))
    · rw [if_neg hi]; simp
  have G := geom_tail f _ _ hf Δ
  have e0 : f 0 = tau r s wa w0 m Δ := by simp [f]
  have eS : rsum Δ (fun i => f (i + 1)) = rsum Δ (fun d => tau r s wa w0 m d) := by
    -- reverse summation: Σ_{i<Δ} τ_{Δ−1−i} = Σ_{d<Δ} τ_d
    have rev : ∀ n (g : Nat → Nat), rsum n (fun i => g (n - 1 - i)) = rsum n g := by
      intro n g
      induction n generalizing g with
      | zero => rfl
      | succ n ih =>
        rw [rsum_shift]
        simp only [rsum]
        have := ih g
        rw [show n + 1 - 1 - 0 = n by omega]
        rw [rsum_congr _ _ (fun i => g (n - 1 - i)) (fun i hi => by dsimp only; congr 1; omega), this]
        omega
    rw [← rev Δ (fun d => tau r s wa w0 m d)]
    apply rsum_congr; intro i hi
    simp only [f]; rw [if_pos (by omega)]; congr 1; omega
  rw [e0, eS] at G
  exact G

/-- κ: τ_Δ·(wa+w0)^Δ = (W^m t_Δ)·r^L·V0^Δ, i.e. τ_Δ/(ρ^L t_Δ) = ((1−2u)/b)^Δ = κ^Δ exactly. -/
theorem tau_kappa (r s wa w0 m Lq : Nat) (hLm : Lq ≤ m) :
    tau r s wa w0 m (m - Lq) * (wa + w0) ^ (m - Lq)
      = (binom m Lq * wa ^ Lq * (wa + w0) ^ (m - Lq)) * r ^ Lq * V0w r s wa w0 ^ (m - Lq) := by
  unfold tau
  rw [show m - (m - Lq) = Lq by omega, ← binom_symm m Lq hLm, Nat.mul_pow]
  ac_rfl

/-! ### The reference mean E[W] and R > 1 -/

/-- Σ_v v·RW(v) = (2α₊ + 2α₋)·r^L·(wa(s−r) + w0·s)^Δ, i.e. E[W] = ᾱ·(1 − θρ)^Δ
    (E W = this / (2 s^Δ r^L · ZR)). -/
theorem EW_closed (q : Int) (r s wa w0 Δ V : Nat) (hrs : r ≤ s) (hV : 2 * s ^ Δ * r ^ (L q).toNat ≤ V) :
    rsum (V + 1) (fun v => v * RW q r s wa w0 Δ v) = (a2p q + a2m q) * r ^ (L q).toNat * (wa * (s - r) + w0 * s) ^ Δ := by
  unfold RW
  rw [rsum_congr _ _ (fun v => rsum (Δ + 1) (fun n => binom Δ n * wa ^ n * w0 ^ (Δ - n) *
      ((if refVal q r s Δ (a2p q) n = v then v else 0) + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then v else 0))))
    (fun v _ => by
      dsimp only
      rw [← rsum_mul_left]; apply rsum_congr; intro n _
      split <;> split <;> simp only [Nat.mul_add, Nat.mul_one, Nat.mul_zero] <;> ac_rfl)]
  rw [rsum_swap]
  rw [rsum_congr _ _ (fun n => binom Δ n * (wa * (s - r)) ^ n * (w0 * s) ^ (Δ - n) * ((a2p q + a2m q) * r ^ (L q).toNat))
    (fun n hn => by
      dsimp only
      rw [rsum_mul_left, rsum_add, rsum_ind_left]
      have b1 := Nat.le_trans (refVal_le q r s Δ (a2p q) n (a2p_le_two q) hrs (by omega)) hV
      have b2 := Nat.le_trans (refVal_le q r s Δ (a2m q) n (a2m_le_two q) hrs (by omega)) hV
      rw [if_pos (by omega)]
      have s2 : rsum (V + 1) (fun v => if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then v else 0) = refVal q r s Δ (a2m q) n := by
        by_cases ha : 0 < a2m q
        · rw [rsum_congr _ _ (fun v => if refVal q r s Δ (a2m q) n = v then v else 0) (fun v _ => by
            dsimp only
            by_cases h : refVal q r s Δ (a2m q) n = v
            · rw [if_pos ⟨ha, h⟩, if_pos h]
            · rw [if_neg (fun h' => h h'.2), if_neg h])]
          rw [rsum_ind_left, if_pos (by omega)]
        · have : a2m q = 0 := by omega
          rw [rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h' => ha h'.1)]), rsum_zero]
          unfold refVal; rw [this]; simp
      rw [s2]
      unfold refVal
      rw [Nat.mul_pow, Nat.mul_pow]
      have e : (s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat * a2p q + (s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat * a2m q
          = (s - r) ^ n * s ^ (Δ - n) * ((a2p q + a2m q) * r ^ (L q).toNat) := by
        rw [Nat.add_mul, Nat.mul_add]; ac_rfl
      calc binom Δ n * wa ^ n * w0 ^ (Δ - n) * (a2p q * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat)
            + a2m q * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat))
          = binom Δ n * wa ^ n * w0 ^ (Δ - n) * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat * a2p q
            + (s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat * a2m q) := by ac_rfl
        _ = _ := by rw [e]; ac_rfl)]
  rw [rsum_mul_right, binom_thm]
  ac_rfl

/-- V0 = (wa(s−r) + w0·s) + wa(s−r): hence R = κ/(1−θρ) = V0/(wa(s−r)+w0 s) > 1 whenever wa > 0 and r < s. -/
theorem V0_split (r s wa w0 : Nat) (hrs : r ≤ s) :
    V0w r s wa w0 = (wa * (s - r) + w0 * s) + wa * (s - r) := by
  unfold V0w
  obtain ⟨t, rfl⟩ : ∃ t, s = r + t := ⟨s - r, by omega⟩
  rw [Nat.add_sub_cancel_left]
  simp only [Nat.mul_add, Nat.add_mul]
  rw [Nat.mul_comm t wa, Nat.mul_comm t w0, Nat.mul_comm r w0]; omega

theorem R_gt_one (r s wa w0 : Nat) (hwa : 0 < wa) (hrs : r < s) :
    wa * (s - r) + w0 * s < V0w r s wa w0 := by
  rw [V0_split r s wa w0 (Nat.le_of_lt hrs)]
  have : 0 < wa * (s - r) := Nat.mul_pos hwa (by omega)
  omega

/-- R^Δ > 1 iff Δ ≥ 1 (and R^0 = 1): the two limits coincide iff Δ = 0. -/
theorem ratio_pow (r s wa w0 Δ : Nat) (hwa : 0 < wa) (hrs : r < s) :
    ((wa * (s - r) + w0 * s) ^ Δ < V0w r s wa w0 ^ Δ ↔ 1 ≤ Δ) := by
  constructor
  · intro h
    by_cases h0 : 1 ≤ Δ
    · exact h0
    · have : Δ = 0 := by omega
      subst this; simp at h
  · intro h; exact pow_lt_pow_of_lt _ _ (R_gt_one r s wa w0 hwa hrs) Δ h

/-- CBD(1) (wa = 1, w0 = 2) with ρ = 1/2: κ = 1 (V0 = s·(wa+w0)) and 1 − θρ = 5/6. -/
theorem cbd1_half : V0w 1 2 1 2 = 2 * (1 + 2) ∧ 1 * (2 - 1) + 2 * 2 = 5 := by decide


/-! ### prop:finite (b) -/

/-- **prop:finite (b)**: with En = Δ·wa, Ed = (L+1)(wa+w0) (ε = En/Ed):
    t_Δ ≤ Pr[P ≥ L] ≤ t_Δ/(1−ε) and σ t_Δ ≤ Pr[D] ≤ σ t_Δ (1+ε)/(1−ε) (all masses over W^m, cross-multiplied). -/
theorem finite_b (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    gP wa w0 m (L q).toNat 0 ≤ sumK (KT wa w0 m) (fun k => if (L q).toNat ≤ k.count 1 then 1 else 0)
    ∧ sumK (KT wa w0 m) (fun k => if (L q).toNat ≤ k.count 1 then 1 else 0)
        * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ gP wa w0 m (L q).toNat 0 * (((L q).toNat + 1) * (wa + w0))
    ∧ sig q * gP wa w0 m (L q).toNat 0 ≤ ZD q r s wa w0 m
    ∧ ZD q r s wa w0 m * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)
        ≤ sig q * gP wa w0 m (L q).toNat 0 * (((L q).toNat + 1) * (wa + w0) + (m - (L q).toNat) * wa) := by
  have hLm : (L q).toNat ≤ m := by have := hs.hLm; have := Lq_cast q hs.hq; omega
  have hσ : 1 ≤ sig q := by unfold sig; split <;> omega
  rw [geq_split, ZD_eq q r s wa w0 m hs]
  have G := Rt_geom wa w0 m _ hLm
  unfold Rt at G ⊢
  generalize sumK (KT wa w0 m) (fun k => if (L q).toNat + 1 ≤ k.count 1 then 1 else 0) = R at G ⊢
  generalize gP wa w0 m (L q).toNat 0 = P0 at G ⊢
  generalize ((L q).toNat + 1) * (wa + w0) = Ed at G ⊢
  generalize (m - (L q).toNat) * wa = En at G ⊢
  generalize sig q = σ at hσ ⊢
  rw [Nat.add_mul] at G
  refine ⟨by omega, ?_, ?_, ?_⟩
  · by_cases h : En ≤ Ed
    · rw [Nat.mul_sub_left_distrib, Nat.add_mul, Nat.add_mul]
      have : P0 * En ≤ P0 * Ed := Nat.mul_le_mul_left _ h
      omega
    · rw [show Ed - En = 0 by omega, Nat.mul_zero]; exact Nat.zero_le _
  · omega
  · by_cases h : En ≤ Ed
    · rw [Nat.mul_sub_left_distrib, Nat.add_mul, Nat.add_mul, Nat.mul_add]
      have a1 : P0 * En ≤ σ * P0 * En := Nat.mul_le_mul_right _ (Nat.le_mul_of_pos_left _ (by omega))
      have a2 : 2 * R * Ed = 2 * (R * Ed) := Nat.mul_assoc _ _ _
      have a3 : 2 * R * En = 2 * (R * En) := Nat.mul_assoc _ _ _
      have a4 : σ * P0 * En ≤ σ * P0 * Ed := Nat.mul_le_mul_left _ h
      omega
    · rw [show Ed - En = 0 by omega, Nat.mul_zero]; exact Nat.zero_le _

/-! ### prop:finite (c) -/

theorem alpha_ineq (α2 a b : Nat) (hα : 1 ≤ α2) (hab : b ≤ a) : α2 * (a - b) + 4 * b ≤ α2 * (a + 3 * b) := by
  obtain ⟨t, rfl⟩ : ∃ t, α2 = 1 + t := ⟨α2 - 1, by omega⟩
  rw [Nat.add_mul, Nat.add_mul, Nat.one_mul, Nat.one_mul]
  have : t * (a - b) ≤ t * (a + 3 * b) := Nat.mul_le_mul_left _ (by omega)
  omega

/-- **prop:finite (c)**: with ε = En/Ed, ε' = E'n/E'd = ΔU/((L+1)V0), λ_Δ = Λn/Λd = Δ²U²/((L+1)V0²),
    and E[W_m | D]/(ᾱκ^Δ) = EN·σ·(wa+w0)^Δ / (r^L·ZD·(2α₊+2α₋)·V0^Δ):
      (1−ε)/(1+ε) ≤ E[W_m | D]/(ᾱκ^Δ) ≤ (1 + 4ε'/(1−ε'))/(1−λ_Δ)   (cross-multiplied below). -/
theorem finite_c (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m)
    (hε' : (m - (L q).toNat) * (r * wa) ≤ ((L q).toNat + 1) * V0w r s wa w0) :
    r ^ (L q).toNat * ZD q r s wa w0 m * (a2p q + a2m q) * V0w r s wa w0 ^ (m - (L q).toNat)
        * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)
      ≤ EN q r s wa w0 m * sig q * (wa + w0) ^ (m - (L q).toNat)
        * (((L q).toNat + 1) * (wa + w0) + (m - (L q).toNat) * wa)
    ∧ EN q r s wa w0 m * sig q * (wa + w0) ^ (m - (L q).toNat)
        * (((L q).toNat + 1) * V0w r s wa w0 - (m - (L q).toNat) * (r * wa))
        * (((L q).toNat + 1) * V0w r s wa w0 ^ 2 - (m - (L q).toNat) ^ 2 * (r * wa) ^ 2)
      ≤ r ^ (L q).toNat * ZD q r s wa w0 m * (a2p q + a2m q) * V0w r s wa w0 ^ (m - (L q).toNat)
        * (((L q).toNat + 1) * V0w r s wa w0 + 3 * ((m - (L q).toNat) * (r * wa)))
        * (((L q).toNat + 1) * V0w r s wa w0 ^ 2) := by
  have hLc := Lq_cast q hs.hq
  have hLm : (L q).toNat ≤ m := by have := hs.hLm; omega
  have hmL : m - (m - (L q).toNat) + 1 = (L q).toNat + 1 := by omega
  have T3 := T3_exact q r s wa w0 m hs.hq hs.hmh hs.hLm
  have FB := finite_b q r s wa w0 m hs
  have K := tau_kappa r s wa w0 m _ hLm
  have FA := finite_a r s wa w0 m (m - (L q).toNat) (m - (L q).toNat) (Nat.le_refl _) (by omega)
  rw [hmL] at FA
  have hSJ : rsum (m - (L q).toNat) (fun d => Jpt r s wa w0 m d)
        * (((L q).toNat + 1) * V0w r s wa w0 ^ 2 - (m - (L q).toNat) ^ 2 * (r * wa) ^ 2)
      ≤ ((L q).toNat + 1) * V0w r s wa w0 ^ 2 * rsum (m - (L q).toNat) (fun d => tau r s wa w0 m d) := by
    rw [← rsum_mul_right, ← rsum_mul_left]
    apply rsum_le; intro d hd
    have F := (finite_a r s wa w0 m d (m - (L q).toNat) (by omega) (by omega)).2
    rw [hmL] at F
    rw [Nat.mul_sub_left_distrib]; rw [Nat.mul_comm (((L q).toNat + 1) * V0w r s wa w0 ^ 2)]; omega
  have TT := tau_tail r s wa w0 m (m - (L q).toNat) (by omega)
  rw [hmL] at TT
  have hα2 : 1 ≤ a2p q + a2m q := by have := a2p_ge_one q; omega
  -- name the pieces
  generalize Jpt r s wa w0 m (m - (L q).toNat) = JD at T3 FA
  generalize rsum (m - (L q).toNat) (fun d => Jpt r s wa w0 m d) = SJ at T3 hSJ
  generalize rsum (m - (L q).toNat) (fun d => tau r s wa w0 m d) = St at hSJ TT
  generalize tau r s wa w0 m (m - (L q).toNat) = tD at K FA TT
  generalize EN q r s wa w0 m = E at T3 ⊢
  generalize ZD q r s wa w0 m = Z at FB ⊢
  have hP0 : gP wa w0 m (L q).toNat 0 = binom m (L q).toNat * wa ^ (L q).toNat * (wa + w0) ^ (m - (L q).toNat) := by
    rw [gP_closed, if_pos (by omega)]; simp only [Nat.add_zero]
  rw [← hP0] at K
  generalize gP wa w0 m (L q).toNat 0 = P0 at K FB ⊢
  generalize sumK (KT wa w0 m) (fun k => if (L q).toNat ≤ k.count 1 then 1 else 0) = Pg at FB
  generalize a2p q + a2m q = α2 at T3 hα2 ⊢
  generalize sig q = σ at FB ⊢
  generalize (wa + w0) ^ (m - (L q).toNat) = BΔ at K ⊢
  generalize V0w r s wa w0 ^ (m - (L q).toNat) = VΔ at K ⊢
  generalize r ^ (L q).toNat = rL at K ⊢
  generalize ((L q).toNat + 1) * (wa + w0) = Ed at FB ⊢
  generalize (m - (L q).toNat) * wa = En at FB ⊢
  generalize ((L q).toNat + 1) * V0w r s wa w0 = Ed' at hε' TT ⊢
  generalize (m - (L q).toNat) * (r * wa) = En' at hε' TT ⊢
  generalize ((L q).toNat + 1) * V0w r s wa w0 ^ 2 = Ld at FA hSJ ⊢
  generalize (m - (L q).toNat) ^ 2 * (r * wa) ^ 2 = Ln at FA hSJ ⊢
  obtain ⟨_, _, hZlow, hZup⟩ := FB
  obtain ⟨hJlow, hJup⟩ := FA
  constructor
  · -- lower bound
    have hE : α2 * tD ≤ E := by rw [T3]; exact Nat.le_trans (Nat.mul_le_mul_left _ hJlow) (Nat.le_add_right _ _)
    calc rL * Z * α2 * VΔ * (Ed - En) = rL * α2 * VΔ * (Z * (Ed - En)) := by ac_rfl
      _ ≤ rL * α2 * VΔ * (σ * P0 * (Ed + En)) := Nat.mul_le_mul_left _ hZup
      _ = α2 * σ * (Ed + En) * (P0 * rL * VΔ) := by ac_rfl
      _ = α2 * σ * (Ed + En) * (tD * BΔ) := by rw [K]
      _ = (α2 * tD) * σ * BΔ * (Ed + En) := by ac_rfl
      _ ≤ E * σ * BΔ * (Ed + En) := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ hE))
  · -- upper bound
    have hJ' : JD * (Ld - Ln) ≤ tD * Ld := by rw [Nat.mul_sub_left_distrib]; omega
    have hT' : St * (Ed' - En') ≤ tD * En' := by
      rw [Nat.add_mul] at TT; rw [Nat.mul_sub_left_distrib]; omega
    have step1 : E * (Ld - Ln) ≤ α2 * (tD * Ld) + 4 * (Ld * St) := by
      rw [T3, Nat.add_mul, Nat.mul_assoc, Nat.mul_assoc]
      exact Nat.add_le_add (Nat.mul_le_mul_left _ hJ') (Nat.mul_le_mul_left _ hSJ)
    have step2 : (α2 * (tD * Ld) + 4 * (Ld * St)) * (Ed' - En') ≤ tD * Ld * (α2 * (Ed' + 3 * En')) := by
      rw [Nat.add_mul]
      have a1 : 4 * (Ld * St) * (Ed' - En') ≤ 4 * (Ld * (tD * En')) := by
        rw [Nat.mul_assoc, Nat.mul_assoc]; exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ hT')
      have a2 := alpha_ineq α2 Ed' En' hα2 hε'
      calc α2 * (tD * Ld) * (Ed' - En') + 4 * (Ld * St) * (Ed' - En')
          ≤ α2 * (tD * Ld) * (Ed' - En') + 4 * (Ld * (tD * En')) := Nat.add_le_add_left a1 _
        _ = tD * Ld * (α2 * (Ed' - En') + 4 * En') := by rw [Nat.mul_add]; ac_rfl
        _ ≤ tD * Ld * (α2 * (Ed' + 3 * En')) := Nat.mul_le_mul_left _ a2
    calc E * σ * BΔ * (Ed' - En') * (Ld - Ln) = σ * BΔ * ((E * (Ld - Ln)) * (Ed' - En')) := by ac_rfl
      _ ≤ σ * BΔ * ((α2 * (tD * Ld) + 4 * (Ld * St)) * (Ed' - En')) :=
          Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ step1)
      _ ≤ σ * BΔ * (tD * Ld * (α2 * (Ed' + 3 * En'))) := Nat.mul_le_mul_left _ step2
      _ = α2 * (Ed' + 3 * En') * Ld * σ * (tD * BΔ) := by ac_rfl
      _ = α2 * (Ed' + 3 * En') * Ld * rL * VΔ * (σ * P0) := by rw [K]; ac_rfl
      _ ≤ α2 * (Ed' + 3 * En') * Ld * rL * VΔ * Z := Nat.mul_le_mul_left _ hZlow
      _ = rL * Z * α2 * VΔ * (Ed' + 3 * En') * Ld := by ac_rfl

end Phase30
