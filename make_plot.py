"""สร้างกราฟ transfer characteristic ของ JFET แล้วบันทึกเป็นไฟล์ PNG.

ใช้ค่าตัวอย่าง: IDSS = 8 mA, VP = −4 V, วาดจาก VGS = −4 V ถึง 0 V
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.jfet_model import transfer_curve

IDSS = 8.0   # mA
VP = -4.0    # V

pts = transfer_curve(IDSS, VP, VP, 0.0, steps=200)
vgs = [p[0] for p in pts]
id_ = [p[1] for p in pts]

plt.figure(figsize=(8, 5))
plt.plot(vgs, id_, "b-", linewidth=2, label="Shockley model")
plt.axhline(0, color="k", linewidth=0.5)
plt.axvline(0, color="k", linewidth=0.5)
plt.grid(True, alpha=0.3)
plt.xlabel(r"$V_{GS}$ (V)")
plt.ylabel(r"$I_D$ (mA)")
plt.title(f"JFET Transfer Characteristic (I$_{{DSS}}$={IDSS} mA, V$_P$={VP} V)")
plt.legend()
plt.tight_layout()

out_path = os.path.join("outputs", "transfer_curve.png")
plt.savefig(out_path, dpi=150)
print(f"Saved {out_path}")
