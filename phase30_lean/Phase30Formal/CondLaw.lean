/-
Phase 30.27 (part B): T2 = thm:law of revision 3 in finite rational form (natural weights, explicit denominators).

Parameters: q ≥ 4; selector ρ = r/s with 0 < r < s; ternary key law χ_p with weights `wa` at ±1 and `w0` at 0
(a = wa/W, b = (wa+w0)/W, θ = wa/(wa+w0), W = 2wa+w0; p = 1 ⇔ w0 = 0); m = L + Δ, m ≤ h, m < L + L₋.

Objects (all defined on the actual key list `keys (tern wa w0 wa) m`, not from the target law):
  * `MD v`, `MG v`, `MC v`: key mass of {e ∈ D (resp. G, D∖G) : DFRnum(e) = v}. Since W_m = DFR(e)/ρ^L = DFRnum(e)/(2 s^Δ r^L),
    the pushforward of W_m is described exactly by the numerators v over the common denominator D0 = 2 s^Δ r^L.
  * `ZD`, `ZG`, `ZC`: the masses of D, G, D∖G (Pr = mass / W^m).
  * `RW v`: the reference mixture W = A·(1−ρ)^{N_Δ}, indexed by branch (+ and, if α₋ > 0, −) and N_Δ = n, with value numerator
    `refVal = 2α·(s−r)^n·s^{Δ−n}·r^L` and mass C(Δ,n)·wa^n·w0^{Δ−n}; total `ZR = σ·(wa+w0)^Δ`.
  * `tvN μ ν Zμ Zν V = Σ_{v ≤ V} |μ(v)·Zν − ν(v)·Zμ|`; d_TV(μ/Zμ, ν/Zν) = tvN / (2·Zμ·Zν) (union support: other terms vanish).
-/
import Phase30Formal.CountLaw

namespace Phase30

/-! ### rsum helpers and the geometric tail lemma -/

theorem rsum_le (n : Nat) (f g : Nat → Nat) (h : ∀ k, k < n → f k ≤ g k) : rsum n f ≤ rsum n g := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih => simp only [rsum]; exact Nat.add_le_add (ih (fun k hk => h k (by omega))) (h n (by omega))

theorem rsum_extend_zero (n t : Nat) (f : Nat → Nat) (h : ∀ k, n ≤ k → f k = 0) : rsum (n + t) f = rsum n f := by
  induction t with
  | zero => rfl
  | succ t ih => rw [← Nat.add_assoc]; simp only [rsum]; rw [ih, h (n + t) (by omega), Nat.add_zero]

/-- **Geometric tail (additive form, no division).** If `f(i+1)·Ed ≤ f(i)·En` for all i, then for every k
    `(Σ_{i=1}^{k} f i)·Ed ≤ (f 0 + Σ_{i=1}^{k} f i)·En`. With En < Ed this is Σ_{i≥1} f i ≤ f 0 · ε/(1−ε), ε = En/Ed. -/
theorem geom_tail (f : Nat → Nat) (En Ed : Nat) (h : ∀ i, f (i + 1) * Ed ≤ f i * En) :
    ∀ k, rsum k (fun i => f (i + 1)) * Ed ≤ (f 0 + rsum k (fun i => f (i + 1))) * En := by
  intro k
  have h1 : rsum k (fun i => f (i + 1)) * Ed ≤ rsum k f * En := by
    rw [← rsum_mul_right, ← rsum_mul_right]
    exact rsum_le k _ _ (fun i _ => h i)
  have h2 : rsum k f ≤ f 0 + rsum k (fun i => f (i + 1)) := by
    rw [← rsum_shift]
    simp only [rsum]; omega
  exact Nat.le_trans h1 (Nat.mul_le_mul_right En h2)

/-! ### H(z) coefficients at 0 and 1 -/

theorem H0_zero (a b N : Nat) : H0 a b N 0 = (b - a) ^ N := by
  induction N with
  | zero => rfl
  | succ N ih => simp only [H0]; rw [ih]; simp [Nat.pow_succ, Nat.mul_comm]

theorem Hco_zero (a b P N : Nat) : Hco a b P N 0 = a ^ P * (b - a) ^ N := by
  induction P with
  | zero => simp [Hco, H0_zero]
  | succ P ih => simp only [Hco]; rw [ih]; simp [Nat.pow_succ]; ac_rfl

/-- `a·[z¹]H_{P,N} ≥ P·a^P·(b−a)^{N+1}` (the event "one +1 omitted, everything else extreme"). -/
theorem Hco_one_lb (a b P N : Nat) : P * a ^ P * (b - a) ^ (N + 1) ≤ a * Hco a b P N 1 := by
  induction P with
  | zero => simp
  | succ P ih =>
    simp only [Hco, if_neg (by decide : (1 : Nat) ≠ 0), Nat.sub_self, Hco_zero]
    have e1 : (P + 1) * a ^ (P + 1) * (b - a) ^ (N + 1)
        = a * (P * a ^ P * (b - a) ^ (N + 1)) + a * ((b - a) * (a ^ P * (b - a) ^ N)) := by
      rw [Nat.pow_succ, Nat.pow_succ]; simp only [Nat.add_mul, Nat.one_mul, Nat.mul_add]; ac_rfl
    rw [e1, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_left a ih) (Nat.le_of_eq (by ac_rfl))

/-! ### Standing hypotheses and per-key facts -/

theorem L_ge_one (q : Int) (hq : 4 ≤ q) : 1 ≤ L q := by unfold L; omega

theorem Lm_cases (q : Int) : (Lm q = L q ∧ 0 < a2m q) ∨ (Lm q = L q + 1 ∧ a2m q = 0) := by
  unfold Lm a2m
  by_cases h1 : q % 4 = 1
  · right; simp [h1]
  · left; simp only [h1, if_false, true_and]
    split <;> omega

/-- Standing hypotheses of the boundary layer (revision 3, Sect. "Ternary noise in the boundary layer"). -/
structure Std (q : Int) (r s m : Nat) : Prop where
  hq : 4 ≤ q
  hr : 0 < r
  hrs : r < s
  hmh : (m : Int) ≤ h q
  hmL : (m : Int) < L q + Lm q
  hLm : L q ≤ (m : Int)

theorem key_facts {wa w0 m : Nat} {p : Nat × List Int} (hp : p ∈ keys (tern wa w0 wa) m) :
    Tern p.2 ∧ p.2.length = m ∧ p.2.count 1 + p.2.count (-1) + p.2.count 0 = m := by
  have ht := keys_tern wa w0 wa m p hp
  have hl := keys_length (tern wa w0 wa) m p hp
  exact ⟨ht, hl, by rw [count_tern p.2 ht, hl]⟩

