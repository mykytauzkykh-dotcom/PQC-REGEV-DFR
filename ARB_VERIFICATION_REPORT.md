# Arb verification report (Phase 19)

**Status: NOT PERFORMED.** `python-flint` (which provides Arb ball arithmetic) is not installed in this workspace, and
package installation is disabled (no network access for the shell). No Arb computation was run, and no statement in this
project is claimed to be verified with Arb.

What was done instead: two independent rigorous routes implemented in plain Python (exact `Fraction` arithmetic; integer
interval arithmetic with directed decimal brackets), cross-checked against each other
(`tests/test_phase18_regressions.py::test_interval_route_vs_pure_fraction_route_gaussian`).

How the author can run an Arb check (suggested, not executed): `pip install python-flint`; for each configuration build the per-term
pmf as `arb` balls (exact rationals for CBD/uniform; `arb.exp` for Gaussian weights with the exact float σ), compute the m-th power
by repeated `acb_poly`/`arb_poly` multiplication, and evaluate DFR = Σ P(S = s) f(s); compare the resulting ball with
`CERTIFIED_DFR_RESULTS.json`. This should be done by a human or recorded with its output before being cited.
