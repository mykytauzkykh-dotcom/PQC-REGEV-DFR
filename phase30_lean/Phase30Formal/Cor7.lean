/-
Phase 30.23 Gate C: Corollary 7 exactly as printed in revision 3 (binomial form).

Printed statement (proofs_body_revised.tex, cor:P0): with the reduced one-coordinate law w(v)/W,
  A(z) = Σ_{v>0} w(v) z^v,  C(z) = Σ_{v<0} w(v) z^{-v},  a_i = Σ_{k<L} [z^k] A(z)^i,  b_j = Σ_{k<L₋} [z^k] C(z)^j,
  Pr_e[DFR(e) = 0] = W^{-m} Σ_{i+j≤m} C(m,i) C(m-i,j) a_i b_j w(0)^{m-i-j}.
Here: `w0`, `Aco`, `Cco` aggregate the atom list (duplicates and zero weights allowed) into w(0), the coefficients of A and
of C (`A_coef_reduced`, `C_coef_reduced`, `w0_reduced` identify them with the reduced law); `pA i k = [z^k] A(z)^i`,
`pC j k = [z^k] C(z)^j` by the product recursion; `binom` is Pascal's binomial coefficient; Nat has 0^0 = 1.
Proof route (no RHS defined as the LHS): G = w(0) + A(X) + C(Y) at the coefficient level (`G_split`), the closed form
`T m u v = Σ_i C(m,i) [X^u]A^i · Σ_j C(m-i,j) w(0)^{m-i-j} [Y^v]C^j` satisfies the same recursion (`D_succ`, `T_succ`,
Pascal's rule), hence equals [X^u Y^v] G^m for every m (`coef_eq_T`); summing over the rectangle factorises (`cor7_printed`).
-/
import Phase30Formal.Rational

namespace Phase30

/-! ### Finite sums over `[0, n)` -/

def rsum : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n + 1, f => rsum n f + f n

theorem rsum_congr (n : Nat) (f g : Nat → Nat) (h : ∀ k, k < n → f k = g k) : rsum n f = rsum n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [rsum]; rw [ih (fun k hk => h k (by omega)), h n (by omega)]

theorem rsum_add (n : Nat) (f g : Nat → Nat) : rsum n (fun k => f k + g k) = rsum n f + rsum n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [rsum, ih]; omega

theorem rsum_zero (n : Nat) : rsum n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [rsum, ih]

theorem rsum_mul_left (n c : Nat) (f : Nat → Nat) : rsum n (fun k => c * f k) = c * rsum n f := by
  induction n with
  | zero => simp [rsum]
  | succ n ih => simp only [rsum, ih, Nat.mul_add]

theorem rsum_mul_right (n c : Nat) (f : Nat → Nat) : rsum n (fun k => f k * c) = rsum n f * c := by
  induction n with
  | zero => simp [rsum]
  | succ n ih => simp only [rsum, ih, Nat.add_mul]

theorem rsum_mul_both (n a c : Nat) (f : Nat → Nat) : a * rsum n f * c = rsum n (fun k => a * f k * c) := by
  rw [← rsum_mul_left, ← rsum_mul_right]

theorem rsum_shift (n : Nat) (f : Nat → Nat) : rsum (n + 1) f = f 0 + rsum n (fun k => f (k + 1)) := by
  induction n with
  | zero => simp [rsum]
  | succ n ih => rw [rsum, ih]; simp only [rsum]; omega

theorem rsum_swap (n m : Nat) (f : Nat → Nat → Nat) :
    rsum n (fun i => rsum m (fun j => f i j)) = rsum m (fun j => rsum n (fun i => f i j)) := by
  induction n with
  | zero => simp only [rsum]; exact (rsum_zero m).symm
  | succ n ih => simp only [rsum]; rw [ih, ← rsum_add]

theorem rsum_ind (n t : Nat) (g : Nat → Nat) : rsum n (fun k => if k = t then g k else 0) = if t < n then g t else 0 := by
  induction n with
  | zero => simp [rsum]
  | succ n ih =>
    simp only [rsum, ih]
    by_cases h1 : t < n
    · rw [if_pos h1, if_neg (by omega), if_pos (by omega)]; rfl
    · by_cases h2 : n = t
      · subst h2; rw [if_neg h1, if_pos rfl, if_pos (by omega)]; omega
      · rw [if_neg h1, if_neg h2, if_neg (by omega)]

theorem list_range_sum (n : Nat) (f : Nat → Nat) : ((List.range n).map f).sum = rsum n f := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.range_succ, List.map_append, nat_sum_append, ih]; simp [rsum]

