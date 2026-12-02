# AI use and authorship disclosure (Phases 0–29)

Supplements `AI_USE_DISCLOSURE.md` and `AI_USE_AND_AUTHORSHIP_RECORD.md` (unchanged).

## Who did what
| Actor | Work | Evidence |
|---|---|---|
| Mykyta Uzkykh (human author) | Wrote/relayed the task descriptions and project rules for every phase (Russian/Ukrainian prompts); chose the topic; relayed external audit points. | prompts preserved in the conversation; not stored as files authored by him |
| Claude (Anthropic), AI system | Literature search and summaries; all definitions, lemmas, proofs; all code (`src/`, experiments, reference implementations, tests); all experiments and numerical certificates; statistical analysis; tables and figures; every manuscript draft (tex/pdf/docx); learning materials; this disclosure. | git history (every commit carries a Claude co-author line) |
| ChatGPT (OpenAI), AI system | Audit points labelled as ChatGPT output by the author (Phase 18 request). | `PHASE18_AUDIT_RESPONSE.md` |
| Human experts | **None so far.** No human has reviewed proofs, code or data. | — |

## Verified by the author vs not yet verified
Nothing is recorded as verified by the author. `AUTHOR_CONTRIBUTION_CHECKLIST.md` lists the items; an item counts as author-verified only
when the author ticks it with a date and a short note in his own words. Until then the work is an AI-generated computational study
initiated and directed by the author.

## Data integrity
All numbers in the manuscript come from code in the repository and are reproducible (`reproduce_all.py`, `EXPERIMENT_REPRODUCIBILITY_MATRIX.csv`).
No values, sources, DOIs or experiments were invented. Earlier errors (P18-01…P18-N2, Phase-22 `_widen`, Phase-24 remark) were found
by the AI's own checks and are documented, not hidden.

## What this means for publication
The text must not be rewritten to conceal its AI origin. Any submission needs (a) the author's own verification of the results he
presents, (b) a disclosure at least as detailed as the one in the manuscript, (c) compliance with the venue's policy
(`PUBLICATION_POLICY_MATRIX.md`). The AI is not and cannot be an author.