/-- D: nonzero per-key DFR ⇔ #(+1) ≥ L or #(−1) ≥ L₋ (ternary key). -/
theorem key_D (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) :
    0 < DFRnum q r s e ↔ (L q ≤ (e.count 1 : Int) ∨ Lm q ≤ (e.count (-1) : Int)) := by
  have hL := L_ge_one q hs.hq
  constructor
  · intro hpos
    by_cases hc : L q ≤ (e.count 1 : Int) ∨ Lm q ≤ (e.count (-1) : Int)
    · exact hc
    · rw [propH_zero q hs.hq r s hs.hr hs.hrs e he (by omega) (by omega)] at hpos
      exact absurd hpos (Nat.lt_irrefl 0)
  · intro hc
    rcases hc with hc | hc
    · rw [propH_pos q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) hc]
      apply Nat.mul_pos (Nat.pos_pow_of_pos _ (by have := hs.hrs; omega))
      have h0 : 0 < Hco r s (e.count 1) (e.count (-1)) 0 := by
        rw [Hco_zero]; exact Nat.mul_pos (Nat.pos_pow_of_pos _ hs.hr) (Nat.pos_pow_of_pos _ (by have := hs.hrs; omega))
      by_cases ht : e.count 1 - (L q).toNat = 0
      · rw [ht]
        have : 1 ≤ a2p q := by unfold a2p; split <;> omega
        exact Nat.lt_of_lt_of_le (Nat.mul_pos this h0) (Nat.le_add_right _ _)
      · obtain ⟨t, ht'⟩ : ∃ t, e.count 1 - (L q).toNat = t + 1 := ⟨_, (Nat.succ_pred_eq_of_ne_zero ht).symm⟩
        rw [ht', rsum_shift]
        exact Nat.lt_of_lt_of_le (Nat.mul_pos (by decide) (Nat.lt_of_lt_of_le h0 (Nat.le_add_right _ _)))
          (Nat.le_add_left _ _)
    · rw [propH_neg q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) hc]
      apply Nat.mul_pos (Nat.pos_pow_of_pos _ (by have := hs.hrs; omega))
      have h0 : 0 < Hco r s (e.count (-1)) (e.count 1) 0 := by
        rw [Hco_zero]; exact Nat.mul_pos (Nat.pos_pow_of_pos _ hs.hr) (Nat.pos_pow_of_pos _ (by have := hs.hrs; omega))
      rcases Lm_cases q with ⟨hE, ha⟩ | ⟨hE, _⟩
      · by_cases ht : e.count (-1) - (L q).toNat = 0
        · rw [ht]; exact Nat.lt_of_lt_of_le (Nat.mul_pos ha h0) (Nat.le_add_right _ _)
        · obtain ⟨t, ht'⟩ : ∃ t, e.count (-1) - (L q).toNat = t + 1 := ⟨_, (Nat.succ_pred_eq_of_ne_zero ht).symm⟩
          rw [ht', rsum_shift]
          exact Nat.lt_of_lt_of_le (Nat.mul_pos (by decide) (Nat.lt_of_lt_of_le h0 (Nat.le_add_right _ _)))
            (Nat.le_add_left _ _)
      · have ht : e.count (-1) - (L q).toNat = (e.count (-1) - (L q).toNat - 1) + 1 := by omega
        rw [ht, rsum_shift]
        exact Nat.lt_of_lt_of_le (Nat.mul_pos (by decide) (Nat.lt_of_lt_of_le h0 (Nat.le_add_right _ _)))
          (Nat.le_add_left _ _)

/-- On P = L: DFRnum = s^{Δ−N}·2α₊·r^L·(s−r)^N (only "all +1 selected, all −1 omitted" fails). -/
theorem key_on_PL (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (hP : e.count 1 = (L q).toNat) :
    DFRnum q r s e = s ^ (m - (L q).toNat - e.count (-1)) * (a2p q * (r ^ (L q).toNat * (s - r) ^ e.count (-1))) := by
  have hL := L_ge_one q hs.hq
  have hc := count_tern e he
  rw [propH_pos q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
  rw [hP, Nat.sub_self, Hco_zero]
  simp only [rsum, Nat.mul_zero, Nat.add_zero]
  rw [show e.count 0 = m - (L q).toNat - e.count (-1) by omega]

/-- On N = L with α₋ > 0: DFRnum = s^{Δ−P}·2α₋·r^L·(s−r)^P. -/
theorem key_on_NL (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (hN : e.count (-1) = (L q).toNat) (ha : 0 < a2m q) :
    DFRnum q r s e = s ^ (m - (L q).toNat - e.count 1) * (a2m q * (r ^ (L q).toNat * (s - r) ^ e.count 1)) := by
  have hL := L_ge_one q hs.hq
  have hc := count_tern e he
  have hE : Lm q = L q := by rcases Lm_cases q with ⟨h1, _⟩ | ⟨_, h2⟩ <;> omega
  rw [propH_neg q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
  rw [hN, Nat.sub_self, Hco_zero]
  simp only [rsum, Nat.mul_zero, Nat.add_zero]
  rw [show e.count 0 = m - (L q).toNat - e.count 1 by omega]

/-- On P = L+1 (requires Δ ≥ 1): r·DFRnum ≥ s^Z·2α₊·(L+1)·r^{L+1}·(s−r)^{N+1}. -/
theorem key_on_PL1 (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (hP : e.count 1 = (L q).toNat + 1) :
    s ^ e.count 0 * (a2p q * (((L q).toNat + 1) * r ^ ((L q).toNat + 1) * (s - r) ^ (e.count (-1) + 1)))
      ≤ r * DFRnum q r s e := by
  have hL := L_ge_one q hs.hq
  rw [propH_pos q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
  rw [hP, show (L q).toNat + 1 - (L q).toNat = 1 by omega]
  have hb := Hco_one_lb r s ((L q).toNat + 1) (e.count (-1))
  have e1 : r * (s ^ e.count 0 * (a2p q * Hco r s ((L q).toNat + 1) (e.count (-1)) 1
        + 2 * rsum 1 (Hco r s ((L q).toNat + 1) (e.count (-1)))))
      = s ^ e.count 0 * (a2p q * (r * Hco r s ((L q).toNat + 1) (e.count (-1)) 1))
        + r * (s ^ e.count 0 * (2 * rsum 1 (Hco r s ((L q).toNat + 1) (e.count (-1))))) := by
    simp only [Nat.mul_add]; ac_rfl
  rw [e1]
  exact Nat.le_trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ hb)) (Nat.le_add_right _ _)


/-! ### Definitions: pushforward masses, reference mixture, TV numerator -/

/-- The key set G = {P = L} ∪ {N = L, α₋ > 0}. -/
abbrev inG (q : Int) (k : List Int) : Prop := k.count 1 = (L q).toNat ∨ (k.count (-1) = (L q).toNat ∧ 0 < a2m q)

/-- Ternary keys: weights wa at ±1, w0 at 0. -/
def KT (wa w0 m : Nat) : List (Nat × List Int) := keys (tern wa w0 wa) m

/-- Mass of {e ∈ D : DFRnum(e) = v} (pushforward of W_m = v / (2 s^Δ r^L) on D). -/
def MD (q : Int) (r s wa w0 m v : Nat) : Nat :=
  sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ DFRnum q r s k = v then 1 else 0)
/-- Mass of {e ∈ G : DFRnum(e) = v}. -/
def MG (q : Int) (r s wa w0 m v : Nat) : Nat :=
  sumK (KT wa w0 m) (fun k => if inG q k ∧ DFRnum q r s k = v then 1 else 0)
/-- Mass of {e ∈ D ∖ G : DFRnum(e) = v}. -/
def MC (q : Int) (r s wa w0 m v : Nat) : Nat :=
  sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ ¬ inG q k ∧ DFRnum q r s k = v then 1 else 0)
def ZD (q : Int) (r s wa w0 m : Nat) : Nat := sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k then 1 else 0)
def ZG (q : Int) (wa w0 m : Nat) : Nat := sumK (KT wa w0 m) (fun k => if inG q k then 1 else 0)
def ZC (q : Int) (r s wa w0 m : Nat) : Nat :=
  sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ ¬ inG q k then 1 else 0)

/-- σ = 1 + [α₋ > 0]; c_q = 1 if α₋ > 0, 2 if α₋ = 0. -/
def sig (q : Int) : Nat := if 0 < a2m q then 2 else 1
def cq (q : Int) : Nat := if 0 < a2m q then 1 else 2

/-- Value numerator of the reference W = α·(1−ρ)^n over the common denominator 2 s^Δ r^L. -/
def refVal (q : Int) (r s Δ a2 n : Nat) : Nat := a2 * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat)

/-- Reference mixture W = A·(1−ρ)^{N_Δ}, N_Δ ~ Bin(Δ, θ), A uniform on the branches {+, −} (only + if α₋ = 0):
    branch-indexed mass of value v (unnormalised; total `ZR`). -/
def RW (q : Int) (r s wa w0 Δ v : Nat) : Nat :=
  rsum (Δ + 1) (fun n => binom Δ n * wa ^ n * w0 ^ (Δ - n) *
    ((if refVal q r s Δ (a2p q) n = v then 1 else 0) + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then 1 else 0)))
def ZR (q : Int) (wa w0 Δ : Nat) : Nat := sig q * (wa + w0) ^ Δ

def absd (x y : Nat) : Nat := (x - y) + (y - x)

/-- TV numerator over values 0..V: d_TV(μ/Zμ, ν/Zν) = tvN / (2·Zμ·Zν). -/
def tvN (μ ν : Nat → Nat) (Zμ Zν V : Nat) : Nat := rsum (V + 1) (fun v => absd (μ v * Zν) (ν v * Zμ))

/-! ### Generic finite TV lemmas -/

theorem absd_comm (x y : Nat) : absd x y = absd y x := by unfold absd; omega
theorem absd_le_add (x y : Nat) : absd x y ≤ x + y := by unfold absd; omega

/-- Mixture: if μ = μG + μC with μG exactly proportional to ν, then Σ|μ·Zν − ν·Zμ| ≤ 2·Zν·ZC
    (d_TV ≤ Pr[G^c | D]). Only Σ μC ≤ ZC and Σ ν ≤ Zν are needed. -/
theorem tv_mixture_le (μG μC ν : Nat → Nat) (ZG' ZC' Zν V : Nat) (hG : ∀ v, μG v * Zν = ν v * ZG')
    (hC : rsum (V + 1) μC ≤ ZC') (hν : rsum (V + 1) ν ≤ Zν) :
    tvN (fun v => μG v + μC v) ν (ZG' + ZC') Zν V ≤ 2 * Zν * ZC' := by
  unfold tvN
  have h1 : ∀ v, v < V + 1 → absd ((μG v + μC v) * Zν) (ν v * (ZG' + ZC')) ≤ μC v * Zν + ν v * ZC' := by
    intro v _
    have e1 : (μG v + μC v) * Zν = ν v * ZG' + μC v * Zν := by rw [Nat.add_mul, hG v]
    have e2 : ν v * (ZG' + ZC') = ν v * ZG' + ν v * ZC' := Nat.mul_add _ _ _
    rw [e1, e2]; unfold absd; omega
  refine Nat.le_trans (rsum_le _ _ _ h1) ?_
  rw [rsum_add, rsum_mul_right, rsum_mul_right]
  have a1 : rsum (V + 1) μC * Zν ≤ ZC' * Zν := Nat.mul_le_mul_right _ hC
  have a2 : rsum (V + 1) ν * ZC' ≤ Zν * ZC' := Nat.mul_le_mul_right _ hν
  rw [Nat.mul_comm ZC' Zν] at a1
  rw [Nat.mul_assoc, Nat.two_mul]; omega

/-- Lower bound: if Σμ = Zμ, Σν = Zν and ν vanishes above t, then Σ|μ·Zν − ν·Zμ| ≥ 2·Zν·Σ_{v>t} μ
    (d_TV ≥ μ(W > t) − ν(W > t) = μ(W > t)). -/
theorem tv_lower (μ ν : Nat → Nat) (Zμ Zν V t : Nat) (hμ : rsum (V + 1) μ = Zμ) (hν : rsum (V + 1) ν = Zν)
    (h0 : ∀ v, t < v → ν v = 0) :
    2 * Zν * rsum (V + 1) (fun v => if t < v then μ v else 0) ≤ tvN μ ν Zμ Zν V := by
  unfold tvN
  have pt : ∀ v, v < V + 1 → ν v * Zμ + (if t < v then μ v * Zν else 0)
      ≤ absd (μ v * Zν) (ν v * Zμ) + (if t < v then 0 else μ v * Zν) := by
    intro v _
    by_cases hv : t < v
    · rw [if_pos hv, if_pos hv, h0 v hv]; unfold absd; simp
    · rw [if_neg hv, if_neg hv]; unfold absd; omega
  have S := rsum_le _ _ _ pt
  rw [rsum_add, rsum_add] at S
  have sA : rsum (V + 1) (fun v => if t < v then μ v * Zν else 0) = rsum (V + 1) (fun v => if t < v then μ v else 0) * Zν := by
    rw [← rsum_mul_right]; apply rsum_congr; intro v _; split <;> simp
  have sB : rsum (V + 1) (fun v => if t < v then 0 else μ v * Zν) = rsum (V + 1) (fun v => if t < v then 0 else μ v) * Zν := by
    rw [← rsum_mul_right]; apply rsum_congr; intro v _; split <;> simp
  have split : rsum (V + 1) (fun v => if t < v then μ v else 0) + rsum (V + 1) (fun v => if t < v then 0 else μ v) = Zμ := by
    rw [← hμ, ← rsum_add]; apply rsum_congr; intro v _; split <;> simp
  rw [rsum_mul_right (V + 1) Zμ ν, sA, sB, hν] at S
  generalize rsum (V + 1) (fun v => if t < v then μ v else 0) = X at S split ⊢
  generalize rsum (V + 1) (fun v => if t < v then 0 else μ v) = Y at S split ⊢
  generalize rsum (V + 1) (fun v => absd (μ v * Zν) (ν v * Zμ)) = T at S ⊢
  subst split
  rw [Nat.mul_add] at S
  rw [Nat.mul_assoc, Nat.two_mul]
  have h1 : Zν * X = X * Zν := Nat.mul_comm _ _
  have h2 : Zν * Y = Y * Zν := Nat.mul_comm _ _
  omega

/-- Value sums of a key mass: Σ_{v ≤ V} mass{P ∧ g = v} ≤ mass{P}, with equality when g < V+1 on P. -/
theorem value_sum_le (K : List (Nat × List Int)) (P : List Int → Prop) [DecidablePred P] (g : List Int → Nat) (V : Nat) :
    rsum (V + 1) (fun v => sumK K (fun k => if P k ∧ g k = v then 1 else 0)) ≤ sumK K (fun k => if P k then 1 else 0) := by
  rw [← sumK_rsum]
  apply sumK_le; intro k
  by_cases hk : P k
  · rw [if_pos hk]
    rw [rsum_congr _ _ (fun v => if g k = v then 1 else 0) (fun v _ => by
      dsimp only
      by_cases hv : g k = v
      · rw [if_pos ⟨hk, hv⟩, if_pos hv]
      · rw [if_neg (fun h => hv h.2), if_neg hv])]
    rw [rsum_ind_left]; split <;> omega
  · rw [if_neg hk]
    rw [rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h => hk h.1)])]
    rw [rsum_zero]; exact Nat.le_refl 0

