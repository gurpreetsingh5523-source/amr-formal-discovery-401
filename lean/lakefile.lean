import Lake
open Lake DSL

/-- Mathlib-free certificate package. Every file under AMR_Certificates/ is a standalone
    Lean 4.36.0 proof that compiles with the core library only: no Mathlib, no `sorry`,
    no custom axioms. Build with `lake build` or compile a single file with
    `lean AMR_Certificates/<file>.lean`. -/
package amr_certificates where
  leanOptions := #[⟨`autoImplicit, false⟩]

@[default_target]
lean_lib AMR_Certificates where
  globs := #[.submodules `AMR_Certificates]
