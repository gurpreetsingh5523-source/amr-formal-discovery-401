set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

-- (1) concrete quadratic identity with decide-proven coefficient canonisation
theorem hz_num (k : Nat) :
    22 * (970200*k*k + 884625*k + 201648) = (9240*k + 4201) * (2310*k + 1056) := by
  have c2 : 22 * 970200 = 9240 * 2310 := by decide
  have c1 : 22 * 884625 = 9240 * 1056 + 4201 * 2310 := by decide
  have c0 : 22 * 201648 = 4201 * 1056 := by decide
  simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
  rw [c2, c1, c0]
  omega

-- (2) es_core, meeting at the common intermediate (4*x)*(n*x)*(n*x)
theorem es_core_a (n x y z u v : Nat) (hu : 0 < u) (hv : 0 < v)
    (hx : 4 * x = n + (u + v)) (hy : y * u = n * x) (hz : z * v = n * x) :
    4 * x * y * z = n * (y * z + x * z + x * y) := by
  have hP : 0 < u * v := Nat.mul_pos hu hv
  have e1 : 4 * x * y * z * (u * v) = (4 * x) * (n * x) * (n * x) := by
    rw [show 4 * x * y * z * (u * v) = (4 * x) * (y * u) * (z * v) from by ac_rfl, hy, hz]
  have e2 : n * (y * z + x * z + x * y) * (u * v) = (4 * x) * (n * x) * (n * x) := by
    rw [show n * (y * z + x * z + x * y) * (u * v)
          = n * ((y * u) * (z * v) + x * (z * v) * u + x * (y * u) * v) from by
            simp only [Nat.mul_add, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
            ac_rfl,
        hy, hz, ← hx]
    simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
    omega
  rw [e1, e2]
  exact (Nat.mul_right_cancel hP) rfl

-- (3) es_core, after distributing (u*v) into the right-hand sum first
theorem es_core_b (n x y z u v : Nat) (hu : 0 < u) (hv : 0 < v)
    (hx : 4 * x = n + (u + v)) (hy : y * u = n * x) (hz : z * v = n * x) :
    4 * x * y * z = n * (y * z + x * z + x * y) := by
  have hP : 0 < u * v := Nat.mul_pos hu hv
  refine Nat.mul_right_cancel hP ?_
  rw [show n * (y * z + x * z + x * y) * (u * v)
        = n * ((y * z) * (u * v) + (x * z) * (u * v) + (x * y) * (u * v)) from by
          simp only [Nat.mul_add, Nat.mul_assoc]
          ac_rfl]
  rw [show (y * z) * (u * v) = (y * u) * (z * v) from by ac_rfl,
      show (x * z) * (u * v) = x * (z * v) * u from by ac_rfl,
      show (x * y) * (u * v) = x * (y * u) * v from by ac_rfl,
      hy, hz, hy, hz, ← hx]
  simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
  omega
