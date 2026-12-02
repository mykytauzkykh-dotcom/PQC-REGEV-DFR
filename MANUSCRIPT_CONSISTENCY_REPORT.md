# Manuscript consistency report (Phase 28)

Files: `REVISED_MANUSCRIPT_PHASE29.tex` (+ `manuscript/derivations_phase29.tex`, `references_phase29.bib`), `.pdf` (12 pages,
latexmk, no undefined references or citations), `.docx` (pandoc 3 with citeproc and `--number-sections`).

## Content changes relative to Phase 23 (only confirmed results)
1. Remark after Theorem 4: "±(M*+1)" → "+(M*+1); −(M*+1) only for q ≢ 1 (mod 4)", with the counterexample (Phase 24).
2. Ties → 0 check range: "10⁴" → "4000" (inconsistency).
3. Lemma 6: hypothesis E χ = 0, σ > 0 (was "symmetric").
4. Proposition 10: finite support; symmetry shown necessary.
5. Proposition 11: "checked residue class by residue class" → general two-line proof.
6. Per-key: zero median stated as exact (Phase 27).
7. Phase-21 grid: 174 configurations, two Gaussian rows evaluated after a documented fix (not added to Table q4, which is unchanged).
8. E3b: wording softened (type-I error possible, sampler defect not excluded).
9. Verification, limitations, AI disclosure, author contributions rewritten (no action attributed to the author that is not recorded).

## PDF ↔ DOCX checks
| Check | Result |
|---|---|
| Math objects in DOCX | 532 OMML objects (Phase 23: 496); 0 raw `$` and 0 backslashes left in DOCX text |
| Greek letters / indices | θ, μ, σ, χ, η, ε present in DOCX math; subscripts (a₀, b₀, C₀) and superscripts (10^(−358.2)) preserved |
| Theorem numbering | identical (Definition 1 … Proposition 11) |
| Section numbering | identical after `--number-sections` (first build lacked it — fixed) |
| Tables | 6 tables in both |
| Title, author, affiliation, ORCID, draft notice | present in both |
| Citation style | **differs**: PDF numeric ([12]), DOCX author–year (citeproc default; no numeric CSL file available offline). Content of references identical. |
| Numbers in text | compared by extraction: differences only from superscript rendering (10^{17.6} vs 10^(17.6)), page numbers, and DOIs printed only in the DOCX bibliography |

## Known remaining issues
* Table q4 still reports 174 "certified configurations" from Phase 21 and does not include the two newly evaluated rows (they are in
  `PHASE27_SADDLEPOINT_FIX.csv`).
* Figures were not regenerated in Phase 29 (unchanged data).
* The DOCX has not been opened in Microsoft Word; checks are structural (XML) and via pandoc round-trip.