theorem rect_eq_rsum (f : Nat → Nat → Nat) (A B : Nat) : rect f A B = rsum A (fun u => rsum B (fun v => f u v)) := by
  unfold rect
  rw [list_range_sum]
  exact rsum_congr _ _ _ (fun u _ => list_range_sum B (fun v => f u v))

/-- `Σ_u Σ_v c·f(u)·g(v) = c·(Σ f)·(Σ g)`. -/
theorem rsum_factor (A B c : Nat) (f g : Nat → Nat) :
    rsum A (fun u => rsum B (fun v => c * f u * g v)) = c * rsum A f * rsum B g := by
  rw [rsum_congr A _ (fun u => (c * f u) * rsum B g) (fun u _ => rsum_mul_left B (c * f u) g)]
  rw [rsum_mul_right, rsum_mul_left]

/-! ### Binomial coefficients -/

theorem binom_zero_right (n : Nat) : binom n 0 = 1 := by cases n <;> rfl

theorem binom_succ_succ (n k : Nat) : binom (n + 1) (k + 1) = binom n k + binom n (k + 1) := rfl

theorem binom_eq_zero (n k : Nat) (h : n < k) : binom n k = 0 := by
  induction n generalizing k with
  | zero => cases k with
    | zero => omega
    | succ k => rfl
  | succ n ih => cases k with
    | zero => omega
    | succ k => rw [binom_succ_succ, ih k (by omega), ih (k + 1) (by omega)]

/-! ### G = w(0) + A(X) + C(Y) -/

/-- `w(0)`: total weight of atoms with centred value 0. -/
def w0 (q : Int) (d : List (Nat × Int)) : Nat := (d.map fun p => if up q p.2 = 0 ∧ vp q p.2 = 0 then p.1 else 0).sum
/-- `[z^k] A(z)`: total weight of atoms with centred value `k > 0`. -/
def Aco (q : Int) (d : List (Nat × Int)) (k : Nat) : Nat := (d.map fun p => if 0 < k ∧ up q p.2 = k then p.1 else 0).sum
/-- `[z^k] C(z)`: total weight of atoms with centred value `-k < 0`. -/
def Cco (q : Int) (d : List (Nat × Int)) (k : Nat) : Nat := (d.map fun p => if 0 < k ∧ vp q p.2 = k then p.1 else 0).sum

theorem up_vp_zero (q x : Int) : up q x = 0 ∨ vp q x = 0 := by
  have h1 := up_cast q x; have h2 := vp_cast q x; omega

theorem A_coef_reduced (q : Int) (d : List (Nat × Int)) (k : Nat) :
    Aco q d k = (d.map fun p => if 0 < k ∧ cent q p.2 = (k : Int) then p.1 else 0).sum := by
  unfold Aco
  apply sum_map_congr
  intro p _
  have h1 := up_cast q p.2
  by_cases c : 0 < k ∧ up q p.2 = k
  · rw [if_pos c, if_pos (by omega)]
  · rw [if_neg c, if_neg (by omega)]

theorem C_coef_reduced (q : Int) (d : List (Nat × Int)) (k : Nat) :
    Cco q d k = (d.map fun p => if 0 < k ∧ cent q p.2 = -(k : Int) then p.1 else 0).sum := by
  unfold Cco
  apply sum_map_congr
  intro p _
  have h1 := vp_cast q p.2
  by_cases c : 0 < k ∧ vp q p.2 = k
  · rw [if_pos c, if_pos (by omega)]
  · rw [if_neg c, if_neg (by omega)]

theorem w0_reduced (q : Int) (d : List (Nat × Int)) :
    w0 q d = (d.map fun p => if cent q p.2 = 0 then p.1 else 0).sum := by
  unfold w0
  apply sum_map_congr
  intro p _
  have h1 := up_cast q p.2; have h2 := vp_cast q p.2
  by_cases c : up q p.2 = 0 ∧ vp q p.2 = 0
  · rw [if_pos c, if_pos (by omega)]
  · rw [if_neg c, if_neg (by omega)]

