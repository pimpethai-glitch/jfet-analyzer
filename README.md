# JFET Analyzer — Lab 05 (ENG29 2121, ภาค 2/2569)

โปรแกรม Python คำนวณ **N-channel JFET Transfer Characteristic** และ **DC Self-Bias Q-point** ตามแบบจำลอง Shockley  
โครงงานนี้แยกจาก BJT DC Bias Web App เดิม เป็น repository ใหม่สำหรับ Lab 05 โดยเฉพาะ

## โครงสร้างไฟล์

```
jfet-analyzer/
├── README.md
├── requirements.txt
├── src/
│   ├── jfet_model.py    # Transfer characteristic (Shockley equation)
│   └── self_bias.py     # Self-bias Q-point solver + region check
├── tests/
│   └── test_jfet.py     # Unit tests (unittest, standard library)
├── docs/
│   ├── ideas.md         # Student brainstorming (Before AI + AI Review)
│   ├── design.md        # Requirements, Input/Output contract, Architecture
│   └── validation.md    # Verification cases J1–J6
└── outputs/
    └── transfer_curve.png  # Transfer curve plot (generated)
```

## ความสามารถ

- คำนวณกระแส drain `I_D` จากสมการ Shockley:  
  `I_D = I_DSS * (1 − V_GS / V_P)^2` สำหรับ `V_P ≤ V_GS ≤ 0`
- ตรวจพื้นที่ทำงาน: cutoff (`V_GS ≤ V_P`), ช่วงนอกขอบเขต (`V_GS > 0`)
- หาจุดทำงาน Q ของวงจร self-bias (gate grounded, `I_G ≈ 0`)
- ตรวจเงื่อนไข saturation: `V_DS ≥ V_GS − V_P` พร้อมแสดง warning ถ้าโมเดลใช้ไม่ได้
- แสดงกราฟ transfer curve (`I_D` vs `V_GS`) พร้อมหน่วย

## กราฟ Transfer Characteristic

ตัวอย่างกราฟ (IDSS = 8 mA, VP = −4 V, ช่วง VGS = −4 V ถึง 0 V):

![JFET Transfer Characteristic](outputs/transfer_curve.png?v=2)

## หน่วยที่ใช้

กระแสเป็น **mA**, แรงดันเป็น **V**, ความต้านทานเป็น **kΩ**  
(หน่วยสอดคล้องกัน: mA × kΩ = V) ห้ามผสมหน่วยโดยไม่แปลง

## การติดตั้งและรัน

```bash
# ติดตั้ง matplotlib สำหรับวาดกราฟ (ไม่บังคับหากไม่ต้องการกราฟ)
# บน Windows ให้ใช้ py (Python launcher); บนระบบอื่นอาจใช้ python หรือ python3
py -m pip install matplotlib

# รันโปรแกรมตัวอย่าง
py -m src.jfet_model

# รันบททดสอบหน่วย (standard library unittest)
py -m unittest discover -s tests -v
```

## ตัวอย่างการใช้งาน

```python
from src.jfet_model import transfer_current, transfer_curve
from src.self_bias import solve_self_bias

# Transfer: IDSS = 8 mA, VP = −4 V, VGS = −2 V
id_ = transfer_current(8.0, -4.0, -2.0)
print(f"ID = {id_:.3f} mA")

# Self-bias: VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V
result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
print(f"IDQ = {result.id_mA:.3f} mA, VGSQ = {result.vgs_V:.3f} V, VDS = {result.vds_V:.3f} V")
print(f"Status: {result.status}")
if result.warning:
    print(f"Warning: {result.warning}")
```

## เอกสารประกอบ

- `docs/ideas.md` — โครงร่างโครงงานก่อนใช้ AI และข้อเสนอแนะจาก AI
- `docs/design.md` — โครงสร้างและข้อกำหนด (Requirements / Architecture)
- `docs/validation.md` — บันทึกการตรวจสอบผล (≥ 4 กรณีทดสอบ)

---

หมายเหตุ: ใช้ forward-active approximation (β คงที่, VBE คงที่) ไม่ใช่ SPICE  
ผลที่อยู่นอกช่วง forward-active จะมี warning เสมอ ห้ามนำเสนอเป็นค่าที่เชื่อถือได้
