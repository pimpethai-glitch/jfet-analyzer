"""JFET N-channel transfer characteristic model (Shockley equation).

Units: current in mA, voltage in V, resistance in kΩ.
       (mA × kΩ = V, so units are mutually consistent.)
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class BiasResult:
    """Result of a JFET calculation.

    All voltages in V, currents in mA.
    """
    id_mA: float
    vgs_V: float
    vds_V: float | None = None
    status: str = "valid"
    warning: str | None = None


def transfer_current(idss_mA: float, vp_V: float, vgs_V: float) -> float:
    """Drain current ID (mA) from the Shockley equation.

    ID = IDSS * (1 - VGS/VP)^2   for VP <= VGS <= 0
    ID ≈ 0                       for VGS <= VP  (cutoff)

    Raises ValueError for invalid parameters or VGS > 0 (out of lab scope).
    """
    if idss_mA <= 0:
        raise ValueError("IDSS must be positive.")
    if vp_V >= 0:
        raise ValueError("VP must be negative for an N-channel JFET.")
    if vgs_V > 0:
        raise ValueError("VGS > 0 is out of scope for this lab.")

    if vgs_V <= vp_V:
        return 0.0

    return idss_mA * (1.0 - vgs_V / vp_V) ** 2


def transfer_curve(
    idss_mA: float,
    vp_V: float,
    vgs_start: float,
    vgs_end: float,
    steps: int = 100,
) -> List[Tuple[float, float]]:
    """Generate (VGS, ID) data points for plotting the transfer curve.

    Returns a list of (vgs_V, id_mA) tuples.
    """
    points: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        vgs = vgs_start + (vgs_end - vgs_start) * i / steps
        id_ = transfer_current(idss_mA, vp_V, vgs)
        points.append((vgs, id_))
    return points
