"""JFET Analyzer — โปรแกรมหลักสำหรับคำนวณ Transfer Characteristic และ Self-Bias Q-point

รันคำสั่ง:  py main.py

หน่วย: กระแส mA, แรงดัน V, ความต้านทาน kΩ (mA × kΩ = V)
"""

from src.jfet_model import transfer_current, transfer_curve
from src.self_bias import solve_self_bias


def print_header(title: str) -> None:
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


def demo_transfer_characteristic() -> None:
    """ตัวอย่างคำนวณ Transfer Characteristic (กรณี J1–J3)."""
    print_header("TRANSFER CHARACTERISTIC (Shockley Equation)")
    print("สูตร: ID = IDSS * (1 - VGS/VP)^2   สำหรับ VP ≤ VGS ≤ 0")
    print("หน่วย: IDSS = mA, VP = V, VGS = V, ID = mA\n")

    idss = 8.0   # mA
    vp = -4.0    # V

    # J1: VGS = 0 → ID = IDSS
    id_ = transfer_current(idss, vp, 0.0)
    print(f"J1: VGS = 0 V   →  ID = {id_:.3f} mA  (ควรเท่ากับ IDSS = {idss} mA)")

    # J2: VGS = VP → cutoff
    id_ = transfer_current(idss, vp, vp)
    print(f"J2: VGS = {vp} V (VP)   →  ID = {id_:.3f} mA  (cutoff ≈ 0)")

    # J3: VGS = -2 V
    id_ = transfer_current(idss, vp, -2.0)
    print(f"J3: VGS = -2 V   →  ID = {id_:.3f} mA  (คำนวณด้วยมือ: 8*(1-(-2)/(-4))^2 = 2.000 mA)")

    # แสดงชุดข้อมูลสำหรับวาดกราฟ
    print("\nชุดข้อมูล Transfer Curve (ตัวอย่าง 5 จุด):")
    pts = transfer_curve(idss, vp, vp, 0.0, steps=4)
    for vgs, id_ in pts:
        print(f"  VGS = {vgs:6.2f} V   ID = {id_:7.3f} mA")

    print("\nคำสั่งสร้างกราฟ:  py make_plot.py")


def demo_self_bias() -> None:
    """ตัวอย่างคำนวณ Self-Bias Q-point (กรณี J4–J5)."""
    print_header("SELF-BIAS Q-POINT")
    print("วงจร: Gate grounded, IG ≈ 0, VGS = -ID * RS")
    print("หน่วย: VDD = V, RD = kΩ, RS = kΩ, IDSS = mA, VP = V\n")

    # J4: VDD=15, RD=2, RS=1, IDSS=8, VP=-4 → IDQ=2, VGSQ=-2, VDSQ=9, valid
    print("กรณี J4: VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V")
    result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
    print(f"  → IDQ = {result.id_mA:.3f} mA")
    print(f"  → VGSQ = {result.vgs_V:.3f} V")
    print(f"  → VDS  = {result.vds_V:.3f} V")
    print(f"  → สถานะ = {result.status}")
    if result.warning:
        print(f"  → Warning: {result.warning}")
    print("  ตรวจ: VGS = -ID*RS = -2*1 = -2 V (อยู่ในช่วง VP ≤ VGS ≤ 0: -4 ≤ -2 ≤ 0 ✓)")
    print("  ตรวจ: VDS ≥ VGS - VP → 9 ≥ -2 - (-4) = 2 ✓ (saturation)")

    # J5: VDD=6 (จาก J4) → warning
    print("\nกรณี J5: VDD = 6 V (เปลี่ยนจาก J4), RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V")
    result = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
    print(f"  → IDQ = {result.id_mA:.3f} mA")
    print(f"  → VGSQ = {result.vgs_V:.3f} V")
    print(f"  → VDS  = {result.vds_V:.3f} V")
    print(f"  → สถานะ = {result.status}")
    if result.warning:
        print(f"  → Warning: {result.warning}")
    print("  ตรวจ: VDS ≥ VGS - VP → 0 ≥ -2 - (-4) = 2 → 0 ≥ 2 ✗ (ไม่อยู่ใน saturation)")


def main() -> None:
    print("JFET Analyzer — ENG29 2121 Lab 05")
    print("N-channel JFET Transfer Characteristic และ Self-Bias Q-point")

    demo_transfer_characteristic()
    demo_self_bias()

    print("\n" + "=" * 50)
    print("จบการทำงาน")
    print("=" * 50)


if __name__ == "__main__":
    main()
