/-
Phase 30.24 environment-based acceptance auditor (Claude's implementation; v2 after finding A24-01).

Run (from scripts/check.sh, after the acceptance/regression files were compiled to .olean files placed first on LEAN_PATH):
  lake env bash -c 'LEAN_PATH=<acc-olean-dir>:$LEAN_PATH lean --run scripts/AxiomAudit.lean'
Exit 0 only if ALL of the following hold, otherwise 1:
  * compiler is Lean 4.15.0, githash 11651562caae0a0b3973811508db2ab8903d3854;
  * PROVENANCE BY FILE ORIGIN (not by name): after importing `Phase30Formal`, `Acceptance`, `RegressionTests`,
    `RegressionTestsP0`, every imported module whose .olean is NOT inside the toolchain's `lib/lean` directory is a local
    module; the set of local modules must equal the registered list below (an extra lean_lib, a module outside
    Phase30Formal/, a package dependency all fail);
  * every `.lean` file under the project directory (except `.lake/`) is a registered module or a registered script;
  * every SAFE constant of every local module (library, acceptance and regression files; public, private, attributed,
    generated) depends only on propext, Classical.choice, Quot.sound, and is not an axiom, opaque, `extern` or
    `implemented_by`;
  * no safe local constant depends, transitively through types and values, on any unsafe constant (checked by an explicit
    traversal; this is independent of any naming convention). Unsafe local constants are listed and counted; their origin
    (code generation) is NOT asserted;
  * every main theorem listed below is present as a theorem.
-/
import Lean
open Lean

def expectedGithash : String := "11651562caae0a0b3973811508db2ab8903d3854"
def expectedVersion : String := "4.15.0"
def allowedAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

def libraryModules : List Name :=
  [`Phase30Formal, `Phase30Formal.Defs, `Phase30Formal.Step, `Phase30Formal.Masks, `Phase30Formal.T1M,
   `Phase30Formal.Bridge, `Phase30Formal.InclusionExclusion, `Phase30Formal.Threshold, `Phase30Formal.ExactP0,
   `Phase30Formal.Rational, `Phase30Formal.Cor7, `Phase30Formal.SemanticBridge,
   `Phase30Formal.PerKey, `Phase30Formal.PropH, `Phase30Formal.CountLaw, `Phase30Formal.CondLaw, `Phase30Formal.CondMean,
   `Phase30Formal.Moments, `Phase30Formal.GeneralB, `Phase30Formal.ModRegev, `Phase30Formal.Reconcile]
def checkFileModules : List Name := [`Acceptance, `FrozenSpec, `RegressionTests, `RegressionTestsP0]
def localModules : List Name := libraryModules ++ checkFileModules
/-- `.lean` files that are not modules of the audited environment. -/
def registeredScripts : List String :=
  ["scripts/AxiomAudit.lean",
   -- historical ChatGPT auditor (Phase 30.22), kept byte-for-byte for comparison; not part of the audited environment
   "gate_d/third_party_30_22_recovered/PHASE30_ENV_AXIOM_AUDIT.lean"]

def mainTheorems : List Name :=
  [`Phase30.step_form, `Phase30.T1M_core, `Phase30.T1M, `Phase30.T1M_small_entries, `Phase30.T1M_small,
   `Phase30.counterexample_q4, `Phase30.inclusion_exclusion, `Phase30.threshold_zero, `Phase30.threshold_attained,
   `Phase30.exact_P0_num, `Phase30.exact_P0_trunc, `Phase30.coef_spec, `Phase30.tcoef_eq, `Phase30.T1M_zero_iff,
   `Phase30.keys_total, `Phase30.P0num_le_total, `Phase30.P0_complement, `Phase30.allMasks_nodup, `Phase30.DFRnum_le,
   `Phase30.NNQ.mk_eq_iff, `Phase30.P0_eq_rect, `Phase30.P0_le_one, `Phase30.P0_nonneg, `Phase30.PrD_add_P0,
   `Phase30.P0_selector_indep, `Phase30.DFR_le_one, `Phase30.dfr_den_pos, `Phase30.denom_pow_pos,
   `Phase30.G_split, `Phase30.coef_eq_T, `Phase30.cor7_printed, `Phase30.cor7_P0, `Phase30.A_coef_reduced,
   `Phase30.C_coef_reduced, `Phase30.tcoef_outside, `Phase30.thresholds_pos,
   -- Phase 30.25 semantic bridge
   `Phase30.T1M_any_positive_weights, `Phase30.weight_eq_pow, `Phase30.weight_append, `Phase30.marginal_true,
   `Phase30.marginal_false, `Phase30.regev_noise_identity, `Phase30.f2_eq_regev_failures, `Phase30.dec_congr,
   `Phase30.L_eq_ceil_half_h, `Phase30.step_form_fails_beyond_h, `Phase30.T1M_m0,
   -- Phase 30.26 per-key law
   `Phase30.bit0_iff, `Phase30.bit1_iff, `Phase30.bit_thresholds_min, `Phase30.bits_at_L, `Phase30.DFRnum_eq_bits,
   `Phase30.zero_sets_equal, `Phase30.DFRbit0_pos_iff, `Phase30.DFRbit1_pos_iff, `Phase30.branch_disjoint,
   `Phase30.perkey_fixed, `Phase30.perkey_uncond, `Phase30.perkey_uncond_sym, `Phase30.keys_sym, `Phase30.exchangeable,
   `Phase30.pmass_tern, `Phase30.nonzero_ternary, `Phase30.overlap_counterexample_q8, `Phase30.Hco_N_succ,
   `Phase30.cnt_dist, `Phase30.maskSum_tern, `Phase30.propH_pos, `Phase30.propH_neg, `Phase30.propH_zero, `Phase30.Hco_half,
   `Phase30.propH_half_q2_pos, `Phase30.propH_half_q2_neg, `Phase30.propH_counterexample_q8, `Phase30.delta_minus_J,
   -- Phase 30.27 T2/T3 finite
   `Phase30.binom_succ_mul, `Phase30.binom_succ_left_mul, `Phase30.binom_symm, `Phase30.tri_succ, `Phase30.tri_ratio, `Phase30.cmass_closed,
   `Phase30.sumK_counts, `Phase30.count1_mass, `Phase30.cmass_symm, `Phase30.countm1_mass, `Phase30.binom_thm, `Phase30.thin_sum,
   `Phase30.law_equiv_sum, `Phase30.thin_tern, `Phase30.sum_tern, `Phase30.geom_tail, `Phase30.Hco_zero, `Phase30.Hco_one_lb,
   `Phase30.key_D, `Phase30.key_on_PL, `Phase30.key_on_NL, `Phase30.key_on_PL1, `Phase30.tv_mixture_le, `Phase30.tv_lower,
   `Phase30.value_sum_eq, `Phase30.joint_PL, `Phase30.joint_NL, `Phase30.tDelta_pos, `Phase30.MG_eq, `Phase30.ZG_eq,
   `Phase30.T2a, `Phase30.ZR_pos, `Phase30.ZG_pos, `Phase30.ZC_eq, `Phase30.ZD_eq, `Phase30.ZD_split,
   `Phase30.MD_split, `Phase30.gP_closed, `Phase30.gP_ratio, `Phase30.gP_first, `Phase30.Rt_geom, `Phase30.RW_sum,
   `Phase30.T2b_tv_le, `Phase30.T2b_GC_add, `Phase30.T2b, `Phase30.T2_Delta0, `Phase30.refVal_le, `Phase30.RW_zero_above,
   `Phase30.MD_sum, `Phase30.key_PL1_big, `Phase30.T2c, `Phase30.T2_tv_eventually, `Phase30.J_thin, `Phase30.J_point, `Phase30.trterm_zero,
   `Phase30.J_gt, `Phase30.EN_pushforward, `Phase30.T3_exact, `Phase30.trterm_ratio, `Phase30.finite_a, `Phase30.tau_step,
   `Phase30.tau_tail, `Phase30.tau_kappa, `Phase30.EW_closed, `Phase30.V0_split, `Phase30.R_gt_one, `Phase30.ratio_pow,
   `Phase30.cbd1_half, `Phase30.finite_b, `Phase30.finite_c,
   -- Phase 30.28 T4/T5 finite
   `Phase30.binom_fct, `Phase30.tri_fct, `Phase30.rising_binom, `Phase30.fct_binom_le, `Phase30.H0_explicit, `Phase30.Hco_explicit,
   `Phase30.Hco_factor, `Phase30.class_pos, `Phase30.class_pos_lb, `Phase30.class_neg0, `Phase30.mom_pushforward, `Phase30.MomN_eq_MomD,
   `Phase30.scaling_identity, `Phase30.momG_ref, `Phase30.mom_Delta0, `Phase30.ref_moment, `Phase30.binom_mono_le, `Phase30.H0_partial_le,
   `Phase30.class_pos_ub, `Phase30.deficit_ge_one, `Phase30.deficit_eq_one_iff, `Phase30.posSum_add_defi, `Phase30.t_le_defi, `Phase30.posD_iff,
   `Phase30.D_iff_budget, `Phase30.a2_le, `Phase30.a2_eq_iff, `Phase30.a2_counterexample, `Phase30.expo_le, `Phase30.expo_lt_max_iff,
   `Phase30.expo_crit_max_iff, `Phase30.expo_super_max_iff, `Phase30.expo_mirror_lt, `Phase30.pascal_sum, `Phase30.selSum_block, `Phase30.f2_split,
   `Phase30.DFRnum_split, `Phase30.DFRneg_zero, `Phase30.nonB_len, `Phase30.DFRpos_decomp, `Phase30.defi_nonB, `Phase30.gk_vanish,
   `Phase30.gk_vanish0, `Phase30.gk_top_pos, `Phase30.gk_top_pos0, `Phase30.dominant_exact, `Phase30.pattern_mass, `Phase30.all_value_mass,
   `Phase30.gk_allBm1, `Phase30.dominant_mass,
   -- Phase 30.29
   `Phase30.dot_emod, `Phase30.maskSum_emod, `Phase30.pkB_eq, `Phase30.modRes_eq, `Phase30.decMod_eq, `Phase30.failMod_bits, `Phase30.failMod_f2, `Phase30.DFRnum_modular, `Phase30.decMod_bit, `Phase30.ctU_range, `Phase30.modRegev_example, `Phase30.dot_truncates, `Phase30.wmass_add_compl, `Phase30.jmass_add_compl, `Phase30.L2_denoms_pos, `Phase30.RemN_zero, `Phase30.mem_keys_replicate, `Phase30.maskSum_ones, `Phase30.wmass_ones_pos, `Phase30.F04c_bound, `Phase30.F04c_pos, `Phase30.markov_keys, `Phase30.markov_DFR, `Phase30.EXP_one, `Phase30.EXP_factor, `Phase30.EXP_fail, `Phase30.EXP_fail_modular, `Phase30.EXP_pub_modular, `Phase30.weight_half, `Phase30.T5_setting, `Phase30.T5_residues]

def kindOf : ConstantInfo → String
  | .thmInfo _ => "theorem" | .defnInfo _ => "def" | .axiomInfo _ => "AXIOM" | .opaqueInfo _ => "OPAQUE"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor" | .recInfo _ => "rec"

partial def leanFiles (dir : System.FilePath) : IO (Array System.FilePath) := do
  let mut out := #[]
  for e in (← dir.readDir) do
    if e.fileName == ".lake" || e.fileName == ".git" then continue
    if (← e.path.isDir) then out := out ++ (← leanFiles e.path)
    else if e.path.extension == some "lean" then out := out.push e.path
  return out

def relModule (p : System.FilePath) : String :=
  let comps := (p.withExtension "").components.filter (· != ".")
  ".".intercalate comps

def main (args : List String) : IO UInt32 := do
  let mut fails : Array String := #[]
  -- check files to import in this stage (proof stage: Acceptance FrozenSpec; test stage: + RegressionTests RegressionTestsP0)
  let stageFiles : List Name := args.map String.toName
  for m in stageFiles do
    unless checkFileModules.contains m do fails := fails.push s!"argument is not a registered check file: {m}"
  let expectedLocals : List Name := libraryModules ++ stageFiles
  IO.println s!"stage check files: {stageFiles}" 
  IO.println s!"Lean.versionString = {Lean.versionString}; Lean.githash = {Lean.githash}"
  if Lean.githash != expectedGithash then fails := fails.push s!"githash {Lean.githash} != {expectedGithash}"
  if Lean.versionString != expectedVersion then fails := fails.push s!"version {Lean.versionString} != {expectedVersion}"
  -- every .lean file on disk is registered
  for p in (← leanFiles ".") do
    let rel := relModule p
    let relPath := "/".intercalate ((p.components.filter (· != ".")))
    unless localModules.contains rel.toName || registeredScripts.contains relPath do
      fails := fails.push s!"unregistered .lean file on disk: {relPath}"
  -- import library + check files; provenance by .olean location
  let sysroot ← Lean.findSysroot
  let tcLib := (sysroot / "lib" / "lean").toString
  Lean.initSearchPath sysroot
  let env ← Lean.importModules ((#[`Phase30Formal] ++ stageFiles.toArray).map fun m => { module := m }) {} 0
  let imported := env.allImportedModuleNames
  let mut nTool := 0
  let mut locals : Array Name := #[]
  for m in imported do
    let path ← Lean.findOLean m
    if path.toString.startsWith (tcLib ++ "/") then nTool := nTool + 1
    else
      locals := locals.push m
      unless expectedLocals.contains m do fails := fails.push s!"unexpected non-toolchain module {m} ({path})"
  for m in expectedLocals do
    unless locals.contains m do fails := fails.push s!"registered local module not imported: {m}"
  IO.println s!"modules: {nTool} toolchain (.olean under {tcLib}), {locals.size} local: {locals.toList}"
  -- audit every constant of every local module
  let mut nAll := 0; let mut nSafe := 0; let mut nThm := 0; let mut nPriv := 0; let mut unsafeNames : Array Name := #[]
  let mut safeLocal : Array Name := #[]
  let mut lines : Array String := #[]
  for (n, ci) in env.constants.map₁.toList do
    let some idx := env.getModuleIdxFor? n | continue
    let mod := imported[idx.toNat]!
    unless locals.contains mod do continue
    nAll := nAll + 1
    if ci.isUnsafe then
      unsafeNames := unsafeNames.push n
      continue
    let k := kindOf ci
    if k == "theorem" then
      nThm := nThm + 1
      if isPrivateName n then nPriv := nPriv + 1
    if k == "AXIOM" || k == "OPAQUE" then fails := fails.push s!"forbidden declaration kind {k}: {n}"
    if (Lean.Compiler.implementedByAttr.getParam? env n).isSome then fails := fails.push s!"implemented_by: {n}"
    if Lean.isExtern env n then fails := fails.push s!"extern: {n}"
    nSafe := nSafe + 1
    safeLocal := safeLocal.push n
    let ((), st) := ((CollectAxioms.collect n).run env).run {}
    let bad := st.axioms.toList.filter (fun a => !allowedAxioms.contains a)
    unless bad.isEmpty do fails := fails.push s!"non-standard axioms in {n}: {bad}"
    lines := lines.push s!"{k}\t{if isPrivateName n then "private" else "public"}\t{mod}\t{n}\t{st.axioms.toList}"
  -- explicit transitive dependency traversal: no safe local constant reaches an unsafe constant
  let mut visited : NameSet := {}
  let mut stack : Array Name := safeLocal
  let mut nVisited := 0
  while !stack.isEmpty do
    let n := stack.back!
    stack := stack.pop
    if visited.contains n then continue
    visited := visited.insert n
    nVisited := nVisited + 1
    match env.find? n with
    | none => fails := fails.push s!"dependency not found in environment: {n}"
    | some ci =>
      if ci.isUnsafe then fails := fails.push s!"safe local constant reaches unsafe constant {n}"
      for c in ci.getUsedConstantsAsSet.toList do
        unless visited.contains c do stack := stack.push c
  for l in lines.qsort (· < ·) do IO.println l
  for t in mainTheorems do
    match env.find? t with
    | some (.thmInfo _) => pure ()
    | _ => fails := fails.push s!"main theorem missing: {t}"
  IO.println s!"UNSAFE local constants (not used by any safe constant; origin not asserted): {unsafeNames.size}"
  IO.println s!"SUMMARY: local constants {nAll} = {nSafe} safe (all axiom-audited) + {unsafeNames.size} unsafe; theorem constants {nThm} (private {nPriv}); dependency closure traversed {nVisited} constants; main theorems {mainTheorems.length}; local modules {locals.size}"
  if fails.isEmpty then
    IO.println "AXIOM AUDIT PASS"
    return 0
  else
    for f in fails do IO.eprintln s!"AUDIT FAILURE: {f}"
    IO.println s!"AXIOM AUDIT FAIL ({fails.size} failures)"
    return 1
