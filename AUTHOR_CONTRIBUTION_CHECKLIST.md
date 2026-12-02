# Author contribution checklist (to be completed by Mykyta Uzkykh personally)

Tick an item only after doing it yourself, without AI help, and write the date. Unticked items must not be described
as done in any submission, cover letter or presentation.

## A. Understanding (needed before any submission)
- [ ] Re-derive Lemma 3.3 (decoding region) and the residue-class table for q mod 4 on paper. Date: ____
- [ ] Re-derive Theorem 3.5 (threshold) and explain why the converse needs the support assumption; check the {−4,0,4}, q = 4 example by hand. Date: ____
- [ ] Re-derive Theorem 3.6 (exact DFR formula) and Lemma 7 (per-key structure). Date: ____
- [ ] Explain the float error recurrence and why the old bound was wrong (P13-01/07). Date: ____
- [ ] Explain the difference between the hybrid, CC1 and CC2 saddlepoint variants. Date: ____
- [ ] Explain Wilson, Clopper–Pearson, the zero-failure bound and Holm's procedure. Date: ____
- [ ] Explain why the E3b rejection is treated as a false alarm, and why that cannot be proven. Date: ____

## B. Verification you can do yourself
- [ ] Run `make test` and record the result. Date: ____
- [ ] Run `python3 -m pytest -q INDEPENDENT_REFERENCE_IMPLEMENTATION`. Date: ____
- [ ] Reproduce at least E2 and E5: `MCPQC_DATA_DIR=my_repro python3 -m experiments.run E2 E5` and `python3 tools/compare_reproduction.py my_repro`. Date: ____
- [ ] Compute one exact DFR by hand or with your own short program (e.g. CBD(1), m = 4, q = 7) and compare. Date: ____
- [ ] Open the dashboard and check that each number shown in "Real results" matches `data/processed/`. Date: ____

## C. Literature (the AI could not read these in full)
- [ ] CK2026 (Yavas, Chen, Kadlec; Mach. Learn.: Sci. Technol. 7(1), 2026) — decide whether it overlaps with E5. Date: ____
- [ ] WWJ2024 (IET Inf. Secur. 2024) — compare with our certified computation. Date: ____
- [ ] Zhou2026, Xiao2026, Cam2026 (ePrint 2026/1350, 2026/2250, 2026/2751). Date: ____
- [ ] Butler (2007) §1.2 and Daniels (1987) for the continuity corrections. Date: ____

## D. Decisions only the author can make
- [ ] Whether to name the researcher mentioned in the acknowledgements (only with his written permission).
- [ ] Choice of licence (code MIT, text/data CC BY 4.0 proposed).
- [ ] Whether and where to deposit (Zenodo) or submit (ePrint, a journal) — see `PUBLICATION_READINESS_REPORT.md`.
- [ ] Final AI-use disclosure wording (template in `AI_USE_DISCLOSURE.md`).
- [ ] Ask a qualified human (teacher, university researcher) to review the proofs and the code before submission.

## E. What may be claimed as your personal contribution today
Only: conceptualisation of the project, setting of the rules, approval of the protocol and research direction, and
commissioning the audit remediation. Everything in A–C becomes yours only after you have done it.

## F. Phase 22 learning package (added 2026-12-01)
- [ ] Study `AUTHOR_LEARNING_GUIDE_UK.md` sections 1–10. Date: ____
- [ ] Theory questions A1–A20 answered in writing without AI. Date: ____
- [ ] Mathematical problems B1–B15 solved. Date: ____
- [ ] Programming tasks C1–C10 done (own code, no AI). Date: ____
- [ ] Mini-experiments D1–D5 run and written up. Date: ____
- [ ] Counterexample tasks E1–E5 done. Date: ____
- [ ] Own proofs (section Д) written and checked by a named human (with permission). Date / reviewer: ____
- [ ] Run `python reproduce_all.py --quick` on own computer (Windows or Linux) and keep the output. Date: ____

## G. Фази 24–29 (додано 2026-12-02; жоден пункт не позначено — автор позначає сам, з датою і коментарем)
- [ ] Перевірив(ла) контрприклад до примітки після теореми 4 (q = 5) вручну.
- [ ] Перевірив(ла) загальне доведення включення у твердженні 11.
- [ ] Запустив(ла) `python reproduce_all.py --quick` на власному комп'ютері; результат: ______
- [ ] Прочитав(ла) повністю принаймні одну з найближчих статей (назва: ______).
- [ ] Розв'язав(ла) задачі 56–65 самостійно.
- [ ] Відповів(ла) усно на ≥ 30 питань з `AUTHOR_ORAL_DEFENCE_QUESTIONS_UK.md` перед людиною-наставником.
- [ ] Прочитав(ла) `AI_USE_AND_AUTHORSHIP_DISCLOSURE.md` і погоджуюся з описом розподілу роботи.
- [ ] Обговорив(ла) рукопис із людиною-експертом (хто: ______, коли: ______).

Станом на 2026-12-02 жоден пункт розділів A–G не позначено; автор не оголошується підготовленим.
