# CURRENT STATUS CROSSWALK (Phase 30.29, 2026-12-10)

This is the **single current** statement crosswalk. It supersedes the status columns of older reports for current status:
`phase30_closure/deliverables/FORMAL_PROOF_STATUS.md` (30.18, "Machine-checked theorems: 0"), the OPEN rows `T1-prob`, `L2`,
`P2`, `P3`, `T2-T5,P5',P6,C7` of `FORMAL_OBLIGATIONS_MATRIX.csv` (30.22) and the "Not formalised (OPEN)" paragraph of
`README.md`. Those files are **kept as history** (the matrix rows carry an explicit "SUPERSEDED [30.29]" note; nothing was
deleted). Source lines refer to `phase30_closure/deliverables/RESEARCH_MANUSCRIPT_REVISED.tex` (SHA-256
`73223f8939c772315a7d4f2f6258c8fd38af06fbf90763b527f339e7059383da`, unchanged); the same labels occur in
`RIGOROUS_PROOFS_REVISED.tex` and `proofs_body_revised.tex` (offsets −41 and −55 lines).

Status vocabulary (kept separate):
* **FINITE-FORMAL** — Lean 4.15.0 core theorem about the finite model (integers, natural weights = rational probabilities),
  archive-checked by `scripts/check.sh` and the environment axiom audit (axioms ⊆ {propext, Classical.choice, Quot.sound}).
* **ORDINARY** — written proof by an AI (Claude), not reviewed by a human. Real ρ, real χ, real ν and all m → ∞ limits.
* **Lean OPEN** — no Lean proof (real analysis needs Mathlib, unavailable here).
* **TEST** — exact computations/oracles; never counted as proofs.
* **PENDING** — human review; none has taken place.
Machine-readable copy: `CURRENT_STATUS_CROSSWALK.csv` (same rows). Declarations are in namespace `Phase30`.

