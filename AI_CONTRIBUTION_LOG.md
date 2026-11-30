# AI CONTRIBUTION LOG

AI system: Claude (Anthropic), used via claude.ai in a cloud sandbox, 2026-11-29 to 2026-11-30.
Purpose of this log: to separate clearly what the author did, what came from others, and what the AI produced,
so that no AI work is attributed to the author (rule 15 of the brief).

## 1. Ideas of the author (Mykyta Uzkykh)
- The project itself, as a continuation of MATHCRYPT 6.0; the full research brief (phases 0–12, rules, priorities).
- Decisions: checkpoint on 2026-11-29; approval to continue on 2026-11-30 ("do everything to the end"), which was
  interpreted as approving the recommended options (main direction C+A with B secondary; Regev's scheme; H0–H6 unchanged).

## 2. Recommendations of external researchers
- Eight directions suggested informally in private correspondence by a researcher in lattice cryptography (brief §2;
  his message itself was partly AI-assisted). Name withheld pending permission. He is not a co-author, supervisor or
  reviewer, and has not endorsed the work.

## 3. Code created by the AI (all of it)
`src/` (11 modules), `reference/`, `tests/` (76 tests), `experiments/` (runner, analysis, diagnostic D1, report
tables), `figures/make_figures.py`, `tools/` (coverage, mutation testing, reproduction check), `dashboard/`
(bilingual laboratory), `manuscript/make_tables.py`, `literature/build_bibliography.py`, the feasibility pilot.

## 4. Mathematical results proposed by the AI
- Lemma 3.3 (exact decoding region, asymmetry for odd q), Theorem 3.5 (threshold ⌊(q−2)/4⌋), Theorem 3.6 (exact
  formula), Lemma 3.8 (kurt(r·e) = 2·kurt(e)), Lemmas 3.9–3.10 (error bounds), Proposition 3.11 (IS weights).
  These are elementary or standard; the AI does not claim they are new.
- The choice of research gap, hypotheses H0–H6 (including their flawed wording — see Amendment H-A1), the
  experiment grid and the statistical design.

## 5. Results of automatic computation (run by the AI)
Feasibility pilot; E1–E10; diagnostic D1; analysis (verdicts in `reports/HYPOTHESIS_RESULTS.md`); figures;
coverage 96.5 %; mutation score 0.80 → 1.00; reproduction check (E4, E7, E9 bit-identical).

## 6. Text written by the AI
All Markdown documents, the manuscript (LaTeX/PDF/DOCX/MD), READMEs (EN/UK), dashboard texts (UK/EN), the author
guides (UK/EN) including the 50 jury questions, the audit documents.

## 7. Literature work by the AI
~45 web searches/fetches; 51 sources recorded with verification levels; summaries based mostly on abstracts.

## 8. Independent verification by the author
**None yet.** (To be filled in by the author: what was checked, how, when, and the result.)

| Date | What the author checked | Method | Result |
|---|---|---|---|
| | | | |

## 9. Claims that still require human verification
1. All proofs in `theory/THEOREMS_AND_PROOFS.md` (machine-checked numerically, not by a human).
2. Every literature summary and the novelty assessment (full texts not read).
3. All numbers in the manuscript (generated from data, but the pipeline itself is AI-written).
4. The interpretation of hypothesis verdicts (especially H1, H4, H5 wording issues).
5. ML-KEM statements (q = 3329 facts were computed; FIPS 203 was not read in full by the AI either).
6. Ukrainian texts (machine-written; a native check is advisable).
