/-
Phase 30.28 (part A): T4 = thm:moments of revision 3, finite integer/rational parts (natural weights).

  * `fct`, `binom_fct`: n! = C(n,k)·k!·(n−k)!; `rising_binom`: i!·C(L+i,i) = (L+1)(L+2)…(L+i); `fct_binom_le`: x!·C(n,x) ≤ n^x.
  * `H0_explicit`, `Hco_explicit`: the coefficient array of prop:H as an explicit binomial convolution.
  * `class_pos`: on the class P = L+i, N = n (ternary key, standing hypotheses), DFRnum = r^L·s^Z·(leading + remainder), where
    leading = 2α₊·(s−r)^{i+n}·C(L+i,i) and the remainder is an explicit sum of terms (independent of L)·C(L+i,x) with x < i.
    Hence W_m = DFR/ρ^L has the binomial-basis expansion with top term α₊ (1−ρ)^{i+n} C(L+i,i) (degree i, leading coefficient
    α₊(1−ρ)^{i+n}/i! by `rising_binom`), and W_m ≥ α₊ C(L+i,i) (1−ρ)^{i+n}.
  * `class_neg0`: mirror with α₋ = 0, N = L+i (i ≥ 1): DFRnum = r^{L+1}·s^Z·(2 (s−r)^{i−1+n} C(L+i,i−1) + remainder with x < i−1):
    degree i−1, leading coefficient ρ (1−ρ)^{i−1+n}/(i−1)!.
  * `MomD`, `mom_pushforward`, `scaling_identity`: E[W_m^j | D] = MomD j / ((2 s^Δ r^L)^j ZD) and E[DFR^j] = ρ^{jL} Pr[D] E[W_m^j | D].
  * `momG_ref`, `mom_Delta0`, `ref_moment`: on G (every Δ) and on D for Δ = 0 the integer moments equal those of the reference
    mixture, and Σ_v v^j RW(v) = (2^j(α₊^j + α₋^j))·r^{jL}·(wa(s−r)^j + w0 s^j)^Δ, i.e. E W^j = E A^j (1−θ+θ(1−ρ)^j)^Δ.
-/
import Phase30Formal.CondMean

namespace Phase30

/-! ### Factorials -/

def fct : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fct n

theorem fct_pos (n : Nat) : 0 < fct n := by
  induction n with
  | zero => decide
  | succ n ih => simp only [fct]; exact Nat.mul_pos (by omega) ih

/-- n! = C(n,k)·k!·(n−k)! for k ≤ n (also gives the printed factorial form of the trinomial point mass). -/
theorem binom_fct (n : Nat) : ∀ k, k ≤ n → binom n k * fct k * fct (n - k) = fct n := by
  induction n with
  | zero => intro k hk; have : k = 0 := by omega
            subst this; rfl
  | succ n ih =>
    intro k hk
    cases k with
    | zero => simp [binom_zero_right, fct]
    | succ k =>
      by_cases hkn : k + 1 ≤ n
      · -- C(n+1,k+1)(k+1)!(n-k)! ; use C(n+1,k+1)(k+1) = C(n,k)(n+1)? via I2 on (n,k+1) and I1
        have I1 := binom_succ_mul (n + 1) k
        rw [show n + 1 - (k + 1) = n - k by omega]
        have e : binom (n + 1) (k + 1) * fct (k + 1) * fct (n - k)
            = (binom (n + 1) (k + 1) * (k + 1)) * fct k * fct (n - k) := by simp only [fct]; ac_rfl
        rw [e, I1, show n + 1 - k = (n - k) + 1 by omega]
        have e2 : binom (n + 1) k * (n - k + 1) * fct k * fct (n - k) = binom (n + 1) k * fct k * fct (n - k + 1) := by
          simp only [fct]; ac_rfl
        rw [e2, show n - k + 1 = n + 1 - k by omega]
        -- C(n+1,k) k! (n+1-k)! = (n+1)!  from I2: C(n+1,k)(n+1-k) = C(n,k)(n+1)
        have I2 := binom_succ_left_mul n k
        have h := ih k (by omega)
        rw [show n + 1 - k = (n - k) + 1 by omega]
        have e3 : binom (n + 1) k * fct k * fct (n - k + 1) = (binom (n + 1) k * (n - k + 1)) * fct k * fct (n - k) := by
          simp only [fct]; ac_rfl
        rw [e3, show n - k + 1 = n + 1 - k by omega, I2]
        simp only [fct]; rw [← h]; ac_rfl
      · have hk' : k = n := by omega
        subst hk'
        rw [binom_self, Nat.sub_self]; simp [fct]

/-- Printed factorial form of the trinomial coefficient (closes the 30.27 representation gap):
    tri m A B · A!·B!·(m−A−B)! = m!, i.e. C(m,A)·C(m−A,B) = m!/(A! B! (m−A−B)!). -/
theorem tri_fct (m A B : Nat) (h : A + B ≤ m) : tri m A B * (fct A * fct B * fct (m - A - B)) = fct m := by
  unfold tri
  have h1 := binom_fct m A (by omega)
  have h2 := binom_fct (m - A) B (by omega)
  calc binom m A * binom (m - A) B * (fct A * fct B * fct (m - A - B))
      = binom m A * fct A * (binom (m - A) B * fct B * fct (m - A - B)) := by ac_rfl
    _ = binom m A * fct A * fct (m - A) := by rw [h2]
    _ = fct m := h1

