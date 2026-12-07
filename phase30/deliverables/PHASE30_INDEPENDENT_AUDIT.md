# PHASE30_INDEPENDENT_AUDIT (30.13)

Auditor: Claude (Anthropic AI), 2026-12-07. This is an AI self-check, **not** human peer review.

## 1. What was supposed to be audited, and what was available
The task asks for an independent audit of a *new ChatGPT research package* containing five results (exact
probability of a nonzero DFR; conditional distribution of the per-key DFR; limit law of the scaled DFR;
non-coincidence of the limit of the conditional mean with the mean of the limit distribution; higher-moment
asymptotics) together with 48 configurations and 27,126 checks.

Searched, without success: this session's uploads and repository (branch research/phase29.3 and all others), the
Google Drive folder MATHCRYPT_AI_COORDINATOR (all subfolders, including 04_CHATGPT_TASKS and 06_INDEPENDENT_AUDITS;
newest ChatGPT files there are dated 2026-12-03 and concern DIOPHANTINE LMS v5.3), the linked computer (no folder
connected), and past chats. The approved Phase 30 plan (30.3–30.12) and the Riepel addendum were not found either.

**Consequence.** ChatGPT's statements, constants, conditions and proofs could not be read, so they could not be
confirmed or refuted. Writing an "audit" of them would require inventing their content; this was not done.

## 2. What was done instead (labelled as Claude's own work)
For each of the five named topics Claude derived its own statement and proof (RIGOROUS_PROOFS.tex), then tried to
break it. The audit questions of 30.13 are answered for these statements:

| Topic | Claude's statement | Proof checked by | Boundary cases examined | Counterexamples to natural variants |
|---|---|---|---|---|
| Exact Pr[DFR(e)>0] | T1 | exhaustive enumeration (V2, 465,645 checks in the full run), random laws (V7) | ρ = 1; mB > h (no counterexample found, CE4); q ≡ 1 (mod 4); both tails at once (m ≥ L+L₋) | CE1, CE5, CE6 |
| Conditional distribution | T2(a) exact on G | exact class sums (V3) | Δ = 0; α₋ = 0; p = 1 (no zeros) | — |
| Limit law and rate | T2(b,c) | exact TV vs bounds (V3), m·TV sequences (V4) | small m; rate sharpness | CE7 (rate is not o(1/m)) |
| Mean of limit vs limit of mean | T3 | exact finite-m formula three ways (class sum, convolution, closed form) | CBD(1) ρ=½ (κ=1); B ≥ 2 (mismatch vanishes) | CE2, CE3 |
| Higher moments | T4, T5 | sequences up to L = 320 (V4/V5) and L = 1280 (V5b) | s < 1, s = 1, s > 1; s vs B; Δ < B | CE3 (second moment, CBD(2)) |

Particular attention, as requested:
* **CBD(1)** (ternary, p = ½): all results hold; for ρ = ½ the conditional-mean limit is ᾱ for every Δ while the
  mean of the limit law is ᾱ(5/6)^Δ.
* **Arbitrary symmetric ternary noise** (p ∈ (0,1]): T1–T4 are proved for all p; p = 1 (no zero coordinate) makes N_Δ
  deterministic (θ = 1) and the limit law degenerate, but the mismatch persists: for p = 1, R = (2−2ρ)/(1−ρ) = 2, so the ratio is 2^Δ for every ρ.
* **Distance from the boundary**: Δ = 0 (no mismatch, W ≡ A); fixed Δ ≥ 1 (theorems); Δ → ∞ with Δ²/m → 0
  (Corollary 7: same leading terms, mismatch ratio → ∞); Δ ∝ m not treated.

## 3. Errors found in Claude's own drafts during this phase (kept for the record)
1. First draft of Theorem 2(c) used the condition α₊(L+1)(1−ρ) > 1; the proof needs α₊(L+1)(1−ρ)^Δ > 1 (the key with
   P = L+1 may carry up to Δ−1 minus-ones). Corrected before the final run; the check was strengthened accordingly.
2. First draft of the s = B constant in Theorem 5 omitted the mirror side (factor E A^B instead of α₊^B); detected by
   the exact computation for CBD(3) (observed ≈ 1.027, draft predicted 1.014; corrected value 1 + 1/36 ≈ 1.028).
3. Verification criteria for the slow asymptotic families were revised three times after failures that turned out
   to be pre-asymptotic behaviour (documented verbatim in the JSON field `criteria_revisions`); an extended-m family
   (V5b) re-tests those cases at four times larger m.

## 4. Verdict
* Claude's statements T1–T5: written proofs complete at the level of a careful preprint; every exact claim agrees
  with exact computation; every asymptotic claim agrees with the computed sequences. Not machine-checked.
* ChatGPT's statements: **not audited — input missing.** Once the package is supplied, compare it line by line with
  MAIN_THEOREMS.md; in particular check (i) whether its nonzero-probability formula handles q ≡ 1 (mod 4) (CE1),
  (ii) whether it assumes mB ≤ h and ρ < 1 (CE4, CE5), and (iii) whether its mean-mismatch claim is restricted to B = 1 (CE3).
