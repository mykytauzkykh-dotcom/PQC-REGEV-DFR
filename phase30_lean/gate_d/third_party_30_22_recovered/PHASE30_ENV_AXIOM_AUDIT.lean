import Lean
import Phase30Formal

open Lean Elab Command

-- Audit every theorem declaration originating in imported project modules, not text patterns.
run_cmd do
  let env ← getEnv
  let names := env.constants.fold (fun acc n _ =>
    match env.getModuleIdxFor? n with
    | some idx =>
      let modName := env.allImportedModuleNames[idx.toNat]!
      if Name.isPrefixOf `Phase30Formal modName then acc.push n else acc
    | none => acc) (#[] : Array Name)
  let mut bad := 0
  let mut thms := 0
  for n in names do
    if let some (.thmInfo _) := env.find? n then
      thms := thms + 1
      let ax ← collectAxioms n
      let unexpected := ax.filter (fun a => !([`propext, `Classical.choice, `Quot.sound].contains a))
      if !unexpected.isEmpty then
        bad := bad + 1
        logError m!"NONSTANDARD {n}: {unexpected}"
  logInfo m!"PROJECT_DECLS {names.size}; THEOREMS {thms}; BAD {bad}"
  if names.isEmpty || thms < 98 || bad > 0 then
    throwError "Environment axiom audit rejected"