/-- i!·C(L+i, i) = (L+1)(L+2)…(L+i) (a monic polynomial of degree i in L). -/
def rising (L : Nat) : Nat → Nat
  | 0 => 1
  | i + 1 => rising L i * (L + i + 1)

theorem rising_binom (L i : Nat) : fct i * binom (L + i) i = rising L i := by
  have h := binom_fct (L + i) i (by omega)
  rw [show L + i - i = L by omega] at h
  -- fct (L+i) = rising L i * fct L
  have r : ∀ i, fct (L + i) = rising L i * fct L := by
    intro i; induction i with
    | zero => simp [rising]
    | succ i ih => rw [show L + (i + 1) = (L + i) + 1 by omega]; simp only [fct, rising]; rw [ih]; ac_rfl
  rw [r i] at h
  apply Nat.eq_of_mul_eq_mul_left (fct_pos L)
  calc fct L * (fct i * binom (L + i) i) = binom (L + i) i * fct i * fct L := by ac_rfl
    _ = rising L i * fct L := h
    _ = fct L * rising L i := Nat.mul_comm _ _

/-- Lower-degree terms: x!·C(n,x) ≤ n^x. -/
theorem fct_binom_le (n : Nat) : ∀ x, fct x * binom n x ≤ n ^ x := by
  induction n with
  | zero => intro x; cases x with
    | zero => simp [fct, binom]
    | succ x => simp [binom]
  | succ n ih =>
    intro x
    cases x with
    | zero => simp [fct, binom_zero_right]
    | succ x =>
      -- (x+1)! C(n+1,x+1) = (n+1)·x!·C(n,x)   (absorption: C(n+1,x+1)(x+1) = C(n,x)(n+1))
      have A : binom (n + 1) (x + 1) * (x + 1) = binom n x * (n + 1) := by
        have I1 := binom_succ_mul (n + 1) x
        have I2 := binom_succ_left_mul n x
        rw [I1, show n + 1 - x = n + 1 - x from rfl, I2]
      calc fct (x + 1) * binom (n + 1) (x + 1) = (binom (n + 1) (x + 1) * (x + 1)) * fct x := by simp only [fct]; ac_rfl
        _ = (n + 1) * (fct x * binom n x) := by rw [A]; ac_rfl
        _ ≤ (n + 1) * n ^ x := Nat.mul_le_mul_left _ (ih x)
        _ ≤ (n + 1) * (n + 1) ^ x := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by omega) x)
        _ = (n + 1) ^ (x + 1) := by rw [Nat.pow_succ, Nat.mul_comm]

/-! ### The coefficient array of prop:H as an explicit binomial convolution -/

theorem H0_explicit (a b : Nat) (N : Nat) : ∀ j, H0 a b N j = binom N j * a ^ j * (b - a) ^ (N - j) := by
  induction N with
  | zero => intro j; cases j with
    | zero => rfl
    | succ j => simp [H0, binom]
  | succ N ih =>
    intro j
    simp only [H0]
    cases j with
    | zero => rw [if_pos rfl, ih 0]; simp [binom_zero_right, Nat.pow_succ]; ac_rfl
    | succ j =>
      rw [if_neg (by omega), Nat.add_sub_cancel, ih (j + 1), ih j, binom_succ_succ]
      by_cases hj : j + 1 ≤ N
      · rw [show N + 1 - (j + 1) = N - (j + 1) + 1 by omega, show N - j = N - (j + 1) + 1 by omega]
        simp only [Nat.pow_succ, Nat.add_mul]; ac_rfl
      · have z : binom N (j + 1) = 0 := binom_eq_zero _ _ (by omega)
        rw [z, show N + 1 - (j + 1) = N - j by omega]
        simp only [Nat.zero_mul, Nat.mul_zero, Nat.zero_add, Nat.add_zero, Nat.pow_succ]; ac_rfl

/-- `[x^k] (a + (b−a)z)^P` = C(P,k)·(b−a)^k·a^{P−k}. -/
def HP (a b P k : Nat) : Nat := binom P k * (b - a) ^ k * a ^ (P - k)

/-- Hco = Σ_{y ≤ j} [z^y]((b−a)+az)^N · [z^{j−y}](a+(b−a)z)^P. -/
theorem Hco_explicit (a b N : Nat) (P : Nat) :
    ∀ j, Hco a b P N j = rsum (j + 1) (fun y => H0 a b N y * HP a b P (j - y)) := by
  induction P with
  | zero =>
    intro j
    simp only [Hco]
    rw [rsum_congr _ _ (fun y => if y = j then H0 a b N y else 0) (fun y hy => by
      dsimp only; unfold HP
      by_cases h : y = j
      · subst h; rw [if_pos rfl, Nat.sub_self]; simp [binom_zero_right]
      · rw [if_neg h, binom_eq_zero 0 (j - y) (by omega)]; simp)]
    rw [rsum_ind, if_pos (by omega)]
  | succ P ih =>
    intro j
    simp only [Hco]
    have hp : ∀ k, HP a b (P + 1) k = a * HP a b P k + (b - a) * (if k = 0 then 0 else HP a b P (k - 1)) := by
      intro k; unfold HP
      cases k with
      | zero => simp [binom_zero_right, Nat.pow_succ]; ac_rfl
      | succ k =>
        rw [if_neg (by omega), Nat.add_sub_cancel, binom_succ_succ]
        by_cases hk : k + 1 ≤ P
        · rw [show P + 1 - (k + 1) = P - (k + 1) + 1 by omega, show P - k = P - (k + 1) + 1 by omega]
          simp only [Nat.pow_succ, Nat.add_mul]; ac_rfl
        · have z : binom P (k + 1) = 0 := binom_eq_zero _ _ (by omega)
          rw [z, show P + 1 - (k + 1) = P - k by omega]
          simp only [Nat.zero_mul, Nat.zero_add, Nat.pow_succ]; ac_rfl
    rw [rsum_congr _ _ (fun y => a * (H0 a b N y * HP a b P (j - y))
        + (b - a) * (if j - y = 0 then 0 else H0 a b N y * HP a b P (j - y - 1))) (fun y _ => by
      dsimp only; rw [hp]
      split <;> simp only [Nat.mul_add, Nat.mul_zero, Nat.add_zero] <;> ac_rfl)]
    rw [rsum_add, rsum_mul_left, rsum_mul_left, ← ih j]
    congr 1
    cases j with
    | zero => simp [rsum]
    | succ j =>
      rw [if_neg (by omega), Nat.add_sub_cancel, ih j]
      have step : ∀ (n : Nat) (f : Nat → Nat), rsum (n + 1) f = rsum n f + f n := fun _ _ => rfl
      rw [step (j + 1) (fun y => if j + 1 - y = 0 then 0 else H0 a b N y * HP a b P (j + 1 - y - 1))]
      rw [if_pos (by omega), Nat.add_zero]
      congr 1
      apply rsum_congr; intro y hy
      rw [if_neg (by omega), show j + 1 - y - 1 = j - y by omega]


