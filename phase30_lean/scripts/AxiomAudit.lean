/-
Phase 30.23 environment-based acceptance auditor (Claude's implementation of the method described in
PHASE30_22_ACCEPTANCE_AUDIT.md: module provenance + ConstantInfo + Lean.CollectAxioms; the auditor's own file
PHASE30_ENV_AXIOM_AUDIT.lean was not available to Claude).

Run:  lake env lean --run scripts/AxiomAudit.lean
Exit code 0 only if ALL of the following hold, otherwise 1:
  * compiler is Lean 4.15.0, githash 11651562caae0a0b3973811508db2ab8903d3854;
  * the set of `.lean` files under Phase30Formal/ equals the registered module manifest below, and every one of them is
    imported by `Phase30Formal` (a new or forgotten module cannot escape the audit);
  * every SAFE constant whose defining module is a project module (theorems incl. private/attributed/indented ones,
    definitions, equation lemmas and other elaborator-generated declarations) depends only on the axioms propext,
    Classical.choice, Quot.sound, and is not an axiom, opaque, `extern` or `implemented_by`;
  * every UNSAFE project constant is a code-generator auxiliary (`compilerAux`); any other unsafe declaration fails;
  * every main theorem listed below is present as a theorem declaration.
The list of all checked constants with their kind, provenance and axioms is printed.
-/
import Lean
open Lean

def expectedGithash : String := "11651562caae0a0b3973811508db2ab8903d3854"
def expectedVersion : String := "4.15.0"
def allowedAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

