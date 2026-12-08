# Phase 30.21 — narrow closure addendum (2026-12-08)

Author: Claude (AI). Input: ChatGPT post-closure audit `PHASE30_POST_CLOSURE_AUDIT.md` and archive
`PQC_PHASE30_POST_CLOSURE_ADDENDUM.zip` (SHA-256 651979c4…caf51; its SHA256SUMS: 4/4 OK). Working copy: separate clone, branch
`research/phase30-addendum` from `e9f27d2`. No push, publication or external message. No new research phase started.

## 1. T1-M (positivity criterion for every m)
* **Proof checked independently** (Thm 6 in RIGOROUS_PROOFS_REVISED, rev. 3), including even q with the centred tie convention
  c = +h, the bound 2L−2 ≤ h−1 for the positive branch and 2L₋−2 = h when q ≡ 1 (mod 4). Accepted. Not extended to the size
  formula L2 or to the fixed-bit case (no separate proof).
* **Computation** (my own code, `addendum_30_21.py`, independent of ChatGPT's script): 304,367 keys (284,367 exhaustive with entries
  in [−q−2, q+2], q = 4..24, m ≤ 3; 20,000 random with m ≤ 12 and entries up to ±3q), literal decoder over all subsets: 0 mismatches.
  Unreduced criterion on 36,642 keys with |e_i| ≤ h: 0 mismatches. Counterexample for B > h confirmed (q = 4, e = (4): DFR = 0 but Σ⁺ ≥ L).
* Consequence: open question M4 is resolved (mB ≤ h is not needed for the criterion when B ≤ h).

## 2. Exact P0 for all 56 archived rows
* Input `MATHCRYPT_PQC_RESEARCH_PHASE29.1.zip` SHA-256 728442760a9c…157457 (identical to ChatGPT's input); member
  PERKEY_P0_CERTIFIED.csv SHA-256 7131eeed908a…bc457f74.
* ChatGPT's `verify_modular_t1_p0.py` re-run: exit 0; its CSV is **byte-identical** to the supplied P0_EXACT_56.csv.
* My Cor. P0 implementation: 56/56 exact rationals inside the archived **exact** rational bounds; 56/56 equal to ChatGPT's values.
* **Class counts clarified.** By the hypothesis mB ≤ h: 35 rows inside, 21 outside. In the closure (revision 2) I recomputed 41 rows:
  the 35 with mB ≤ h by Theorem 1 plus the 6 ternary rows with mB > h by class enumeration; the 15 rows with B ≥ 2 and mB > h were
  not recomputed. Now all 56 are covered (35 + 21; the 21 = 6 ternary + 15 with B ≥ 2). Revision 2 compared with the float
  columns P0_lo/P0_hi; revision 3 compares with the exact columns.
* Negative results kept: closure steps 10 (cancelled), 10b-1 (cancelled), 10b-2 (wrong sparse-law weights).

## 3. Wording corrections (both TeX files, theorem table)
| Audit point | Done |
|---|---|
| Abstract: mean mismatch only for Δ ≥ 1; Δ = 0 exact | yes (manuscript abstract) |
| Remark [Mechanism] needs Δ ≥ 1 | yes (title and first sentence) |
| moments at s ≥ B require Δ ≥ B; "converges" means to the moment of the limit law | yes (abstract; Remark N&S now uses W_∞, the limit-law variable) |
| CORRECTED_THEOREMS T3: R > 1 always, R^Δ > 1 iff Δ ≥ 1 | yes |
| E[lim W_m^s] → E[W_∞^s] | yes |
| P3 ρ = ½ formula needs q ≡ 2 (mod 4), J and Z defined, mirror branch | yes, with the counterexample q = 8, m = 2, e = (1,1) (Y_m = ½ vs 1) |
| REMAINING_BLOCKERS M4, C07 | yes |

## 4. Certificates without binary64 rounding
`CERTIFICATE_COMPARISON_RAW.csv` (180 rows) stores the exact DFR numerator/denominator (100 exact rows), the Arb endpoints as dyadic
mantissa (hex) and exponent and as exact fractions (80 interval rows), and the archived endpoints as binary64 hex and exact fractions.
Re-checked twice: inside the Arb script from the stored strings (`recheck_from_strings_all = true`) and by a separate fractions-only
program (`check_raw_certificates.py`, step 36: 100/100 exact, 80/80 interval, 180/180 hex = archive). Negative control re-run: 0/66
and 0/66 perturbed widths still inside. The revision-2 CSV is kept unchanged; the audit was right that it alone did not allow an
independent re-check.

## 5. R7 failures
Kept as FAIL with their original criterion (|seq[−1] − pred| < |seq[0] − pred|), which asks for more than the theorem (the theorem
states asymptotic equivalence, not monotone approach). The criterion was not replaced. R7 was not re-run in the addendum.

## 6. Logs (REPRODUCTION_LOGS, steps 30–36)
| Step | Exit | Result |
|---|---|---|
| 31 ChatGPT verify_modular_t1_p0.py | 0 | 115,144 key cases and 160 mass cases, 0 mismatches; 56/56 inside; CSV byte-identical |
| 32 Claude addendum_30_21.py | 0 | see §1–2 |
| 33 Claude certify_independent_raw.py | 0 | 100/100, 80/80, recheck_from_strings_all = true |
| 34 negative control | 0 | 0/66, 0/66 |
| 35 pytest tests/test_phase30.py | 0 | 151 passed |
| 36 check_raw_certificates.py (fractions only) | 0 | 180/180 |

## 7. Status
Machine-checked theorems: 0 (no proof checker run). The phase is **not formally complete**. All proofs are AI-written and need human
review (EXPERT_REVIEW_CHECKLIST_H0_H5.md). No novelty or priority is claimed.
