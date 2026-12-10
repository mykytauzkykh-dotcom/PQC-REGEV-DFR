/- FrozenSpec (Phase 30.24, A24-03). The literal body of every definition that the main statements depend on is restated
   here and checked by `rfl`. A change of any definition body (semantic drift) makes this file fail to elaborate even when
   all proofs still compile and `Acceptance.lean` (which restates the theorem statements) still elaborates.
   Elaboration of this file says that the Lean objects are exactly these formulas; it does NOT say that these formulas are
   the objects of revision 3 — that comparison is SPEC_COMPARISON_REV3.md and needs human review.
   This file is a registered module of the audited environment (compiled to .olean by scripts/check.sh). -/
import Phase30Formal
open Phase30

-- decoder, failure function, thresholds (revision 3, Setting)
example : ∀ q : Int, h q = q / 2 := fun _ => rfl
example : ∀ q x : Int, cyc q x = min (x % q) (q - x % q) := fun _ _ => rfl
example : ∀ q d : Int, dec q d = if cyc q d < cyc q (d - h q) then 0 else 1 := fun _ _ => rfl
example : ∀ q s : Int, f2 q s = (if dec q s ≠ 0 then 1 else 0) + (if dec q (s + h q) ≠ 1 then 1 else 0) :=
  fun _ _ => rfl
example : ∀ q : Int, L q = (q - 2) / 4 + 1 := fun _ => rfl
example : ∀ q : Int, Lm q = if q % 4 = 1 then L q + 1 else L q := fun _ => rfl
example : ∀ q : Int, a2p q = if q % 4 = 2 then 2 else 1 := fun _ => rfl
example : ∀ q : Int, a2m q = if q % 4 = 0 then 1 else if q % 4 = 1 then 0 else 2 := fun _ => rfl
-- centred reduction and the sums U, V (revision 3, Theorem T1-M)
example : ∀ q x : Int, cent q x = if x % q ≤ h q then x % q else x % q - q := fun _ _ => rfl
example : posSum [] = 0 := rfl
example : ∀ (x : Int) (xs : List Int), posSum (x :: xs) = max x 0 + posSum xs := fun _ _ => rfl
example : negSum [] = 0 := rfl
example : ∀ (x : Int) (xs : List Int), negSum (x :: xs) = max (-x) 0 + negSum xs := fun _ _ => rfl
example : ∀ q (e : List Int), U q e = posSum (e.map (cent q)) := fun _ _ => rfl
example : ∀ q (e : List Int), V q e = negSum (e.map (cent q)) := fun _ _ => rfl
-- selections and their weights (selector probability rho = a/b)
example : ∀ bs : List Bool, maskSum [] bs = 0 := fun bs => by cases bs <;> rfl
example : ∀ (x : Int) (xs : List Int), maskSum (x :: xs) [] = 0 + maskSum xs [] := fun _ _ => rfl
example : ∀ (x : Int) (xs : List Int) (b : Bool) (bs : List Bool),
    maskSum (x :: xs) (b :: bs) = (if b then x else 0) + maskSum xs bs := fun _ _ _ _ => rfl
example : allMasks 0 = [[]] := rfl
example : ∀ n, allMasks (n + 1) = (allMasks n).map (fun m => true :: m) ++ (allMasks n).map (fun m => false :: m) :=
  fun _ => rfl
example : ∀ a b : Nat, weight a b [] = 1 := fun _ _ => rfl
example : ∀ (a b : Nat) (bs : List Bool), weight a b (true :: bs) = a * weight a b bs := fun _ _ _ => rfl
example : ∀ (a b : Nat) (bs : List Bool), weight a b (false :: bs) = (b - a) * weight a b bs := fun _ _ _ => rfl
example : ∀ q (a b : Nat) (e : List Int),
    DFRnum q a b e = ((allMasks e.length).map (fun msk => weight a b msk * f2 q (maskSum e msk))).sum :=
  fun _ _ _ _ => rfl
