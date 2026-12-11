# Boundary-Layer Asymptotics of Key-Dependent Decryption Failure Probabilities in Regev LWE

**Mykyta Uzkykh** ·[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25099682.svg)](https://doi.org/10.5281/zenodo.25099682) [ORCID](https://orcid.org/0009-0001-7704-8083) · Preprint v1.0 (11 December 2026) · Not peer reviewed.

This research concerns the distribution of full-key decryption failure probabilities in an idealized bounded-noise, one-bit Regev LWE model near the perfect-correctness boundary. The candidate mathematical contributions include an exact positivity criterion, an explicit conditional limit law, a mean mismatch factor, and a model-specific critical moment order equal to the noise bound, with explicit asymptotic constants. Neither worldwide priority nor deployed-scheme security is claimed.

## Start here
- [Consolidated manuscript (PDF)](manuscript_consolidated/PQC_PREPRINT_v1.0.pdf) and [LaTeX source](manuscript_consolidated/PQC_CONSOLIDATED_MANUSCRIPT.tex).
- [Literature comparison](manuscript_consolidated/LITERATURE_COMPARISON.md).
- [Frozen finite-model status](phase30_lean/README.md) and [independent AI audit](publication/PHASE30_29_FINAL_ACCEPTANCE_AUDIT.md).
- [Historical project README](HISTORICAL_README_PHASE30_29.md). Earlier manuscript versions and logs remain historical; the consolidated manuscript supersedes them.

## Reproducibility
Accepted research commit: `a3969442c196855324828853bed9cf3b0ee60b23` (tag `phase30.29-frozen`).
Editorial consolidation: `6cb830192d975d8e6e1aef6331240367eebcd065`.
Manifest SHA-256: `f105eefba419f8217005718b32f983e6d8a60ed926f389a7bfad4f0e31775b4d` (60 entries).

From repository root:
```bash
sha256sum -c phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256
cd phase30_lean
./scripts/check.sh
```
The Lean project uses Lean 4.15.0. See its README for the exact required toolchain, archived checks and Gate D. The release preparation verified all 60 manifest entries; it did not rerun the Lean kernel because the compiler was unavailable.

## Scope and disclosure
Archived Lean checks cover finite rational statements and integer-order moment building blocks; real extensions, real powers and limits have ordinary proofs only. The actual random sampler/implementation correspondence, F08/F09 and independent human peer review remain open. Computational oracles are tests, not proofs. Not intended for production cryptography.

The author reported on 11 December 2026 that he checked the calculations and obtained consistent results, and authorized public release. This does not constitute an independent review of all proofs. Claude and ChatGPT substantially contributed to mathematical derivation, proof development, Lean formalization, software, audits, literature comparison and manuscript drafting. The manuscript contains the detailed declaration. The author is responsible for the work.

See [LICENSE](LICENSE) and [LICENSING proposal](LICENSES.md); this publication preparation does not impose any new license grant.