/-- One atom: its transition splits into its w(0)-, A- and C-parts. -/
theorem atom_split (q : Int) (w : Nat) (x : Int) (F : Nat → Nat → Nat) (u v : Nat) :
    (if up q x ≤ u ∧ vp q x ≤ v then w * F (u - up q x) (v - vp q x) else 0)
    = (if up q x = 0 ∧ vp q x = 0 then w else 0) * F u v
      + rsum (u + 1) (fun k => (if 0 < k ∧ up q x = k then w else 0) * F (u - k) v)
      + rsum (v + 1) (fun k => (if 0 < k ∧ vp q x = k then w else 0) * F u (v - k)) := by
  have hA : rsum (u + 1) (fun k => (if 0 < k ∧ up q x = k then w else 0) * F (u - k) v)
      = if up q x < u + 1 then (if 0 < up q x then w * F (u - up q x) v else 0) else 0 := by
    refine Eq.trans ?_ (rsum_ind (u + 1) (up q x) (fun k => if 0 < up q x then w * F (u - k) v else 0))
    apply rsum_congr; intro k _
    by_cases h : k = up q x
    · subst h; rw [if_pos rfl]; by_cases h0 : 0 < up q x
      · rw [if_pos ⟨h0, rfl⟩, if_pos h0]
      · rw [if_neg (fun hh => h0 hh.1), if_neg h0, Nat.zero_mul]
    · rw [if_neg h, if_neg (fun hh => h hh.2.symm), Nat.zero_mul]
  have hC : rsum (v + 1) (fun k => (if 0 < k ∧ vp q x = k then w else 0) * F u (v - k))
      = if vp q x < v + 1 then (if 0 < vp q x then w * F u (v - vp q x) else 0) else 0 := by
    refine Eq.trans ?_ (rsum_ind (v + 1) (vp q x) (fun k => if 0 < vp q x then w * F u (v - k) else 0))
    apply rsum_congr; intro k _
    by_cases h : k = vp q x
    · subst h; rw [if_pos rfl]; by_cases h0 : 0 < vp q x
      · rw [if_pos ⟨h0, rfl⟩, if_pos h0]
      · rw [if_neg (fun hh => h0 hh.1), if_neg h0, Nat.zero_mul]
    · rw [if_neg h, if_neg (fun hh => h hh.2.symm), Nat.zero_mul]
  rw [hA, hC]
  rcases up_vp_zero q x with hu | hv
  · rw [hu]
    by_cases hv0 : vp q x = 0
    · rw [hv0]; simp
    · have h0 : 0 < vp q x := by omega
      by_cases hle : vp q x ≤ v
      · have h1 : vp q x < v + 1 := by omega
        simp [hv0, h0, hle, h1]
      · have h1 : ¬ vp q x < v + 1 := by omega
        simp [hv0, h0, hle, h1]
  · rw [hv]
    by_cases hu0 : up q x = 0
    · rw [hu0]; simp
    · have h0 : 0 < up q x := by omega
      by_cases hle : up q x ≤ u
      · have h1 : up q x < u + 1 := by omega
        simp [hu0, h0, hle, h1]
      · have h1 : ¬ up q x < u + 1 := by omega
        simp [hu0, h0, hle, h1]

/-- **Convolution decomposition** `G = w(0) + A(X) + C(Y)`: one multiplication by G of any coefficient array F. -/
theorem G_split (q : Int) (d : List (Nat × Int)) (F : Nat → Nat → Nat) (u v : Nat) :
    (d.map (fun p => if up q p.2 ≤ u ∧ vp q p.2 ≤ v then p.1 * F (u - up q p.2) (v - vp q p.2) else 0)).sum
    = w0 q d * F u v + rsum (u + 1) (fun k => Aco q d k * F (u - k) v)
      + rsum (v + 1) (fun k => Cco q d k * F u (v - k)) := by
  induction d with
  | nil => simp [w0, Aco, Cco, rsum_zero]
  | cons p rest ih =>
    simp only [List.map_cons, List.sum_cons, w0, Aco, Cco] at *
    rw [ih, atom_split q p.1 p.2 F u v]
    simp only [Nat.add_mul]
    rw [rsum_add, rsum_add]
    omega

