/- k=5 Schur witness for n = 160, kernel-checked (standalone Lean 4, no Mathlib).
   Source witness: witness_n160_prefix.json — every colouring was first accepted by the locked audit_schur.py. -/
set_option maxRecDepth 1000000

def cols : List Nat := [0, 1, 2, 0, 3, 3, 0, 3, 2, 1, 2, 0, 1, 1, 0, 2, 3, 1, 1, 3, 2, 1, 0, 3, 1, 0, 3, 2, 0, 1, 4, 0, 2, 0, 2, 3, 0, 3, 4, 0, 2, 0, 2, 4, 0, 1, 4, 0, 3, 0, 1, 4, 0, 1, 4, 0, 1, 2, 0, 4, 3, 1, 1, 4, 2, 1, 0, 3, 4, 3, 4, 4, 2, 4, 0, 4, 4, 0, 4, 4, 4, 4, 0, 4, 4, 0, 4, 2, 4, 4, 3, 4, 4, 0, 1, 2, 4, 4, 1, 3, 4, 0, 2, 1, 0, 4, 1, 0, 4, 1, 0, 3, 0, 4, 1, 0, 4, 2, 0, 2, 0, 4, 3, 0, 3, 2, 0, 2, 0, 4, 1, 0, 2, 3, 0, 1, 3, 0, 1, 2, 3, 1, 1, 3, 2, 0, 1, 1, 0, 2, 1, 2, 3, 0, 3, 3, 0, 2, 1, 2]

def col (i : Nat) : Nat := cols.getD (i - 1) 0

theorem schur_160 : ∀ a b : Fin 161, 1 ≤ a.val → a.val ≤ b.val → a.val + b.val ≤ 160 →
    ¬ (col a.val = col b.val ∧ col a.val = col (a.val + b.val)) := by
  decide

#check schur_160
