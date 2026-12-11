# Boundary-Layer Asymptotics of Key-Dependent Decryption Failure Probabilities in Regev LWE

Mykyta Uzkykh · ORCID 0009-0001-7704-8083 · 11 December 2026

**Preprint release v1.0 (not peer reviewed).** The PDF is the exact consolidated review manuscript prepared on 11 December 2026. The label “review draft” in the PDF identifies its source; this release accompanies it without altering mathematical content.

The main candidate contribution is a model-specific critical moment order equal to the maximum bounded noise amplitude B, as well as explicit conditional limit laws, total-variation convergence rates, mean mismatch and asymptotic moment constants. The phenomenon of non-uniform integrability itself is standard; worldwide priority has not been established.

## Files
- PQC_PREPRINT_v1.0.pdf — consolidated manuscript; corresponding TeX accompanies it.
- PQC_RESEARCH_SOURCE_v1.0.zip — complete tracked research tree from editorial commit 6cb830192d975d8e6e1aef6331240367eebcd065, with the consolidated PDF and this release note added. Earlier manuscripts and logs are historical records; the consolidated manuscript supersedes them.
- PHASE30_29_AUDIT_PACKAGE.zip — original frozen finite-model audit package with Git bundle, original tree and evidence.
- PHASE30_29_INDEPENDENT_AUDIT.zip — independent AI audit and exact rational test oracle.
- PQC_CONSOLIDATED_REVIEW_PACKAGE.zip — editorial review materials, source and literature comparison.
- SHA256SUMS.txt — release file checksums.

## Reproduction and scope
Frozen research commit: a3969442c196855324828853bed9cf3b0ee60b23.
Manifest SHA-256: f105eefba419f8217005718b32f983e6d8a60ed926f389a7bfad4f0e31775b4d (60 entries).
Run from the extracted source root: `sha256sum -c phase30_lean/acceptance/ACCEPTANCE_MANIFEST.sha256`.
For Lean 4.15.0: `cd phase30_lean && ./scripts/check.sh`; see phase30_lean/README.md for Gate D and controls.

The archived Lean checks cover finite rational identities/inequalities and integer-order moment building blocks. The real extensions, real powers and limits have ordinary proofs only. Tests are not proofs. No independent human peer review, deployed-scheme correctness or security claim is made; formalization of real analysis and the implementation/sampler correspondence remain open.

## Author and AI disclosure
The author reported on 11 December 2026 that he checked the calculations and obtained consistent results, and requested public release. This is not a claim that all proofs were independently checked or that H0–H5 was completed. Claude and ChatGPT substantially contributed to derivations, theorem formulations, proofs, Lean formalization, code, audits, literature comparison and manuscript preparation. See the manuscript's full AI declaration and archived contribution log. The author is responsible for the work.

Licensing: see LICENSE and LICENSES.md in the source. Do not infer a license grant for material for which the author has not confirmed the terms.