/-! ### Class expansion of the per-key DFR (binomial basis in L) -/

/-- Term of the expansion: [z^y]((s−r)+rz)^n · C(P, j−y)·(s−r)^{j−y}·r^{i'−(j−y)} (the common factor r^{L'} removed). -/
def tm (r s n P i' j y : Nat) : Nat := H0 r s n y * (binom P (j - y) * (s - r) ^ (j - y) * r ^ (i' - (j - y)))
/-- The same term with the binomial coefficient replaced by 1 (independent of L). -/
def tm1 (r s n i' j y : Nat) : Nat := H0 r s n y * ((s - r) ^ (j - y) * r ^ (i' - (j - y)))

theorem Hco_factor (r s n L' i' j : Nat) (hj : j ≤ i') :
    Hco r s (L' + i') n j = r ^ L' * rsum (j + 1) (fun y => tm r s n (L' + i') i' j y) := by
  rw [Hco_explicit, ← rsum_mul_left]
  apply rsum_congr; intro y hy
  unfold HP tm
  rw [show L' + i' - (j - y) = L' + (i' - (j - y)) by omega, Nat.pow_add]; ac_rfl

theorem rsum_le_mul (n X : Nat) (f g : Nat → Nat) (h : ∀ k, k < n → f k ≤ X * g k) : rsum n f ≤ X * rsum n g := by
  rw [← rsum_mul_left]; exact rsum_le _ _ _ h

theorem binom_le_pow (P x e : Nat) (hP : 1 ≤ P) (hx : x ≤ e) : binom P x ≤ P ^ e :=
  calc binom P x ≤ fct x * binom P x := Nat.le_mul_of_pos_left _ (fct_pos x)
    _ ≤ P ^ x := fct_binom_le P x
    _ ≤ P ^ e := Nat.pow_le_pow_right hP hx

