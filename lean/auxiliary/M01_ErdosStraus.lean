-- M-01 Erdos-Straus certificate (generated). Core Lean 4 only, no Mathlib, no sorry.
-- family: n = 9240*k + 4201, d = 23 = 1 + 22, x = (n+23)/4, y = n*x/1 = n*x, z = n*x/22
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

/-- generic Erdos-Straus bridge: if 4x = n + u + v and y*u = z*v = n*x then the cleared identity holds.
    All variables symbolic, so no large numerals ever enter the AC rewriting. -/
theorem es_core (n x y z u v : Nat) (hu : 0 < u) (hv : 0 < v)
    (hx : 4 * x = n + (u + v)) (hy : y * u = n * x) (hz : z * v = n * x) :
    4 * x * y * z = n * (y * z + x * z + x * y) := by
  have hP : 0 < u * v := Nat.mul_pos hu hv
  refine Nat.mul_right_cancel hP ?_
  have e1 : 4 * x * y * z * (u * v) = (4 * x) * (n * x) * (n * x) := by
    rw [show 4 * x * y * z * (u * v) = (4 * x) * (y * u) * (z * v) from by ac_rfl, hy, hz]
  have e2 : n * (y * z + x * z + x * y) * (u * v) = (4 * x) * (n * x) * (n * x) := by
    rw [show n * (y * z + x * z + x * y) * (u * v)
          = n * ((y * u) * (z * v) + x * (z * v) * u + x * (y * u) * v) from by
            simp only [Nat.mul_add, Nat.mul_comm, Nat.mul_left_comm]
        , hy, hz, hx]
    simp only [Nat.mul_add, Nat.mul_comm, Nat.mul_left_comm]
    omega
  rw [e1, e2]

def n (k : Nat) : Nat := 9240 * k + 4201
def x (k : Nat) : Nat := 2310 * k + 1056
def y (k : Nat) : Nat := n k * x k
def z (k : Nat) : Nat := 970200 * k * k + 884625 * k + 201648

theorem hx_all (k : Nat) : 4 * x k = n k + (1 + 22) := by
  simp only [n, x]
  omega

theorem hz_all (k : Nat) : z k * 22 = n k * x k := by
  have c2 : 22 * 970200 = 9240 * 2310 := by decide
  have c1 : 22 * 884625 = 9240 * 1056 + 4201 * 2310 := by decide
  have c0 : 22 * 201648 = 4201 * 1056 := by decide
  have main : 22 * z k = n k * x k := by
    simp only [n, x, z, Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
    rw [c2, c1, c0]
    omega
  rw [Nat.mul_comm]
  exact main

/-- THE RESULT: the denominator-cleared Erdos-Straus identity for EVERY k : Nat -/
theorem es_identity (k : Nat) :
    4 * x k * y k * z k = n k * (y k * z k + x k * z k + x k * y k) := by
  exact es_core (n k) (x k) (y k) (z k) 1 22 (by decide) (by decide) (hx_all k) (by simp [y]) (hz_all k)

theorem es_positive (k : Nat) : 0 < n k ∧ 0 < x k ∧ 0 < y k ∧ 0 < z k := by
  have hn : 0 < n k := by simp only [n]; omega
  have hx' : 0 < x k := by simp only [x]; omega
  have hz' : 0 < z k := by simp only [z]; omega
  exact ⟨hn, hx', Nat.mul_pos hn hx', hz'⟩

/-- independent cross-check of the same fact on a finite window -/
theorem es_identity_k0_to_200 : ∀ k : Fin 201,
    4 * x k.val * y k.val * z k.val = n k.val * (y k.val * z k.val + x k.val * z k.val + x k.val * y k.val) := by
  decide
