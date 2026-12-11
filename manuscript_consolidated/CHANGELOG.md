# Consolidated manuscript — editorial change ledger (11 December 2026)
This is not a new numbered research or Lean phase. The base is accepted commit a3969442c196855324828853bed9cf3b0ee60b23, anchor f105eefba419f8217005718b32f983e6d8a60ed926f389a7bfad4f0e31775b4d. The new local branch contains only a new manuscript_consolidated/ directory; the accepted source files, Lean modules, old branch and manifest are preserved.

Source: phase30_closure/deliverables/RESEARCH_MANUSCRIPT_REVISED.tex (revision 3; all theorem labels preserved). Errata numbering below is from phase30_lean/RESEARCH_HANDOFF.md; the older separately numbered E1/E2 from ERRATA_ACCEPTANCE_AUDIT.md are also applied (T1-M inclusion-exclusion and convergence wording).

| Item | New manuscript location | Implementation |
|---|---|---|
| E1 | Theorem 15 (T5) | mB<=h and mB<L+L_- explicit; eventual proof q∈{4L−2,...,4L+1} |
| E2 | Theorem 15 proof | floor equality iff u<=d mod B; precise critical maximisers; original counterexample retained |
| E3 | Lemma 2 | distinguish conditional, unsymmetrised average, and symmetric average |
| E4 | Theorem 14 proof | mirror α_-=0 leading coefficient, i=1 zero remainder |
| E5 | §3.1 | full modular key, encryption, decryption, dimensions and cancellation |
| E6 | §3.1 and §5 | ideal product law, rational normalisation; real sampler not established |
| E7 | Theorem 4 | explicit disjointness assumption and q=8 overlap counterexample retained |
| E8 | §5, abstract, scope table, limitations | differentiate finite rational kernel checks, integer-order core, ordinary real arguments and tests |
| 30.21 E1 | Theorem 6 (T1-M) | inclusion-exclusion without no-wrap; size formula still requires sufficient no-wrap assumption |
| 30.21 E2 | Remark 18 | law convergence only, no almost-sure/pointwise assertion |
| 30.29 audit (A,s) | §3.1 and SCHEME_BRIDGE_EDITORIAL.md | secret never called public |
| 30.29 audit q=9 | AUTHOR_LEARNING_PACKET_UK_CORRECTED.md | mB=5>h=4; actual subset sums in [-3,2]; exact 8/243 |
| 30.29 audit moving atoms | §5 and REAL_BRIDGE_EDITORIAL.md | T2(a) branch atoms matched explicitly; TV via mixture/event, no continuity assertion for moving-atom law |
| 30.28 normalisation erratum | §3.1 | χ(v)=w(v)/T, T>0 |
| Growing deficit | Corollary 13 | eventual no-wrap and branch disjointness; convergence of conditional tail to zero |

Other editorial clarifications: standalone decoder notation, explicit product law, distinction between worst-case threshold and sparse law positivity, finite lower bound with its hypotheses and Markov scope, Cauchy-product proof of Corollary 7, both branches of Proposition 8, explicit T5 constants and mirror exponent comparison. These are ordinary arguments from the accepted model and are not new Lean claims. The unproved numerical conjecture about a TV leading constant was removed; the proved order Θ(1/m) remains. The earlier sparse-law failed tests and follow-up remain disclosed as historical computational evidence, not a proof. The candidate novelty section is narrowed in light of new literature and AI contribution disclosure is expanded. Bibliography remains embedded in the standalone TeX; REFERENCES.bib provides machine-readable copies of the entries.

No human-review completion, priority, security, real Lean or implementation claims added. Original Lean checks are archived; the present work validates the editorial deliverables and source integrity, not a new Lean build. No public action taken.
