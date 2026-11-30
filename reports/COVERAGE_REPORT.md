# COVERAGE REPORT

Statement coverage of `src/` by `tests/` (measured with `sys.monitoring`, `tools/line_coverage.py`;
coverage.py was not available). Coverage is one indicator only; it does not show that assertions are strong —
see the mutation-testing results in VERIFICATION_REPORT.md.

**Total: 586/607 statements = 96.5%** (pytest exit code 0)

| file | statements | covered | % | missing lines |
|---|---|---|---|---|
| src/__init__.py | 2 | 2 | 100.0 |  |
| src/analytical_bounds.py | 82 | 74 | 90.2 | 62, 65, 71, 89, 99, 101, 106, 140 |
| src/exact_probability.py | 115 | 115 | 100.0 |  |
| src/lattice_geometry.py | 16 | 16 | 100.0 |  |
| src/lwe.py | 67 | 65 | 97.0 | 70, 84 |
| src/modular_arithmetic.py | 43 | 39 | 90.7 | 41, 47, 53, 62 |
| src/monte_carlo.py | 31 | 31 | 100.0 |  |
| src/noise_distributions.py | 73 | 68 | 93.2 | 48, 74, 93, 133, 160 |
| src/ntt.py | 80 | 78 | 97.5 | 31, 92 |
| src/polynomial_arithmetic.py | 32 | 32 | 100.0 |  |
| src/rare_event.py | 39 | 39 | 100.0 |  |
| src/statistics.py | 27 | 27 | 100.0 |  |
