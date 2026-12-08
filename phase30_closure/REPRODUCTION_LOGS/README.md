# REPRODUCTION_LOGS — Phase 30 closure, 2026-12-08

Each step has `<step>.cmd` (command), `.out`, `.err`, `.exit` ("exit <code> seconds <n>"). Environment: `00_environment.txt`.
Runners: `phase30_closure/run_all_closure.sh` (steps 01–11), `run_tail_steps.sh` (10b, 11 after step 10 was cancelled),
`run_chatgpt_suites.sh <unpacked inputs>` (20–24, on fresh copies, with `sha_before` manifest checks). Step 10c was run by a
one-line Python wrapper (same file conventions). `rerun_*.json` are the result files of steps 01 and 11; the tracked baseline
copies in `phase30/` were restored afterwards (git status clean apart from `phase30_closure/`).

Steps: 01 Claude baseline verifier · 02 pytest · 03 ChatGPT verify_boundary · 04 ChatGPT check_T5_leading · 05 ChatGPT
check_exact_certificates · 06 Claude verify_closure (exit 1: R7, 2 failures, criterion unchanged) · 07 R7 follow-up · 08 Arb/MPFR
recertification · 09 negative control · 10 zero mass (cancelled) · 10b attempts 1 (cancelled) and 2 (exit 1, input error) · 10c zero
mass (exit 0) · 11 mutation · 20–24 ChatGPT suites (23: results identical apart from the mpmath version string, see 23_*.diffnote).
Prior-session logs (2026-12-07): `../PRIOR_SESSION_LOGS_2026-12-07/`.
