/- TEST ONLY — Phase 30.22 bounded evaluations of the exact-P0 objects (#eval), not proofs.
   Compares, for small domains, the direct key enumeration P0num (DFRnum over all masks of every key) with
   Σ_{u<L,v<L₋} coef (convolution recursion) and with the truncated DP tcoef, and checks Σ weights = W^m. -/
import Phase30Formal
open Phase30

def laws : List (String × List (Nat × Int)) :=
  [("cbd1", cbd 1), ("cbd2", cbd 2), ("unif1", unif 1), ("sparse2", sparse2),
   ("dup+zero", [(2, 1), (3, 1), (0, 5), (1, 0), (4, -1)]),          -- duplicate atoms, a zero weight
   ("wide", [(1, -9), (2, 7), (1, 13), (3, 0), (1, -4)]),             -- support beyond one period for small q
   ("ties", [(1, 2), (1, -2), (1, 3), (1, -3), (1, 0)])]              -- centred ties ±h for q = 4, 6

def check1 (q : Int) (d : List (Nat × Int)) (m a b : Nat) : Bool :=
  let A := (L q).toNat; let B := (Lm q).toNat
  let direct := P0num q a b d m
  direct == rect (coef q d m) A B && direct == rect (tcoef q d A B m) A B
    && sumK (keys d m) (fun _ => 1) == total d ^ m && direct ≤ total d ^ m

def runAll : Nat × Nat :=
  laws.foldl (fun acc (_, d) =>
    (List.range 10).foldl (fun acc2 (i : Nat) =>        -- q = 4..13: all residues mod 4, q = 4 and q = 5
      let q : Int := 4 + (i : Int)
      (List.range 5).foldl (fun (bad, tot) m =>  -- m = 0..4 (m*B > h occurs)
        (bad + (if check1 q d m 1 2 && check1 q d m 2 5 then 0 else 1), tot + 1)) acc2) acc) (0, 0)

#eval runAll
#eval (if runAll.1 = 0 then "guard: 0 mismatches" else "MISMATCH")
-- tiny exact values: CBD(1), q = 6 (L = 2), m = 2: P0num / 4^2
#eval (P0num 6 1 2 (cbd 1) 2, rect (coef 6 (cbd 1) 2) 2 2, total (cbd 1) ^ 2)

-- Phase 30.23 (TEST ONLY): printed Cor. 7 right-hand side vs the direct key enumeration, same domain as above.
def runCor7 : Nat × Nat :=
  laws.foldl (fun acc (_, d) =>
    (List.range 10).foldl (fun acc2 (i : Nat) =>
      let q : Int := 4 + (i : Int)
      (List.range 5).foldl (fun (bad, tot) m =>
        let ok := P0num q 1 2 d m == cor7rhs q d m (L q).toNat (Lm q).toNat
        (bad + (if ok then 0 else 1), tot + 1)) acc2) acc) (0, 0)
#eval runCor7
#eval (if runCor7.1 = 0 then "guard cor7: 0 mismatches" else "MISMATCH")
