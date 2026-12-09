# Independent acceptance audit — Phase 30.27 (2026-12-09)

## Verdict
ACCEPT for finite rational T2(a,b,c), T3 exact and prop:finite(a,b,c), subject to the archived Lean evidence (no local Lean compiler available to this auditor). No blocking mathematical discrepancy found in the reviewed statements. Proceed to T4/T5. Neither the real-valued Lean bridge nor real asymptotic limits are closed. This is an AI audit, not human peer review or a security/novelty verdict.

## Integrity and independent executions
- Baseline ab564e1aa475d26872b52ae83e2085f79c66757a; head acc26c8278d9212904496404fdbd54594f0ce2c2, branch research/phase30-27-t2t3, 62 commits.
- Outer SHA256 12/12; separate uploaded report and checksums byte-identical to package. Bundle verify and git fsck --full passed. Tree ZIP: 1384/1384 tracked files exact, no extras. Manifest 50/50; SHA256 2941c0cc2d2da15e99f52836a451c9ae4040324f56cffcab4941c746a5ea4b1c. Prior anchor at ab564e1 unchanged (85ed54f72ceb490e0f7dbee52497813685ee489fae1f5cca5d56393813dce60e). Earlier proof modules intact.
- Independently reran Gate D using pinned launcher with explicit new anchor on fresh bundle clone: 56 rows, 1215 small-domain cases, 1000 oracles; exit 0. TEST ONLY.
- Independently reran prior 30.22, 30.24, 30.25 and 30.26 oracles: all exit 0 and results agree. Phase 30.26 oracle unchanged.
- New phase27_independent_oracle.py uses exact fractions, direct nearest-center bit decoding (ties to one), binomial selected positive/negative counts, independent factorial point masses, conditional pushforwards. 575 domains, no failures; T2c active 143, epsilon-prime >=1 in 64, lambda>=1 in 119; includes all q residues and p=1, rho near one, Delta=0. Boundary-key enumeration restricts to the analytically established D candidate region; does not independently test all zero keys. 186 exact polynomial finite-difference checks for future T4, including alpha-minus=0. Integer reference moments and scaling identities checked for orders 1–4. TEST ONLY, not a proof of polynomial degree in general or limits.
- Archived Claude's new enumeration: 3540 domains, eight detected mutations; not independently rerun in this audit. Archived Lean 34 controls: 33 OK, A4 informative residual risk. Not rerun here.
- Archived clone clean check reports ALL CHECKS PASS. Proof-stage audit: 674 safe declarations, 477 theorem constants, 145 designated main names, 19 local modules; test stage: 689 safe, 477 theorems, 21 local modules. Reported axiom union propext, Classical.choice, Quot.sound only. Source additions CountLaw (32), CondLaw (63), CondMean (22); Acceptance/FrozenSpec append entries; AxiomAudit extends whitelist and main list, with list-closing lines changed only for appending. No local Lean binary: archived proof results are not independently kernel-replayed.

## Statement fidelity
| Item | Status / scope |
|---|---|
| T2(a) | Finite exact pushforward conditioned on G; branch-indexed mixture (correct even if alpha weights coincide); independent count masses, denominator positivity. |
| T2(b) | Exact finite TV numerator with range covering union support; mixture inequality and geometric tail. Natural cross-multiplication is legitimate for positive denominators. |
| T2(c) | Exact finite lower estimate under stated conditions; W_m > 1 event while reference support <= 1. |
| Delta=0 | TV zero and D=G. |
| T3 exact | Mean from unconditional S and binomial-product trinomial mass; coefficient ratio kappa^Delta and exact reference mean; R>1. |
| Printed factorial identity | TEST ONLY, not Lean yet; optional small core factorial lemma could remove representation gap. |
| prop:finite | Rational cross-multiplied inequalities (a,b,c), including p=1 and d=0. Outside strict parameter ranges truncated subtraction is not an informative real bound. |
| T2 fixed Delta | Rational tolerance epsilon–N formal according to archived logs. No Lean real statement or formal Theta rate. |
| T3 fixed Delta, cor:growing | Ordinary written proofs, not formal limits. |
| T4/T5 | Not formalized or accepted as proved in Lean. Next phase. |

Standing hypotheses Std explicitly require q>=4, 0<r<s, L<=m<=h, m<L+Lminus. The positive key atom weight wa>0 is needed for conditioning (proved separately). TV range may be chosen large enough for both masses; use 2*s^m in the full model, not an arbitrary truncation. eps>=1 impossible under standard hypotheses; tests of eps-prime and lambda >=1 are distinct. The ordinary cor:growing proof should explicitly include m<=h eventually: Delta=o(sqrt m), L=m-Delta, h>=2L-1, so 2Delta<=m-1 eventually. The comparison law tends to zero in probability, hence the actual conditional law also tends to zero in probability by TV convergence. These are minor exposition refinements, not new required proof phases. A real-parameter extension should use the direct mixture bound, not assert continuity of TV of moving atomic supports.

## Forward mathematical checks for T4/T5
T4: for the positive branch P=L+i, opposite count n, W_m is a polynomial in L of degree i with leading coefficient alpha+(1-rho)^(i+n)/i!. For the mirror at alpha-=0, use N=L+i with i>=1: degree i-1 and leading coefficient rho*(1-rho)^(i-1+n)/(i-1)!. This branch's moment exponent is s(i-1)-i, not (s-1)i. At i=Delta, the leading term yields the specified C_s for s>1. The exact degree/leading coefficient follows from the selector count k=i,y=0 (or k=i-1,y=0); finite differences above are tests only.
T5: different scale W_m=DFR/rho^m. For positive patterns t non-B, deficit delta, d=Delta-t, u=delta-t, the maximal omission count is floor((d-u)/B). Equality with floor(d/B) iff u<=d mod B, not iff delta=t. Counterexample B=2,Delta=2,pi=(0). For s>=B, the maximizing exponents have d divisible by B, so only there does equality force u=0. With alpha-=0 use negative effective budget Delta-1 and strict threshold, weight one. Need support positivity only at B and B-1 to preserve dominant patterns; keep P5' separate. Preserve exact rational finite vs real analytical status.

## Open
SB1 real parameters, SB2 sampler, SB3(i) modular Regev bridge, L2, T4/T5, F08/F09, real limits, human understanding/review, literature/novelty and EasyCrypt. No security, publication, or originality assertion. No external push or publication. No new technical hardening requested.
