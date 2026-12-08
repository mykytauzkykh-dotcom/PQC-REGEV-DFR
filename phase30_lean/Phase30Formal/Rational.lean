/-
Phase 30.23 Gate B: normalised probabilities as genuine nonnegative rational numbers.

Lean core (4.15.0) has no rational-number library with proofs, and no dependency is added. We construct the nonnegative
rationals here as the quotient `NNQ` of pairs `(num, den)` with `den > 0` by `a/b ~ c/d ↔ a*d = c*b`. Equality in `NNQ`
is therefore equality of rational values (`NNQ.mk_eq_iff`); order and addition are defined on the quotient with
well-definedness proofs. Only the operations and laws used below are developed (no field library).
-/
import Phase30Formal.ExactP0

namespace Phase30

/-- A fraction with positive denominator. -/
structure QP where
  num : Nat
  den : Nat
  pos : 0 < den

def QP.R (x y : QP) : Prop := x.num * y.den = y.num * x.den

theorem QP.R_equiv : Equivalence QP.R where
  refl _ := rfl
  symm h := h.symm
  trans {x y z} h1 h2 := by
    unfold QP.R at *
    apply Nat.eq_of_mul_eq_mul_right y.pos
    calc x.num * z.den * y.den = (x.num * y.den) * z.den := by ac_rfl
      _ = (y.num * x.den) * z.den := by rw [h1]
      _ = (y.num * z.den) * x.den := by ac_rfl
      _ = (z.num * y.den) * x.den := by rw [h2]
      _ = z.num * x.den * y.den := by ac_rfl

instance QP.setoid : Setoid QP := ⟨QP.R, QP.R_equiv⟩

/-- Nonnegative rational numbers. -/
def NNQ : Type := Quotient QP.setoid

/-- `n / d` for `d > 0`. -/
def NNQ.mk (n d : Nat) (h : 0 < d) : NNQ := Quotient.mk _ ⟨n, d, h⟩

/-- Equality of rational values: `a/b = c/d ↔ a·d = c·b`. -/
theorem NNQ.mk_eq_iff (a b c d : Nat) (hb : 0 < b) (hd : 0 < d) :
    NNQ.mk a b hb = NNQ.mk c d hd ↔ a * d = c * b :=
  ⟨fun h => Quotient.exact h, fun h => Quotient.sound h⟩

theorem NNQ.mk_ind (P : NNQ → Prop) (h : ∀ n d hd, P (NNQ.mk n d hd)) (x : NNQ) : P x :=
  Quotient.ind (fun ⟨n, d, hd⟩ => h n d hd) x

def NNQ.zero : NNQ := NNQ.mk 0 1 (by decide)
def NNQ.one : NNQ := NNQ.mk 1 1 (by decide)

/-! ### Order -/

def QP.le (x y : QP) : Prop := x.num * y.den ≤ y.num * x.den

theorem QP.le_transfer (x y x' y' : QP) (hx : QP.R x x') (hy : QP.R y y') (h : QP.le x y) : QP.le x' y' := by
  unfold QP.R QP.le at *
  have h2 := Nat.mul_le_mul_right (x'.den * y'.den) h
  have e1 : x.num * y.den * (x'.den * y'.den) = (x.den * y.den) * (x'.num * y'.den) := by
    calc _ = (x.num * x'.den) * (y.den * y'.den) := by ac_rfl
      _ = (x'.num * x.den) * (y.den * y'.den) := by rw [hx]
      _ = _ := by ac_rfl
  have e2 : y.num * x.den * (x'.den * y'.den) = (x.den * y.den) * (y'.num * x'.den) := by
    calc _ = (y.num * y'.den) * (x.den * x'.den) := by ac_rfl
      _ = (y'.num * y.den) * (x.den * x'.den) := by rw [hy]
      _ = _ := by ac_rfl
  rw [e1, e2] at h2
  exact Nat.le_of_mul_le_mul_left h2 (Nat.mul_pos x.pos y.pos)

