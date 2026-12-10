set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

example (a b c : Nat) (h : 0 < c) (e : a * c = b * c) : a = b := Nat.mul_right_cancel h e

theorem hz_concrete (k : Nat) :
    22 * (970200*k*k + 884625*k + 201648) = (9240*k + 4201) * (2310*k + 1056) := by
  simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
  omega

theorem es_core_calc (n x y z u v : Nat) (hu : 0 < u) (hv : 0 < v)
    (hx : 4 * x = n + (u + v)) (hy : y * u = n * x) (hz : z * v = n * x) :
    4 * x * y * z = n * (y * z + x * z + x * y) := by
  have hP : 0 < u * v := Nat.mul_pos hu hv
  refine Nat.mul_right_cancel hP ?_
  calc 4 * x * y * z * (u * v) = (4 * x) * (y * u) * (z * v) := by ac_rfl
    _ = (n + (u + v)) * (n * x) * (n * x) := by rw [hx, hy, hz]
    _ = n * (y * z + x * z + x * y) * (u * v) := by
        rw [hy, hz, ← hx]
        simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
        omega
