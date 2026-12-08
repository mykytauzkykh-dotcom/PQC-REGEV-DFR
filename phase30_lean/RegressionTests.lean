/- TEST ONLY — bounded regression checks by evaluation (#eval), not proofs. Not part of the acceptance build. -/
import Phase30Formal
open Phase30

/-- all lists of length n with entries in [lo, hi] -/
def allKeys (lo hi : Int) : Nat → List (List Int)
  | 0 => [[]]
  | n + 1 => ((List.range (hi - lo + 1).toNat).map (fun (i : Nat) => lo + (i : Int))).flatMap (fun x => (allKeys lo hi n).map (x :: ·))

def crit (q : Int) (e : List Int) : Bool := decide (L q ≤ U q e ∨ Lm q ≤ V q e)
def critRaw (q : Int) (e : List Int) : Bool := decide (L q ≤ posSum e ∨ Lm q ≤ negSum e)

/-- count of (q, e) with DFRnum > 0 disagreeing with T1-M, over q in [4, qmax], length ≤ n, entries in [-q-2, q+2] (beyond one period) -/
def mismatches (qmax n : Nat) (a b : Nat) : Nat × Nat :=
  (List.range (qmax - 3)).foldl (fun acc (i : Nat) =>
    let q : Int := 4 + (i : Int)
    (List.range (n + 1)).foldl (fun acc2 len =>
      (allKeys (-q - 2) (q + 2) len).foldl (fun (c, t) e =>
        (c + (if decide (0 < DFRnum q a b e) == crit q e then 0 else 1), t + 1)) acc2) acc) (0, 0)

/-- raw criterion for |e_i| ≤ h, including mB > h (long keys). -/
def mismatchesRaw (qmax n : Nat) : Nat × Nat :=
  (List.range (qmax - 3)).foldl (fun acc (i : Nat) =>
    let q : Int := 4 + (i : Int)
    (allKeys (-(h q)) (h q) n).foldl (fun (c, t) e =>
      (c + (if decide (0 < DFRnum q 1 2 e) == critRaw q e then 0 else 1), t + 1)) acc) (0, 0)

#eval mismatches 12 2 1 2      -- all residues mod 4, even ties, entries beyond one period, rho = 1/2
#eval mismatches 9 3 1 3       -- rho = 1/3
#eval mismatchesRaw 9 4        -- |e_i| <= h with m*h > h (mB > h)
#eval (decide (0 < DFRnum 4 1 2 [4]), critRaw 4 [4], crit 4 [4])   -- B > h: (false, true, false)
#eval (List.range 8).map (fun (i : Nat) => let q : Int := 4 + (i : Int); (q, q % 4, L q, Lm q, a2p q, a2m q))

-- Phase 30.22 fail-closed guard (TEST ONLY): print MISMATCH if any of the counts above is nonzero.
#eval (if (mismatches 12 2 1 2).1 + (mismatches 9 3 1 3).1 + (mismatchesRaw 9 4).1 = 0 then "guard: 0 mismatches" else "MISMATCH")