-- i.i.d. keys, mass, P0 numerator
example : ∀ d : List (Nat × Int), extend d [] = [] := fun _ => rfl
example : ∀ (d : List (Nat × Int)) (w : Nat) (k : List Int) (rest : List (Nat × List Int)),
    extend d ((w, k) :: rest) = d.map (fun p => (w * p.1, p.2 :: k)) ++ extend d rest := fun _ _ _ _ => rfl
example : ∀ d : List (Nat × Int), keys d 0 = [(1, [])] := fun _ => rfl
example : ∀ (d : List (Nat × Int)) (m : Nat), keys d (m + 1) = extend d (keys d m) := fun _ _ => rfl
example : ∀ d : List (Nat × Int), total d = (d.map Prod.fst).sum := fun _ => rfl
example : ∀ (K : List (Nat × List Int)) (g : List Int → Nat), sumK K g = (K.map (fun p => p.1 * g p.2)).sum :=
  fun _ _ => rfl
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat),
    P0num q a b d m = sumK (keys d m) (fun k => if DFRnum q a b k = 0 then 1 else 0) := fun _ _ _ _ _ => rfl
example : ∀ P : List Int → Bool, mass P [] = 0 := fun _ => rfl
example : ∀ (P : List Int → Bool) (w : Nat) (e : List Int) (rest : List (Nat × List Int)),
    mass P ((w, e) :: rest) = (if P e then w else 0) + mass P rest := fun _ _ _ _ => rfl
-- generating function G, coefficients, rectangle
example : ∀ q x : Int, up q x = (max (cent q x) 0).toNat := fun _ _ => rfl
example : ∀ q x : Int, vp q x = (max (-cent q x) 0).toNat := fun _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (u v : Nat), coef q d 0 u v = if u = 0 ∧ v = 0 then 1 else 0 :=
  fun _ _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (m u v : Nat), coef q d (m + 1) u v =
    (d.map (fun p => if up q p.2 ≤ u ∧ vp q p.2 ≤ v then p.1 * coef q d m (u - up q p.2) (v - vp q p.2) else 0)).sum :=
  fun _ _ _ _ _ => rfl
example : ∀ (f : Nat → Nat → Nat) (A B : Nat),
    rect f A B = ((List.range A).map (fun u => ((List.range B).map (fun v => f u v)).sum)).sum := fun _ _ _ => rfl
-- the noise laws of the archived tables (used by the specialisation lemmas cbd1_total ... sparse2_total)
example : ∀ η : Nat, cbd η = (List.range (2 * η + 1)).map (fun i => (binom (2 * η) i, (i : Int) - η)) := fun _ => rfl
example : ∀ B : Nat, unif B = (List.range (2 * B + 1)).map (fun i : Nat => ((1 : Nat), (i : Int) - (B : Int))) := fun _ => rfl
example : sparse2 = [(1, -2), (1, 0), (1, 2)] := rfl
-- rational numbers and normalised probabilities
example : ∀ x y : QP, QP.R x y = (x.num * y.den = y.num * x.den) := fun _ _ => rfl
example : ∀ (q : Int) (a b : Nat) (hb : 0 < b) (e : List Int),
    DFR q a b hb e = NNQ.mk (DFRnum q a b e) (2 * b ^ e.length) (dfr_den_pos b e.length hb) := fun _ _ _ _ _ => rfl
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d),
    P0 q a b d m hW = NNQ.mk (P0num q a b d m) (total d ^ m) (denom_pow_pos _ m hW) := fun _ _ _ _ _ _ => rfl
