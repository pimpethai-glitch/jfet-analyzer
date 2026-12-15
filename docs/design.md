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

## Diagram ช่วยแก้ไขปัญหา Input/Output และเงื่อนไขการทำงาน

### Diagram 1: แยกอินพุต/เอาต์พุตระหว่าง Transfer และ Self-Bias

แก้ปัญหา: ในวงจร self-bias `V_GS` **ไม่ใช่ค่าป้อนอิสระ** แต่เกิดจาก `V_GS = −I_D × R_S` ดังนั้นต้องแยกโมดูลออกจากกันชัดเจน ไม่งั้นจะคำนวณ Q-point ไม่ได้

```mermaid
flowchart TD
    subgraph Input ["อินพุตแยกตามส่วน"]
        T1[Transfer:<br/>I_DSS (mA), V_P (V), V_GS (V)]
        S1[Self-Bias:<br/>V_DD (V), R_D (kΩ), R_S (kΩ),<br/>I_DSS (mA), V_P (V)]
    end

    subgraph Transfer ["Transfer Model (FR-01)"]
        T2[Validate: V_P < 0, V_GS ≤ 0]
        T3[Shockley:<br/>I_D = I_DSS*(1−VGS/VP)^2]
        T4[Output:<br/>I_D (mA)]
    end

    subgraph SelfBias ["Self-Bias Solver (FR-03)"]
        S2[Validate: V_P < 0,<br/>V_DD > 0, R_D ≥ 0, R_S > 0]
        S3[Bisection on ID:<br/>VGS = −ID·RS]
        S4[VDS = VDD − ID·(RD+RS)]
        S5[Check Saturation:<br/>VDS ≥ VGS − VP]
        S6[Output:<br/>I_DQ, V_GSQ, V_DS,<br/>สถานะ + warning]
    end

    T1 --> T2
    T2 --> T3
    T3 --> T4
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
```

### Diagram 2: วงจร Self-Bias และสมการ V_GS

แสดงที่มาของ `V_GS = −I_D × R_S` และ `V_DS = V_DD − I_D × (R_D + R_S)` ว่าทำไมจึงต้องมี `R_D` และ `R_S` เป็นอินพุต

```mermaid
flowchart LR
    VDD[+VDD] --> RD[R_D]
    RD --> D[Drain]
    D -->|I_D| JFET[N-channel JFET]
    JFET --> S[Source]
    S --> RS[R_S]
    RS --> GND[GND]
    G[Gate] -->|R_G| GND
    G -.->|I_G ≈ 0| JFET
    S -.->|V_S = I_D·R_S| VGS[V_GS = V_G − V_S<br/>= 0 − I_D·R_S<br/>= −I_D·R_S]
    D -.->|V_D| VDS[V_DS = V_D − V_S<br/>= V_DD − I_D·R_D − I_D·R_S<br/>= V_DD − I_D·(R_D + R_S)]
```

### Diagram 3: ตรวจสอบเงื่อนไขการทำงาน (Validation Flowchart)

แสดงขั้นตอนตรวจสอบว่า `V_P` เป็นลบหรือไม่, `V_GS` เกิน 0 หรือไม่, cutoff หรือไม่, และเงื่อนไข saturation `V_DS ≥ V_GS − V_P` ผ่านหรือไม่

```mermaid
flowchart TD
    Start([เริ่มคำนวณ])
    CheckVP{V_P ≥ 0?}
    ErrorVP[Error: V_P ต้องเป็นลบ<br/>สำหรับ JFET N-channel]
    CheckVGS{V_GS > 0?}
    ErrorVGS[Error: V_GS > 0<br/>นอกขอบเขต Lab]
    CheckCutoff{V_GS ≤ V_P?}
    Cutoff[I_D ≈ 0 (cutoff)]
    Shockley[I_D = I_DSS*(1−VGS/VP)^2]
    CheckSat{V_DS ≥ V_GS − V_P?}
    Valid[สถานะ: valid<br/>ค่าเชื่อถือได้]
    Warning[สถานะ: warning<br/>VDS < V_GS − V_P<br/>โมเดลอาจใช้ไม่ได้]

    Start --> CheckVP
    CheckVP -->|ใช่| ErrorVP
    CheckVP -->|ไม่ใช่| CheckVGS
    CheckVGS -->|ใช่| ErrorVGS
    CheckVGS -->|ไม่ใช่| CheckCutoff
    CheckCutoff -->|ใช่| Cutoff
    CheckCutoff -->|ไม่ใช่| Shockley
    Shockley --> CheckSat
    CheckSat -->|ใช่| Valid
    CheckSat -->|ไม่ใช่| Warning
```