| Item | Source (line, label) | Lean declaration(s) | Scope / hypotheses | Status | Logs |
|---|---|---|---|---|---|
| L1 | RESEARCH_MANUSCRIPT_REVISED.tex l.107 lem:step | step_form; f2_four; dec0_region; dec1_region | q>=4, /s/<=h (fails beyond: step_form_fails_beyond_h) | FINITE-FORMAL (integer) | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| P2 | RESEARCH_MANUSCRIPT_REVISED.tex l.138 prop:bits | bit0_iff; bit1_iff; bit_thresholds_min; bits_at_L; DFRbit0_pos_iff; DFRbit1_pos_iff; DFRnum_eq_bits; zero_sets_equal | /s/<=h; rational rho | FINITE-FORMAL (integer/rational) | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| L2 | RESEARCH_MANUSCRIPT_REVISED.tex l.128 lem:perkey | perkey_fixed; perkey_uncond; perkey_uncond_sym; wmass_add_compl; jmass_add_compl; L2_denoms_pos; dfr_den_pos | atoms in [-B,B], mB<=h, rational rho=a/b, total W>0; symmetric form needs SymLaw d | FINITE-FORMAL (rational); real rho/chi ORDINARY (PHASE30_29_ERRATA_AND_REAL_BRIDGE.md s.1); real Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T1 | RESEARCH_MANUSCRIPT_REVISED.tex l.145 thm:nonzero | T1M_small; inclusion_exclusion; branch_disjoint; pmass_tern; nonzero_ternary; overlap_counterexample_q8 | 0<rho<1 rational, mB<=h; disjointness mB<L+L- | FINITE-FORMAL (rational); real rho ORDINARY | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T1-M | RESEARCH_MANUSCRIPT_REVISED.tex l.171 thm:T1M | T1M; T1M_core; T1M_small_entries; DFRnum_pos_iff; T1M_any_positive_weights; T1M_m0; counterexample_q4 | any m (incl. 0), q>=4, any positive weights | FINITE-FORMAL; real rho ORDINARY (SB1) | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| P0 | RESEARCH_MANUSCRIPT_REVISED.tex l.196 cor:P0 | exact_P0_num; exact_P0_trunc; coef_spec; tcoef_eq; cor7_printed; cor7_P0num; cor7_P0; P0_eq_rect | any m, any finite i.i.d. weight list, no mB<=h | FINITE-FORMAL (rational); 56 archived rows TEST (p0_gate_d_accept.py) | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt; gate_d/out30_29_accept/ |
| P3 | RESEARCH_MANUSCRIPT_REVISED.tex l.206 prop:H | Hco; Hco_N_succ; cnt_dist; maskSum_tern; propH_pos; propH_neg; propH_zero; Hco_half; propH_half_q2_pos; propH_half_q2_neg; propH_counterexample_q8 | ternary keys; rational rho; m<=h, m<L+L- | FINITE-FORMAL (rational); real ORDINARY | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T2 | RESEARCH_MANUSCRIPT_REVISED.tex l.232 thm:law | T2a; MG_eq; ZG_eq; T2b; T2b_tv_le; T2b_GC_add; T2c; key_PL1_big; T2_Delta0; T2_tv_eventually; tv_mixture_le | ternary, Std (0<r<s, m<=h, m<L+L-), fixed Delta | FINITE-FORMAL (rational, exact law on G, finite TV bounds); limit/rate ORDINARY; real Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T3 | RESEARCH_MANUSCRIPT_REVISED.tex l.259 thm:mean | T3_exact; EN_pushforward; J_point; tau_kappa; EW_closed; R_gt_one; ratio_pow | as T2 | FINITE-FORMAL (exact mean, R>1); limit ORDINARY; Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| prop:finite | RESEARCH_MANUSCRIPT_REVISED.tex l.289 prop:finite | finite_a; finite_b; finite_c; geom_tail | eps, eps', lambda < 1 | FINITE-FORMAL (rational); real ORDINARY by scalar continuity | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| cor:growing | RESEARCH_MANUSCRIPT_REVISED.tex l.306 cor:growing | (uses T2b, finite_c) | Delta(m)->inf, Delta^2/m->0 | ORDINARY (30.27 + 30.28 s.0); Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T4 | RESEARCH_MANUSCRIPT_REVISED.tex l.314 thm:moments | MomD; mom_pushforward; scaling_identity; momG_ref; mom_Delta0; ref_moment; class_pos; class_pos_lb; class_pos_ub; class_neg0; RemN_zero; Hco_explicit; rising_binom; binom_fct; tri_fct | ternary, Delta>=1 fixed, real nu>0 | FINITE-FORMAL (integer moments, class expansions); real nu and limits ORDINARY; Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| T5 | RESEARCH_MANUSCRIPT_REVISED.tex l.340 thm:generalB | deficit_eq_one_iff; t_le_defi; D_iff_budget; pattern_mass; DFRpos_decomp; gk_vanish; gk_top_pos; gk_vanish0; gk_top_pos0; a2_eq_iff; a2_counterexample; expo_*; dominant_exact; dominant_mass; gk_allBm1; T5_setting; T5_residues | B>=2, symmetric, chi(B),chi(B-1)>0, mB=L+Delta, mB<=h (corrected), q in {4L-2..4L+1} | FINITE-FORMAL (cores); limits/constants ORDINARY; Lean OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| P5' | RESEARCH_MANUSCRIPT_REVISED.tex l.384 prop:weak | (same Lean lemmas: stated for arbitrary weight lists) | chi(B),chi(B-1)>0 only | ORDINARY; human review required | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| SB3 | RESEARCH_MANUSCRIPT_REVISED.tex l.70-104 (setting, conditioning) | regev_noise_identity; dec_congr; f2_eq_regev_failures; WF; modRes_eq; decMod_eq; failMod_bits; failMod_f2; DFRnum_modular | fixed full key (A,s,e), WF dimensions, both bits | FINITE-FORMAL (modular model); manuscript equivalence human review pending | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| SB2 | RESEARCH_MANUSCRIPT_REVISED.tex l.69-71 (laws of e, r, mu) | weight_eq_pow; weight_append; marginal_true; marginal_false; weight_total; keys_total; EXP_one; EXP_factor; EXP_fail; EXP_fail_modular; EXP_pub_modular; weight_half | idealised finite product law; rational rho; Regev rho=1/2 | FINITE-FORMAL (model); RNG/sampler correspondence = modelling assumption, OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| F04c | FORMAL_PROOF_STATUS.md (closure) F04c | F04c_bound; F04c_pos | atoms in [-B,B], mB<=h; chi(1)>0, L<=m | FINITE-FORMAL Lean analogue; EasyCrypt OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| F07 | FORMAL_PROOF_STATUS.md (closure) F07 | wmass_neg; jmass_sym; markov_keys; markov_DFR; coef_spec; thin_sum | latent-noise/full-key conditioning | PARTIAL: finite pieces FORMAL; public-key posterior not studied; EasyCrypt OPEN | logs/LEAN_AXIOM_AUDIT.txt; logs/LEAN_BUILD_LOG.txt |
| F08/F09 | PHASE30_29_CERTIFICATE_TRUST_BOUNDARY.md | - (fractions checker check_raw_certificates.py) | 180 configs: 100 exact, 80 interval; 595 obsolete excluded | OPEN; TEST/computation with delimited trusted base | logs/phase30_29/CHECK_RAW_CERTIFICATES.txt |
| TESTS | gate_d/ | p2p3_enumeration.py; t2t3_enumeration.py; t4t5_enumeration.py; sb_modular_product.py; oracles 30.22-30.28 | exact rational enumerations with mutations | TEST ONLY (never proof) | gate_d/out30_29/ |
| HUMAN | EXPERT_REVIEW_CHECKLIST_H0_H5.md; AUTHOR_LEARNING_PACKET_UK.md | - | all ordinary proofs and the model-to-manuscript match | PENDING (no human review has taken place) | - |

Notes. (1) "rational" means ρ = a/b with natural 0 < a < b and natural atom weights; every probability is a ratio with a
positive denominator (`L2_denoms_pos`, `dfr_den_pos`, `denom_pow_pos`). (2) FINITE-FORMAL rows were also checked
independently by ChatGPT's oracles (30.22–30.28) as TEST; that independence concerns the tests and the archive, not a human
review. (3) The T5 setting was corrected in 30.29 from "m ≤ h" to "mB ≤ h" (`PHASE30_29_ERRATA_AND_REAL_BRIDGE.md` §2).
