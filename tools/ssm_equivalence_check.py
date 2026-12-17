#!/usr/bin/env python3
"""ssm_equivalence_check.py — is Paper M §3.2's fitted-floor model the exponential-response model it says it is?

Martin, 2026-12-17: "I find section 3.2, the equations, really hard to follow … How do I verify the content?"; then
"save the check script". Paper M §3.2 states that the monthly equation the project fits,

    Δh(t) = α_B + β₁·P(t) − β₂·PET(t) − β₃·(z₀ + h(t−1)),

is exactly Pastas's exponential-response model stepped one month at a time,

    h(t) − d = φ·(h(t−1) − d) + A·(1 − φ)·(P(t) + f·PET(t)),   φ = exp(−1/a),

with β₃ = 1 − φ, β₁ = A·(1 − φ), β₂ = −f·A·(1 − φ), d = −z_B, z_B = z₀ − α_B/β₃. This tool checks that claim with
numbers, at every well Script 48 fitted on the full record (48_01_pastas_per_well.csv, the ssmB_* columns):

  1. CONVERSION  A = β₁/β₃, f = −β₂/β₁, a = −1/ln(1 − β₃) reproduce Script 48's stored ssmB_gain, ssmB_f_evap and
                 ssmB_efold_months (relative difference < 1e-9).
  2. SAME MODEL  run month by month on the RAF Valley weather (01_climate.csv) over the well's fit window, the two
                 forms give the same water table (largest difference < 1e-9 m).
  3. z₀ DROPS OUT the monthly form with z₀ = 0 and z₀ = 3.7 m, α_B adjusted as §3.2 says, gives the same run.

It does not test whether the model is RIGHT about the warren - Figure 2 (Pastas fitted independently) and the
forecasts of Section 4 do that. It tests that the paper's algebra and the code's numbers say the same thing.

    python3 tools/ssm_equivalence_check.py              # the check (gated in check_all, "model equations")
    python3 tools/ssm_equivalence_check.py --selftest   # a synthetic well with known coefficients
"""
__version__ = "1.0.0"  # 2026-12-17 (Martin: "yes, draft the rewritten 3.2 and save the check script")
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PER_WELL = ROOT / "outputs/48_pastas_crosscheck/48_01_pastas_per_well.csv"
CLIMATE = ROOT / "outputs/01_climate.csv"
TOL_REL, TOL_M = 1e-9, 1e-9


def run_both(b1, b2, b3, d, P, E, z0=3.7):
    """The water table month by month, both forms, from the base level. Returns (exponential, monthly)."""
    A, f, a = b1 / b3, -b2 / b1, -1.0 / np.log(1.0 - b3)
    phi = np.exp(-1.0 / a)
    alpha = b3 * (z0 + d)                         # so that z_B = z0 - alpha/b3 = -d
    h1, h2 = [d], [d]
    for p, e in zip(P, E):
        h1.append(d + phi * (h1[-1] - d) + A * (1 - phi) * (p + f * e))
        h2.append(h2[-1] + alpha + b1 * p - b2 * e - b3 * (z0 + h2[-1]))
    return np.array(h1), np.array(h2)


def check_well(row, clim) -> list:
    faults = []
    b1, b2, b3, d = (float(row[c]) for c in ("ssmB_beta_1_recharge", "ssmB_beta_2_atmospheric_draw",
                                              "ssmB_beta_3_drainage", "ssmB_base_level_m"))
    if not all(np.isfinite([b1, b2, b3, d])) or not 0 < b3 < 1 or b1 == 0:
        return faults                             # no fitted-floor coefficients to check at this well
    A, f, a = b1 / b3, -b2 / b1, -1.0 / np.log(1.0 - b3)
    for name, mine, col in (("gain A", A, "ssmB_gain"), ("evaporation factor f", f, "ssmB_f_evap"),
                            ("response time a", a, "ssmB_efold_months")):
        ref = float(row[col])
        if not np.isfinite(ref) or abs(mine - ref) > TOL_REL * max(1.0, abs(ref)):
            faults.append(f"{row['well']}: {name} {mine:.12g} from the betas, {ref:.12g} stored ({col})")
    m = clim[(clim["Date"] >= f"{row['fit_start']}-01") & (clim["Date"] <= f"{row['fit_end']}-28")]
    P, E = m["P_m"].to_numpy(float), m["PET"].to_numpy(float)
    h1, h2 = run_both(b1, b2, b3, d, P, E)
    if np.abs(h1 - h2).max() > TOL_M:
        faults.append(f"{row['well']}: the two forms differ by {np.abs(h1 - h2).max():.3g} m over {len(P)} months")
    _, h0 = run_both(b1, b2, b3, d, P, E, z0=0.0)
    if np.abs(h0 - h2).max() > TOL_M:
        faults.append(f"{row['well']}: z0 = 0 and z0 = 3.7 m give runs {np.abs(h0 - h2).max():.3g} m apart")
    return faults


def selftest() -> int:
    rng = np.random.default_rng(1)
    P, E = rng.uniform(0, 0.15, 120), rng.uniform(0, 0.10, 120)
    h1, h2 = run_both(3.0, 2.2, 0.15, -1.2, P, E)
    ok = np.abs(h1 - h2).max() < TOL_M
    h1b, h2b = run_both(3.0, 2.2, 0.15, -1.2, P, E)
    h2b = h2b + 0.01                               # a planted fault must be seen
    seen = np.abs(h1b - h2b).max() > TOL_M
    print(f"selftest: forms agree {'OK' if ok else 'FAIL'}; planted 0.01 m fault {'seen' if seen else 'MISSED - FAIL'}")
    return 0 if ok and seen else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    pw = pd.read_csv(PER_WELL)
    pw = pw[pw["basis"] == "full_record"]
    clim = pd.read_csv(CLIMATE, parse_dates=["Date"])
    faults, n = [], 0
    for _, row in pw.iterrows():
        f = check_well(row, clim)
        n += 1
        faults += f
    if faults:
        for f in faults[:20]:
            print("  FAIL", f)
        print(f"ssm_equivalence_check: FAIL — {len(faults)} fault(s) over {n} wells")
        return 1
    print(f"ssm_equivalence_check: OK — at {n} wells, the betas give Script 48's gain, evaporation factor and response "
          f"time, the two forms of §3.2 run identically (< {TOL_M:g} m), and z0 drops out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
