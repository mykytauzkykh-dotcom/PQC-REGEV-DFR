# SCIENTIFIC_NOVELTY_MATRIX — Phase 30 (30.14)

(The Phase 29 file of the same name at the repository root is kept unchanged.)

Statuses: **K** known · **DC** direct consequence of known results · **IG** independent generalisation ·
**PO** potentially original (not found in the search; elementary) · **ID** insufficient data.
"Not found" refers to the limited search in LITERATURE_REVIEW.md (abstracts + HHM22 Def. 5; no full texts of
DGJ+19, BS20, DB22; Riepel's recommendations unknown). No priority is claimed.

| Result | Closest prior work (where) | Relation | Status |
|---|---|---|---|
| L1 step form of f | Phase 29.3 Lemma 2 (decoding region), Thm 4 | Rewriting of the decoding region near the threshold | DC |
| L2 per-key representation | Phase 29.3 Thm 5, Lemma 7 | Restriction of the exact formula to \|S\| ≤ h | DC |
| T1 Pr[DFR(e)>0] exact | Phase 29.3 zero condition (after Prop. 9) gives sufficiency; DGJ+19 weak keys (qualitative) | Adds necessity, the asymmetric threshold L₋ and the binomial-tail formula | PO (elementary) |
| T2 conditional limit law + Θ(1/m) TV rate | DGJ+19 weak-key model (qualitative; PKC 2019, LNCS 11443, pp. 565–598); nothing quantitative found | New object: law of DFR(e)/ρ^L given DFR(e)>0 at the boundary | PO |
| T3 limit of conditional mean ≠ mean of limit law | Textbook: convergence in law does not give convergence of means without uniform integrability | Mechanism is textbook; occurrence and constants here are specific | PO (instance of a known mechanism) |
| P6 / C7 finite-m bounds, growing Δ | — | Routine ratio bounds | PO (routine) |
| T4 higher-moment asymptotics (ternary) | HHM22 Def. 5 (Sect. 6.1, p. 33 of arXiv 2203.10182): σ²_δik, variance of a randomness-indexed failure probability; MS24 mean/variance characterisation | Different object (key-indexed), explicit asymptotics | PO |
| T5 moment threshold s = B; mean mismatch only for B = 1 | — | Generalisation of T3/T4 to bounded symmetric laws | PO |
| Reproduction of ChatGPT's 48 configurations / 27,126 checks | — | Inputs unavailable | ID |
| Comparison with ChatGPT's stated theorems | — | Inputs unavailable | ID |

## Assessment
* Everything is **elementary** (binomial/trinomial combinatorics and uniform-integrability bookkeeping). An expert
  would likely regard T1 as an exercise and T2–T5 as a careful but routine boundary-case analysis.
* The most distinctive items are T3 (an explicit closed-form example in which the limit of the conditional means of
  the per-key DFR differs from the mean of the limit law, by the factor R^Δ) and T5 (the threshold s = B separating
  convergent, mismatched and divergent moments). Their **cryptographic relevance is limited** to toy parameters
  near the perfect-correctness boundary.
* Novelty cannot be confirmed without (i) a full-text check of the weak-key literature, (ii) the Riepel
  recommendations, and (iii) review by a probabilist or a lattice cryptographer.