theorem value_sum_eq (K : List (Nat × List Int)) (P : List Int → Prop) [DecidablePred P] (g : List Int → Nat) (V : Nat)
    (hb : ∀ p ∈ K, P p.2 → g p.2 ≤ V) :
    rsum (V + 1) (fun v => sumK K (fun k => if P k ∧ g k = v then 1 else 0)) = sumK K (fun k => if P k then 1 else 0) := by
  rw [← sumK_rsum]
  apply sumK_congr_mem; intro p hp
  by_cases hk : P p.2
  · rw [if_pos hk]
    rw [rsum_congr _ _ (fun v => if g p.2 = v then 1 else 0) (fun v _ => by
      dsimp only
      by_cases hv : g p.2 = v
      · rw [if_pos ⟨hk, hv⟩, if_pos hv]
      · rw [if_neg (fun h => hv h.2), if_neg hv])]
    rw [rsum_ind_left, if_pos (by have := hb p hp hk; omega)]
  · rw [if_neg hk]
    rw [rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h => hk h.1)])]
    rw [rsum_zero]


/-! ### Per-key indicator identities (standing hypotheses) -/

theorem Lq_cast (q : Int) (hq : 4 ≤ q) : ((L q).toNat : Int) = L q := Int.toNat_of_nonneg (by have := L_ge_one q hq; omega)

theorem key_counts {q : Int} {r s wa w0 m : Nat} (_hs : Std q r s m) {p : Nat × List Int} (hp : p ∈ KT wa w0 m) :
    p.2.count 1 + p.2.count (-1) ≤ m := by
  have := (key_facts hp).2.2; omega

theorem ind_D (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m) :
    (if 0 < DFRnum q r s p.2 then 1 else 0)
      = (if (L q).toNat ≤ p.2.count 1 then 1 else 0) + (if (L q).toNat + 1 ≤ p.2.count (-1) then 1 else 0)
        + (if (L q).toNat = p.2.count (-1) ∧ 0 < a2m q then 1 else 0) := by
  obtain ⟨ht, hl, _⟩ := key_facts hp
  have hc := key_counts hs hp
  have hD := key_D q r s m hs p.2 ht hl
  have hLc := Lq_cast q hs.hq
  have hmL := hs.hmL
  rcases Lm_cases q with ⟨hE, ha⟩ | ⟨hE, ha⟩
  · by_cases h1 : (L q).toNat ≤ p.2.count 1
    · rw [if_pos (hD.mpr (Or.inl (by omega))), if_pos h1, if_neg (by omega), if_neg (by omega)]
    · by_cases h2 : (L q).toNat ≤ p.2.count (-1)
      · rw [if_pos (hD.mpr (Or.inr (by omega))), if_neg h1]
        by_cases h3 : (L q).toNat + 1 ≤ p.2.count (-1)
        · rw [if_pos h3, if_neg (by omega)]
        · rw [if_neg h3, if_pos ⟨by omega, ha⟩]
      · rw [if_neg (fun h => by have := hD.mp h; omega), if_neg h1, if_neg (by omega), if_neg (by omega)]
  · by_cases h1 : (L q).toNat ≤ p.2.count 1
    · rw [if_pos (hD.mpr (Or.inl (by omega))), if_pos h1, if_neg (by omega), if_neg (by omega)]
    · by_cases h3 : (L q).toNat + 1 ≤ p.2.count (-1)
      · rw [if_pos (hD.mpr (Or.inr (by omega))), if_neg h1, if_pos h3, if_neg (by omega)]
      · rw [if_neg (fun h => by have := hD.mp h; omega), if_neg h1, if_neg h3, if_neg (by omega)]

theorem inG_D (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m)
    (hG : inG q p.2) : 0 < DFRnum q r s p.2 := by
  obtain ⟨ht, hl, _⟩ := key_facts hp
  have hLc := Lq_cast q hs.hq
  apply (key_D q r s m hs p.2 ht hl).mpr
  rcases hG with h | ⟨h, ha⟩
  · left; omega
  · right; rcases Lm_cases q with ⟨hE, _⟩ | ⟨_, h2⟩
    · omega
    · omega

theorem ind_G (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m) :
    (if inG q p.2 then 1 else 0) = (if p.2.count 1 = (L q).toNat then 1 else 0)
      + (if p.2.count (-1) = (L q).toNat ∧ 0 < a2m q then 1 else 0) := by
  have hc := key_counts hs hp
  have hLc := Lq_cast q hs.hq
  have hmL := hs.hmL
  by_cases h1 : p.2.count 1 = (L q).toNat
  · rw [if_pos (Or.inl h1), if_pos h1, if_neg (fun h => by
      rcases Lm_cases q with ⟨hE, _⟩ | ⟨_, h2⟩
      · omega
      · omega)]
  · by_cases h2 : p.2.count (-1) = (L q).toNat ∧ 0 < a2m q
    · rw [if_pos (Or.inr h2), if_neg h1, if_pos h2]
    · rw [if_neg (fun h => by rcases h with h | h <;> contradiction), if_neg h1, if_neg h2]

theorem ind_C (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m) :
    (if 0 < DFRnum q r s p.2 ∧ ¬ inG q p.2 then 1 else 0)
      = (if (L q).toNat + 1 ≤ p.2.count 1 then 1 else 0) + (if (L q).toNat + 1 ≤ p.2.count (-1) then 1 else 0) := by
  obtain ⟨ht, hl, _⟩ := key_facts hp
  have hc := key_counts hs hp
  have hD := key_D q r s m hs p.2 ht hl
  have hLc := Lq_cast q hs.hq
  have hmL := hs.hmL
  rcases Lm_cases q with ⟨hE, ha⟩ | ⟨hE, ha⟩
  · by_cases h1 : (L q).toNat + 1 ≤ p.2.count 1
    · rw [if_pos ⟨hD.mpr (Or.inl (by omega)), fun h => by rcases h with h | h <;> omega⟩, if_pos h1, if_neg (by omega)]
    · by_cases h2 : (L q).toNat + 1 ≤ p.2.count (-1)
      · rw [if_pos ⟨hD.mpr (Or.inr (by omega)), fun h => by rcases h with h | h <;> omega⟩, if_neg h1, if_pos h2]
      · rw [if_neg (fun h => by
          have h' := hD.mp h.1
          apply h.2
          rcases h' with h' | h'
          · left; omega
          · right; exact ⟨by omega, ha⟩), if_neg h1, if_neg h2]
  · by_cases h1 : (L q).toNat + 1 ≤ p.2.count 1
    · rw [if_pos ⟨hD.mpr (Or.inl (by omega)), fun h => by rcases h with h | h <;> omega⟩, if_pos h1, if_neg (by omega)]
    · by_cases h2 : (L q).toNat + 1 ≤ p.2.count (-1)
      · rw [if_pos ⟨hD.mpr (Or.inr (by omega)), fun h => by rcases h with h | h <;> omega⟩, if_neg h1, if_pos h2]
      · rw [if_neg (fun h => by
          have h' := hD.mp h.1
          apply h.2
          rcases h' with h' | h'
          · left; omega
          · omega), if_neg h1, if_neg h2]