example : NNQ.zero = NNQ.mk 0 1 (by decide) := rfl
example : NNQ.one = NNQ.mk 1 1 (by decide) := rfl
-- Corollary 7 objects
example : ∀ n : Nat, binom n 0 = 1 := fun n => by cases n <;> rfl
example : ∀ k : Nat, binom 0 (k + 1) = 0 := fun _ => rfl
example : ∀ n k : Nat, binom (n + 1) (k + 1) = binom n k + binom n (k + 1) := fun _ _ => rfl
example : ∀ f : Nat → Nat, rsum 0 f = 0 := fun _ => rfl
example : ∀ (n : Nat) (f : Nat → Nat), rsum (n + 1) f = rsum n f + f n := fun _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)), w0 q d = (d.map fun p => if up q p.2 = 0 ∧ vp q p.2 = 0 then p.1 else 0).sum :=
  fun _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat),
    Aco q d k = (d.map fun p => if 0 < k ∧ up q p.2 = k then p.1 else 0).sum := fun _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat),
    Cco q d k = (d.map fun p => if 0 < k ∧ vp q p.2 = k then p.1 else 0).sum := fun _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat), pA q d 0 k = if k = 0 then 1 else 0 := fun _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (i k : Nat),
    pA q d (i + 1) k = rsum (k + 1) (fun j => Aco q d j * pA q d i (k - j)) := fun _ _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat), pC q d 0 k = if k = 0 then 1 else 0 := fun _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (j k : Nat),
    pC q d (j + 1) k = rsum (k + 1) (fun l => Cco q d l * pC q d j (k - l)) := fun _ _ _ _ => rfl
example : ∀ (q : Int) (d : List (Nat × Int)) (m A B : Nat), cor7rhs q d m A B =
    rsum (m + 1) (fun i => rsum (m - i + 1) (fun j =>
      binom m i * binom (m - i) j * rsum A (pA q d i) * rsum B (pC q d j) * w0 q d ^ (m - i - j))) := fun _ _ _ _ _ => rfl
-- Phase 30.25 semantic-bridge objects (new definitions; baseline definitions above unchanged)
example : ∀ (q s : Int), stepRHS q s =
    if -L q < s ∧ s < L q then 0 else if s = L q then a2p q else if s = -L q then a2m q else 2 := fun _ _ => rfl
example : ∀ (x y : Int) (xs ys : List Int), dot (x :: xs) (y :: ys) = x * y + dot xs ys := fun _ _ _ _ => rfl
example : ∀ ys : List Int, dot [] ys = 0 := fun _ => rfl
example : ∀ xs : List Int, dot xs [] = 0 := fun xs => by cases xs <;> rfl
example : ∀ (n : Nat) (a : List Int) (as : List (List Int)) (ms : List Bool),
    selVec n (a :: as) (true :: ms) = List.zipWith (· + ·) a (selVec n as ms) := fun _ _ _ _ => rfl
example : ∀ (n : Nat) (a : List Int) (as : List (List Int)) (ms : List Bool),
    selVec n (a :: as) (false :: ms) = selVec n as ms := fun _ _ _ _ => rfl
example : ∀ (n : Nat) (ms : List Bool), selVec n [] ms = List.replicate n 0 := fun _ ms => by cases ms <;> rfl
example : ∀ (n : Nat) (as : List (List Int)), selVec n as [] = List.replicate n 0 := fun _ as => by cases as <;> rfl
example : ∀ (n : Nat) (rows : List (List Int × Int)) (r : List Bool), regevU n rows r = selVec n (rows.map Prod.fst) r :=
  fun _ _ _ => rfl
example : ∀ (q : Int) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int),
    regevV q s rows r μ = maskSum (rows.map (fun p => dot p.1 s + p.2)) r + μ * h q := fun _ _ _ _ _ => rfl
example : ∀ (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int),
    regevD q n s rows r μ = regevV q s rows r μ - dot (regevU n rows r) s := fun _ _ _ _ _ _ => rfl
-- Phase 30.26 per-key objects (new definitions; baseline definitions above unchanged)
example : ∀ (q μ s : Int), fbit q μ s = if dec q (s + μ * h q) ≠ μ then 1 else 0 := fun _ _ _ => rfl
example : ∀ q : Int, cc q = q - h q := fun _ => rfl
example : ∀ q : Int, Lp0 q = L q := fun _ => rfl
example : ∀ q : Int, Lm0 q = (cc q + 1) / 2 := fun _ => rfl
example : ∀ q : Int, Lp1 q = cc q / 2 + 1 := fun _ => rfl
example : ∀ q : Int, Lm1 q = h q / 2 + 1 := fun _ => rfl
example : ∀ (q μ : Int) (a b : Nat) (e : List Int),
    DFRbit q μ a b e = ((allMasks e.length).map (fun msk => weight a b msk * fbit q μ (maskSum e msk))).sum := fun _ _ _ _ _ => rfl