theorem tm_le (r s n P i' j y e : Nat) (hP : 1 ≤ P) (hx : j - y ≤ e) : tm r s n P i' j y ≤ P ^ e * tm1 r s n i' j y := by
  unfold tm tm1
  have := binom_le_pow P (j - y) e hP hx
  calc H0 r s n y * (binom P (j - y) * (s - r) ^ (j - y) * r ^ (i' - (j - y)))
      = binom P (j - y) * (H0 r s n y * ((s - r) ^ (j - y) * r ^ (i' - (j - y)))) := by ac_rfl
    _ ≤ P ^ e * (H0 r s n y * ((s - r) ^ (j - y) * r ^ (i' - (j - y)))) := Nat.mul_le_mul_right _ this

/-- Remainder of the positive class (all binomial lower indices < i). -/
def RemP (q : Int) (r s n P i : Nat) : Nat :=
  a2p q * rsum i (fun y => tm r s n P i i (y + 1)) + 2 * rsum i (fun j => rsum (j + 1) (fun y => tm r s n P i j y))
/-- Its L-free majorant coefficient. -/
def KP (q : Int) (r s n i : Nat) : Nat :=
  a2p q * rsum i (fun y => tm1 r s n i i (y + 1)) + 2 * rsum i (fun j => rsum (j + 1) (fun y => tm1 r s n i j y))

/-- **T4 class expansion (positive branch).** For a ternary key with P = L+i, N = n, Z zeros (standing hypotheses):
    DFRnum = r^L·s^Z·(2α₊·(s−r)^{i+n}·C(L+i,i) + RemP), and RemP ≤ (L+i)^{i−1}·KP with KP independent of L.
    So W_m = DFRnum/(2 s^Δ r^L) = α₊ (1−ρ)^{i+n} C(L+i,i) + O(L^{i−1}): degree i, leading coefficient α₊(1−ρ)^{i+n}/i!
    (`rising_binom`). -/
theorem class_pos (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (i : Nat) (hP : e.count 1 = (L q).toNat + i) :
    DFRnum q r s e = r ^ (L q).toNat * (s ^ e.count 0 *
        (a2p q * ((s - r) ^ (i + e.count (-1)) * binom ((L q).toNat + i) i) + RemP q r s (e.count (-1)) ((L q).toNat + i) i))
    ∧ RemP q r s (e.count (-1)) ((L q).toNat + i) i ≤ ((L q).toNat + i) ^ (i - 1) * KP q r s (e.count (-1)) i := by
  have hL := L_ge_one q hs.hq
  have hLc := Lq_cast q hs.hq
  constructor
  · rw [propH_pos q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
    rw [hP, show (L q).toNat + i - (L q).toNat = i by omega]
    generalize e.count (-1) = n
    rw [Hco_factor r s n _ i i (Nat.le_refl i)]
    rw [rsum_congr i _ (fun j => r ^ (L q).toNat * rsum (j + 1) (fun y => tm r s n ((L q).toNat + i) i j y))
      (fun j hj => Hco_factor r s n _ i j (by omega))]
    rw [rsum_mul_left, rsum_shift]
    have t0 : tm r s n ((L q).toNat + i) i i 0 = (s - r) ^ (i + n) * binom ((L q).toNat + i) i := by
      unfold tm; rw [H0_explicit]
      simp only [Nat.sub_zero, Nat.sub_self, binom_zero_right, Nat.pow_zero, Nat.mul_one, Nat.one_mul, Nat.pow_add]; ac_rfl
    rw [t0]; unfold RemP
    simp only [Nat.mul_add]; ac_rfl
  · unfold RemP KP
    have h1 : rsum i (fun y => tm r s (e.count (-1)) ((L q).toNat + i) i i (y + 1))
        ≤ ((L q).toNat + i) ^ (i - 1) * rsum i (fun y => tm1 r s (e.count (-1)) i i (y + 1)) :=
      rsum_le_mul _ _ _ _ (fun y hy => tm_le r s _ _ i i (y + 1) (i - 1) (by omega) (by omega))
    have h2 : rsum i (fun j => rsum (j + 1) (fun y => tm r s (e.count (-1)) ((L q).toNat + i) i j y))
        ≤ ((L q).toNat + i) ^ (i - 1) * rsum i (fun j => rsum (j + 1) (fun y => tm1 r s (e.count (-1)) i j y)) :=
      rsum_le_mul _ _ _ _ (fun j hj => rsum_le_mul _ _ _ _ (fun y hy => tm_le r s _ _ i j y (i - 1) (by omega) (by omega)))
    calc _ ≤ a2p q * (((L q).toNat + i) ^ (i - 1) * rsum i (fun y => tm1 r s (e.count (-1)) i i (y + 1)))
          + 2 * (((L q).toNat + i) ^ (i - 1) * rsum i (fun j => rsum (j + 1) (fun y => tm1 r s (e.count (-1)) i j y))) :=
          Nat.add_le_add (Nat.mul_le_mul_left _ h1) (Nat.mul_le_mul_left _ h2)
      _ = _ := by rw [Nat.mul_add]; ac_rfl

/-- Lower bound by the leading term: W_m ≥ α₊·C(L+i,i)·(1−ρ)^{i+n} on the class P = L+i. -/
theorem class_pos_lb (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (i : Nat) (hP : e.count 1 = (L q).toNat + i) :
    r ^ (L q).toNat * s ^ e.count 0 * (a2p q * ((s - r) ^ (i + e.count (-1)) * binom ((L q).toNat + i) i)) ≤ DFRnum q r s e := by
  rw [(class_pos q r s m hs e he hl i hP).1, Nat.mul_assoc]
  exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (Nat.le_add_right _ _))

/-- Remainder of the α₋ = 0 mirror class (binomial lower indices < i−1). -/
def RemN (r s n P i' : Nat) : Nat :=
  2 * rsum i' (fun j => rsum (j + 1) (fun y => tm r s n P i' j y)) + 2 * rsum i' (fun y => tm r s n P i' i' (y + 1))
def KN (r s n i' : Nat) : Nat :=
  2 * rsum i' (fun j => rsum (j + 1) (fun y => tm1 r s n i' j y)) + 2 * rsum i' (fun y => tm1 r s n i' i' (y + 1))

/-- **T4 class expansion, mirror with α₋ = 0.** N = L+i with i ≥ 1, P = n: threshold L+1 with weight 1:
    DFRnum = r^{L+1}·s^Z·(2·(s−r)^{(i−1)+n}·C(L+i,i−1) + RemN), RemN ≤ (L+i)^{i−2}·KN:
    W_m = ρ (1−ρ)^{i−1+n} C(L+i,i−1) + O(L^{i−2}): degree i−1, leading coefficient ρ(1−ρ)^{i−1+n}/(i−1)!. -/
theorem class_neg0 (q : Int) (r s m : Nat) (hs : Std q r s m) (ha : a2m q = 0) (e : List Int) (he : Tern e) (hl : e.length = m)
    (i : Nat) (hi : 1 ≤ i) (hN : e.count (-1) = (L q).toNat + i) :
    DFRnum q r s e = r ^ ((L q).toNat + 1) * (s ^ e.count 0 *
        (2 * ((s - r) ^ ((i - 1) + e.count 1) * binom ((L q).toNat + i) (i - 1)) + RemN r s (e.count 1) ((L q).toNat + i) (i - 1)))
    ∧ RemN r s (e.count 1) ((L q).toNat + i) (i - 1) ≤ ((L q).toNat + i) ^ (i - 2) * KN r s (e.count 1) (i - 1) := by
  have hL := L_ge_one q hs.hq
  have hLc := Lq_cast q hs.hq
  have hE : Lm q = L q + 1 := by rcases Lm_cases q with ⟨_, h2⟩ | ⟨h1, _⟩ <;> omega
  have hPi : (L q).toNat + i = ((L q).toNat + 1) + (i - 1) := by omega
  constructor
  · rw [propH_neg q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
    rw [hN, ha, Nat.zero_mul, Nat.zero_add, show (L q).toNat + i - (L q).toNat = (i - 1) + 1 by omega]
    generalize e.count 1 = n
    rw [rsum_congr ((i - 1) + 1) _ (fun j => r ^ ((L q).toNat + 1) * rsum (j + 1) (fun y => tm r s n ((L q).toNat + i) (i - 1) j y))
      (fun j hj => by dsimp only; rw [hPi, Hco_factor r s n _ (i - 1) j (by omega), ← hPi])]
    rw [rsum_mul_left]
    have step : ∀ (k : Nat) (f : Nat → Nat), rsum (k + 1) f = rsum k f + f k := fun _ _ => rfl
    rw [step (i - 1), rsum_shift]
    have t0 : tm r s n ((L q).toNat + i) (i - 1) (i - 1) 0 = (s - r) ^ ((i - 1) + n) * binom ((L q).toNat + i) (i - 1) := by
      unfold tm; rw [H0_explicit]
      simp only [Nat.sub_zero, Nat.sub_self, binom_zero_right, Nat.pow_zero, Nat.mul_one, Nat.one_mul, Nat.pow_add]; ac_rfl
    rw [t0]; unfold RemN
    simp only [Nat.mul_add]; ac_rfl
  · unfold RemN KN
    have h1 : rsum (i - 1) (fun y => tm r s (e.count 1) ((L q).toNat + i) (i - 1) (i - 1) (y + 1))
        ≤ ((L q).toNat + i) ^ (i - 2) * rsum (i - 1) (fun y => tm1 r s (e.count 1) (i - 1) (i - 1) (y + 1)) :=
      rsum_le_mul _ _ _ _ (fun y hy => tm_le r s _ _ (i - 1) (i - 1) (y + 1) (i - 2) (by omega) (by omega))
    have h2 : rsum (i - 1) (fun j => rsum (j + 1) (fun y => tm r s (e.count 1) ((L q).toNat + i) (i - 1) j y))
        ≤ ((L q).toNat + i) ^ (i - 2) * rsum (i - 1) (fun j => rsum (j + 1) (fun y => tm1 r s (e.count 1) (i - 1) j y)) :=
      rsum_le_mul _ _ _ _ (fun j hj => rsum_le_mul _ _ _ _ (fun y hy => tm_le r s _ _ (i - 1) j y (i - 2) (by omega) (by omega)))
    calc _ ≤ 2 * (((L q).toNat + i) ^ (i - 2) * rsum (i - 1) (fun j => rsum (j + 1) (fun y => tm1 r s (e.count 1) (i - 1) j y)))
          + 2 * (((L q).toNat + i) ^ (i - 2) * rsum (i - 1) (fun y => tm1 r s (e.count 1) (i - 1) (i - 1) (y + 1))) :=
          Nat.add_le_add (Nat.mul_le_mul_left _ h2) (Nat.mul_le_mul_left _ h1)
      _ = _ := by rw [Nat.mul_add]; ac_rfl


/-! ### Integer moments: definitions, pushforward, scaling, reference moments -/

/-- j-th moment numerator of the per-key DFR restricted to D: E[W_m^j | D] = MomD j / ((2 s^Δ r^L)^j · ZD). -/
def MomD (q : Int) (r s wa w0 m j : Nat) : Nat :=
  sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k then DFRnum q r s k ^ j else 0)
/-- Unconditional j-th moment numerator: E[DFR^j] = MomN j / ((2 s^m)^j · W^m). -/
def MomN (q : Int) (r s wa w0 m j : Nat) : Nat := sumK (KT wa w0 m) (fun k => DFRnum q r s k ^ j)

/-- The same moment from the pushforward law of T2: MomD j = Σ_v v^j·MD(v). -/
theorem mom_pushforward (q : Int) (r s wa w0 m j : Nat) (hrs : r ≤ s) :
    MomD q r s wa w0 m j = rsum (2 * s ^ m + 1) (fun v => v ^ j * MD q r s wa w0 m v) := by
  unfold MomD MD
  rw [rsum_congr _ _ (fun v => sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ DFRnum q r s k = v then v ^ j else 0))
    (fun v _ => by
      dsimp only
      rw [← sumK_mul_left]; apply sumK_congr; intro k; split <;> simp)]
  rw [← sumK_rsum]
  apply sumK_congr_mem; intro p hp
  have hb := DFRnum_le q r s hrs p.2
  rw [keys_length (tern wa w0 wa) m p hp] at hb
  by_cases h0 : 0 < DFRnum q r s p.2
  · rw [if_pos h0]
    rw [rsum_congr _ _ (fun v => if v = DFRnum q r s p.2 then DFRnum q r s p.2 ^ j else 0) (fun v _ => by
      dsimp only
      by_cases h : DFRnum q r s p.2 = v
      · rw [if_pos ⟨h0, h⟩, if_pos h.symm, h]
      · rw [if_neg (fun h' => h h'.2), if_neg (fun h' => h h'.symm)])]
    rw [rsum_ind, if_pos (by omega)]
  · rw [if_neg h0, rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h' => h0 h'.1)]), rsum_zero]

/-- For j ≥ 1 the restriction to D is automatic (DFR = 0 off D). -/
theorem MomN_eq_MomD (q : Int) (r s wa w0 m j : Nat) (hj : 1 ≤ j) : MomN q r s wa w0 m j = MomD q r s wa w0 m j := by
  unfold MomN MomD; apply sumK_congr; intro k
  by_cases h : 0 < DFRnum q r s k
  · rw [if_pos h]
  · rw [if_neg h, show DFRnum q r s k = 0 by omega, Nat.zero_pow hj]

/-- **Unconditional scaling identity** (j ≥ 1): E[DFR(e)^j] = ρ^{jL}·Pr[D]·E[W_m^j | D], cross-multiplied:
    MomN/((2s^m)^j W^m) = (r^L/s^L)^j · (ZD/W^m) · MomD/((2 s^Δ r^L)^j ZD), with m = L + Δ. -/
theorem scaling_identity (q : Int) (r s wa w0 Lq Δ j : Nat) (hj : 1 ≤ j) :
    MomN q r s wa w0 (Lq + Δ) j * ((s ^ Lq) ^ j * (total (tern wa w0 wa)) ^ (Lq + Δ) * ((2 * s ^ Δ * r ^ Lq) ^ j * ZD q r s wa w0 (Lq + Δ)))
      = (r ^ Lq) ^ j * ZD q r s wa w0 (Lq + Δ) * MomD q r s wa w0 (Lq + Δ) j
        * ((2 * s ^ (Lq + Δ)) ^ j * (total (tern wa w0 wa)) ^ (Lq + Δ)) := by
  rw [MomN_eq_MomD q r s wa w0 _ j hj]
  have e : (2 * s ^ (Lq + Δ)) ^ j * (r ^ Lq) ^ j = (2 * s ^ Δ * r ^ Lq) ^ j * (s ^ Lq) ^ j := by
    rw [← Nat.mul_pow, ← Nat.mul_pow, Nat.pow_add]; congr 1; ac_rfl
  calc MomD q r s wa w0 (Lq + Δ) j * ((s ^ Lq) ^ j * (total (tern wa w0 wa)) ^ (Lq + Δ) * ((2 * s ^ Δ * r ^ Lq) ^ j * ZD q r s wa w0 (Lq + Δ)))
      = MomD q r s wa w0 (Lq + Δ) j * ZD q r s wa w0 (Lq + Δ) * (total (tern wa w0 wa)) ^ (Lq + Δ)
          * ((2 * s ^ Δ * r ^ Lq) ^ j * (s ^ Lq) ^ j) := by ac_rfl
    _ = MomD q r s wa w0 (Lq + Δ) j * ZD q r s wa w0 (Lq + Δ) * (total (tern wa w0 wa)) ^ (Lq + Δ)
          * ((2 * s ^ (Lq + Δ)) ^ j * (r ^ Lq) ^ j) := by rw [e]
    _ = _ := by ac_rfl

/-- On G (every Δ): the integer moments of W_m given G equal those of the reference mixture:
    (Σ_v v^j MG v)·ZR = (Σ_v v^j RW v)·ZG. -/
theorem momG_ref (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (j V : Nat) :
    rsum (V + 1) (fun v => v ^ j * MG q r s wa w0 m v) * ZR q wa w0 (m - (L q).toNat)
      = rsum (V + 1) (fun v => v ^ j * RW q r s wa w0 (m - (L q).toNat) v) * ZG q wa w0 m := by
  rw [← rsum_mul_right, ← rsum_mul_right]
  apply rsum_congr; intro v _
  rw [Nat.mul_assoc, T2a q r s wa w0 m hs v, ← Nat.mul_assoc]

/-- **Δ = 0**: W_m on D has exactly the branch law of A, so all integer moments agree:
    MomD j · ZR = (Σ_v v^j RW v) · ZD. -/
theorem mom_Delta0 (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (h0 : m = (L q).toNat) (j : Nat) :
    MomD q r s wa w0 m j * ZR q wa w0 (m - (L q).toNat)
      = rsum (2 * s ^ m + 1) (fun v => v ^ j * RW q r s wa w0 (m - (L q).toNat) v) * ZD q r s wa w0 m := by
  obtain ⟨hC, hDG, _⟩ := T2_Delta0 q r s wa w0 m hs h0 0
  have hMC : ∀ v, MC q r s wa w0 m v = 0 := by
    intro v
    have : MC q r s wa w0 m v ≤ ZC q r s wa w0 m := by
      unfold MC ZC; apply sumK_le; intro k; split <;> split <;> simp_all
    omega
  rw [mom_pushforward q r s wa w0 m j (Nat.le_of_lt hs.hrs), hDG]
  rw [rsum_congr _ _ (fun v => v ^ j * MG q r s wa w0 m v) (fun v _ => by
    dsimp only; rw [MD_split q r s wa w0 m hs v, hMC, Nat.add_zero])]
  exact momG_ref q r s wa w0 m hs j _

/-- **Reference moments**: Σ_v v^j·RW(v) = (a2p^j + [α₋>0] a2m^j)·(r^L)^j·(wa(s−r)^j + w0 s^j)^Δ, i.e.
    E W^j = E A^j · (1 − θ + θ(1−ρ)^j)^Δ (branch mixture and the binomial theorem). -/
theorem ref_moment (q : Int) (r s wa w0 Δ V j : Nat) (hrs : r ≤ s) (hV : 2 * s ^ Δ * r ^ (L q).toNat ≤ V) :
    rsum (V + 1) (fun v => v ^ j * RW q r s wa w0 Δ v)
      = (a2p q ^ j + (if 0 < a2m q then a2m q ^ j else 0)) * (r ^ (L q).toNat) ^ j * (wa * (s - r) ^ j + w0 * s ^ j) ^ Δ := by
  unfold RW
  rw [rsum_congr _ _ (fun v => rsum (Δ + 1) (fun n => binom Δ n * wa ^ n * w0 ^ (Δ - n) *
      ((if refVal q r s Δ (a2p q) n = v then v ^ j else 0) + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then v ^ j else 0))))
    (fun v _ => by
      dsimp only
      rw [← rsum_mul_left]; apply rsum_congr; intro n _
      split <;> split <;> simp only [Nat.mul_add, Nat.mul_one, Nat.mul_zero] <;> ac_rfl)]
  rw [rsum_swap]
  rw [rsum_congr _ _ (fun n => binom Δ n * (wa * (s - r) ^ j) ^ n * (w0 * s ^ j) ^ (Δ - n)
      * ((a2p q ^ j + (if 0 < a2m q then a2m q ^ j else 0)) * (r ^ (L q).toNat) ^ j))
    (fun n hn => by
      dsimp only
      rw [rsum_mul_left, rsum_add, rsum_ind_left]
      have b1 := Nat.le_trans (refVal_le q r s Δ (a2p q) n (a2p_le_two q) hrs (by omega)) hV
      have b2 := Nat.le_trans (refVal_le q r s Δ (a2m q) n (a2m_le_two q) hrs (by omega)) hV
      rw [if_pos (by omega)]
      have s2 : rsum (V + 1) (fun v => if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then v ^ j else 0)
          = if 0 < a2m q then refVal q r s Δ (a2m q) n ^ j else 0 := by
        by_cases ha : 0 < a2m q
        · rw [if_pos ha, rsum_congr _ _ (fun v => if refVal q r s Δ (a2m q) n = v then v ^ j else 0) (fun v _ => by
            dsimp only
            by_cases h : refVal q r s Δ (a2m q) n = v
            · rw [if_pos ⟨ha, h⟩, if_pos h]
            · rw [if_neg (fun h' => h h'.2), if_neg h])]
          rw [rsum_ind_left, if_pos (by omega)]
        · rw [if_neg ha, rsum_congr _ _ (fun _ => 0) (fun v _ => by dsimp only; rw [if_neg (fun h' => ha h'.1)]), rsum_zero]
      rw [s2]
      have rv : ∀ a2, refVal q r s Δ a2 n ^ j = a2 ^ j * (((s - r) ^ j) ^ n * (s ^ j) ^ (Δ - n) * (r ^ (L q).toNat) ^ j) := by
        intro a2; unfold refVal; simp only [Nat.mul_pow, ← Nat.pow_mul]; rw [Nat.mul_comm j n, Nat.mul_comm j (Δ - n)]
      by_cases ha : 0 < a2m q
      · rw [if_pos ha, if_pos ha, rv, rv]; simp only [Nat.mul_pow, Nat.add_mul, Nat.mul_add]; ac_rfl
      · rw [if_neg ha, if_neg ha, rv]; simp only [Nat.mul_pow, Nat.add_zero]; ac_rfl)]
  rw [rsum_mul_right, binom_thm]
  ac_rfl


/-! ### Upper bound on a class: W_m ≤ (i+1)·C(L+i,i) (≤ (i+1)·C(L+i,i)·ρ^{−i}, the printed bound) -/

theorem binom_step_mono (P x : Nat) (h : 2 * x + 1 ≤ P) : binom P x ≤ binom P (x + 1) := by
  have I1 := binom_succ_mul P x
  apply Nat.le_of_mul_le_mul_left (c := x + 1) _ (by omega)
  rw [Nat.mul_comm (x + 1) (binom P (x + 1)), I1, Nat.mul_comm]; exact Nat.mul_le_mul_left _ (by omega)

theorem binom_mono_le (P i : Nat) (h : 2 * i ≤ P) : ∀ x, x ≤ i → binom P x ≤ binom P i := by
  intro x hx
  induction i with
  | zero =>
    have : x = 0 := by omega
    subst this; exact Nat.le_refl _
  | succ i ih =>
    by_cases hx' : x = i + 1
    · subst hx'; exact Nat.le_refl _
    · exact Nat.le_trans (ih (by omega) (by omega)) (binom_step_mono P i (by omega))

theorem rsum_le_len (n k : Nat) (f : Nat → Nat) (h : n ≤ k) : rsum n f ≤ rsum k f := by
  induction k with
  | zero =>
    have : n = 0 := by omega
    subst this; exact Nat.le_refl _
  | succ k ih =>
    by_cases hn : n = k + 1
    · subst hn; exact Nat.le_refl _
    · exact Nat.le_trans (ih (by omega)) (by simp only [rsum]; omega)

theorem H0_partial_le (r s n j : Nat) (hrs : r ≤ s) : rsum (j + 1) (H0 r s n) ≤ s ^ n := by
  have tot : rsum (n + 1) (H0 r s n) = s ^ n := by
    rw [rsum_congr _ _ (fun y => binom n y * r ^ y * (s - r) ^ (n - y)) (fun y _ => H0_explicit r s n y), binom_thm]
    congr 1; omega
  by_cases hj : j + 1 ≤ n + 1
  · rw [← tot]; exact rsum_le_len _ _ _ hj
  · rw [show j + 1 = (n + 1) + (j - n) by omega, rsum_extend_zero _ _ _ (fun y hy => by
      rw [H0_explicit, binom_eq_zero n y (by omega)]; simp), tot]; exact Nat.le_refl _

/-- **Upper bound on the class P = L+i**: DFRnum ≤ 2(i+1)·C(L+i,i)·r^L·s^Δ, i.e. W_m ≤ (i+1)·C(L+i,i)
    (which implies the printed W_m ≤ (i+1)·C(L+i,i)·ρ^{−i}). -/
theorem class_pos_ub (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m)
    (i : Nat) (hP : e.count 1 = (L q).toNat + i) :
    DFRnum q r s e ≤ 2 * (i + 1) * binom ((L q).toNat + i) i * r ^ (L q).toNat * s ^ (m - (L q).toNat) := by
  have hL := L_ge_one q hs.hq
  have hLc := Lq_cast q hs.hq
  have hc := count_tern e he
  have hmL := hs.hmL
  have hLm : Lm q ≤ L q + 1 := by rcases Lm_cases q with ⟨h1, _⟩ | ⟨h1, _⟩ <;> omega
  have hrs : r ≤ s := Nat.le_of_lt hs.hrs
  rw [propH_pos q hs.hq r s hs.hr hs.hrs e he (by rw [hl]; exact hs.hmh) (by rw [hl]; exact hs.hmL) (by omega)]
  rw [hP, show (L q).toNat + i - (L q).toNat = i by omega]
  generalize hn : e.count (-1) = n
  have hZ : e.count 0 + i + n = m - (L q).toNat := by omega
  -- each HP(L+i, x) with x ≤ i is ≤ M := C(L+i,i)·r^L·s^i
  have hP' : ∀ x, x ≤ i → HP r s ((L q).toNat + i) x ≤ binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i) := by
    intro x hx
    unfold HP
    have b := binom_mono_le ((L q).toNat + i) i (by omega) x hx
    have p1 : (s - r) ^ x * r ^ ((L q).toNat + i - x) ≤ r ^ (L q).toNat * s ^ i := by
      rw [show (L q).toNat + i - x = (L q).toNat + (i - x) by omega, Nat.pow_add]
      calc (s - r) ^ x * (r ^ (L q).toNat * r ^ (i - x)) = r ^ (L q).toNat * ((s - r) ^ x * r ^ (i - x)) := by ac_rfl
        _ ≤ r ^ (L q).toNat * (s ^ x * s ^ (i - x)) :=
            Nat.mul_le_mul_left _ (Nat.mul_le_mul (Nat.pow_le_pow_left (by omega) _) (Nat.pow_le_pow_left hrs _))
        _ = r ^ (L q).toNat * s ^ i := by rw [← Nat.pow_add]; congr 2; omega
    calc binom ((L q).toNat + i) x * (s - r) ^ x * r ^ ((L q).toNat + i - x)
        = binom ((L q).toNat + i) x * ((s - r) ^ x * r ^ ((L q).toNat + i - x)) := by rw [Nat.mul_assoc]
      _ ≤ binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i) := Nat.mul_le_mul b p1
  have hH : ∀ j, j ≤ i → Hco r s ((L q).toNat + i) n j ≤ s ^ n * (binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i)) := by
    intro j hj
    rw [Hco_explicit]
    calc rsum (j + 1) (fun y => H0 r s n y * HP r s ((L q).toNat + i) (j - y))
        ≤ rsum (j + 1) (fun y => H0 r s n y * (binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i))) :=
          rsum_le _ _ _ (fun y hy => Nat.mul_le_mul_left _ (hP' _ (by omega)))
      _ = rsum (j + 1) (H0 r s n) * (binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i)) := by rw [rsum_mul_right]
      _ ≤ s ^ n * (binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i)) := Nat.mul_le_mul_right _ (H0_partial_le r s n j hrs)
  obtain ⟨M, hM⟩ : ∃ M, M = s ^ n * (binom ((L q).toNat + i) i * (r ^ (L q).toNat * s ^ i)) := ⟨_, rfl⟩
  rw [← hM] at hH
  have h1 : a2p q * Hco r s ((L q).toNat + i) n i ≤ 2 * M := Nat.mul_le_mul (a2p_le_two q) (hH i (Nat.le_refl _))
  have h2 : rsum i (Hco r s ((L q).toNat + i) n) ≤ i * M := by
    calc rsum i (Hco r s ((L q).toNat + i) n) ≤ rsum i (fun _ => M) := rsum_le _ _ _ (fun j hj => hH j (by omega))
      _ = i * M := by
          have : ∀ k, rsum k (fun _ => M) = k * M := by
            intro k; induction k with
            | zero => simp [rsum]
            | succ k ih => simp only [rsum]; rw [ih, Nat.succ_mul]
          exact this i
  calc s ^ e.count 0 * (a2p q * Hco r s ((L q).toNat + i) n i + 2 * rsum i (Hco r s ((L q).toNat + i) n))
      ≤ s ^ e.count 0 * (2 * M + 2 * (i * M)) := Nat.mul_le_mul_left _ (Nat.add_le_add h1 (Nat.mul_le_mul_left 2 h2))
    _ = 2 * (i + 1) * binom ((L q).toNat + i) i * r ^ (L q).toNat * s ^ (e.count 0 + i + n) := by
        rw [hM, Nat.pow_add, Nat.pow_add]; simp only [Nat.mul_add, Nat.add_mul, Nat.one_mul, Nat.mul_one]; ac_rfl
    _ = _ := by rw [hZ]

end Phase30
