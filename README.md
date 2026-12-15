# JFET Analyzer — ENG29 2121 Lab 05 (Individual Project)

โครงงานเดี่ยว: คำนวณ **N-channel JFET Transfer Characteristic** และหาจุดทำงาน **Self-Bias (Q-point)** ด้วยแบบจำลอง Shockley

## ขอบเขตของโครงงานนี้

- N-channel JFET หนึ่งชนิด
- DC Transfer Characteristic: `ID = IDSS * (1 - VGS/VP)^2` ในช่วง `VP ≤ VGS ≤ 0`
- DC Self-Bias: หาค่า Q-point (`IDQ`, `VGSQ`, `VDSQ`) จาก `VDD, RD, RS, IDSS, VP`
- ตรวจเงื่อนไขแบบจำลอง (`VDS ≥ VGS − VP`) แสดง Warning เมื่อโมเดลใช้ไม่ได้
- แสดงหน่วยชัดเจน (mA, kΩ, V)

## โครงสร้างไฟล์ (ตัวอย่าง)

```text
jfet-analyzer/
├── README.md
├── .gitignore
├── docs/
│   ├── ideas.md          # ไอเดียของนักศึกษา (Before AI) + คำทบทวนจาก AI (AI Review)
│   ├── design.md         # Requirements, I/O Contract, Data Flow Diagram
│   └── validation.md     # เปรียบเทียบคำนวณมือกับผลจากโปรแกรม (≥4 กรณี)
├── src/
│   ├── jfet_model.py     # Transfer current & curve samples
│   └── self_bias.py      # Q-point & operating-region check
└── outputs/
    └── transfer_curve.png  (ไม่บังคับ commit)
```

## การติดตั้งและรัน

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install matplotlib   # ติดตั้งถ้าต้องการวาดกราฟ
python src/jfet_model.py
```

> หมายเหตุ: Lab 5 **ไม่บังคับ Flask, ngspice, Playwright หรือ GUI** ใช้ Python CLI / Jupyter / ง่าย ๆ ก็พอ

## ชิ้นงานที่ต้องส่ง (ตรวจใน Moodle)

1. GitHub Repository URL + Commit SHA ของโปรเจกต์นี้ (สร้างใหม่ ไม่ใช่ Repo BJT เดิม)
2. `docs/ideas.md` — ไอเดียของคุณก่อนใช้ AI + คำทบทวนจาก AI
3. `docs/design.md` — Requirements และ Architecture Diagram
4. โปรแกรม Python ที่รันได้จริง (Transfer Curve + Self-Bias Q-point)
5. `docs/validation.md` — เปรียบเทียบคำนวณมือกับผลโปรแกรม อย่างน้อย 4 กรณี