## Diagram อ้างอิงจากตัวอย่างในไฟล์ Lab05 HTML

### Diagram 4: วงจร Self-Bias และกราฟ Transfer Characteristic

อ้างอิงจาก **ภาพที่ 1** ในไฟล์ `Lab05_JFET_Project_Design_2-2569.html` (บรรทัด 72–134) แสดงวงจร N-channel JFET Self-Bias และกราฟ Transfer Characteristic เชิงแนวคิด

```mermaid
flowchart TD
    subgraph Circuit ["วงจร N-channel JFET Self-Bias"]
        VDD[+VDD] --> RD[R_D]
        RD --> D[Drain]
        D -->|I_D| Q[Q1 N-JFET]
        Q --> S[Source]
        S --> RS[R_S]
        RS --> GND[GND]
        G[Gate] -->|R_G| GND
        G -.->|I_G ≈ 0| Q
        S -.->|V_S = I_D·R_S| VGS[V_GS = V_G − V_S<br/>= −I_D·R_S]
        D -.->|V_D| VDS[V_DS = V_D − V_S<br/>= V_DD − I_D·(R_D + R_S)]
    end

    subgraph Graph ["Transfer Characteristic (Shockley)"]
        VP[V_P < 0] --> Curve[I_D = I_DSS·(1 − VGS/VP)^2]
        Curve --> Qpoint[จุด Q บนเส้นโค้ง]
        Zero[V_GS = 0] --> IDSS[I_D = I_DSS]
        Cutoff[V_GS ≤ V_P] --> ZeroI[I_D ≈ 0]
    end

    Circuit -.->|ผล Q-point| Qpoint
```

### Diagram 5: Student-led Workflow

อ้างอิงจาก **ภาพที่ 2** ในไฟล์ `Lab05_JFET_Project_Design_2-2569.html` (บรรทัด 165–192) แสดงขั้นตอนการทำงานที่นักศึกษาต้องตัดสินใจเองก่อนใช้ AI

```mermaid
flowchart LR
    S1[01 · Individual<br/>คิดโจทย์เอง<br/>No AI yet] --> S2[02 · Own Scope<br/>ร่าง Scope เอง<br/>My decision]
    S2 --> S3[03 · AI Review<br/>ถาม–ท้วง–ชี้ช่องว่าง<br/>Superpowers]
    S3 --> S4[04 · Design & Build<br/>Diagram → Python<br/>AI-assisted]
    S4 --> S5[05 · Verify<br/>นักศึกษาตรวจผล<br/>Engineering check]

    style S1 fill:#e2f3ef,stroke:#07766e,stroke-width:2px
    style S2 fill:#e2f3ef,stroke:#07766e,stroke-width:2px
    style S3 fill:#eef3fa,stroke:#94b7c8,stroke-width:2px
    style S4 fill:#eef3fa,stroke:#94b7c8,stroke-width:2px
    style S5 fill:#fff4ea,stroke:#a65a2c,stroke-width:2px
```

### Diagram 6: Data Flow ของ JFET Analyzer

อ้างอิงจาก **ภาพที่ 3** ในไฟล์ `Lab05_JFET_Project_Design_2-2569.html` (บรรทัด 246–276) แสดงการไหลของข้อมูลจากอินพุตผ่านการตรวจสอบ แยกเป็นโมดูล Transfer และ Self-Bias แล้วจึงแสดงผลและตรวจสอบ

```mermaid
flowchart TD
    A[User Inputs<br/>CLI / Notebook<br/>เลือกได้เอง] --> B[Validate<br/>หน่วย / ขอบเขต<br/>Error ≠ result]
    B --> C[Transfer Model<br/>I_D(VGS) · Curve<br/>VP ≤ VGS ≤ 0]
    B --> D[Self-Bias Solver<br/>Q-point · Region Check]
    C --> F[Results<br/>ตาราง + กราฟ<br/>Valid / Warning]
    D --> F
    F --> G[Student Verify<br/>สมการ + กรณีทดสอบ]

    style A fill:#fff,stroke:#9ab6c5,stroke-width:2px
    style B fill:#fff,stroke:#9ab6c5,stroke-width:2px
    style C fill:#e5f5f0,stroke:#07766e,stroke-width:2px
    style D fill:#e5f5f0,stroke:#07766e,stroke-width:2px
    style F fill:#fff,stroke:#9ab6c5,stroke-width:2px
    style G fill:#fff4ea,stroke:#a65a2c,stroke-width:2px
```

---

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