def projectModules : List Name :=
  [`Phase30Formal, `Phase30Formal.Defs, `Phase30Formal.Step, `Phase30Formal.Masks, `Phase30Formal.T1M,
   `Phase30Formal.Bridge, `Phase30Formal.InclusionExclusion, `Phase30Formal.Threshold, `Phase30Formal.ExactP0,
   `Phase30Formal.Rational, `Phase30Formal.Cor7]

def mainTheorems : List Name :=
  [`Phase30.step_form, `Phase30.T1M_core, `Phase30.T1M, `Phase30.T1M_small_entries, `Phase30.T1M_small,
   `Phase30.counterexample_q4, `Phase30.inclusion_exclusion, `Phase30.threshold_zero, `Phase30.threshold_attained,
   `Phase30.exact_P0_num, `Phase30.exact_P0_trunc, `Phase30.coef_spec, `Phase30.tcoef_eq, `Phase30.T1M_zero_iff,
   `Phase30.keys_total, `Phase30.P0num_le_total, `Phase30.P0_complement, `Phase30.allMasks_nodup, `Phase30.DFRnum_le,
   -- Phase 30.23
   `Phase30.NNQ.mk_eq_iff, `Phase30.P0_eq_rect, `Phase30.P0_le_one, `Phase30.P0_nonneg, `Phase30.PrD_add_P0,
   `Phase30.P0_selector_indep, `Phase30.DFR_le_one, `Phase30.dfr_den_pos, `Phase30.denom_pow_pos,
   `Phase30.G_split, `Phase30.coef_eq_T, `Phase30.cor7_printed, `Phase30.cor7_P0, `Phase30.A_coef_reduced,
   `Phase30.C_coef_reduced, `Phase30.tcoef_outside, `Phase30.thresholds_pos]

def kindOf : ConstantInfo → String
  | .thmInfo _ => "theorem" | .defnInfo _ => "def" | .axiomInfo _ => "AXIOM" | .opaqueInfo _ => "OPAQUE"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor" | .recInfo _ => "rec"

/-- Code-generator auxiliaries (`_cstage1/2`, `_spec_n`, `_closed_n`, `_lambda_n`, `_rarg`, `_redArg`, `_boxed`, `._at.`):
    unsafe constants added by the compiler for executable code. The kernel forbids safe declarations from using unsafe
    constants, so they cannot enter any proof; they are listed and counted, not axiom-audited. -/
def compilerAux (n : Name) : Bool :=
  n.components.any fun c =>
    let s := c.toString
    s.startsWith "_cstage" || s.startsWith "_spec_" || s.startsWith "_closed_" || s.startsWith "_lambda_"
      || s == "_rarg" || s == "_redArg" || s == "_boxed" || s == "_at"

/-- Heuristic label only (the audit itself checks every constant regardless of this label). -/
def generated (n : Name) : Bool :=
  n.isInternal || (n.toString.splitOn "match_").length > 1 || (n.toString.splitOn "proof_").length > 1
    || (n.toString.splitOn ".eq_").length > 1 || (n.toString.splitOn "._unfold").length > 1
    || (n.toString.splitOn ".induct").length > 1 || (n.toString.splitOn "._sunfold").length > 1

partial def leanFiles (dir : System.FilePath) : IO (Array System.FilePath) := do
  let mut out := #[]
  for e in (← dir.readDir) do
    if (← e.path.isDir) then out := out ++ (← leanFiles e.path)
    else if e.path.extension == some "lean" then out := out.push e.path
  return out

def main : IO UInt32 := do
  let mut fails : Array String := #[]
  IO.println s!"Lean.versionString = {Lean.versionString}; Lean.githash = {Lean.githash}"
  if Lean.githash != expectedGithash then fails := fails.push s!"githash {Lean.githash} != {expectedGithash}"
  if Lean.versionString != expectedVersion then fails := fails.push s!"version {Lean.versionString} != {expectedVersion}"
  -- module manifest vs files on disk
  let files ← leanFiles "Phase30Formal"
  let diskMods : List Name := (files.toList.map fun p =>
      Name.mkSimple "Phase30Formal" ++ Name.mkSimple ((p.fileStem.getD ""))) ++ [`Phase30Formal]
  for m in diskMods do
    unless projectModules.contains m do fails := fails.push s!"module file not in manifest: {m}"
  for m in projectModules do
    unless diskMods.contains m do fails := fails.push s!"manifest module has no file: {m}"
  for p in files do
    if (p.components.length) != 2 then fails := fails.push s!"nested module file not supported by manifest: {p}"
  -- import the library
  Lean.initSearchPath (← Lean.findSysroot)
  let env ← Lean.importModules #[{ module := `Phase30Formal }] {} 0
  let imported := env.allImportedModuleNames
  for m in projectModules do
    unless imported.contains m do fails := fails.push s!"module not imported by Phase30Formal: {m}"
  -- every project constant
  let mut nThm := 0; let mut nThmGen := 0; let mut nThmPriv := 0; let mut nAll := 0; let mut nAux := 0; let mut nSafe := 0
  let mut lines : Array String := #[]
  for (n, ci) in env.constants.map₁.toList do
    let some idx := env.getModuleIdxFor? n | continue
    let mod := imported[idx.toNat]!
    unless projectModules.contains mod do continue
    nAll := nAll + 1
    let k := kindOf ci
    if ci.isUnsafe then
      if compilerAux n then
        nAux := nAux + 1
        continue
      else
        fails := fails.push s!"unsafe declaration (not a compiler auxiliary): {n}"
        continue
    if k == "theorem" then
      nThm := nThm + 1
      if generated n then nThmGen := nThmGen + 1
      if isPrivateName n then nThmPriv := nThmPriv + 1
    if k == "AXIOM" || k == "OPAQUE" then fails := fails.push s!"forbidden declaration kind {k}: {n}"
    if (Lean.Compiler.implementedByAttr.getParam? env n).isSome then fails := fails.push s!"implemented_by: {n}"
    if Lean.isExtern env n then fails := fails.push s!"extern: {n}"
    nSafe := nSafe + 1
    let ((), st) := ((CollectAxioms.collect n).run env).run {}
    let bad := st.axioms.toList.filter (fun a => !allowedAxioms.contains a)
    unless bad.isEmpty do fails := fails.push s!"non-standard axioms in {n}: {bad}"
    lines := lines.push s!"{k}\t{if generated n then "generated" else "explicit"}\t{if isPrivateName n then "private" else "public"}\t{mod}\t{n}\t{st.axioms.toList}"
  for l in lines.qsort (· < ·) do IO.println l
  -- main theorems
  for t in mainTheorems do
    match env.find? t with
    | some (.thmInfo _) => pure ()
    | _ => fails := fails.push s!"main theorem missing: {t}"
  IO.println s!"SUMMARY: project constants {nAll} = {nSafe} safe (all axiom-audited) + {nAux} unsafe compiler auxiliaries; theorem declarations {nThm} (generated {nThmGen}, private {nThmPriv}); main theorems {mainTheorems.length}; modules {projectModules.length}"
  if fails.isEmpty then
    IO.println "AXIOM AUDIT PASS: every safe project constant depends only on propext, Classical.choice, Quot.sound"
    return 0
  else
    for f in fails do IO.eprintln s!"AUDIT FAILURE: {f}"
    IO.println s!"AXIOM AUDIT FAIL ({fails.size} failures)"
    return 1