theorem coef_split (q : Int) (d : List (Nat × Int)) (m u v : Nat) :
    coef q d (m + 1) u v = w0 q d * coef q d m u v + rsum (u + 1) (fun k => Aco q d k * coef q d m (u - k) v)
      + rsum (v + 1) (fun k => Cco q d k * coef q d m u (v - k)) :=
  G_split q d (coef q d m) u v

/-! ### One-dimensional powers and the closed form -/

/-- `[z^k] A(z)^i`. -/
def pA (q : Int) (d : List (Nat × Int)) : Nat → Nat → Nat
  | 0, k => if k = 0 then 1 else 0
  | i + 1, k => rsum (k + 1) (fun j => Aco q d j * pA q d i (k - j))

/-- `[z^k] C(z)^j`. -/
def pC (q : Int) (d : List (Nat × Int)) : Nat → Nat → Nat
  | 0, k => if k = 0 then 1 else 0
  | j + 1, k => rsum (k + 1) (fun l => Cco q d l * pC q d j (k - l))

/-- `[Y^v] (w(0) + C(Y))^n = Σ_j C(n,j) w(0)^{n-j} [Y^v] C^j`. -/
def Dn (q : Int) (d : List (Nat × Int)) (n v : Nat) : Nat :=
  rsum (n + 1) (fun j => binom n j * w0 q d ^ (n - j) * pC q d j v)

/-- Closed form `Σ_i C(m,i) [X^u]A^i · [Y^v](w(0)+C)^{m-i}`. -/
def Tm (q : Int) (d : List (Nat × Int)) (m u v : Nat) : Nat :=
  rsum (m + 1) (fun i => binom m i * pA q d i u * Dn q d (m - i) v)

theorem pow_step (w n j : Nat) (h : j < n) : w * w ^ (n - (j + 1)) = w ^ (n - j) := by
  have e : n - j = (n - (j + 1)) + 1 := by omega
  rw [e, Nat.pow_succ, Nat.mul_comm]

theorem D_succ (q : Int) (d : List (Nat × Int)) (n v : Nat) :
    Dn q d (n + 1) v = w0 q d * Dn q d n v + rsum (v + 1) (fun k => Cco q d k * Dn q d n (v - k)) := by
  -- the C-part
  have hX : rsum (v + 1) (fun k => Cco q d k * Dn q d n (v - k))
      = rsum (n + 1) (fun j => binom n j * w0 q d ^ (n - j) * pC q d (j + 1) v) := by
    unfold Dn
    rw [rsum_congr (v + 1) _ (fun k => rsum (n + 1) (fun j => Cco q d k * (binom n j * w0 q d ^ (n - j) * pC q d j (v - k))))
          (fun k _ => (rsum_mul_left _ _ _).symm)]
    rw [rsum_swap]
    apply rsum_congr; intro j _
    show rsum (v + 1) (fun k => Cco q d k * (binom n j * w0 q d ^ (n - j) * pC q d j (v - k)))
        = binom n j * w0 q d ^ (n - j) * rsum (v + 1) (fun k => Cco q d k * pC q d j (v - k))
    rw [← rsum_mul_left]
    apply rsum_congr; intro k _
    simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
  -- the w(0)-part
  have hW : w0 q d * Dn q d n v
      = w0 q d ^ (n + 1) * pC q d 0 v + rsum n (fun j => binom n (j + 1) * w0 q d ^ (n - j) * pC q d (j + 1) v) := by
    unfold Dn
    rw [← rsum_mul_left, rsum_shift, binom_zero_right]
    congr 1
    · rw [Nat.sub_zero, Nat.pow_succ]; simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm, Nat.one_mul]
    · apply rsum_congr; intro j hj
      rw [← pow_step (w0 q d) n j hj]
      simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
  -- the left-hand side
  have hL : Dn q d (n + 1) v
      = w0 q d ^ (n + 1) * pC q d 0 v
        + rsum (n + 1) (fun j => binom n j * w0 q d ^ (n - j) * pC q d (j + 1) v)
        + rsum (n + 1) (fun j => binom n (j + 1) * w0 q d ^ (n - j) * pC q d (j + 1) v) := by
    unfold Dn
    rw [rsum_shift, binom_zero_right, Nat.sub_zero, Nat.one_mul, Nat.add_assoc, ← rsum_add]
    congr 1
    apply rsum_congr; intro j _
    rw [binom_succ_succ, Nat.add_sub_add_right, Nat.add_mul, Nat.add_mul]
  have hT : rsum (n + 1) (fun j => binom n (j + 1) * w0 q d ^ (n - j) * pC q d (j + 1) v)
      = rsum n (fun j => binom n (j + 1) * w0 q d ^ (n - j) * pC q d (j + 1) v) := by
    simp only [rsum]; rw [binom_eq_zero n (n + 1) (by omega)]; simp
  rw [hL, hX, hW, hT]
  omega