def NNQ.le : NNQ → NNQ → Prop :=
  Quotient.lift₂ QP.le (fun x y x' y' hx hy =>
    propext ⟨QP.le_transfer x y x' y' hx hy, QP.le_transfer x' y' x y (QP.R_equiv.symm hx) (QP.R_equiv.symm hy)⟩)

theorem NNQ.mk_le_iff (a b c d : Nat) (hb : 0 < b) (hd : 0 < d) :
    NNQ.le (NNQ.mk a b hb) (NNQ.mk c d hd) ↔ a * d ≤ c * b := Iff.rfl

theorem NNQ.le_refl (x : NNQ) : NNQ.le x x :=
  NNQ.mk_ind (fun x => NNQ.le x x) (fun n d hd => (NNQ.mk_le_iff n d n d hd hd).mpr (Nat.le_refl _)) x

/-! ### Addition -/

def QP.add (x y : QP) : QP := ⟨x.num * y.den + y.num * x.den, x.den * y.den, Nat.mul_pos x.pos y.pos⟩

theorem QP.add_wd (x y x' y' : QP) (hx : QP.R x x') (hy : QP.R y y') : QP.R (QP.add x y) (QP.add x' y') := by
  unfold QP.R QP.add at *
  simp only
  rw [Nat.add_mul, Nat.add_mul]
  have e1 : x.num * y.den * (x'.den * y'.den) = x'.num * y'.den * (x.den * y.den) := by
    calc _ = (x.num * x'.den) * (y.den * y'.den) := by ac_rfl
      _ = (x'.num * x.den) * (y.den * y'.den) := by rw [hx]
      _ = _ := by ac_rfl
  have e2 : y.num * x.den * (x'.den * y'.den) = y'.num * x'.den * (x.den * y.den) := by
    calc _ = (y.num * y'.den) * (x.den * x'.den) := by ac_rfl
      _ = (y'.num * y.den) * (x.den * x'.den) := by rw [hy]
      _ = _ := by ac_rfl
  rw [e1, e2]

def NNQ.add : NNQ → NNQ → NNQ :=
  Quotient.lift₂ (fun x y => Quotient.mk _ (QP.add x y)) (fun x y x' y' hx hy => Quotient.sound (QP.add_wd x y x' y' hx hy))

theorem NNQ.mk_add (a b c d : Nat) (hb : 0 < b) (hd : 0 < d) :
    NNQ.add (NNQ.mk a b hb) (NNQ.mk c d hd) = NNQ.mk (a * d + c * b) (b * d) (Nat.mul_pos hb hd) := rfl

/-- Same denominator: `a/d + c/d = (a+c)/d`. -/
theorem NNQ.add_same_den (a c d : Nat) (hd : 0 < d) :
    NNQ.add (NNQ.mk a d hd) (NNQ.mk c d hd) = NNQ.mk (a + c) d hd := by
  rw [NNQ.mk_add, NNQ.mk_eq_iff, Nat.add_mul, Nat.add_mul, Nat.mul_assoc, Nat.mul_assoc]

/-- `n/d = 1 ↔ n = d`. -/
theorem NNQ.mk_eq_one (n d : Nat) (hd : 0 < d) : NNQ.mk n d hd = NNQ.one ↔ n = d := by
  unfold NNQ.one; rw [NNQ.mk_eq_iff]; simp

/-! ### Denominators -/

theorem denom_pow_pos (W m : Nat) (hW : 0 < W) : 0 < W ^ m := Nat.pos_pow_of_pos m hW

/-- The DFR denominator `2 b^m` is positive (in particular for `0 < a < b`). -/
theorem dfr_den_pos (b m : Nat) (hb : 0 < b) : 0 < 2 * b ^ m := Nat.mul_pos (by decide) (Nat.pos_pow_of_pos m hb)

/-! ### Per-key DFR as a rational number -/

