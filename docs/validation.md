# บันทึกการตรวจสอบผล — JFET Analyzer (Validation)

กรณีทดสอบตามใบงาน Lab 05 (J1–J6)  
ทุกกรณีรันจริงด้วยโปรแกรมและเปรียบเทียบกับการคำนวณด้วยมือ (สมการ Shockley)

## สภาพแวดล้อมที่ทดสอบ
- Python 3.15.2
- โค้ด: `src/jfet_model.py`, `src/self_bias.py`
- บททดสอบ: `tests/test_jfet.py` (unittest, standard library)

## ผลการทดสอบ (รันจริงจาก unittest)

| Case | อินพุต | สิ่งที่ต้องตรวจ | ผลที่สังเกตได้ (Observed) | ผล |
|------|--------|----------------|--------------------------|-----|
| J1 | I_DSS=8 mA, V_P=−4 V, V_GS=0 V | ที่ V_GS = 0, I_D ต้องเท่ากับ I_DSS | I_D = 8.000000 mA | PASS |
| J2 | I_DSS=8 mA, V_P=−4 V, V_GS=−4 V | กระแสที่ cutoff ควรเข้าใกล้ศูนย์ | I_D = 0.000000 mA | PASS |
| J3 | I_DSS=8 mA, V_P=−4 V, V_GS=−2 V | แสดงการคำนวณด้วย Shockley และเปรียบเทียบกับโปรแกรม | I_D = 2.000000 mA (คำนวณด้วยมือ: 8×(1−(−2)/(−4))² = 8×0.25 = 2) | PASS |
| J4 | V_DD=15 V, R_D=2 kΩ, R_S=1 kΩ, I_DSS=8 mA, V_P=−4 V | คำนวณ Q-point, ตรวจ V_GS = −I_D·R_S, V_DS และ Operating Region | I_DQ=2.000000 mA, V_GSQ=−2.000000 V, V_DSQ=9.000000 V, status=valid | PASS |
| J5 | V_DD=6 V (จาก J4, เปลี่ยนเฉพาะ V_DD) | ตรวจว่าใช้สมการ Shockley ได้หรือไม่; ต้องมี Warning ถ้าไม่ผ่าน | I_DQ=2.000000 mA, V_DSQ=0.000000 V, V_GS−V_P=2 V → V_DS < V_GS−V_P, status=warning | PASS |
| J6 | V_P=4 V (≥0) หรือ V_GS=0.5 V (>0) | ตรวจ Input Validation / Model Limit และ Error Message | ValueError: "VP must be negative..." / "VGS > 0 is out of scope..." | PASS |

## การคำนวณอ้างอิง (ตัวอย่าง)

### การคำนวณ Transfer (กรณี J3)
สมการ Shockley:
```
I_D = I_DSS × (1 − V_GS / V_P)²
    = 8 × (1 − (−2) / (−4))²
    = 8 × (1 − 0.5)²
    = 8 × 0.25
    = 2 mA
```
ผลจากโปรแกรม: I_D = 2.000000 mA → ตรงกัน

### การคำนวณ Self-Bias Q-point (กรณี J4)
สมการ self-bias (gate grounded, I_G ≈ 0):
```
V_GS = −I_D × R_S
```
แทนในสมการ Shockley:
```
I_D = 8 × (1 − (−I_D × 1) / (−4))²
    = 8 × (1 − I_D/4)²
```
แก้ด้วย bisection → ได้ I_D = 2 mA

ตรวจค่าอื่น ๆ:
```
V_GSQ = −2 × 1 = −2 V      (อยู่ในช่วง V_P ≤ V_GS ≤ 0: −4 ≤ −2 ≤ 0 ✓)
V_DSQ = 15 − 2×(2+1) = 15 − 6 = 9 V
เงื่อนไข saturation: V_DS ≥ V_GS − V_P → 9 ≥ −2 − (−4) = 2 ✓
```
สรุป: status = valid

### การคำนวณกรณี Warning (กรณี J5)
ใช้พารามิเตอร์เดียวกับ J4 แต่เปลี่ยน V_DD = 6 V:
```
I_DQ = 2 mA (เดียวกับ J4 เพราะไม่ขึ้นกับ V_DD)
V_GSQ = −2 V
V_DSQ = 6 − 2×(2+1) = 6 − 6 = 0 V
เงื่อนไข saturation: V_DS ≥ V_GS − V_P → 0 ≥ −2 − (−4) = 2 → 0 ≥ 2 ✗
```
สรุป: status = warning, แจ้งว่า VDS < VGS − VP โมเดลอาจใช้ไม่ได้

## ข้อสังเกต
- ผลจากโปรแกรมตรงกับการคำนวณด้วยมือทุกกรณี
- กรณี J5 แสดง warning อย่างถูกต้องเมื่อ V_DS ต่ำเกินไปสำหรับเงื่อนไข saturation
- Input validation (J6) ทำงานถูกต้อง ป้องกันไม่ให้แสดงค่าที่ไม่น่าเชื่อถือ