theorem ind_split (q : Int) (r s wa w0 m v : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m) :
    (if 0 < DFRnum q r s p.2 ∧ DFRnum q r s p.2 = v then 1 else 0)
      = (if inG q p.2 ∧ DFRnum q r s p.2 = v then 1 else 0)
        + (if 0 < DFRnum q r s p.2 ∧ ¬ inG q p.2 ∧ DFRnum q r s p.2 = v then 1 else 0) := by
  have hGD := inG_D q r s wa w0 m hs p hp
  by_cases hG : inG q p.2
  · by_cases hv : DFRnum q r s p.2 = v
    · rw [if_pos ⟨hGD hG, hv⟩, if_pos ⟨hG, hv⟩, if_neg (fun h => h.2.1 hG)]
    · rw [if_neg (fun h => hv h.2), if_neg (fun h => hv h.2), if_neg (fun h => hv h.2.2)]
  · rw [if_neg (show ¬ (inG q p.2 ∧ DFRnum q r s p.2 = v) from fun h => hG h.1)]
    by_cases h : 0 < DFRnum q r s p.2 ∧ DFRnum q r s p.2 = v
    · rw [if_pos h, if_pos ⟨h.1, hG, h.2⟩]
    · rw [if_neg h, if_neg (fun h' => h ⟨h'.1, h'.2.2⟩)]

theorem ind_G_val (q : Int) (r s wa w0 m v : Nat) (hs : Std q r s m) (p : Nat × List Int) (hp : p ∈ KT wa w0 m) :
    (if inG q p.2 ∧ DFRnum q r s p.2 = v then 1 else 0)
      = (if p.2.count 1 = (L q).toNat then (if refVal q r s (m - (L q).toNat) (a2p q) (p.2.count (-1)) = v then 1 else 0) else 0)
        + (if p.2.count (-1) = (L q).toNat ∧ 0 < a2m q then
            (if refVal q r s (m - (L q).toNat) (a2m q) (p.2.count 1) = v then 1 else 0) else 0) := by
  obtain ⟨ht, hl, _⟩ := key_facts hp
  have hc := key_counts hs hp
  have hLc := Lq_cast q hs.hq
  have hmL := hs.hmL
  have v1 : p.2.count 1 = (L q).toNat →
      DFRnum q r s p.2 = refVal q r s (m - (L q).toNat) (a2p q) (p.2.count (-1)) := by
    intro h; rw [key_on_PL q r s m hs p.2 ht hl h]; unfold refVal; ac_rfl
  have v2 : p.2.count (-1) = (L q).toNat → 0 < a2m q →
      DFRnum q r s p.2 = refVal q r s (m - (L q).toNat) (a2m q) (p.2.count 1) := by
    intro h ha; rw [key_on_NL q r s m hs p.2 ht hl h ha]; unfold refVal; ac_rfl
  by_cases h1 : p.2.count 1 = (L q).toNat
  · have n2 : ¬ (p.2.count (-1) = (L q).toNat ∧ 0 < a2m q) := by
      intro h; rcases Lm_cases q with ⟨hE, _⟩ | ⟨_, h2⟩
      · omega
      · omega
    rw [if_pos h1, if_neg n2, Nat.add_zero, ← v1 h1]
    by_cases hv : DFRnum q r s p.2 = v
    · rw [if_pos ⟨Or.inl h1, hv⟩, if_pos hv]
    · rw [if_neg (fun h => hv h.2), if_neg hv]
  · rw [if_neg h1, Nat.zero_add]
    by_cases h2 : p.2.count (-1) = (L q).toNat ∧ 0 < a2m q
    · rw [if_pos h2, ← v2 h2.1 h2.2]
      by_cases hv : DFRnum q r s p.2 = v
      · rw [if_pos ⟨Or.inr h2, hv⟩, if_pos hv]
      · rw [if_neg (fun h => hv h.2), if_neg hv]
    · rw [if_neg h2, if_neg (fun h => by rcases h.1 with h' | h' <;> contradiction)]

/-! ### Masses of count events -/

/-- `π_i = W[P = L + i] = C(m, L+i)·wa^{L+i}·(wa+w0)^{m−L−i}` (zero beyond m). -/
def gP (wa w0 m Lq i : Nat) : Nat := sumK (KT wa w0 m) (fun k => if k.count 1 = Lq + i then 1 else 0)

theorem gP_closed (wa w0 m Lq i : Nat) :
    gP wa w0 m Lq i = if Lq + i ≤ m then binom m (Lq + i) * wa ^ (Lq + i) * (wa + w0) ^ (m - (Lq + i)) else 0 := by
  unfold gP KT; rw [count1_mass]

theorem mass_neg_eq (w w0 m : Nat) (c : Nat → Prop) [DecidablePred c] :
    sumK (KT w w0 m) (fun k => if c (k.count (-1)) then 1 else 0) = sumK (KT w w0 m) (fun k => if c (k.count 1) then 1 else 0) := by
  unfold KT
  rw [keys_sym _ (tern_sym w w0) m]
  apply sumK_congr; intro k; rw [(count_negList k).2]

/-- Upper tail: W[P ≥ L+1] = Σ_{i=1}^{Δ} π_i. -/
theorem tail_eq (wa w0 m Lq : Nat) (hLm : Lq ≤ m) :
    sumK (KT wa w0 m) (fun k => if Lq + 1 ≤ k.count 1 then 1 else 0) = rsum (m - Lq) (fun i => gP wa w0 m Lq (i + 1)) := by
  unfold gP
  rw [← sumK_rsum]
  apply sumK_congr_mem; intro p hp
  have hl := keys_length (tern wa w0 wa) m p hp
  have hc := List.count_le_length (1 : Int) p.2
  rw [rsum_congr _ _ (fun i => if i = p.2.count 1 - (Lq + 1) then (if Lq + 1 ≤ p.2.count 1 then 1 else 0) else 0)
    (fun i _ => by
      dsimp only
      by_cases h : p.2.count 1 = Lq + (i + 1)
      · rw [if_pos h, if_pos (by omega), if_pos (by omega)]
      · rw [if_neg h]
        by_cases h' : i = p.2.count 1 - (Lq + 1)
        · rw [if_pos h', if_neg (by omega)]
        · rw [if_neg h'])]
  rw [rsum_ind]
  by_cases h : Lq + 1 ≤ p.2.count 1
  · rw [if_pos h, if_pos (by omega)]
  · rw [if_neg h]; split <;> rfl

theorem geq_split (wa w0 m Lq : Nat) :
    sumK (KT wa w0 m) (fun k => if Lq ≤ k.count 1 then 1 else 0)
      = gP wa w0 m Lq 0 + sumK (KT wa w0 m) (fun k => if Lq + 1 ≤ k.count 1 then 1 else 0) := by
  unfold gP; rw [← sumK_add]; apply sumK_congr; intro k
  by_cases h : Lq + 1 ≤ k.count 1
  · rw [if_pos (by omega), if_neg (by omega), if_pos h]
  · by_cases h' : k.count 1 = Lq
    · rw [if_pos (by omega), if_pos (by omega), if_neg h]
    · rw [if_neg (by omega), if_neg (by omega), if_neg h]

/-- Ratio of consecutive P-masses: π_{i+1}·(L+1)(wa+w0) ≤ π_i·Δ·wa (i.e. t_{j−1}/t_j ≤ ε). -/
theorem gP_ratio (wa w0 m Lq : Nat) (hLm : Lq ≤ m) (i : Nat) :
    gP wa w0 m Lq (i + 1) * ((Lq + 1) * (wa + w0)) ≤ gP wa w0 m Lq i * ((m - Lq) * wa) := by
  rw [gP_closed, gP_closed]
  by_cases h : Lq + (i + 1) ≤ m
  · rw [if_pos h, if_pos (by omega)]
    have I1 := binom_succ_mul m (Lq + i)
    rw [show Lq + (i + 1) = Lq + i + 1 by omega]
    generalize hj : Lq + i = j at I1 h ⊢
    have ht : m - j = (m - (j + 1)) + 1 := by omega
    -- X(j+1)B = Y(m-j)wa with X = C(m,j+1) wa^{j+1} B^{m-j-1}, Y = C(m,j) wa^j B^{m-j}
    have key : binom m (j + 1) * wa ^ (j + 1) * (wa + w0) ^ (m - (j + 1)) * ((j + 1) * (wa + w0))
        = binom m j * wa ^ j * (wa + w0) ^ (m - j) * ((m - j) * wa) := by
      rw [ht, Nat.pow_succ, Nat.pow_succ]
      calc binom m (j + 1) * (wa ^ j * wa) * (wa + w0) ^ (m - (j + 1)) * ((j + 1) * (wa + w0))
          = (binom m (j + 1) * (j + 1)) * (wa ^ j * wa * ((wa + w0) ^ (m - (j + 1)) * (wa + w0))) := by ac_rfl
        _ = (binom m j * (m - j)) * (wa ^ j * wa * ((wa + w0) ^ (m - (j + 1)) * (wa + w0))) := by rw [I1]
        _ = binom m j * wa ^ j * ((wa + w0) ^ (m - (j + 1)) * (wa + w0)) * ((m - (j + 1) + 1) * wa) := by
            rw [← ht]; ac_rfl
    -- multiply the goal by (j+1) and use (L+1)(m-j) ≤ (j+1)(m-L)
    apply Nat.le_of_mul_le_mul_left (c := j + 1) _ (by omega)
    have hineq : (Lq + 1) * (m - j) ≤ (j + 1) * (m - Lq) := Nat.mul_le_mul (by omega) (by omega)
    calc (j + 1) * (binom m (j + 1) * wa ^ (j + 1) * (wa + w0) ^ (m - (j + 1)) * ((Lq + 1) * (wa + w0)))
        = (Lq + 1) * (binom m (j + 1) * wa ^ (j + 1) * (wa + w0) ^ (m - (j + 1)) * ((j + 1) * (wa + w0))) := by ac_rfl
      _ = (Lq + 1) * (binom m j * wa ^ j * (wa + w0) ^ (m - j) * ((m - j) * wa)) := by rw [key]
      _ = ((Lq + 1) * (m - j)) * (binom m j * wa ^ j * (wa + w0) ^ (m - j) * wa) := by ac_rfl
      _ ≤ ((j + 1) * (m - Lq)) * (binom m j * wa ^ j * (wa + w0) ^ (m - j) * wa) := Nat.mul_le_mul_right _ hineq
      _ = (j + 1) * (binom m j * wa ^ j * (wa + w0) ^ (m - j) * ((m - Lq) * wa)) := by ac_rfl
  · rw [if_neg h]; simp

/-- Exact first ratio: π_1·(L+1)(wa+w0) = π_0·Δ·wa (i.e. t_{Δ−1} = ε·t_Δ). -/
theorem gP_first (wa w0 m Lq : Nat) (hLm : Lq ≤ m) :
    gP wa w0 m Lq 1 * ((Lq + 1) * (wa + w0)) = gP wa w0 m Lq 0 * ((m - Lq) * wa) := by
  rw [gP_closed, gP_closed]
  by_cases h : Lq + 1 ≤ m
  · rw [if_pos h, if_pos (by omega)]
    have I1 := binom_succ_mul m Lq
    have ht : m - Lq = (m - (Lq + 1)) + 1 := by omega
    simp only [Nat.add_zero]
    rw [ht, Nat.pow_succ, Nat.pow_succ]
    calc binom m (Lq + 1) * (wa ^ Lq * wa) * (wa + w0) ^ (m - (Lq + 1)) * ((Lq + 1) * (wa + w0))
        = (binom m (Lq + 1) * (Lq + 1)) * (wa ^ Lq * wa * ((wa + w0) ^ (m - (Lq + 1)) * (wa + w0))) := by ac_rfl
      _ = (binom m Lq * (m - Lq)) * (wa ^ Lq * wa * ((wa + w0) ^ (m - (Lq + 1)) * (wa + w0))) := by rw [I1]
      _ = binom m Lq * wa ^ Lq * ((wa + w0) ^ (m - (Lq + 1)) * (wa + w0)) * ((m - (Lq + 1) + 1) * wa) := by
          rw [← ht]; ac_rfl
  · rw [if_neg h, if_pos (by omega)]
    have : m - Lq = 0 := by omega
    rw [this]; simp


/-! ### T2(a): exact conditional law on G -/

theorem binom_pos (n : Nat) : ∀ k, k ≤ n → 0 < binom n k := by
  induction n with
  | zero => intro k hk; have : k = 0 := by omega
            rw [this]; decide
  | succ n ih =>
    intro k hk
    cases k with
    | zero => rw [binom_zero_right]; decide
    | succ k => rw [binom_succ_succ]; have := ih k (by omega); omega

/-- Count sum with #(+1) fixed to A: W-mass of {P = A, N = n} is C(m,A)·wa^A · C(m−A,n)·wa^n·w0^{m−A−n}. -/
theorem fix1 (wa w0 m A : Nat) (hA : A ≤ m) (g : Nat → Nat) :
    sumK (KT wa w0 m) (fun k => if k.count 1 = A then g (k.count (-1)) else 0)
      = binom m A * wa ^ A * rsum (m - A + 1) (fun n => binom (m - A) n * wa ^ n * w0 ^ (m - A - n) * g n) := by
  unfold KT
  rw [sumK_counts wa w0 wa m (fun A' B => if A' = A then g B else 0)]
  rw [rsum_congr _ _ (fun A' => if A' = A then rsum (m + 1) (fun B => cmass wa w0 wa m A B * g B) else 0) (fun A' _ => by
    dsimp only
    by_cases h : A' = A
    · rw [if_pos h]; subst h; apply rsum_congr; intro B _; rw [if_pos rfl]
    · rw [if_neg h, rsum_congr _ _ (fun _ => 0) (fun B _ => by dsimp only; rw [if_neg h, Nat.mul_zero]), rsum_zero])]
  rw [rsum_ind, if_pos (by omega)]
  rw [show m + 1 = (m - A + 1) + A by omega, rsum_extend_zero]
  · rw [← rsum_mul_left]
    apply rsum_congr; intro n _
    rw [cmass_closed]; unfold tri; ac_rfl
  · intro n hn
    rw [cmass_closed]; unfold tri; rw [binom_eq_zero (m - A) n (by omega)]; simp

/-- **Joint count mass at P = L** (multinomial) and the conditional law of N given P = L:
    W[P = L, N = n] = (C(m,L)·wa^L) · (C(Δ,n)·wa^n·w0^{Δ−n}), so Pr[N = n | P = L] = C(Δ,n) θ^n (1−θ)^{Δ−n}. -/
theorem joint_PL (wa w0 m Lq n : Nat) :
    cmass wa w0 wa m Lq n = (binom m Lq * wa ^ Lq) * (binom (m - Lq) n * wa ^ n * w0 ^ (m - Lq - n)) := by
  rw [cmass_closed]; unfold tri; ac_rfl

/-- Symmetric converse: W[N = L, P = n] = W[P = L, N = n]. -/
theorem joint_NL (wa w0 m Lq n : Nat) :
    cmass wa w0 wa m n Lq = (binom m Lq * wa ^ Lq) * (binom (m - Lq) n * wa ^ n * w0 ^ (m - Lq - n)) := by
  rw [cmass_symm, joint_PL]

/-- W[P = L] = C(m,L)·wa^L·(wa+w0)^Δ (= W^m·t_Δ), positive when wa > 0. -/
theorem tDelta_pos (wa w0 m Lq : Nat) (hwa : 0 < wa) (hLm : Lq ≤ m) :
    0 < gP wa w0 m Lq 0 := by
  rw [gP_closed, if_pos (by omega)]
  apply Nat.mul_pos (Nat.mul_pos (binom_pos m _ (by omega)) (Nat.pos_pow_of_pos _ hwa))
  exact Nat.pos_pow_of_pos _ (by omega)

theorem MG_eq (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat) :
    MG q r s wa w0 m v = binom m (L q).toNat * wa ^ (L q).toNat * RW q r s wa w0 (m - (L q).toNat) v := by
  have hLc := Lq_cast q hs.hq
  have hLm : (L q).toNat ≤ m := by have := hs.hLm; omega
  unfold MG
  rw [sumK_congr_mem _ _ (fun k => (if k.count 1 = (L q).toNat then
        (if refVal q r s (m - (L q).toNat) (a2p q) (k.count (-1)) = v then 1 else 0) else 0)
      + (if k.count (-1) = (L q).toNat ∧ 0 < a2m q then
        (if refVal q r s (m - (L q).toNat) (a2m q) (k.count 1) = v then 1 else 0) else 0))
    (fun p hp => ind_G_val q r s wa w0 m v hs p hp), sumK_add]
  -- second term: move the condition `0 < a2m` into the value test, then exchange the roles of ±1
  rw [sumK_congr _ (fun k => if k.count (-1) = (L q).toNat ∧ 0 < a2m q then
        (if refVal q r s (m - (L q).toNat) (a2m q) (k.count 1) = v then 1 else 0) else 0)
      (fun k => if k.count (-1) = (L q).toNat then
        (if 0 < a2m q ∧ refVal q r s (m - (L q).toNat) (a2m q) (k.count 1) = v then 1 else 0) else 0) (fun k => by
    dsimp only
    by_cases h1 : k.count (-1) = (L q).toNat
    · by_cases h2 : 0 < a2m q
      · rw [if_pos ⟨h1, h2⟩, if_pos h1]
        by_cases h3 : refVal q r s (m - (L q).toNat) (a2m q) (k.count 1) = v
        · rw [if_pos h3, if_pos ⟨h2, h3⟩]
        · rw [if_neg h3, if_neg (fun h => h3 h.2)]
      · rw [if_neg (fun h => h2 h.2), if_pos h1, if_neg (fun h => h2 h.1)]
    · rw [if_neg (fun h => h1 h.1), if_neg h1])]
  have sym : sumK (KT wa w0 m) (fun k => if k.count (-1) = (L q).toNat then
        (if 0 < a2m q ∧ refVal q r s (m - (L q).toNat) (a2m q) (k.count 1) = v then 1 else 0) else 0)
      = sumK (KT wa w0 m) (fun k => if k.count 1 = (L q).toNat then
        (if 0 < a2m q ∧ refVal q r s (m - (L q).toNat) (a2m q) (k.count (-1)) = v then 1 else 0) else 0) := by
    unfold KT; rw [keys_sym _ (tern_sym wa w0) m]
    apply sumK_congr; intro k; rw [(count_negList k).1, (count_negList k).2]
  rw [sym, fix1 wa w0 m _ hLm (fun n => if refVal q r s (m - (L q).toNat) (a2p q) n = v then 1 else 0),
    fix1 wa w0 m _ hLm (fun n => if 0 < a2m q ∧ refVal q r s (m - (L q).toNat) (a2m q) n = v then 1 else 0),
    ← Nat.mul_add, ← rsum_add]
  unfold RW
  rw [show m - (L q).toNat + 1 = m - (L q).toNat + 1 from rfl]
  congr 1
  apply rsum_congr; intro n _
  rw [Nat.mul_add]

theorem ZG_eq (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    ZG q wa w0 m = sig q * gP wa w0 m (L q).toNat 0 := by
  unfold ZG
  rw [sumK_congr_mem _ _ (fun k => (if k.count 1 = (L q).toNat then 1 else 0)
      + (if k.count (-1) = (L q).toNat ∧ 0 < a2m q then 1 else 0)) (fun p hp => ind_G q r s wa w0 m hs p hp), sumK_add]
  have h2 : sumK (KT wa w0 m) (fun k => if k.count (-1) = (L q).toNat ∧ 0 < a2m q then 1 else 0)
      = if 0 < a2m q then gP wa w0 m (L q).toNat 0 else 0 := by
    by_cases ha : 0 < a2m q
    · rw [if_pos ha]
      rw [sumK_congr _ _ (fun k => if k.count (-1) = (L q).toNat then 1 else 0) (fun k => by
        dsimp only
        by_cases h : k.count (-1) = (L q).toNat
        · rw [if_pos ⟨h, ha⟩, if_pos h]
        · rw [if_neg (fun h' => h h'.1), if_neg h])]
      rw [mass_neg_eq wa w0 m (fun c => c = (L q).toNat)]; rfl
    · rw [if_neg ha, sumK_congr _ _ (fun _ => 0) (fun k => by rw [if_neg (fun h => ha h.2)])]; exact sumK_zero _
  rw [h2]; unfold sig gP
  by_cases ha : 0 < a2m q
  · rw [if_pos ha, if_pos ha, Nat.add_zero]; omega
  · rw [if_neg ha, if_neg ha]; simp

/-- **T2(a).** Conditional on G, W_m has exactly the law of the reference mixture W:
    for every value v, MG(v)/ZG = RW(v)/ZR (cross-multiplied; ZG, ZR > 0 when wa > 0). -/
theorem T2a (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat) :
    MG q r s wa w0 m v * ZR q wa w0 (m - (L q).toNat) = RW q r s wa w0 (m - (L q).toNat) v * ZG q wa w0 m := by
  rw [MG_eq q r s wa w0 m hs, ZG_eq q r s wa w0 m hs, gP_closed, if_pos (by have := hs.hLm; have := Lq_cast q hs.hq; omega)]
  unfold ZR; ac_rfl

theorem ZR_pos (q : Int) (wa w0 Δ : Nat) (hwa : 0 < wa) : 0 < ZR q wa w0 Δ := by
  unfold ZR sig; apply Nat.mul_pos (by split <;> decide) (Nat.pos_pow_of_pos _ (by omega))

theorem ZG_pos (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (hwa : 0 < wa) : 0 < ZG q wa w0 m := by
  rw [ZG_eq q r s wa w0 m hs]
  apply Nat.mul_pos (by unfold sig; split <;> decide)
  exact tDelta_pos wa w0 m _ hwa (by have := hs.hLm; have := Lq_cast q hs.hq; omega)


/-! ### T2(b): masses of D, G, D∖G; mixture TV bound; geometric bound -/

/-- R = W[P ≥ L+1] (the strict upper tail on the positive side). -/
def Rt (wa w0 m Lq : Nat) : Nat := sumK (KT wa w0 m) (fun k => if Lq + 1 ≤ k.count 1 then 1 else 0)

theorem ZC_eq (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    ZC q r s wa w0 m = 2 * Rt wa w0 m (L q).toNat := by
  unfold ZC Rt
  rw [sumK_congr_mem _ _ (fun k => (if (L q).toNat + 1 ≤ k.count 1 then 1 else 0) + (if (L q).toNat + 1 ≤ k.count (-1) then 1 else 0))
    (fun p hp => ind_C q r s wa w0 m hs p hp), sumK_add]
  rw [mass_neg_eq wa w0 m (fun c => (L q).toNat + 1 ≤ c)]; omega

theorem ZD_eq (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    ZD q r s wa w0 m = sig q * gP wa w0 m (L q).toNat 0 + 2 * Rt wa w0 m (L q).toNat := by
  unfold ZD
  rw [sumK_congr_mem _ _ (fun k => (if (L q).toNat ≤ k.count 1 then 1 else 0) + (if (L q).toNat + 1 ≤ k.count (-1) then 1 else 0)
      + (if (L q).toNat = k.count (-1) ∧ 0 < a2m q then 1 else 0)) (fun p hp => ind_D q r s wa w0 m hs p hp), sumK_add, sumK_add]
  rw [geq_split, mass_neg_eq wa w0 m (fun c => (L q).toNat + 1 ≤ c)]
  have h3 : sumK (KT wa w0 m) (fun k => if (L q).toNat = k.count (-1) ∧ 0 < a2m q then 1 else 0)
      = if 0 < a2m q then gP wa w0 m (L q).toNat 0 else 0 := by
    by_cases ha : 0 < a2m q
    · rw [if_pos ha, sumK_congr _ _ (fun k => if k.count (-1) = (L q).toNat then 1 else 0) (fun k => by
        dsimp only
        by_cases h : k.count (-1) = (L q).toNat
        · rw [if_pos ⟨h.symm, ha⟩, if_pos h]
        · rw [if_neg (fun h' => h h'.1.symm), if_neg h])]
      rw [mass_neg_eq wa w0 m (fun c => c = (L q).toNat)]; rfl
    · rw [if_neg ha, sumK_congr _ _ (fun _ => 0) (fun k => by rw [if_neg (fun h => ha h.2)])]; exact sumK_zero _
  rw [h3]; unfold sig Rt
  by_cases ha : 0 < a2m q
  · rw [if_pos ha, if_pos ha]; omega
  · rw [if_neg ha, if_neg ha]; omega

theorem ZD_split (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    ZD q r s wa w0 m = ZG q wa w0 m + ZC q r s wa w0 m := by
  rw [ZD_eq q r s wa w0 m hs, ZG_eq q r s wa w0 m hs, ZC_eq q r s wa w0 m hs]

theorem MD_split (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat) :
    MD q r s wa w0 m v = MG q r s wa w0 m v + MC q r s wa w0 m v := by
  unfold MD MG MC
  rw [← sumK_add]
  exact sumK_congr_mem _ _ _ (fun p hp => ind_split q r s wa w0 m v hs p hp)

/-- Geometric tail: R·Ed ≤ (W[P = L] + R)·En with Ed = (L+1)(wa+w0), En = Δ·wa (R ≤ t_Δ ε/(1−ε)). -/
theorem Rt_geom (wa w0 m Lq : Nat) (hLm : Lq ≤ m) :
    Rt wa w0 m Lq * ((Lq + 1) * (wa + w0)) ≤ (gP wa w0 m Lq 0 + Rt wa w0 m Lq) * ((m - Lq) * wa) := by
  unfold Rt; rw [tail_eq wa w0 m Lq hLm]
  exact geom_tail (gP wa w0 m Lq) _ _ (gP_ratio wa w0 m Lq hLm) (m - Lq)

theorem RW_sum (q : Int) (r s wa w0 Δ V : Nat) :
    rsum (V + 1) (RW q r s wa w0 Δ) ≤ ZR q wa w0 Δ ∧
    ((∀ n, n ≤ Δ → refVal q r s Δ (a2p q) n ≤ V ∧ refVal q r s Δ (a2m q) n ≤ V) → rsum (V + 1) (RW q r s wa w0 Δ) = ZR q wa w0 Δ) := by
  unfold RW
  rw [rsum_swap]
  have inner : ∀ n, rsum (V + 1) (fun v => binom Δ n * wa ^ n * w0 ^ (Δ - n) *
      ((if refVal q r s Δ (a2p q) n = v then 1 else 0) + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then 1 else 0)))
      = binom Δ n * wa ^ n * w0 ^ (Δ - n) * ((if refVal q r s Δ (a2p q) n < V + 1 then 1 else 0)
        + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n < V + 1 then 1 else 0)) := by
    intro n
    rw [rsum_mul_left, rsum_add, rsum_ind_left]
    congr 2
    by_cases ha : 0 < a2m q
    · rw [rsum_congr _ _ (fun v => if refVal q r s Δ (a2m q) n = v then 1 else 0) (fun v _ => by
        dsimp only
        by_cases h : refVal q r s Δ (a2m q) n = v
        · rw [if_pos ⟨ha, h⟩, if_pos h]
        · rw [if_neg (fun h' => h h'.2), if_neg h])]
      rw [rsum_ind_left]
      by_cases h : refVal q r s Δ (a2m q) n < V + 1
      · rw [if_pos h, if_pos ⟨ha, h⟩]
      · rw [if_neg h, if_neg (fun h' => h h'.2)]
    · rw [rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h' => ha h'.1)]), rsum_zero,
        if_neg (fun h' => ha h'.1)]
  rw [rsum_congr _ _ _ (fun n _ => inner n)]
  have tot : ZR q wa w0 Δ = rsum (Δ + 1) (fun n => binom Δ n * wa ^ n * w0 ^ (Δ - n) * sig q) := by
    unfold ZR; rw [rsum_mul_right, binom_thm, Nat.mul_comm]
  rw [tot]
  constructor
  · apply rsum_le; intro n _
    apply Nat.mul_le_mul_left
    unfold sig; split <;> split <;> (try split) <;> simp_all <;> omega
  · intro hb
    apply rsum_congr; intro n hn
    congr 1
    have h1 := (hb n (by omega)).1; have h2 := (hb n (by omega)).2
    unfold sig
    rw [if_pos (by omega)]
    by_cases ha : 0 < a2m q
    · rw [if_pos ⟨ha, by omega⟩, if_pos ha]
    · rw [if_neg (fun h => ha h.1), if_neg ha]

/-- **T2(b), first inequality**: d_TV(L(W_m | D), L(W)) ≤ Pr[G^c | D], i.e. tvN ≤ 2·ZR·ZC (any value range V). -/
theorem T2b_tv_le (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (V : Nat) :
    tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V
      ≤ 2 * ZR q wa w0 (m - (L q).toNat) * ZC q r s wa w0 m := by
  have e1 : MD q r s wa w0 m = fun v => MG q r s wa w0 m v + MC q r s wa w0 m v := funext (MD_split q r s wa w0 m hs)
  rw [e1, ZD_split q r s wa w0 m hs]
  apply tv_mixture_le _ _ _ _ _ _ _ (fun v => T2a q r s wa w0 m hs v)
  · unfold MC ZC
    have := value_sum_le (KT wa w0 m) (fun k => 0 < DFRnum q r s k ∧ ¬ inG q k) (DFRnum q r s) V
    simp only [and_assoc] at this
    exact this
  · exact (RW_sum q r s wa w0 _ V).1

/-- Pr[G^c | D] ≤ c_q·ε/(1−ε), additive form: ZC·Ed ≤ ZC·En + c_q·En·ZD (no hypothesis needed). -/
theorem T2b_GC_add (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) :
    ZC q r s wa w0 m * (((L q).toNat + 1) * (wa + w0))
      ≤ ZC q r s wa w0 m * ((m - (L q).toNat) * wa) + cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m := by
  have hLm : (L q).toNat ≤ m := by have := hs.hLm; have := Lq_cast q hs.hq; omega
  rw [ZC_eq q r s wa w0 m hs, ZD_eq q r s wa w0 m hs]
  have G := Rt_geom wa w0 m _ hLm
  generalize Rt wa w0 m (L q).toNat = R at G ⊢
  generalize gP wa w0 m (L q).toNat 0 = P0 at G ⊢
  generalize ((L q).toNat + 1) * (wa + w0) = Ed at G ⊢
  generalize (m - (L q).toNat) * wa = En at G ⊢
  rw [Nat.add_mul] at G
  unfold cq sig
  by_cases ha : 0 < a2m q
  · simp only [if_pos ha, Nat.one_mul, Nat.mul_add]
    have e1 : 2 * R * Ed = 2 * (R * Ed) := Nat.mul_assoc _ _ _
    have e2 : 2 * R * En = 2 * (R * En) := Nat.mul_assoc _ _ _
    have e3 : En * (2 * P0) = 2 * (P0 * En) := by rw [Nat.mul_comm En, Nat.mul_assoc, Nat.mul_comm P0]
    have e4 : En * (2 * R) = 2 * (R * En) := by rw [Nat.mul_comm En, Nat.mul_assoc, Nat.mul_comm R]
    rw [e1, e2, e3, e4]; omega
  · simp only [if_neg ha, Nat.one_mul, Nat.mul_add]
    have e1 : 2 * R * Ed = 2 * (R * Ed) := Nat.mul_assoc _ _ _
    have e2 : 2 * R * En = 2 * (R * En) := Nat.mul_assoc _ _ _
    have e3 : 2 * En * P0 = 2 * (P0 * En) := by rw [Nat.mul_assoc, Nat.mul_comm En]
    have e4 : 2 * En * (2 * R) = 4 * (R * En) := by
      rw [Nat.mul_assoc, Nat.mul_comm En, Nat.mul_assoc, Nat.mul_comm R, ← Nat.mul_assoc, show 2 * 2 = 4 from rfl]
    rw [e1, e2, e3, e4]; omega

/-- **T2(b)**: with ε = En/Ed < 1 (En = Δ·wa, Ed = (L+1)(wa+w0), i.e. ε = Δθ/(m−Δ+1)):
    Pr[G^c | D] ≤ c_q·ε/(1−ε) and d_TV(L(W_m | D), L(W)) ≤ Pr[G^c | D] ≤ c_q·ε/(1−ε), cross-multiplied
    (d_TV = tvN/(2·ZD·ZR), Pr[G^c|D] = ZC/ZD). -/
theorem T2b (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (V : Nat)
    (_hε : (m - (L q).toNat) * wa < ((L q).toNat + 1) * (wa + w0)) :
    ZC q r s wa w0 m * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)
        ≤ cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m
    ∧ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V
        * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)
      ≤ 2 * ZR q wa w0 (m - (L q).toNat) * (cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m) := by
  have A := T2b_GC_add q r s wa w0 m hs
  have T := T2b_tv_le q r s wa w0 m hs V
  generalize ((L q).toNat + 1) * (wa + w0) = Ed at A T ⊢
  generalize (m - (L q).toNat) * wa = En at A T ⊢
  have first : ZC q r s wa w0 m * (Ed - En) ≤ cq q * En * ZD q r s wa w0 m := by
    rw [Nat.mul_sub_left_distrib]; omega
  refine ⟨first, ?_⟩
  calc tvN _ _ _ _ V * (Ed - En) ≤ (2 * ZR q wa w0 (m - (L q).toNat) * ZC q r s wa w0 m) * (Ed - En) := Nat.mul_le_mul_right _ T
    _ = 2 * ZR q wa w0 (m - (L q).toNat) * (ZC q r s wa w0 m * (Ed - En)) := by rw [Nat.mul_assoc]
    _ ≤ _ := Nat.mul_le_mul_left _ first

/-- **Δ = 0**: D = G and d_TV = 0 (correction A1). -/
theorem T2_Delta0 (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (h0 : m = (L q).toNat) (V : Nat) :
    ZC q r s wa w0 m = 0 ∧ ZD q r s wa w0 m = ZG q wa w0 m
    ∧ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V = 0 := by
  have hR : Rt wa w0 m (L q).toNat = 0 := by
    unfold Rt
    rw [sumK_congr_mem _ _ (fun _ => 0) (fun p hp => by
      have hl := keys_length (tern wa w0 wa) m p hp
      have hc := List.count_le_length (1 : Int) p.2
      rw [if_neg (by omega)])]
    exact sumK_zero _
  have hC : ZC q r s wa w0 m = 0 := by rw [ZC_eq q r s wa w0 m hs, hR]
  refine ⟨hC, by rw [ZD_split q r s wa w0 m hs, hC, Nat.add_zero], ?_⟩
  have := T2b_tv_le q r s wa w0 m hs V
  rw [hC, Nat.mul_zero] at this; omega


/-! ### T2(c): lower bound -/

theorem refVal_le (q : Int) (r s Δ a2 n : Nat) (ha2 : a2 ≤ 2) (hrs : r ≤ s) (hn : n ≤ Δ) :
    refVal q r s Δ a2 n ≤ 2 * s ^ Δ * r ^ (L q).toNat := by
  unfold refVal
  have h1 : (s - r) ^ n * s ^ (Δ - n) ≤ s ^ Δ := by
    calc (s - r) ^ n * s ^ (Δ - n) ≤ s ^ n * s ^ (Δ - n) := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left (by omega) n)
      _ = s ^ Δ := by rw [← Nat.pow_add]; congr 1; omega
  calc a2 * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat) ≤ 2 * (s ^ Δ * r ^ (L q).toNat) :=
        Nat.mul_le_mul ha2 (Nat.mul_le_mul_right _ h1)
    _ = 2 * s ^ Δ * r ^ (L q).toNat := by rw [Nat.mul_assoc]

theorem a2p_le_two (q : Int) : a2p q ≤ 2 := by unfold a2p; split <;> omega
theorem a2m_le_two (q : Int) : a2m q ≤ 2 := by unfold a2m; split <;> (try split) <;> omega
theorem a2p_ge_one (q : Int) : 1 ≤ a2p q := by unfold a2p; split <;> omega

/-- D0 = 2 s^Δ r^L ≤ 2 s^m: every value numerator lies in 0..2 s^m. -/
theorem D0_le (r s m Lq : Nat) (hrs : r ≤ s) (hLm : Lq ≤ m) : 2 * s ^ (m - Lq) * r ^ Lq ≤ 2 * s ^ m := by
  rw [Nat.mul_assoc]
  apply Nat.mul_le_mul_left
  calc s ^ (m - Lq) * r ^ Lq ≤ s ^ (m - Lq) * s ^ Lq := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hrs _)
    _ = s ^ m := by rw [← Nat.pow_add]; congr 1; omega

/-- The reference law has no mass above D0 = 2 s^Δ r^L (max supp W ≤ 1). -/
theorem RW_zero_above (q : Int) (r s wa w0 Δ v : Nat) (hrs : r ≤ s) (hv : 2 * s ^ Δ * r ^ (L q).toNat < v) :
    RW q r s wa w0 Δ v = 0 := by
  unfold RW
  rw [rsum_congr _ _ (fun _ => 0) (fun n hn => by
    dsimp only
    have b1 := refVal_le q r s Δ (a2p q) n (a2p_le_two q) hrs (by omega)
    have b2 := refVal_le q r s Δ (a2m q) n (a2m_le_two q) hrs (by omega)
    rw [if_neg (by omega), if_neg (fun h => by omega)]; simp), rsum_zero]

theorem MD_sum (q : Int) (r s wa w0 m : Nat) (hrs : r ≤ s) :
    rsum (2 * s ^ m + 1) (MD q r s wa w0 m) = ZD q r s wa w0 m := by
  unfold MD ZD
  exact value_sum_eq (KT wa w0 m) (fun k => 0 < DFRnum q r s k) (DFRnum q r s) _ (fun p hp _ => by
    have := DFRnum_le q r s hrs p.2
    rw [keys_length (tern wa w0 wa) m p hp] at this; exact this)

/-- On P = L+1, under α₊(L+1)(1−ρ)^Δ > 1 (i.e. 2 s^Δ < 2α₊(L+1)(s−r)^Δ): W_m > 1, i.e. DFRnum > D0. -/
theorem key_PL1_big (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (hP : e.count 1 = (L q).toNat + 1)
    (hα : 2 * s ^ (m - (L q).toNat) < a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat)) :
    2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < DFRnum q r s e := by
  have hb := key_on_PL1 q r s m hs e he hl hP
  have hc := count_tern e he
  have hΔ : e.count 0 + (e.count (-1) + 1) = m - (L q).toNat := by omega
  have hsr : (s - r) ^ e.count 0 ≤ s ^ e.count 0 := Nat.pow_le_pow_left (by omega) _
  have hr : 0 < r := hs.hr
  -- r·(2 s^Δ r^L) < 2α₊(L+1)(s−r)^Δ · r^{L+1} ≤ s^Z · 2α₊(L+1) r^{L+1} (s−r)^{N+1} ≤ r·DFRnum
  have step1 : r * (2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat)
      < a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat) * r ^ ((L q).toNat + 1) := by
    have : r * (2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat) = 2 * s ^ (m - (L q).toNat) * r ^ ((L q).toNat + 1) := by
      rw [Nat.pow_succ]; ac_rfl
    rw [this]
    exact Nat.mul_lt_mul_of_lt_of_le hα (Nat.le_refl _) (Nat.pos_pow_of_pos _ hr)
  have step2 : a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat) * r ^ ((L q).toNat + 1)
      ≤ s ^ e.count 0 * (a2p q * (((L q).toNat + 1) * r ^ ((L q).toNat + 1) * (s - r) ^ (e.count (-1) + 1))) := by
    rw [← hΔ, Nat.pow_add]
    calc a2p q * ((L q).toNat + 1) * ((s - r) ^ e.count 0 * (s - r) ^ (e.count (-1) + 1)) * r ^ ((L q).toNat + 1)
        = (s - r) ^ e.count 0 * (a2p q * (((L q).toNat + 1) * r ^ ((L q).toNat + 1) * (s - r) ^ (e.count (-1) + 1))) := by
          ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right _ hsr
  exact Nat.lt_of_mul_lt_mul_left (Nat.lt_of_lt_of_le step1 (Nat.le_trans step2 hb))

/-- **T2(c)**: if Δ ≥ 1 and α₊(L+1)(1−ρ)^Δ > 1, then d_TV ≥ Pr[P = L+1 | D] ≥ ε(1−ε)/2, cross-multiplied:
    (i) 2·ZR·W[P = L+1] ≤ tvN   (d_TV ≥ Pr[P = L+1 | D]);
    (ii) ZD·En·(Ed − En) ≤ 2·W[P = L+1]·Ed²   (Pr[P = L+1 | D] ≥ ε(1−ε)/2);
    (iii) ZD·ZR·En·(Ed − En) ≤ tvN·Ed²   (d_TV ≥ ε(1−ε)/2).
    The value range is V = 2 s^m, which contains every value numerator. -/
theorem T2c (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (hΔ : (L q).toNat + 1 ≤ m)
    (hα : 2 * s ^ (m - (L q).toNat) < a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat)) :
    2 * ZR q wa w0 (m - (L q).toNat) * gP wa w0 m (L q).toNat 1
        ≤ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) (2 * s ^ m)
    ∧ ZD q r s wa w0 m * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa))
        ≤ 2 * gP wa w0 m (L q).toNat 1 * (((L q).toNat + 1) * (wa + w0)) ^ 2
    ∧ ZD q r s wa w0 m * ZR q wa w0 (m - (L q).toNat)
          * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa))
        ≤ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) (2 * s ^ m)
          * (((L q).toNat + 1) * (wa + w0)) ^ 2 := by
  have hrs : r ≤ s := Nat.le_of_lt hs.hrs
  have hLm : (L q).toNat ≤ m := by omega
  -- (i)
  have i1 : 2 * ZR q wa w0 (m - (L q).toNat) * gP wa w0 m (L q).toNat 1
      ≤ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) (2 * s ^ m) := by
    have lower := tv_lower (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat))
      (2 * s ^ m) (2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat) (MD_sum q r s wa w0 m hrs)
      ((RW_sum q r s wa w0 _ (2 * s ^ m)).2 (fun n hn =>
        ⟨Nat.le_trans (refVal_le q r s _ _ n (a2p_le_two q) hrs hn) (D0_le r s m _ hrs hLm),
         Nat.le_trans (refVal_le q r s _ _ n (a2m_le_two q) hrs hn) (D0_le r s m _ hrs hLm)⟩))
      (fun v hv => RW_zero_above q r s wa w0 _ v hrs hv)
    refine Nat.le_trans (Nat.mul_le_mul_left _ ?_) lower
    -- Σ_{v > D0} MD v ≥ W[P = L+1]
    have e1 : rsum (2 * s ^ m + 1) (fun v => if 2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < v then MD q r s wa w0 m v else 0)
        = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ 2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < DFRnum q r s k then 1 else 0) := by
      rw [← value_sum_eq (KT wa w0 m) (fun k => 0 < DFRnum q r s k ∧ 2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < DFRnum q r s k)
        (DFRnum q r s) (2 * s ^ m) (fun p hp _ => by
          have := DFRnum_le q r s hrs p.2
          rw [keys_length (tern wa w0 wa) m p hp] at this; exact this)]
      apply rsum_congr; intro v _
      unfold MD
      by_cases hv : 2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < v
      · rw [if_pos hv]; apply sumK_congr; intro k
        by_cases h : 0 < DFRnum q r s k ∧ DFRnum q r s k = v
        · rw [if_pos h, if_pos ⟨⟨h.1, by omega⟩, h.2⟩]
        · rw [if_neg h, if_neg (fun h' => h ⟨h'.1.1, h'.2⟩)]
      · rw [if_neg hv, sumK_congr _ _ (fun _ => 0) (fun k => by
          rw [if_neg (fun h' => hv (by have := h'.1.2; have := h'.2; omega))])]
        exact (sumK_zero _).symm
    rw [e1]
    unfold gP
    apply sumK_le_mem; intro p hp
    obtain ⟨ht, hl, _⟩ := key_facts hp
    by_cases h : p.2.count 1 = (L q).toNat + 1
    · have big := key_PL1_big q r s m hs p.2 ht hl h hα
      rw [if_pos h, if_pos ⟨by omega, big⟩]; exact Nat.le_refl _
    · rw [if_neg h]; exact Nat.zero_le _
  -- (ii)
  have i2 : ZD q r s wa w0 m * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa))
      ≤ 2 * gP wa w0 m (L q).toNat 1 * (((L q).toNat + 1) * (wa + w0)) ^ 2 := by
    rw [ZD_eq q r s wa w0 m hs]
    have G := Rt_geom wa w0 m _ hLm
    have F := gP_first wa w0 m _ hLm
    generalize Rt wa w0 m (L q).toNat = R at G ⊢
    generalize gP wa w0 m (L q).toNat 0 = P0 at G F ⊢
    generalize gP wa w0 m (L q).toNat 1 = P1 at F ⊢
    generalize ((L q).toNat + 1) * (wa + w0) = Ed at G F ⊢
    generalize (m - (L q).toNat) * wa = En at G F ⊢
    -- ZD·(Ed−En) ≤ 2·P0·Ed, then multiply by En and use P1·Ed = P0·En
    have hZ : (sig q * P0 + 2 * R) * (Ed - En) ≤ 2 * P0 * Ed := by
      rw [Nat.add_mul] at G
      rw [Nat.add_mul, Nat.mul_sub_left_distrib, Nat.mul_sub_left_distrib]
      have hg : 2 * R * Ed ≤ 2 * (P0 * En) + 2 * R * En := by
        rw [Nat.mul_assoc, Nat.mul_assoc]; omega
      unfold sig
      by_cases ha : 0 < a2m q
      · rw [if_pos ha]
        by_cases hE : En ≤ Ed
        · have : 2 * P0 * En ≤ 2 * P0 * Ed := Nat.mul_le_mul_left _ hE
          have e : 2 * (P0 * En) = 2 * P0 * En := (Nat.mul_assoc _ _ _).symm
          omega
        · have : Ed - En = 0 := by omega
          have h0 : 2 * P0 * Ed ≤ 2 * P0 * En := Nat.mul_le_mul_left _ (by omega)
          have h1 : 2 * R * Ed ≤ 2 * R * En := Nat.mul_le_mul_left _ (by omega)
          omega
      · rw [if_neg ha]
        by_cases hE : En ≤ Ed
        · have : 1 * P0 * En ≤ 1 * P0 * Ed := Nat.mul_le_mul_left _ hE
          have e : 2 * (P0 * En) = 2 * P0 * En := (Nat.mul_assoc _ _ _).symm
          have e2 : 2 * P0 * En = 1 * P0 * En + 1 * P0 * En := by rw [Nat.two_mul, Nat.add_mul, Nat.one_mul]
          have e3 : 2 * P0 * Ed = 1 * P0 * Ed + 1 * P0 * Ed := by rw [Nat.two_mul, Nat.add_mul, Nat.one_mul]
          omega
        · have h1 : 2 * R * Ed ≤ 2 * R * En := Nat.mul_le_mul_left _ (by omega)
          have h0 : 1 * P0 * Ed ≤ 1 * P0 * En := Nat.mul_le_mul_left _ (by omega)
          have h2 : 1 * P0 * Ed ≤ 2 * P0 * Ed := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (by decide))
          omega
    calc (sig q * P0 + 2 * R) * (En * (Ed - En)) = En * ((sig q * P0 + 2 * R) * (Ed - En)) := by ac_rfl
      _ ≤ En * (2 * P0 * Ed) := Nat.mul_le_mul_left _ hZ
      _ = 2 * (P0 * En) * Ed := by ac_rfl
      _ = 2 * (P1 * Ed) * Ed := by rw [F]
      _ = 2 * P1 * Ed ^ 2 := by rw [Nat.pow_two]; ac_rfl
  refine ⟨i1, i2, ?_⟩
  -- (iii)
  calc ZD q r s wa w0 m * ZR q wa w0 (m - (L q).toNat)
        * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa))
      = ZR q wa w0 (m - (L q).toNat) * (ZD q r s wa w0 m
        * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa))) := by ac_rfl
    _ ≤ ZR q wa w0 (m - (L q).toNat) * (2 * gP wa w0 m (L q).toNat 1 * (((L q).toNat + 1) * (wa + w0)) ^ 2) :=
        Nat.mul_le_mul_left _ i2
    _ = (2 * ZR q wa w0 (m - (L q).toNat) * gP wa w0 m (L q).toNat 1) * (((L q).toNat + 1) * (wa + w0)) ^ 2 := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ i1


