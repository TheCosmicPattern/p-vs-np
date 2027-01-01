import BooleanKernel
import ResidualObstruction.SceneClosureCommon
import Lean

/-!
The `#check` lines confirm that the shared theorems exist under these names.
They say nothing about what a proof rests on. The compiler therefore also walks
every theorem declared by the `BooleanKernel` modules and by the imported
`ResidualObstruction` modules, private and generated lemmas included, and stops
the build at the first one that depends on anything other than `propext`,
`Classical.choice` or `Quot.sound`.

A theorem belongs to the walk when the name it was written under begins with
one of the two roots, or when a module under one of them declares it. Lean
compiles a `private theorem` under a name beginning with `_private`, so a test
of the compiled name alone would pass over every private lemma.
-/

open Lean in
elab "compiledTheoremAudit" : term => do
  let env ← getEnv
  let under : Name → Name → Bool := fun root name =>
    root.isPrefixOf ((privateToUserName? name).getD name) ||
    (match env.getModuleIdxFor? name with
     | some idx => root.isPrefixOf env.header.moduleNames[idx.toNat]!
     | none => false)
  let mut own : Nat := 0
  let mut shared : Nat := 0
  for (name, info) in env.constants do
    if info.isTheorem then
      let isOwn := under `BooleanKernel name
      if isOwn || under `ResidualObstruction name then
        for ax in ← collectAxioms name do
          unless [`propext, `Classical.choice, `Quot.sound].contains ax do
            throwError "unapproved dependency {ax} in {(privateToUserName? name).getD name}"
        if isOwn then own := own + 1 else shared := shared + 1
  if own == 0 then throwError "no BooleanKernel theorem declarations imported"
  if shared == 0 then throwError "no ResidualObstruction theorem declarations imported"
  logInfo m!"Checked axiom dependencies for {own} compiled BooleanKernel theorems and {shared} shared ResidualObstruction theorems"
  return mkNatLit (own + shared)

private def auditedCount : Nat := compiledTheoremAudit

#check @ResidualObstruction.boolean_law2_and_polar_collapse
#check @ResidualObstruction.complement_polarized_horn_exact
#check @ResidualObstruction.binary_midy_pointwise_affine_barrier
#check @ResidualObstruction.binary_power_radices_trapped_on_plane_A_vs_decimal_exchange

def main : IO Unit := do
  IO.println "BooleanKernel: all pure-Init incidence, cocycle, Law-2 collapse, DAG budget, and shared SceneClosureCommon theorems verified."
  IO.println s!"Dependencies checked at build time for {auditedCount} compiled theorems. To replay: lake env lean Main.lean"
