# เอกสารออกแบบ — JFET Analyzer (Design)

## Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือคำนวณ transfer characteristic และ Q-point ของ N-channel JFET แบบ self-bias ที่ตรวจสอบได้ โดยต้องแสดงหน่วยชัดเจน ตรวจช่วงการทำงานทางฟิสิกส์ และแจ้ง warning เมื่อโมเดล Shockley ใช้ไม่ได้ แทนที่จะแสดงค่าที่ผิดว่าเป็นผลที่ถูกต้อง

## Functional Requirements (อย่างน้อย 3 ข้อ)

| ID | ข้อกำหนด | อินพุต | เอาต์พุต |
|----|-----------|--------|----------|
| FR-01 | คำนวณกระแส drain I_D จากสมการ Shockley | I_DSS (mA), V_P (V), V_GS (V) | I_D (mA) หรือข้อผิดพลาด |
| FR-02 | สร้างชุดข้อมูล transfer curve สำหรับวาดกราฟ | I_DSS (mA), V_P (V), ช่วง V_GS | รายการ (V_GS, I_D) พร้อมหน่วย |
| FR-03 | หาจุดทำงาน Q ของวงจร self-bias | V_DD (V), R_D (kΩ), R_S (kΩ), I_DSS (mA), V_P (V) | I_DQ, V_GSQ, V_DSQ, สถานะ, warning |

## Non-functional Requirements (อย่างน้อย 2 ข้อ)

| ID | ข้อกำหนด |
|----|-----------|
| NFR-01 | ทุกค่าที่แสดงต้องมีหน่วยกำกับชัดเจน (mA, V, kΩ) และหน่วยต้องสอดคล้องกันทั้งระบบ |
| NFR-02 | หากอินพุตผิด (เช่น V_P ≥ 0, V_GS > 0, I_DSS ≤ 0) ต้องแจ้งข้อผิดพลาด ไม่แสดงผลสำเร็จ |
| NFR-03 | โค้ดต้องรันได้ด้วย Python standard library เท่านั้น (ไม่บังคับใช้ package ภายนอกยกเว้น matplotlib สำหรับกราฟ) |

## Acceptance Criteria (อย่างน้อย 4 กรณี)

| ID | อินพุต | ผลที่คาดหวัง |
|----|--------|--------------|
| AC-01 (J1) | I_DSS=8, V_P=−4, V_GS=0 | I_D = 8 mA (= I_DSS) |
| AC-02 (J2) | I_DSS=8, V_P=−4, V_GS=−4 | I_D ≈ 0 mA (cutoff) |
| AC-03 (J3) | I_DSS=8, V_P=−4, V_GS=−2 | I_D = 2 mA |
| AC-04 (J4) | V_DD=15, R_D=2, R_S=1, I_DSS=8, V_P=−4 | I_DQ=2 mA, V_GSQ=−2 V, V_DSQ=9 V, status=valid |
| AC-05 (J5) | V_DD=6 (จาก J4) | V_DS=0 < V_GS−VP=2 → status=warning |
| AC-06 (J6) | V_P=4 (≥0) หรือ V_GS=0.5 (>0) | ValueError (input validation) |

## Out-of-Scope
- AC analysis, MOSFET modeling, SPICE simulation
- Web UI / Flask / ngspice / GUI
- การปรับค่า Parameter แบบอัตโนมัติหรือ optimization

## Input / Output Contract

**หน่วยที่ใช้ (สอดคล้องกันทั้งระบบ):**
- กระแส: **mA**
- แรงดัน: **V**
- ความต้านทาน: **kΩ**
- (mA × kΩ = V, จึงคูณกันตรง ๆ ได้โดยไม่ต้องแปลง)

**อินพุต:** I_DSS, V_P, V_GS, V_DD, R_D, R_S พร้อมหน่วยและขอบเขตค่า  
**เอาต์พุต:** I_D (mA), V_GS (V), V_DS (V), สถานะ (valid/warning), ข้อความ warning  
**กรณีให้คำตอบไม่ได้:** V_P ≥ 0, V_GS > 0, I_DSS ≤ 0, หรือไม่มี root ในช่วงทางฟิสิกส์ → แจ้งข้อผิดพลาดหรือ warning

## Architecture Diagram (Data Flow)

```mermaid
flowchart TD
    A[User Inputs<br/>I_DSS, V_P, V_GS, V_DD, R_D, R_S<br/>หน่วย: mA, V, kΩ]
    B[Validate<br/>ตรวจหน่วยและขอบเขต<br/>Error ≠ result]
    C[Transfer Model<br/>Shockley: ID = IDSS*(1−VGS/VP)^2<br/>VP ≤ VGS ≤ 0]
    D[Self-Bias Solver<br/>Bisection on ID<br/>VGS = −ID·RS]
    E[Results<br/>I_DQ, V_GSQ, V_DSQ<br/>สถานะ + warning]
    F[Plot<br/>กราฟ I_D vs V_GS<br/>แกนและหน่วยครบ]
    G[Student Verify<br/>สมการอ้างอิง + กรณีทดสอบ]

    A --> B
    B --> C
    B --> D
    C --> F
    D --> E
    E --> G
    F --> G
```

คำอธิบายโมดูลแต่ละส่วน:

1. **User Inputs** — รับพารามิเตอร์ JFET จากผู้ใช้หรือจากสคริปต์ทดสอบ
2. **Validate** — ตรวจสอบว่าพารามิเตอร์ถูกต้อง (I_DSS > 0, V_P < 0, V_GS ≤ 0 ฯลฯ) ถ้าไม่ถูกต้องให้ยกเลิกและแจ้งข้อผิดพลาด
3. **Transfer Model** (`src/jfet_model.py`) — คำนวณ I_D จากสมการ Shockley ในช่วงที่ถูกต้อง และสร้างข้อมูลสำหรับวาดกราฟ
4. **Self-Bias Solver** (`src/self_bias.py`) — หาค่า ID โดยใช้ bisection method แทนสมการ VGS = −ID·RS ร่วมกับ Shockley จากนั้นคำนวณ V_GSQ และ V_DSQ
5. **Results** — คืนค่าเป็น `BiasResult` ประกอบด้วย I_D (mA), V_GS (V), V_DS (V), สถานะ, และข้อความ warning
6. **Plot** — วาดกราฟ transfer curve (I_D vs V_GS) แกน X เป็น V_GS (V), แกน Y เป็น I_D (mA)
7. **Student Verify** — นักศึกษาตรวจผลด้วยสมการอ้างอิงและบันทึกผลใน `docs/validation.md`

---

**Design reviewed and approved by me**  
นักศึกษาตรวจสอบแล้วว่าแผนภูมิข้อมูลข้างต้นสอดคล้องกับโมดูลจริงในโค้ด (src/jfet_model.py, src/self_bias.py) หน่วยถูกต้อง และการไหลของข้อมูลจากอินพุตผ่านการตรวจสอบ แยกเป็นโมดูล Transfer และ Self-Bias แล้วจึงแสดงผลและตรวจสอบ เหมาะสมสำหรับโครงงานขนาดนี้ที่ต้องการความเรียบง่าย ตรวจสอบได้ และไม่มี dependency เกินจำเป็น
