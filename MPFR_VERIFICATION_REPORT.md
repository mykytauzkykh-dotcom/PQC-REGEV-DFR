# MPFR verification report (Phase 19)

**Status: NOT PERFORMED.** `gmpy2` (MPFR bindings) is not installed and cannot be installed here (no network). Python's
`decimal` module with explicit ROUND_FLOOR / ROUND_CEILING contexts was used as the directed-rounding arithmetic instead
(assumption A4 in `CERTIFICATION_ASSUMPTIONS.md`); it is a different library from MPFR and is not presented as an MPFR check.
No high-precision non-interval computation (e.g. mpmath at high precision) is presented as certification.

Suggested independent check for the author or a reviewer: reproduce the Gaussian brackets of `src/certified.dgauss_bracket` with
`gmpy2` contexts `RoundDown` / `RoundUp` (exp via `gmpy2.exp` in both modes), and the float-route bound by re-evaluating the
convolution of a few configurations in MPFR at 200 bits with both roundings.