/-! ### Fixed Δ: d_TV → 0 in ε–N form with rational tolerance (consequence of T2(b)) -/

/-- For fixed Δ and key weights (wa > 0), and any rational tolerance η = a/b > 0, there is L0 such that for every q, ρ with the
    standing hypotheses, m = L + Δ and L ≥ L0: d_TV(L(W_m | D), L(W)) = tvN/(2·ZD·ZR) ≤ a/b. (Uniform in ρ and in the residue
    class of q; the rate is the one of T2(b).) -/
theorem T2_tv_eventually (wa w0 Δ a b : Nat) (hwa : 0 < wa) (ha : 0 < a) :
    ∃ L0 : Nat, ∀ (q : Int) (r s m V : Nat), Std q r s m → m = (L q).toNat + Δ → L0 ≤ (L q).toNat →
      b * tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V
        ≤ a * (2 * ZD q r s wa w0 m * ZR q wa w0 (m - (L q).toNat)) := by
  refine ⟨(2 * b + a) * (Δ * wa), fun q r s m V hs hm hL0 => ?_⟩
  have hΔ : m - (L q).toNat = Δ := by omega
  have hEd : (L q).toNat + 1 ≤ ((L q).toNat + 1) * (wa + w0) := Nat.le_mul_of_pos_right _ (by omega)
  have hEn : Δ * wa ≤ (2 * b + a) * (Δ * wa) := Nat.le_mul_of_pos_left _ (by omega)
  have T := (T2b q r s wa w0 m hs V (by rw [hΔ]; omega)).2
  rw [hΔ] at T ⊢
  have hcq : cq q ≤ 2 := by unfold cq; split <;> omega
  generalize tvN (MD q r s wa w0 m) (RW q r s wa w0 Δ) (ZD q r s wa w0 m) (ZR q wa w0 Δ) V = X at T ⊢
  generalize ZD q r s wa w0 m = Z at T ⊢
  generalize ZR q wa w0 Δ = R at T ⊢
  generalize cq q = c at T hcq
  generalize ((L q).toNat + 1) * (wa + w0) = Ed at T hEd
  generalize Δ * wa = En at T hEn hL0
  -- (2b+a)·En < Ed, hence a·(Ed − En) ≥ 2b·En ≥ b·c·En and Ed − En > 0
  have hlt : (2 * b + a) * En < Ed := by omega
  have hpos : 0 < Ed - En := by omega
  have key : b * (c * En) ≤ a * (Ed - En) := by
    have h1 : b * (c * En) ≤ b * (2 * En) := Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ hcq)
    have h2 : Ed ≤ a * Ed := Nat.le_mul_of_pos_left _ ha
    rw [Nat.mul_sub_left_distrib]
    have e1 : (2 * b + a) * En = b * (2 * En) + a * En := by rw [Nat.add_mul, Nat.mul_assoc, Nat.mul_left_comm]
    omega
  apply Nat.le_of_mul_le_mul_left (c := Ed - En) _ hpos
  calc (Ed - En) * (b * X) = b * (X * (Ed - En)) := by ac_rfl
    _ ≤ b * (2 * R * (c * En * Z)) := Nat.mul_le_mul_left _ T
    _ = 2 * R * Z * (b * (c * En)) := by ac_rfl
    _ ≤ 2 * R * Z * (a * (Ed - En)) := Nat.mul_le_mul_left _ key
    _ = (Ed - En) * (a * (2 * Z * R)) := by ac_rfl

end Phase30
