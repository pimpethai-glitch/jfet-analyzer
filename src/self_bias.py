"""N-channel JFET self-bias DC operating point solver.

Units: current in mA, voltage in V, resistance in kΩ.
       (mA × kΩ = V, so units are mutually consistent.)

Circuit: Drain -- RD -- VDD; Source -- RS -- GND; Gate -- RG -- GND (IG ≈ 0).
Equations:
    VGS = -ID * RS
    ID  = IDSS * (1 - VGS/VP)^2   (Shockley, valid region VP <= VGS <= 0)
    VD  = VDD - ID * RD
    VDS = VDD - ID * (RD + RS)
"""

from dataclasses import dataclass
from typing import Optional

from .jfet_model import BiasResult, transfer_current


@dataclass
class SelfBiasResult(BiasResult):
    """Self-bias Q-point result extending BiasResult.

    Fields:
        idq_mA   : Drain current at Q-point (mA)
        vgsq_V   : Gate-source voltage at Q-point (V)
        vds_V    : Drain-source voltage at Q-point (V)
        status   : "valid" or "warning"
        warning  : Human-readable warning message, or None
    """


def solve_self_bias(
    vdd_V: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_mA: float,
    vp_V: float,
) -> SelfBiasResult:
    """Solve for the self-bias Q-point using bisection.

    Unknown: ID. From self-bias, VGS = -ID * RS. Substituting into Shockley:

        ID = IDSS * (1 - (-ID*RS)/VP)^2
        ID = IDSS * (1 + ID*RS/VP)^2        (VP < 0, so RS/VP < 0)

    We solve f(ID) = ID - IDSS*(1 + ID*RS/VP)^2 = 0
    over ID in [0, IDSS], which corresponds to VGS in [0, VP].

    Returns a SelfBiasResult with IDQ, VGSQ, VDSQ, status, and warning.
    """
    # ---- Parameter validation ----
    if idss_mA <= 0:
        raise ValueError("IDSS must be positive.")
    if vp_V >= 0:
        raise ValueError("VP must be negative for an N-channel JFET.")
    if vdd_V <= 0:
        raise ValueError("VDD must be positive.")
    if rd_kohm < 0:
        raise ValueError("RD must be non-negative.")
    if rs_kohm <= 0:
        raise ValueError("RS must be positive.")

    # ---- Define scalar equation f(ID) = 0 ----
    def f(id_mA: float) -> float:
        return id_mA - idss_mA * (1.0 + id_mA * rs_kohm / vp_V) ** 2

    lo, hi = 0.0, idss_mA
    flo, fhi = f(lo), f(hi)

    # No sign change in the physical range → no physically valid root.
    if flo * fhi > 0:
        return SelfBiasResult(
            id_mA=0.0,
            vgs_V=0.0,
            vds_V=vdd_V,
            status="warning",
            warning=(
                "No physically valid root in VP <= VGS <= 0. "
                "The Shockley model may not apply to these parameters."
            ),
        )

    # ---- Bisection ----
    for _ in range(100):
        mid = (lo + hi) / 2.0
        fmid = f(mid)
        if abs(fmid) < 1e-12:
            lo = hi = mid
            break
        if flo * fmid <= 0:
            hi = mid
            fhi = fmid
        else:
            lo = mid
            flo = fmid

    idq = (lo + hi) / 2.0
    vgsq = -idq * rs_kohm
    vdsq = vdd_V - idq * (rd_kohm + rs_kohm)

    # ---- Saturation region check: VDS >= VGS - VP ----
    vgs_minus_vp = vgsq - vp_V
    if vdsq < vgs_minus_vp - 1e-9:
        return SelfBiasResult(
            id_mA=idq,
            vgs_V=vgsq,
            vds_V=vdsq,
            status="warning",
            warning=(
                f"VDS ({vdsq:.3f} V) < VGS - VP ({vgs_minus_vp:.3f} V). "
                "Device may not be in saturation; Shockley result is not reliable."
            ),
        )

    return SelfBiasResult(
        id_mA=idq,
        vgs_V=vgsq,
        vds_V=vdsq,
        status="valid",
    )