example : ∀ (a b : Nat) (e : List Int) (P : Int → Bool),
    wmass a b e P = ((allMasks e.length).map (fun msk => weight a b msk * (if P (maskSum e msk) then 1 else 0))).sum :=
  fun _ _ _ _ => rfl
example : ∀ k : List Int, negList k = k.map (fun x => -x) := fun _ => rfl
example : ∀ d : List (Nat × Int), SymLaw d =
    ∀ G : Int → Nat, (d.map (fun p => p.1 * G p.2)).sum = (d.map (fun p => p.1 * G (-p.2))).sum := fun _ => rfl
example : ∀ (a b : Nat) (d : List (Nat × Int)) (m : Nat) (P : Int → Bool),
    jmass a b d m P = sumK (keys d m) (fun k => wmass a b k P) := fun _ _ _ _ _ => rfl
example : ∀ (wn w0 wp : Nat), tern wn w0 wp = [(wn, -1), (w0, 0), (wp, 1)] := fun _ _ _ => rfl
example : ∀ (d : List (Nat × Int)) (m j : Nat), pmass d m j = sumK (keys d m) (fun k => if posSum k = j then 1 else 0) :=
  fun _ _ _ => rfl
example : ∀ (a b j : Nat), H0 a b 0 j = if j = 0 then 1 else 0 := fun _ _ _ => rfl
example : ∀ (a b N j : Nat), H0 a b (N + 1) j = (b - a) * H0 a b N j + a * (if j = 0 then 0 else H0 a b N (j - 1)) :=
  fun _ _ _ _ => rfl
example : ∀ (a b N j : Nat), Hco a b 0 N j = H0 a b N j := fun _ _ _ _ => rfl
example : ∀ (a b P N j : Nat), Hco a b (P + 1) N j = a * Hco a b P N j + (b - a) * (if j = 0 then 0 else Hco a b P N (j - 1)) :=
  fun _ _ _ _ _ => rfl
example : ∀ (σ x : Int) (t : Bool), cval σ x t = (if x = σ ∧ t = false then 1 else 0) + (if x = -σ ∧ t = true then 1 else 0) :=
  fun _ _ _ => rfl
example : ∀ (σ x : Int) (xs : List Int) (t : Bool) (ts : List Bool), cntU σ (x :: xs) (t :: ts) = cval σ x t + cntU σ xs ts :=
  fun _ _ _ _ _ => rfl
example : ∀ e : List Int, Tern e = ∀ x ∈ e, x = -1 ∨ x = 0 ∨ x = 1 := fun _ => rfl
-- prop:bits thresholds for each residue class (q = 8, 9, 10, 11)
example : (Lp0 8, Lm0 8, Lp1 8, Lm1 8) = (2, 2, 3, 3) ∧ (Lp0 9, Lm0 9, Lp1 9, Lm1 9) = (2, 3, 3, 3)
    ∧ (Lp0 10, Lm0 10, Lp1 10, Lm1 10) = (3, 3, 3, 3) ∧ (Lp0 11, Lm0 11, Lp1 11, Lm1 11) = (3, 3, 4, 3) := by decide
-- Phase 30.27 count law, conditional law, TV and mean objects (new definitions; earlier definitions unchanged)
example : ∀ (m A B : Nat), tri m A B = binom m A * binom (m - A) B := fun _ _ _ => rfl
example : ∀ (wn w0 wp m A B : Nat), cmass wn w0 wp m A B
    = sumK (keys (tern wn w0 wp) m) (fun k => if k.count 1 = A ∧ k.count (-1) = B then 1 else 0) := fun _ _ _ _ _ _ => rfl