/-- `DFR(e) = DFRnum / (2 b^m) ∈ ℚ≥0`, for the selector probability `ρ = a/b`. -/
def DFR (q : Int) (a b : Nat) (hb : 0 < b) (e : List Int) : NNQ :=
  NNQ.mk (DFRnum q a b e) (2 * b ^ e.length) (dfr_den_pos b e.length hb)

theorem DFR_nonneg (q : Int) (a b : Nat) (hb : 0 < b) (e : List Int) : NNQ.le NNQ.zero (DFR q a b hb e) := by
  unfold DFR NNQ.zero; rw [NNQ.mk_le_iff]; simp

theorem DFR_le_one (q : Int) (a b : Nat) (hab : a ≤ b) (hb : 0 < b) (e : List Int) : NNQ.le (DFR q a b hb e) NNQ.one := by
  unfold DFR NNQ.one; rw [NNQ.mk_le_iff]; simp only [Nat.mul_one, Nat.one_mul]; exact DFRnum_le q a b hab e

theorem DFR_eq_zero_iff (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (e : List Int) :
    DFR q a b (by omega) e = NNQ.zero ↔ (U q e < L q ∧ V q e < Lm q) := by
  unfold DFR NNQ.zero; rw [NNQ.mk_eq_iff, ← T1M_zero_iff q hq a b ha hab e]; simp

/-! ### P0 and Pr[D] as rational numbers -/

/-- `P0 = Pr_e[DFR(e) = 0] = P0num / W^m ∈ ℚ≥0` (needs `W > 0`). -/
def P0 (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) : NNQ :=
  NNQ.mk (P0num q a b d m) (total d ^ m) (denom_pow_pos _ m hW)

/-- `Pr_e[DFR(e) > 0]`. -/
def PrD (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) : NNQ :=
  NNQ.mk (sumK (keys d m) (fun k => if DFRnum q a b k = 0 then 0 else 1)) (total d ^ m) (denom_pow_pos _ m hW)

/-- **Normalised exact P0**: `P0 = (Σ_{u<L} Σ_{v<L₋} [XᵘYᵛ] Gᵐ) / Wᵐ` as an equality of rational numbers. -/
theorem P0_eq_rect (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (m : Nat)
    (hW : 0 < total d) :
    P0 q a b d m hW = NNQ.mk (rect (coef q d m) (L q).toNat (Lm q).toNat) (total d ^ m) (denom_pow_pos _ m hW) := by
  unfold P0
  rw [NNQ.mk_eq_iff, exact_P0_num q hq a b ha hab d m]

theorem P0_nonneg (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) :
    NNQ.le NNQ.zero (P0 q a b d m hW) := by
  unfold P0 NNQ.zero; rw [NNQ.mk_le_iff]; simp

theorem P0_le_one (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) :
    NNQ.le (P0 q a b d m hW) NNQ.one := by
  unfold P0 NNQ.one; rw [NNQ.mk_le_iff]; simp only [Nat.mul_one, Nat.one_mul]; exact P0num_le_total q a b d m

/-- Complement: `Pr[D] + P0 = 1`. -/
theorem PrD_add_P0 (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) :
    NNQ.add (PrD q a b d m hW) (P0 q a b d m hW) = NNQ.one := by
  unfold PrD P0
  rw [NNQ.add_same_den, NNQ.mk_eq_one]
  exact P0_complement q a b d m

/-- P0 does not depend on the selector probability `ρ = a/b ∈ (0,1)`. -/
theorem P0_selector_indep (q : Int) (hq : 4 ≤ q) (a b a' b' : Nat) (ha : 0 < a) (hab : a < b) (ha' : 0 < a')
    (hab' : a' < b') (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d) :
    P0 q a b d m hW = P0 q a' b' d m hW := by
  rw [P0_eq_rect q hq a b ha hab d m hW, P0_eq_rect q hq a' b' ha' hab' d m hW]

end Phase30
