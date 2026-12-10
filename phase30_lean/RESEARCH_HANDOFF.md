# RESEARCH HANDOFF — authoritative mapping of the unchanged manuscript, errata, formal scope and novelty questions (Phase 30.29)

**This is not a publication, a submission, or a claim of correctness, priority, novelty or security.** All proofs in the
manuscript are AI-written (Claude, with a ChatGPT audit) and **no human has reviewed them**. The author's own
understanding has not been verified (see `AUTHOR_LEARNING_PACKET_UK.md`, checklist H0–H5, nothing marked done).

## 1. Which text is the candidate source
No new consolidated manuscript was written in 30.29 (rewriting would create a third version with no new mathematics).
The candidate source is the **unchanged** revision-3 pair:
* `phase30_closure/deliverables/RESEARCH_MANUSCRIPT_REVISED.tex` (SHA-256 `73223f89…83da`, 493 lines) — statements;
* `phase30_closure/deliverables/RIGOROUS_PROOFS_REVISED.tex` (SHA-256 `0fe467d5…726f`) and its body
  `phase30_closure/proofs_body_revised.tex` (SHA-256 `02d56c42…a1ba4cc`, pinned in the acceptance manifest) — proofs;
* plus the errata in §2 below, which take precedence where they apply.
Labels in all three files are identical; line offsets: proofs = manuscript − 41, body = manuscript − 55.

## 2. Errata to the candidate source (apply on top; the .tex files are not edited)
| # | Where (manuscript line, label) | Correction | Basis |
|---|---|---|---|
| E1 | l. 340 thm:generalB, hypotheses | add explicitly: mB ≤ h and mB < L + L₋ (both automatic for fixed Δ once Δ < L, since q ∈ {4L−2,…,4L+1} gives h ≥ 2L−1, L₋ ≥ L) | `T5_setting`, `T5_residues` |
| E2 | proof of thm:generalB (c), s = B | equality of floors: ⌊(d−u)/B⌋ = ⌊d/B⌋ iff u ≤ d mod B (correction A2, already in rev. 3); maximisers are exactly δ = t and B \| (Δ−t) | `a2_eq_iff`, `expo_crit_max_iff` |
| E3 | l. 128 lem:perkey | "which is symmetric" is a hypothesis of the second identity (symmetric χ); the first identity and the unsymmetrised unconditional form hold without it | `perkey_uncond`, `perkey_uncond_sym` |
| E4 | thm:moments proof, mirror with α₋ = 0 | on {N = L+1, P = n} the remainder vanishes: W_m = ρ(1−ρ)^n exactly | `RemN_zero`, `class_neg0` |
| E5 | §Setting, "Conditioning" l. 98–104 | add the explicit finite scheme: modular b, u, v, Dec_q with well-formed dimensions; DFR(e) equals the full-key failure probability for every A, s | `DFRnum_modular` |
| E6 | §Setting l. 69–71 | the probability space is an idealised product law (i.i.d. χ, i.i.d. Bernoulli(ρ), uniform μ); agreement with a real sampler is an assumption, not a result | `EXP_*`; modelling assumption |
| E7 | thm:nonzero, P[D] | the disjoint-sum formula needs mB < L+L₋; example q = 8, m = 4, χ uniform on {±1}: P[D] = 1, formula 11/8 (already in rev. 3, l. 154) | `overlap_counterexample_q8` |
| E8 | all limit statements (T2–T5, P5′, cor:growing) | proved only on paper; Lean proves the finite identities/inequalities; real ρ, χ, s and limits are ORDINARY | crosswalk |
The 30.28 ordinary-proof file has its own errata in `PHASE30_29_ERRATA_AND_REAL_BRIDGE.md` §2 (m ≤ h → mB ≤ h; χ = wAt/total).

## 3. Formal scope table (summary; full table `CURRENT_STATUS_CROSSWALK.md`)
| Statement | Finite (integers/rational weights) | Real parameters / limits |
|---|---|---|
| L1, P2, L2, T1, T1-M, Cor. P0, P3 | Lean, archive-checked | ORDINARY polynomial/real-weight extension |
| T2(a) exact law on G, T2(b)(c) finite TV bounds, T3 exact mean, prop:finite | Lean | limits and Θ(1/m) ORDINARY |
| T4 integer moments, class expansions | Lean | real s, limits ORDINARY |
| T5 patterns, decomposition, A2, maximisers, dominant keys/mass, setting | Lean | (a)(b)(c) limits and constants ORDINARY |
| P5′ | same lemmas (arbitrary weights) | ORDINARY; separate; human review required |
| scheme (modular one-bit Regev), sampler product space | Lean (finite model) | real sampler: assumption |
| certificates (180) | computation, trusted base delimited | F08/F09 OPEN |

