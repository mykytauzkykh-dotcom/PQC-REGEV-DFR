# For a reviewing mathematician or cryptographer

**What this is.** A small study of decryption failures in Regev's one-bit LWE encryption at *toy* (insecure) parameters,
using exact rational / certified computation as ground truth for approximations. Author: Mykyta Uzkykh (student researcher,
Kharkiv). **The work, including all code, proofs and text, was produced with extensive AI assistance (Claude, Anthropic) and
has not yet been checked by any human expert.** It makes no claim about ML-KEM or any deployed system. This package has not
been sent to anyone by the AI; the author decides whether and to whom to send it.

**Contents.** `MANUSCRIPT.pdf` (AI-assisted working draft), `KEY_PROOFS.md`, `POTENTIAL_NOVELTY.md`, `OPEN_QUESTIONS.md`,
`QUESTIONS_FOR_REVIEWER.md`, `code/` (minimal reproducible code: exact DFR, per-key law, certified intervals, tests).

**Five-minute check.** `cd code && python -m pytest -q` (Python ≥ 3.11, numpy, scipy).
