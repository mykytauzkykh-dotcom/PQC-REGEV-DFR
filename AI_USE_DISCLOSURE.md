# AI use disclosure

**System:** Claude (Anthropic), used as an AI assistant through Claude's agent environment, in sessions from
29 November to 1 December 2026. The AI is a tool and is **not** an author.

## What the AI did
* Literature search, retrieval and summaries (Phases 1 and 14), including the access-status records.
* All mathematical derivations, proofs and counterexample searches as written in `theory/` and `phase13_17/math/`.
* All source code (`src/`, `reference/`, `INDEPENDENT_REFERENCE_IMPLEMENTATION/`, `experiments/`, `tools/`, `dashboard/`),
  all tests, the mutation tests and the coverage measurement.
* Running every experiment, the reproduction runs, the certification runs and the statistical analysis.
* All figures, tables, the manuscript (original and revised), the author guides (UK/EN) and all reports.
* The internal "audits", including the response to the external audit. These are self-checks by the same system that
  produced the work; they are **not** independent review.

## What the author did (as recorded in the conversation)
* Defined the project and its rules (no fabrication, no publishing, no contact with researchers, preservation of data,
  AI disclosure), approved the research direction and the frozen protocol, and asked for the external-audit remediation.
* Relayed the external audit findings (P13-01 … P13-14) to the AI. (Who wrote that audit is not recorded in the project.)
* Everything else listed in `AUTHOR_CONTRIBUTION_CHECKLIST.md` is still **to be done by the author**.

## What has NOT happened
* No independent human expert has reviewed any proof, code path or result.
* No formal verification (Lean, Coq, Isabelle, EasyCrypt) exists for any statement.
* Nothing has been published, deposited (Zenodo), submitted (ePrint, journals) or sent to anyone.

## Suggested disclosure text for a submission (to be adapted and approved by the author)
> "An AI assistant (Claude, Anthropic) was used extensively in this work: for literature search and summarisation,
> for drafting proofs, for writing all code and tests, for running the experiments and the statistical analysis, and
> for drafting the text. The author defined the research question and the protocol, [describe what the author
> personally verified], and takes full responsibility for the content. The AI system is not an author."

The bracketed part must describe only checks the author has actually carried out.