## 4. Candidate novelty matrix (to be checked by a human and a literature audit)
"Standard" = textbook machinery; "model-specific" = statements about this particular conditioned object. No item is claimed
new. Sources read are those in `phase30_closure/deliverables/SCIENTIFIC_NOVELTY_MATRIX_UPDATED.md` (read 2026-12-07/08:
Regev J. ACM 2009 §5; Peikert's survey §§4.2.3, 5.2.1; Barbosa et al. CCS 2025 §§2.1, 3.2, 4.2, 5.1–5.4, 6; Bindel–Schanck
PQCrypto 2020 §§2–6; Hövelmanns–Hülsing–Majenz ASIACRYPT 2022 §6.1). **No new literature was read in 30.29.**

| Ingredient | Type | Comment |
|---|---|---|
| step form of the decoder, residue table α± | standard (bookkeeping of Regev's decision rule) | exact ties are bookkeeping |
| noise identity, modular reduction | standard | Regev §5 |
| finite convolution / generating functions (Cor. P0, prop:H, L2) | standard | elementary |
| binomial and multinomial tail asymptotics, C(m,Δ) ratios | standard | elementary |
| TV bound by a mixture/event argument | standard technique | applied to a moving-atom law |
| non-uniform integrability ⇒ limit of means ≠ mean of limit | standard mechanism (e.g. Billingsley, *Probability and Measure*, uniform integrability theorem; cited via a secondary source, not re-read) | |
| conditional law of the scaled per-key DFR given D, exact on G, rate Θ(1/m) | **model-specific** | weak-key literature discusses key-dependent failures qualitatively (D'Anvers et al. PKC 2019 — full text not accessed) |
| mean mismatch ratio R^Δ, R = (2−2ρp)/(2−p−ρp) | **model-specific** (explicit instance of the standard mechanism) | |
| moment threshold s = B with explicit constant Σ Δ!/((Δ−kB)!(k!)^B)λ^{kB} | **model-specific; strongest candidate** | none found in the sources read; not confirmed |
| P5′ weaker support | model-specific, AI-derived | separate, needs human check |

## 5. Unresolved comparisons, access gaps, and targeted questions for an independent literature audit
**Access gaps.** Stehlé, ePrint 2026/3104: full text not accessible (abstract only). D'Anvers, Guo, Johansson, Nilsson,
Vercauteren, Verbauwhede, PKC 2019: full text failed to load here (server error); only passages relayed by the ChatGPT audit.
Majenz–Sisinni ePrint 2024/835 and 2025/1997; Cam ePrint 2026/2751: abstracts only.

**Questions.**
1. Is the law of a key-indexed failure probability *conditional on being nonzero*, near the perfect-correctness boundary,
   studied in the weak-key / failure-boosting literature (D'Anvers et al.; Bindel–Schanck; Hövelmanns et al.)?
2. Are endpoint (upper-tail) asymptotics of sums of bounded i.i.d. lattice variables with a moving threshold mB − Δ, and the
   resulting conditional moments, known in probability (large-deviation local limit at the boundary of the support)?
3. Is the moment threshold "conditional moments converge iff s < B" (with the explicit s = B constant) a known example
   of failure of uniform integrability?
4. Does Stehlé 2026/3104 treat per-key or conditional failure distributions?
**Keywords.** "per-key decryption failure probability", "weak keys LWE decryption failure distribution", "conditional
failure probability given failure", "boundary of support local limit theorem lattice", "extreme upper tail bounded i.i.d.
sum moving threshold", "uniform integrability counterexample conditional moments", "failure boosting key-dependent".
**Not claimed:** absence of prior art. No publication identifiers are introduced beyond those in the manuscript's bibliography and
in the 30.19 source table of `SCIENTIFIC_NOVELTY_MATRIX_UPDATED.md`.