example : ∀ (r s : Nat) (d : List (Nat × Int)), thin r s d = d.map (fun p => (r * p.1, p.2)) ++ [((s - r) * total d, 0)] :=
  fun _ _ _ => rfl
example : ∀ (r s : Nat) (k : List Int) (G : Int → Nat),
    selSum r s k G = ((allMasks k.length).map (fun msk => weight r s msk * G (maskSum k msk))).sum := fun _ _ _ _ => rfl
example : ∀ (d d' : List (Nat × Int)), LawEq d d'
    = ∀ F : Int → Nat, (d.map (fun p => p.1 * F p.2)).sum = (d'.map (fun p => p.1 * F p.2)).sum := fun _ _ => rfl
example : ∀ (q : Int) (k : List Int), inG q k = (k.count 1 = (L q).toNat ∨ (k.count (-1) = (L q).toNat ∧ 0 < a2m q)) :=
  fun _ _ => rfl
example : ∀ (wa w0 m : Nat), KT wa w0 m = keys (tern wa w0 wa) m := fun _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m v : Nat), MD q r s wa w0 m v
    = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ DFRnum q r s k = v then 1 else 0) := fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m v : Nat), MG q r s wa w0 m v
    = sumK (KT wa w0 m) (fun k => if inG q k ∧ DFRnum q r s k = v then 1 else 0) := fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m v : Nat), MC q r s wa w0 m v
    = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ ¬ inG q k ∧ DFRnum q r s k = v then 1 else 0) :=
  fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m : Nat), ZD q r s wa w0 m = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k then 1 else 0) :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (wa w0 m : Nat), ZG q wa w0 m = sumK (KT wa w0 m) (fun k => if inG q k then 1 else 0) := fun _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m : Nat), ZC q r s wa w0 m
    = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k ∧ ¬ inG q k then 1 else 0) := fun _ _ _ _ _ _ => rfl
example : ∀ q : Int, sig q = (if 0 < a2m q then 2 else 1) := fun _ => rfl
example : ∀ q : Int, cq q = (if 0 < a2m q then 1 else 2) := fun _ => rfl
example : ∀ (q : Int) (r s Δ a2 n : Nat), refVal q r s Δ a2 n = a2 * ((s - r) ^ n * s ^ (Δ - n) * r ^ (L q).toNat) :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 Δ v : Nat), RW q r s wa w0 Δ v
    = rsum (Δ + 1) (fun n => binom Δ n * wa ^ n * w0 ^ (Δ - n) *
      ((if refVal q r s Δ (a2p q) n = v then 1 else 0) + (if 0 < a2m q ∧ refVal q r s Δ (a2m q) n = v then 1 else 0))) :=
  fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (wa w0 Δ : Nat), ZR q wa w0 Δ = sig q * (wa + w0) ^ Δ := fun _ _ _ _ => rfl
example : ∀ (x y : Nat), absd x y = (x - y) + (y - x) := fun _ _ => rfl
example : ∀ (μ ν : Nat → Nat) (Zμ Zν V : Nat), tvN μ ν Zμ Zν V = rsum (V + 1) (fun v => absd (μ v * Zν) (ν v * Zμ)) :=
  fun _ _ _ _ _ => rfl
example : ∀ (wa w0 m Lq i : Nat), gP wa w0 m Lq i = sumK (KT wa w0 m) (fun k => if k.count 1 = Lq + i then 1 else 0) :=
  fun _ _ _ _ _ => rfl
example : ∀ (wa w0 m Lq : Nat), Rt wa w0 m Lq = sumK (KT wa w0 m) (fun k => if Lq + 1 ≤ k.count 1 then 1 else 0) :=
  fun _ _ _ _ => rfl
example : ∀ (q : Int) (r s m : Nat), Std q r s m ↔
    (4 ≤ q ∧ 0 < r ∧ r < s ∧ (m : Int) ≤ h q ∧ (m : Int) < L q + Lm q ∧ L q ≤ (m : Int)) :=
  fun _ _ _ _ => ⟨fun h => ⟨h.hq, h.hr, h.hrs, h.hmh, h.hmL, h.hLm⟩, fun h => ⟨h.1, h.2.1, h.2.2.1, h.2.2.2.1, h.2.2.2.2.1, h.2.2.2.2.2⟩⟩