theorem T_succ (q : Int) (d : List (Nat × Int)) (m u v : Nat) :
    Tm q d (m + 1) u v = w0 q d * Tm q d m u v + rsum (u + 1) (fun k => Aco q d k * Tm q d m (u - k) v)
      + rsum (v + 1) (fun k => Cco q d k * Tm q d m u (v - k)) := by
  -- A-part
  have hA : rsum (u + 1) (fun k => Aco q d k * Tm q d m (u - k) v)
      = rsum (m + 1) (fun i => binom m i * pA q d (i + 1) u * Dn q d (m - i) v) := by
    unfold Tm
    rw [rsum_congr (u + 1) _ (fun k => rsum (m + 1) (fun i => Aco q d k * (binom m i * pA q d i (u - k) * Dn q d (m - i) v)))
          (fun k _ => (rsum_mul_left _ _ _).symm)]
    rw [rsum_swap]
    apply rsum_congr; intro i _
    show rsum (u + 1) (fun k => Aco q d k * (binom m i * pA q d i (u - k) * Dn q d (m - i) v))
        = binom m i * rsum (u + 1) (fun k => Aco q d k * pA q d i (u - k)) * Dn q d (m - i) v
    rw [rsum_mul_both]
    apply rsum_congr; intro k _
    simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
  -- S = Σ_i C(m,i) pA_i(u) D_{m-i+1}(v) = w0·T + C-part
  have hS : rsum (m + 1) (fun i => binom m i * pA q d i u * Dn q d (m - i + 1) v)
      = w0 q d * Tm q d m u v + rsum (v + 1) (fun k => Cco q d k * Tm q d m u (v - k)) := by
    rw [rsum_congr (m + 1) _ (fun i => w0 q d * (binom m i * pA q d i u * Dn q d (m - i) v)
          + rsum (v + 1) (fun k => Cco q d k * (binom m i * pA q d i u * Dn q d (m - i) (v - k))))]
    · rw [rsum_add, rsum_mul_left, rsum_swap]
      congr 1
      unfold Tm
      apply rsum_congr; intro k _
      rw [rsum_mul_left]
    · intro i _
      rw [D_succ, Nat.mul_add]
      congr 1
      · simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
      · rw [← rsum_mul_left]; apply rsum_congr; intro k _
        simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
  -- left-hand side
  have hL : Tm q d (m + 1) u v
      = pA q d 0 u * Dn q d (m + 1) v
        + rsum (m + 1) (fun i => binom m i * pA q d (i + 1) u * Dn q d (m - i) v)
        + rsum (m + 1) (fun i => binom m (i + 1) * pA q d (i + 1) u * Dn q d (m - i) v) := by
    unfold Tm
    rw [rsum_shift, binom_zero_right, Nat.sub_zero, Nat.one_mul, Nat.add_assoc, ← rsum_add]
    congr 1
    apply rsum_congr; intro i _
    rw [binom_succ_succ, Nat.add_sub_add_right, Nat.add_mul, Nat.add_mul]
  have hS' : rsum (m + 1) (fun i => binom m i * pA q d i u * Dn q d (m - i + 1) v)
      = pA q d 0 u * Dn q d (m + 1) v + rsum (m + 1) (fun i => binom m (i + 1) * pA q d (i + 1) u * Dn q d (m - i) v) := by
    rw [rsum_shift, binom_zero_right, Nat.one_mul, Nat.sub_zero]
    congr 1
    simp only [rsum]
    rw [binom_eq_zero m (m + 1) (by omega), Nat.zero_mul, Nat.zero_mul, Nat.add_zero]
    apply rsum_congr; intro i hi
    have e : m - (i + 1) + 1 = m - i := by omega
    rw [e]
  rw [hL, hA]
  have hSS := hS.symm.trans hS'
  omega

