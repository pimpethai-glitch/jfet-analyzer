"""สร้างกราฟ transfer characteristic ของ JFET แล้วบันทึกเป็นไฟล์ PNG.

ใช้ค่าตัวอย่าง: IDSS = 8 mA, VP = −4 V, วาดจาก VGS = −4 V ถึง 0 V
คำนวณจุด Q (Self-Bias) ด้วยโมดูลจริง: VDD=15 V, RD=2 kΩ, RS=1 kΩ
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.jfet_model import transfer_curve
from src.self_bias import solve_self_bias

IDSS = 8.0   # mA
VP = -4.0    # V
VDD = 15.0   # V
RD = 2.0     # kΩ
RS = 1.0     # kΩ

pts = transfer_curve(IDSS, VP, VP, 0.0, steps=200)
vgs = [p[0] for p in pts]
id_ = [p[1] for p in pts]

# Q-point from self-bias (same module logic)
q = solve_self_bias(VDD, RD, RS, IDSS, VP)

plt.figure(figsize=(8, 5))
plt.plot(vgs, id_, "b-", linewidth=2, label="Shockley model")

# Plot Q point
if q.status == "valid":
    plt.plot([q.vgs_V, q.vgs_V], [0, q.id_mA], color="#a7c6c3", linestyle="--", linewidth=1.5)
    plt.plot([VP, q.vgs_V], [q.id_mA, q.id_mA], color="#a7c6c3", linestyle="--", linewidth=1.5)
    plt.plot(q.vgs_V, q.id_mA, "o", color="#a65a2c", markersize=8, label=f"Q-point ({q.vgs_V:.2f} V, {q.id_mA:.2f} mA)")
    plt.annotate("Q", (q.vgs_V, q.id_mA), textcoords="offset points", xytext=(8, 8),
                 fontsize=12, fontweight="bold", color="#815025")
else:
    # still show the point but mark warning
    plt.plot(q.vgs_V, q.id_mA, "x", color="#a65a2c", markersize=8,
             label=f"Q-point (warning): ({q.vgs_V:.2f} V, {q.id_mA:.2f} mA)")

plt.axhline(0, color="k", linewidth=0.5)
plt.axvline(0, color="k", linewidth=0.5)
plt.grid(True, alpha=0.3)
plt.xlabel(r"$V_{GS}$ (V)")
plt.ylabel(r"$I_D$ (mA)")
plt.title(f"JFET Transfer Characteristic (IDSS={IDSS} mA, VP={VP} V)\nSelf-Bias Q-point: VDD={VDD} V, RD={RD} kΩ, RS={RS} kΩ")
plt.legend()
plt.tight_layout()

out_path = os.path.join("outputs", "transfer_curve.png")
plt.savefig(out_path, dpi=150)
print(f"Saved {out_path}")
print(f"Q-point: IDQ={q.id_mA:.3f} mA, VGSQ={q.vgs_V:.3f} V, VDS={q.vds_V:.3f} V, status={q.status}")