example : ∀ (r s wa w0 : Nat), V0w r s wa w0 = r * w0 + (s - r) * (wa + w0 + wa) := fun _ _ _ _ => rfl
example : ∀ (r s wa w0 m d : Nat), Jpt r s wa w0 m d
    = sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if k.sum = (m : Int) - (d : Int) then 1 else 0) :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (U V0 m d b : Nat), trterm U V0 m d b = tri m (m - d + b) b * U ^ (m - d + b) * U ^ b * V0 ^ (d - 2 * b) :=
  fun _ _ _ _ _ => rfl
example : ∀ (r s wa w0 m d : Nat), tau r s wa w0 m d = binom m d * (r * wa) ^ (m - d) * V0w r s wa w0 ^ d :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m : Nat), EN q r s wa w0 m = sumK (KT wa w0 m) (fun k => DFRnum q r s k) :=
  fun _ _ _ _ _ _ => rfl
-- sanity values (kernel decide): q = 8, Δ = 1 joint masses and thinned weights for CBD(1), ρ = 1/2
example : tri 3 2 1 = 3 ∧ tri 3 1 1 = 6 ∧ V0w 1 2 1 2 = 6 ∧ sig 8 = 2 ∧ sig 9 = 1 ∧ cq 9 = 2 := by decide
-- Phase 30.28 moment and pattern objects (new definitions; earlier definitions unchanged)
example : fct 0 = 1 ∧ ∀ n, fct (n + 1) = (n + 1) * fct n := ⟨rfl, fun _ => rfl⟩
example : ∀ L, rising L 0 = 1 ∧ ∀ i, rising L (i + 1) = rising L i * (L + i + 1) := fun _ => ⟨rfl, fun _ => rfl⟩
example : ∀ (a b P k : Nat), HP a b P k = binom P k * (b - a) ^ k * a ^ (P - k) := fun _ _ _ _ => rfl
example : ∀ (r s n P i' j y : Nat), tm r s n P i' j y = H0 r s n y * (binom P (j - y) * (s - r) ^ (j - y) * r ^ (i' - (j - y))) :=
  fun _ _ _ _ _ _ _ => rfl
example : ∀ (r s n i' j y : Nat), tm1 r s n i' j y = H0 r s n y * ((s - r) ^ (j - y) * r ^ (i' - (j - y))) :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s n P i : Nat), RemP q r s n P i
    = a2p q * rsum i (fun y => tm r s n P i i (y + 1)) + 2 * rsum i (fun j => rsum (j + 1) (fun y => tm r s n P i j y)) :=
  fun _ _ _ _ _ _ => rfl
example : ∀ (r s n P i' : Nat), RemN r s n P i'
    = 2 * rsum i' (fun j => rsum (j + 1) (fun y => tm r s n P i' j y)) + 2 * rsum i' (fun y => tm r s n P i' i' (y + 1)) :=
  fun _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m j : Nat), MomD q r s wa w0 m j
    = sumK (KT wa w0 m) (fun k => if 0 < DFRnum q r s k then DFRnum q r s k ^ j else 0) := fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (r s wa w0 m j : Nat), MomN q r s wa w0 m j = sumK (KT wa w0 m) (fun k => DFRnum q r s k ^ j) :=
  fun _ _ _ _ _ _ _ => rfl
example : ∀ (B : Int) (k : List Int), nonB B k = k.filter (fun x => x != B) := fun _ _ => rfl
example : ∀ (B : Int), defi B [] = 0 ∧ ∀ x xs, defi B (x :: xs) = (B - max x 0) + defi B xs := fun _ => ⟨rfl, fun _ _ => rfl⟩
example : ∀ (B Δ j t δ : Nat), expo B Δ j t δ = t + j * ((Δ - δ) / B) := fun _ _ _ _ _ => rfl
example : ∀ (T : Int) (w : Nat) (x : Int), fpos T w x = if x = T then w else if T < x then 2 else 0 := fun _ _ _ => rfl
example : ∀ (w : Nat) (z : Int), fposz w z = if z = 0 then w else if 0 < z then 2 else 0 := fun _ _ => rfl
example : ∀ (q : Int) (r s : Nat) (e : List Int), DFRpos q r s e = selSum r s e (fpos (L q) (a2p q)) := fun _ _ _ _ => rfl
example : ∀ (q : Int) (r s : Nat) (e : List Int), DFRneg q r s e = selSum r s e (fun y => fpos (L q) (a2m q) (-y)) :=
  fun _ _ _ _ => rfl
example : ∀ (B Δ : Int) (π : List Int) (w r s K : Nat),
    gk B Δ π w r s K = selSum r s π (fun y => fposz w (Δ - B * (π.length : Int) - B * (K : Int) + y)) := fun _ _ _ _ _ _ _ => rfl
example : ∀ (d : List (Nat × Int)) (v : Int), wAt d v = (d.map (fun p => if p.2 = v then p.1 else 0)).sum := fun _ _ => rfl
example : ∀ (d : List (Nat × Int)) (v : Int), lawNot d v = d.filter (fun p => p.2 != v) := fun _ _ => rfl
-- sanity values (kernel decide): factorials, A2 counterexample pattern, exponents for B = 2, Δ = 5
example : fct 5 = 120 ∧ rising 3 2 = 20 ∧ expo 2 5 2 1 1 = 5 ∧ expo 2 5 3 1 1 = 7 ∧ expo 2 5 1 5 5 = 5 := by decide
-- Phase 30.29 definitions (appended)
example : ∀ (q : Int) (x : List Int), modv q x = x.map (fun t => t % q) := fun _ _ => rfl
example : ∀ (q : Int) (A : List (List Int)) (s e : List Int), pkB q A s e = List.zipWith (fun a ei => (dot a s + ei) % q) A e :=
  fun _ _ _ _ => rfl
example : ∀ (q : Int) (n : Nat) (A : List (List Int)) (r : List Bool), ctU q n A r = modv q (selVec n A r) := fun _ _ _ _ => rfl
example : ∀ (q : Int) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int),
    ctV q A s e r μ = (maskSum (pkB q A s e) r + μ * h q) % q := fun _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int),
    decMod q n A s e r μ = dec q ((ctV q A s e r μ - dot (ctU q n A r) s) % q) := fun _ _ _ _ _ _ _ => rfl
example : ∀ (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int),
    failMod q n A s e r μ = if decMod q n A s e r μ ≠ μ then 1 else 0 := fun _ _ _ _ _ _ _ => rfl
example : ∀ (d : List (Nat × Int)) (a b m : Nat) (F : List Int → List Bool → Int → Nat),
    EXP d a b m F = sumK (keys d m) (fun k => ((allMasks m).map (fun r => weight a b r * (F k r 0 + F k r 1))).sum) :=
  fun _ _ _ _ _ => rfl
-- sanity values pinned by evaluation (kernel `decide`): thresholds for each residue class mod 4
example : L 4 = 1 ∧ Lm 4 = 1 ∧ L 5 = 1 ∧ Lm 5 = 2 ∧ L 6 = 2 ∧ Lm 6 = 2 ∧ L 7 = 2 ∧ Lm 7 = 2 := by decide
example : cent 6 3 = 3 ∧ cent 6 (-3) = 3 ∧ cent 7 3 = 3 ∧ cent 7 4 = -3 ∧ cent 4 4 = 0 := by decide
-- ties decode to 1 (q = 4, d = 1: |1| = |1 - 2|), and the even tie s = h
example : dec 4 1 = 1 ∧ dec 4 2 = 1 ∧ dec 6 3 = 1 ∧ f2 4 1 = 1 ∧ f2 5 (-1) = 0 := by decide