theorem coef_eq_T (q : Int) (d : List (Nat × Int)) (m : Nat) : ∀ u v, coef q d m u v = Tm q d m u v := by
  induction m with
  | zero =>
    intro u v
    show (if u = 0 ∧ v = 0 then 1 else 0) = 0 + binom 0 0 * pA q d 0 u * (0 + binom 0 0 * w0 q d ^ 0 * pC q d 0 v)
    simp only [pA, pC, binom, Nat.pow_zero]
    by_cases hu : u = 0 <;> by_cases hv : v = 0 <;> simp [hu, hv]
  | succ m ih =>
    intro u v
    have hf : coef q d m = fun u v => Tm q d m u v := funext (fun u => funext (fun v => ih u v))
    rw [coef_split, T_succ, hf]

/-- The printed right-hand side: `Σ_{i+j≤m} C(m,i) C(m-i,j) a_i b_j w(0)^{m-i-j}` with
    `a_i = Σ_{k<A} [z^k]A^i`, `b_j = Σ_{k<B} [z^k]C^j`. -/
def cor7rhs (q : Int) (d : List (Nat × Int)) (m A B : Nat) : Nat :=
  rsum (m + 1) (fun i => rsum (m - i + 1) (fun j =>
    binom m i * binom (m - i) j * rsum A (pA q d i) * rsum B (pC q d j) * w0 q d ^ (m - i - j)))

/-- **Corollary 7, printed binomial form, numerator identity** (any rectangle `A × B`, every m incl. m = 0). -/
theorem cor7_printed (q : Int) (d : List (Nat × Int)) (m A B : Nat) :
    rect (coef q d m) A B = cor7rhs q d m A B := by
  rw [rect_eq_rsum]
  rw [rsum_congr A _ (fun u => rsum B (fun v => Tm q d m u v))
        (fun u _ => rsum_congr B _ _ (fun v _ => coef_eq_T q d m u v))]
  unfold Tm cor7rhs
  -- Σ_u Σ_v Σ_i  →  Σ_i Σ_u Σ_v
  rw [rsum_congr A _ (fun u => rsum (m + 1) (fun i => rsum B (fun v => binom m i * pA q d i u * Dn q d (m - i) v)))
        (fun u _ => rsum_swap B (m + 1) _)]
  rw [rsum_swap]
  apply rsum_congr; intro i _
  rw [rsum_factor]
  unfold Dn
  rw [rsum_swap, ← rsum_mul_left]
  apply rsum_congr; intro j _
  rw [rsum_mul_left]
  simp only [Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]

/-- Corollary 7 for the P0 numerator (thresholds `L`, `L₋`), q ≥ 4, 0 < a < b, every m, no mB ≤ h. -/
theorem cor7_P0num (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (m : Nat) :
    P0num q a b d m = cor7rhs q d m (L q).toNat (Lm q).toNat := by
  rw [exact_P0_num q hq a b ha hab d m, cor7_printed]

/-- **Corollary 7 as printed, normalised**: `P0 = W^{-m} Σ_{i+j≤m} C(m,i) C(m-i,j) a_i b_j w(0)^{m-i-j}` in ℚ≥0. -/
theorem cor7_P0 (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (m : Nat)
    (hW : 0 < total d) :
    P0 q a b d m hW = NNQ.mk (cor7rhs q d m (L q).toNat (Lm q).toNat) (total d ^ m) (denom_pow_pos _ m hW) := by
  rw [P0_eq_rect q hq a b ha hab d m hW, cor7_printed]

/-! ### Truncated DP: scope of `tcoef` -/

/-- From step 1 on, states outside the rectangle are 0. (At m = 0, `tcoef` is the unit state (0,0) regardless of the
    rectangle; this matters only for an empty rectangle, which never occurs for P0: `thresholds_pos`.) -/
theorem tcoef_outside (q : Int) (d : List (Nat × Int)) (A B m u v : Nat) (h : ¬ (u < A ∧ v < B)) :
    tcoef q d A B (m + 1) u v = 0 := by
  simp only [tcoef]; rw [if_neg h]

theorem thresholds_pos (q : Int) (hq : 4 ≤ q) : 0 < (L q).toNat ∧ 0 < (Lm q).toNat := by
  have h1 := L_pos q hq; have h2 := L_le_Lm q
  constructor <;> omega

end Phase30
