# Crystal Dice — Nine-Character Sprite Pipeline

วันที่ 2026-11-17 · ต่อจาก `Alexander_8Dir/PERFORMANCE_REPORT.md` · ระบบต้นแบบเท่านั้น ไม่ได้เชื่อมเกม ไม่ได้แก้ระบบกระดาน

## สรุป

**โครงสร้างผลิตตัวละครทั้ง 9 ตัวพร้อมใช้แล้ว ยังมีแค่ Alexander ที่มี Asset ครบ อีก 8 ตัวเป็น Pending**

ทั้ง 8 ตัวมีแค่ภาพการ์ดครึ่งตัวในเกม ซึ่งใช้ยืนยันตัวตนได้แต่ยังไม่พอสร้าง sprite 8 ทิศ จึงไม่ได้สร้าง Asset ตัวละครใหม่ตามข้อกำหนด

**สิ่งที่ทำแล้ว:**

| ส่วน | รายละเอียด |
|---|---|
| ข้อมูลตัวละคร | ทุกตัวมี `character.json` ของตัวเอง: id, ภาพอ้างอิง, ความสูง, ชิ้นส่วนพิเศษ, รายละเอียดข้างเดียว, format |
| Controller | อ่านตัวละครจาก `registry.json` และโหลด Asset แยกตาม Character ID |
| Preview Studio | เลือกตัวละคร ดู Idle/Walk ครบ 8 ทิศ เทียบหลายตัว ดูประสิทธิภาพ ตัวที่ยังไม่มี Asset แสดง Pending |
| QA รายตัว | `qa_character.py` + negative test ที่พิสูจน์ว่าจับข้อผิดพลาดได้จริง |
| QA fixtures 2 ชุด | ทดสอบหลาย texture, ความสูง และจุดหมุนที่ต่างกัน (ข้อมูลทดสอบ ไม่ใช่ตัวละคร) |

**Alexander ยังเป็นตัวอ้างอิงที่ไม่ได้แก้:**
- ไม่ได้สร้างใหม่ ไม่ได้ย้ายไฟล์ rig, animation หรือ atlas
- QA ผ่าน 100/100 รายการ
- ทดสอบซ้ำผ่าน runtime ใหม่: KTX2 UASTC → ASTC 4x4, 60 fps, ไม่มีเฟรมกระโดด

## 1. วิเคราะห์ตัวละครทั้ง 9

ข้อมูล roster มาจาก `characters/character-roster.js` ของเกม (อ่านอย่างเดียว)

| id | ชื่อ | ในเกม | ภาพที่มี | สถานะ pipeline | สิ่งที่เห็นจากการ์ด (ต้องยืนยันจาก turnaround) |
|---|---|---|---|---|---|
| alexander | Alexander | FREE | การ์ด + turnaround + parts + technical rig | **reference** (QA PASS) | ตราที่อกซ้ายของตัวละคร |
| mama (เกม: mamasan) | MAMA | FREE | Master Design + turnaround V4 + แผ่นชิ้นส่วน 8 ทิศ | **ready** (QA PASS 99/99, 2026-11-19) | ดู `characters/mama/qa/MAMA_PRODUCTION_QA.md` |
| milo | Milo | FREE | การ์ด (มุมข้าง) | **ready** (2026-11-23, ข้อ 12) | แว่นกรอบดำ หูฟังไร้สาย เสื้อสีเบจ |
| albert | Albert | LOCKED | การ์ดครึ่งตัว | pending | แว่นกลม เสื้อกรมท่ามีตรา เสื้อยืดขาวด้านใน |
| alice | Alice | LOCKED | การ์ดครึ่งตัว | pending | ผมยาว (ต้องมี hair_back ที่แกว่ง) เสื้อขาว ไม่เห็นท่อนล่าง |
| dylan | Dylan | LOCKED | การ์ดครึ่งตัว | pending | เสื้อขาว เนกไทเขียว กางเกงดำมีเข็มขัด |
| nancy | Nancy | LOCKED | การ์ดครึ่งตัว | pending | ผมรวบ เสื้อขาวติดเข็ม ไม่เห็นท่อนล่าง |
| nicolas | Nicolas | LOCKED | การ์ดครึ่งตัว | pending | ผมน้ำตาล เสื้อเบจ เนกไทเขียวมีตรา |
| noah | Noah | LOCKED | การ์ดครึ่งตัว | pending | แว่น เสื้อเชิ้ตน้ำตาลเปิด เสื้อยืดขาวด้านใน |

- การ์ดเป็นภาพครึ่งตัวสไตล์อนิเมะ ไม่ใช่ chibi เต็มตัว และไม่มีมุมอื่น
- การ์ดอาจถูกพลิกซ้ายขวา จึงห้ามใช้กำหนดด้านของตราหรือรายละเอียดข้างเดียว
- **สิ่งที่ต่างจาก Alexander และระบบต้องรองรับ:**
  - แว่น (milo, albert, noah)
  - หูฟังข้างเดียว (milo)
  - ผมยาวด้านหลัง (alice)
  - เนกไท (dylan, nicolas)
  - เสื้อซ้อนสองชั้น (albert, noah)
  - ท่อนล่างที่อาจเป็นกระโปรง (alice, nancy)
  - ความสูงต่างกัน
- ทั้งหมดนี้ใส่ใน `character.json` ได้ โดยไม่ต้องแก้โค้ด (ดูข้อ 2)

**ส่วนของ tool เดิมที่ผูกกับ Alexander (ตรวจจากโค้ด):**

| ประเภท | รายการ |
|---|---|
| ใช้ซ้ำได้ทันที | rig8, anim8, render8, verify8, fit_v2, rig_v2, atlas_v2, verify_sides, toe_check, debug rig |
| ผูกกับ layout ของแผ่นภาพ | `slice_v2.py` (PANELS) ใช้ได้ถ้าแผ่นใหม่วางตาม `standard_v2` |
| งานซ่อมเฉพาะ Alexander | `repair_v2.py` (ลบแขนจากลำตัวด้านข้าง, วาดตาปิด, ตัดสะโพก, กลับด้านขา) ตัวใหม่เริ่มแบบไม่ซ่อม และป้องกันไว้ตั้งแต่ภาพอ้างอิง |
| prefix ชื่อไฟล์ `alexander_` | แก้ใน `atlas_v2.py` และ `atlas8.py` ให้อ่าน `SPRITE_CHAR_ID` |

- เพิ่มตัวแปร `SPRITE_CHAR_ROOT` / `SPRITE_CHAR_ID` ใน `common.py`
- ถ้าไม่ตั้งค่า เครื่องมือยังชี้ไปที่ Alexander เหมือนเดิมทุกอย่าง

## 2. โครงสร้างโครงการ

```
prototypes/
├─ Alexander_8Dir/                  ตัวอ้างอิงที่ตรวจแล้ว (ไม่ย้าย ไม่สร้างใหม่)
│  ├─ source_v2/ validated_parts/ rigs/ export/ atlas_v2/ (hd, sd: webp + .uastc.ktx2 + .etc1s.ktx2)
│  ├─ tools/                        pipeline เดิม (ตอนนี้รับ SPRITE_CHAR_ROOT / SPRITE_CHAR_ID)
│  └─ integration/                  Crystal Palace test (sprite-character.js re-export runtime ใหม่)
└─ sprite-characters/               ★ pipeline 9 ตัว
   ├─ registry.json                 สร้างอัตโนมัติจาก character.json ทุกตัว (ที่เดียวที่ runtime อ่าน)
   ├─ QA_ROSTER.md                  สรุป QA ทุกตัว
   ├─ NINE_CHARACTER_PIPELINE.md    เอกสารนี้
   ├─ templates/
   │  ├─ character.template.json    schema sprite-character/1
   │  ├─ REFERENCE_SPEC.md          ภาพที่ต้องส่ง + บทเรียนจาก Alexander
   │  └─ REFERENCE_ART_BRIEF.md     วิธีสั่งสร้างภาพ: layout, prompt, เช็กลิสต์ (จากบทเรียน MAMA V2)
   ├─ characters/<id>/              9 ตัว
   │  ├─ character.json             id, สถานะ, ภาพการ์ด, ความสูง, เฟรม, states, ชิ้นพิเศษ, รายละเอียดข้างเดียว, format
   │  ├─ reference/                 แผ่นภาพผลิต 4 แผ่น (ตอนนี้มีแค่ README)
   │  ├─ parts/ rigs/ export/ atlas_v2/   ผลลัพธ์ pipeline ของตัวนั้น
   │  └─ qa/qa_report.json, QA_SUMMARY.md
   │     (alexander/ มีแค่ character.json + qa/ แล้วชี้ asset_root ไป Alexander_8Dir/)
   ├─ _qa_fixtures/qa_tint, qa_short   ข้อมูลทดสอบ (ไม่ใช่ตัวละคร ไม่เข้า roster ของเกม)
   ├─ runtime/sprite-character.js   Character Sprite Controller v2 (ย้ายมาจาก integration/)
   ├─ studio/                       Character Preview Studio
   └─ tools/  scaffold.py · qa_character.py · test_qa_negative.py · make_fixtures.py
```

**ไม่ยึดพิกัดของ Alexander แบบตายตัว:**

| สิ่งที่ต่างกันได้ | มาจากไหน |
|---|---|
| ความสูงของตัวละคร | `world_height` ใน character.json; runtime คำนวณขนาดการ์ดจาก `world_height / figure_height_px` |
| ขนาดช่อง atlas และจุดเท้า | manifest ของแต่ละตัว แยกต่อท่า (`frame_width`, `frame_height`, `feet_anchor`) |
| จุดหมุนและสัดส่วนชิ้นส่วน | rig ของแต่ละตัว (`pv`, `s`, `x`, `y`, `z`) ที่ fit จากภาพอ้างอิงของตัวนั้นเอง |
| tier และ format | แต่ละตัวมีได้ไม่เท่ากัน เช่น มีแค่ sd หรือมีแค่ WebP ช่วงที่ยังผลิตอยู่ |
| ชิ้นพิเศษ | `rig.extra_parts`; QA ตรวจว่ามีครบ |
| รายละเอียดข้างเดียว | `asymmetric_details` |

ผลทดสอบด้วย `qa_short` (สูง 1.45, ช่องแคบ 0.82 เท่า, มีแถบว่าง 24 px ด้านบน):
- การ์ดสูง 1.6545 ตรงกับที่คำนวณจาก manifest ของตัวมันเอง (Alexander 1.8432)
- เท้ายังอยู่บนจุดกำเนิด

## 3. Character Preview Studio

**หน้า:** `http://127.0.0.1:4192/prototypes/sprite-characters/studio/` (เซิร์ฟเวอร์ทดสอบเดิม `palace-alexander-itest`)

**สิ่งที่มี:**
- **รายชื่อ:** 9 ตัวละคร + QA fixtures พร้อมป้ายสถานะ (reference / ready / pending / fixture) และผล QA
- **Idle / Walk 8 ทิศ:**
  - 16 ช่องพร้อมกัน แต่ละช่องล็อกทิศด้วย prop `direction` ใหม่ของ controller
  - Walk เดินอยู่กับที่ที่ความเร็วเท้าล็อก 1.35
- **เทียบหลายตัว:** ตัวละครที่มี Asset ทุกตัวเดินพร้อมกัน และหมุนผ่านทุกทิศ
- **Pending:** แสดงภาพการ์ด, รายการที่ต้องได้ก่อนเริ่มผลิต, สิ่งที่เห็นจากการ์ด และผล QA โดยไม่โหลด Asset ใด ๆ
- **แผงประสิทธิภาพ:**
  - fps, เฟรม p95, draw calls, จำนวน texture, GPU/เพดาน cache, เวลาอัปโหลดนานสุด
  - format ที่ขอ/ที่ใช้, เหตุผล fallback, ตาราง texture แยกตามตัวละคร (KTX2/WebP/MB) และ log
- **สลับ format / tier:** UASTC/WebP และ auto/sd/hd ที่แถบบน (`?fmt=` `?tier=`)
- **ทดสอบอัตโนมัติ:** `?autotest=1` (ข้อ 4)

**ตรวจด้วยตาใน Safari:**
- 16 ช่องของ Alexander หันถูกทุกทิศ พร้อมใน 531 ms, UASTC → ASTC 4x4, 60 fps
- หน้า Pending ของ Alice แสดงครบ
- โหมดเทียบ: Alexander, qa_short (เตี้ยกว่า) และ qa_tint (เสื้อเขียวน้ำทะเล) เดินพร้อมกัน ตาราง texture แยกตัวถูก

## 4. ผลทดสอบ

### 4.1 Studio autotest (Chrome headless GPU / Safari)

| ทดสอบ | Chrome UASTC | Safari UASTC | Chrome WebP | Chrome `ktx2fail=file` | Chrome `ktx2fail=loader` |
|---|---|---|---|---|---|
| roster: 9 ตัว + สถานะ + ผล QA | ✅ | ✅ | ✅ | ✅ | ✅ |
| Alexander 16/16 ช่องถูกท่าถูกทิศ | ✅ KTX2 16 | ✅ KTX2 16 | ✅ WebP 16 | ✅ KTX2 8 + WebP 8 | ✅ WebP 16 |
| qa_tint 16/16 | ✅ KTX2 16 | ✅ KTX2 16 | ✅ WebP 16 | ✅ KTX2 8 + WebP 8 | ✅ WebP 16 |
| qa_short 16/16 (ตั้งไว้เป็น WebP อย่างเดียว) | ✅ WebP 16 | ✅ WebP 16 | ✅ | ✅ | ✅ |
| ความสูงการ์ดตาม manifest ของแต่ละตัว | ✅ ทั้ง 3 | ✅ | ✅ | ✅ | ✅ |
| Pending 8 ตัว: แสดง Pending, โหลด atlas 0, network ใต้โฟลเดอร์ 0 | ✅ | ✅ | ✅ | ✅ | ✅ |
| เทียบ 3 ตัว (texture ต่างกัน) | 59.9 fps, p95 16.9 ms | 60 fps, p95 18 ms | 60.1 fps | 60 fps | 60 fps |

- ผลอยู่ที่ `Alexander_8Dir/integration/results/studio-*.json`
- **เวลาพร้อม** (ทั้ง 16 ช่องแสดงท่าของตัวเอง):
  - qa_tint 344–362 ms, qa_short 361–570 ms
  - Alexander ครั้งแรก 1.0 วินาที เพราะรวมการโหลดหน้าและตัวแปลง KTX2
- **Cache:**
  - ทุกตัวมีรายการ cache แยกกัน (key = URL ของตัวนั้น) ตาราง `byCharacter` แยกถูกทุกครั้ง
  - เลือก Alexander ซ้ำหลังดูอีก 2 ตัว ต้องโหลดใหม่ 6 ไฟล์ เพราะ qa_short ที่เป็น WebP ใช้ 88 MB ดันรวมเกินเพดาน 128 MB จน atlas เก่าถูกทิ้ง 8 ไฟล์
  - ระบบไม่เกินเพดานเลย (overBudgetFrames 0) ตรงตามที่ออกแบบ
  - ตัวละครที่มี KTX2 ใช้แค่ 24 MB ต่อชุด จึงอยู่ร่วมกันได้หลายตัวกว่ามาก
- **ข้อสังเกต:** ค่า `active: "mixed"` ของสถานะรวมรวมตัวที่ตั้งใจใช้ WebP (qa_short) ไว้ด้วย ต้องดูความจริงรายตัวจากตาราง `byCharacter`

### 4.2 Alexander ผ่าน runtime ใหม่

- perftest ใน Crystal Palace (`Alexander_8Dir/integration`): UASTC → ASTC 4x4, KTX2 16 atlas, 24.3 MB, 60 fps, ไม่มีเฟรมกระโดด
- หน้าทดสอบเดิมใช้ได้ทั้งหมด เพราะ `integration/sprite-character.js` re-export runtime ใหม่

### 4.3 QA รายตัว (`tools/qa_character.py --all` → `QA_ROSTER.md`)

| id | ผล | หมายเหตุ |
|---|---|---|
| alexander | **PASS** 100/100 | ด้านล่าง |
| mama | **PASS** 99/99 | ผลิตครบ 8 ทิศ (2026-11-19) |
| milo | **PASS 100/100** | ผลิตเสร็จ 2026-11-23 (ข้อ 12) |
| albert, alice, dylan, nancy, nicolas, noah | **PENDING** | รอแผ่นภาพผลิต |
| qa_tint, qa_short | **PASS** 17/17 | |

ผลของ Alexander:
- rig 8 ทิศ: ชื่อชิ้น, ด้านซ้าย-ขวา, ภาพ, จุดหมุน, parent และลำดับการซ้อน
- manifest 2 tier, format 3 แบบ, ขนาดไฟล์จริงตรงกับ manifest
- พิกเซลรายเฟรม และผลตรวจละเอียดเดิม:
  - ตรา และทิศรองเท้า: ผ่าน
  - แขนโผล่ออกจากแขนเสื้อ: 0 px
  - ช่องคอใหญ่สุด 128 px (ไม่เกินเกณฑ์ QA_Report_v4)
  - ขา near/far ทุกเฟรม และ loop ต่อเนื่อง: ผ่าน

**Negative test (`tools/test_qa_negative.py`):**
- สร้างตัวละครพังชั่วคราวที่ฝังข้อผิดพลาด 10 จุด:
  - แขนไกลหาย
  - แขนใกล้ไปอยู่หลังลำตัว
  - ไฟล์ชิ้นส่วนหาย
  - จำนวนเฟรมผิด
  - ขนาดช่องไม่ใช่ทวีคูณ 4
  - ไม่มีไฟล์ KTX2
  - ขนาดไฟล์ไม่ตรง manifest
  - เฟรมว่าง
  - เท้าขยับใน idle
  - ไม่มีแผ่นภาพอ้างอิง
- **QA จับได้ครบ 10/10 และตัดสิน FAIL**

ระหว่างทำพบว่าการตรวจแขนเสื้อและช่องคอเดิมผ่านโดยไม่ได้วัดจริง (อ่าน field ผิด) จึงแก้ให้ใช้ค่าวัดจริงแล้ว

## 5. แผนผลิตตัวละครทั้ง 9 ตัว

**ลำดับที่เสนอ:**
1. **MAMASan, Milo:** เป็นตัวเริ่มต้น (FREE) ที่ผู้เล่นเลือกได้
2. **Dylan, Nicolas:** กางเกง ผมสั้น เนกไทติดลำตัว ใกล้ Alexander ที่สุด
3. **Albert, Noah:** แว่น และเสื้อซ้อนชั้น
4. **Alice, Nancy:** อาจมีกระโปรงและผมยาว ต้องมีชิ้นพิเศษและกติกาแกว่งใหม่ จึงทำหลังจากโครงสร้างพิสูจน์แล้วกับ 4–6 ตัว

**ขั้นตอนต่อตัว** (ทุกคำสั่งรันในโฟลเดอร์ต้นแบบ ไม่แตะเกม):

| # | ขั้น | ทำอะไร | ผ่านเมื่อ |
|---|---|---|---|
| 0 | เตรียม | ส่ง REFERENCE_SPEC + REFERENCE_ART_BRIEF ให้ฝ่ายภาพ ยืนยันความสูง, ชิ้นพิเศษ, รายละเอียดข้างเดียว | กรอก character.json ครบ |
| 1 | รับภาพ | วางแผ่น 4 แผ่นใน `reference/` ตั้ง `status: in_production` | QA กลุ่ม B ผ่าน |
| 2 | ตัดชิ้นส่วน | `SPRITE_CHAR_ROOT=…/characters/<id>/ SPRITE_CHAR_ID=<id>` แล้วรัน slice_v2 → fit_v2 → recon_qa_v2 | ค่าความต่างจากภาพอ้างอิงใกล้ Alexander (2.9–5.3) |
| 3 | rig | rig_v2 → verify_sides → rigfix_v2 → debug_rig_v2 | QA กลุ่ม C ผ่าน; ภาพ debug rig ตรงกับภาพจริง (ห้ามดูแค่ชื่อไฟล์) |
| 4 | แอนิเมชัน | anim8 / render8 / verify8 (idle 48 + walk 20 เฟรม × 8 ทิศ) | loop ต่อเนื่อง, idle เท้านิ่ง, ไม่มีเฟรมซ้ำ |
| 5 | ตรวจละเอียด | ทิศรองเท้า, ขา near/far ทุกเฟรม, แขนเสื้อ, ช่องคอ, รายละเอียดข้างเดียวไม่ถูกสะท้อน | กลุ่ม F ผ่าน |
| 6 | atlas | atlas_v2 (sd + hd) → เข้ารหัส KTX2 UASTC + WebP | QA กลุ่ม D/E ผ่าน |
| 7 | ตรวจรับ | `qa_character.py <id>` = PASS → ตั้ง `status: ready` → `scaffold.py --registry` → Studio autotest + ดูด้วยตาทั้ง 16 ช่องและโหมดเทียบ | ข้อ 6 ครบ |

- ถ้าขั้นไหนต้องซ่อมภาพ ให้บันทึกใน `character.json` → `repairs` และแจ้งฝ่ายภาพ เพื่อแก้แผ่นต้นทางในรอบถัดไป
- **เครื่องมือที่ยังต้องเตรียมเมื่อได้ภาพตัวที่ 2:**
  - `slice_v2.py` อ่าน layout จาก character.json แทนค่าคงที่
  - `debug_rig_v2.py` อ่าน `asymmetric_details` แทนชุด EMBLEM ของ Alexander
  - `motn8.py` ใช้ CHAR_ID
  - กติกาแกว่งของ `extra_parts` (กระโปรง, ผมยาว) ใน anim8
  - เลื่อนไว้ทำตอนมีภาพจริง เพราะต้องทดสอบกับภาพจริงจึงจะรู้ว่าทำถูก

## 6. ขั้นตอนตรวจรับรายตัว (Acceptance Checklist)

ตัวละครจะได้ `status: ready` เมื่อครบทุกข้อ:

1. แผ่นภาพผลิต 4 แผ่นอยู่ใน `reference/` และตรงกับ REFERENCE_SPEC
2. `qa_character.py <id>` = **PASS**:
   - rig 8 ทิศถูกชื่อ, ถูกด้าน, ถูกลำดับซ้อน
   - manifest 16 ท่าต่อ tier
   - ไฟล์ WebP + KTX2 ครบและขนาดตรง
   - ไม่มีเฟรมว่าง, idle เท้านิ่ง, เท้าอยู่บนจุดยึด
3. Debug rig ทั้ง 8 ทิศตรวจด้วยตาว่าชิ้นส่วนอยู่ตำแหน่งจริงตามภาพ (ห้ามสลับชิ้นจากชื่อไฟล์อย่างเดียว)
4. ตรวจละเอียด:
   - รองเท้าหันตามทิศทุกเฟรม (side + 3/4)
   - near ทับ far ทุกเฟรม
   - แขนไม่โผล่ออกจากแขนเสื้อ
   - ช่องคอไม่เกิน 128 px
   - รายละเอียดข้างเดียวอยู่ถูกข้างทุกทิศ
5. Studio autotest ผ่านทั้ง Chrome และ Safari:
   - 16/16 ช่อง
   - format ที่ตั้งไว้ใช้งานจริง (KTX2 เมื่อมี)
   - ความสูงการ์ดตรงกับ `world_height`
6. โหมดเทียบกับ Alexander: สัดส่วนและความสูงดูถูกต้องเมื่อยืนข้างกัน, 60 fps
7. สำรองไฟล์ของตัวนั้นก่อนสร้างใหม่ทุกครั้ง (`backup/<วันที่>_<เหตุผล>/`)

## 7. ไฟล์ที่เปลี่ยนในรอบนี้และการสำรอง

| ไฟล์ | เปลี่ยนอะไร |
|---|---|
| `prototypes/sprite-characters/` | ใหม่ทั้งหมด (ข้อ 2) |
| `Alexander_8Dir/integration/sprite-character.js` | เหลือแค่ re-export runtime ใหม่ (ทุก export และพฤติกรรมเดิมอยู่ครบ) |
| `Alexander_8Dir/tools/common.py`, `atlas_v2.py`, `atlas8.py` | รับ `SPRITE_CHAR_ROOT` / `SPRITE_CHAR_ID` ค่าเริ่มต้นเป็น Alexander เหมือนเดิม |

- runtime ใหม่เพิ่ม: registry, prop `direction`, กรณี Pending, format ต่อตัวละคร, tier ที่มีไม่ครบ, `byCharacter` ในรายงาน format
- สำรองไฟล์ก่อนเริ่มไว้ที่ `Alexander_8Dir/backup/2026-11-17_before_nine_pipeline/` (sprite-character.js, app.js, serve.mjs, common.py, atlas_v2.py, atlas8.py, motn8.py)
- **ไม่ได้แตะ:** ไฟล์ Asset ของ Alexander ทุกไฟล์ (rig, parts, export, atlas, manifest มีเวลาแก้ไขเดิม), ไฟล์เกมหลัก และระบบกระดาน (git status นอก prototypes/ เหมือนเดิม)
- ไม่ได้สร้าง Board Action หรือ Run animation
- ไม่ได้สร้าง Asset ตัวละครใหม่

## 8. จุดที่ยังเหลือ

- **8 ตัวรอแผ่นภาพผลิต:** ภาพการ์ดใช้แทนไม่ได้
- **QA fixtures:** สร้างจาก Alexander เพื่อทดสอบระบบเท่านั้น
  - qa_tint: ตาเปลี่ยนเป็นสีเขียวน้ำทะเลด้วย เพราะตัวเลือกสีจับโทนแดง ไม่กระทบการทดสอบ
  - ถ้าไม่ต้องการแล้ว ลบ `_qa_fixtures/` ได้ (47 MB) แต่ negative test ใช้ qa_short อยู่
- **ตัวเข้ารหัส KTX2:** อยู่ใน scratchpad ซึ่งถูกล้างได้ ถ้าต้องใช้กับตัวใหม่ควรวางไว้ในโปรเจกต์หรือเครื่องที่ใช้ผลิต
- **เครื่องมือที่ยังผูกกับ Alexander บางส่วน:** slice layout, ชุดตรวจตรา, motn8 (ข้อ 5) ตั้งใจทำเมื่อมีภาพตัวที่ 2
- **แท็บ Studio ใน Safari:** ยังเปิดค้างอยู่หลายแท็บจากการตรวจ ปิดได้


## 9. อัปเดต 2026-11-19: MAMA ผลิตเสร็จ (ตัวที่ 2 ต่อจาก Alexander)

**ลำดับที่ใช้จริง** (ต่างจากแผนข้อ 5: แผ่นภาพเป็น**แผ่นชิ้นส่วนต่อทิศ** ไม่ใช่ cardinal/diagonal 2 แผ่น):

| ขั้น | เครื่องมือ |
|---|---|
| ตรวจภาพอ้างอิง | Master Design → turnaround V4 → แผ่นชิ้นส่วน (เกณฑ์อยู่ใน `characters/mama/reference/MAMA_PARTS_SPEC.md`) |
| เตรียมชิ้นส่วน | `tools/prepare_mama_parts.py` (front) / `prepare_mama_7dir.py` |
| fit ขาและ hips | `tools/fit_mama_legs.py` |
| rig | Alexander `rig_v2` → `rigfix_v2` → `tools/trim_nape_patch.py` → `calib8` |
| แอนิเมชันและตรวจ | `render8` → `verify8` → `tools/char_tools.py debug` |
| Motion | `tools/char_tools.py motion` |
| atlas | Alexander `atlas8` → `atlas_v2` → `tools/ktx2/encode_dir.sh` |
| ตรวจรับ | `qa_character.py` → Studio autotest Chrome + Safari |

**บทเรียนสำหรับตัวถัดไป:**
- ขอแผ่นชิ้นส่วนต่อทิศแบบ MAMA ได้เลย: ภาพเต็มตัว + ชิ้นสเกลเดียวกัน, พื้นโปร่งใส, ไม่ต้องมี hips (ตัดจากภาพเต็มตัว)
- การวางชิ้นอัตโนมัติ: ใช้พื้นที่สีกับลำตัว แขน ขา, ใช้ SIFT หรือผิวที่โผล่กับหัว, ใช้เงาผมกับผม
- ต้องดูภาพจริงทุกทิศ เพราะตัวเลขอย่างเดียวพลาดได้ (เช่น หูซ้อนจาก nape_patch)
- **ตัวตรวจของ Alexander ที่ต้องปรับต่อตัวละคร:** ตราที่มีหลายจุด, torso ทิศ right ที่ Alexander สะท้อนภาพแต่ตัวอื่นไม่สะท้อน
- `QA_ROSTER.md`: Alexander ขึ้น FAIL 99/1 เพราะ repo ย้าย `assets/` ไป `Web Content/assets/` (ภาพการ์ด) ไม่ได้เกิดจากงาน sprite

## 10. รอบเกลา 2026-11-21: Alexander + MAMA (คอ, ลำดับชั้น, การเคลื่อนไหว)

ใช้ชิ้นส่วนเดิมทั้งหมด ไม่เจนภาพใหม่ ไม่วาดเพิ่ม เปลี่ยนเฉพาะตำแหน่ง ลำดับชั้น และกราฟการเคลื่อนไหว

**สำรองก่อนแก้:** `Alexander_8Dir/backup/2026-11-21_before_polish/` (rigs, rigs_v2, validated_parts, export, atlas, atlas_v2, motion, manifest, tools) · `sprite-characters/backup/2026-11-21_mama_before_polish/`

| ปัญหา | สาเหตุ | แก้ |
|---|---|---|
| มีคอทั้งที่ดีไซน์ไม่มี | ชิ้นหัวกับเสื้อจากแผ่นชิ้นส่วนเหลือช่องใต้คาง rig จึงเติมแท่งคอสีผิว (neck8) | `tools/polish_rig.py`: เลื่อนหัว (พร้อมผม เปลือกตา) ลงให้คางทับปกเสื้อ 0.6% ของความสูง · Alexander 0–8.3 px, MAMA 0–31 px (px ของภาพอ้างอิง) · คอเหลือเป็นตัวอุดที่ซ่อนอยู่หลังหัว (สูง 60%, กว้าง 80%) |
| หูซ้อน / เส้นปกเสื้อลอยที่ไหล่ | `nape_patch` (rigfix_v2) ตัดจาก reference_full แล้วติดหู ปก และขอบไหล่มาด้วย ชิ้นนี้อยู่กับลำตัวขณะหัวขยับ | เอา `nape_patch` ออกจาก rig (ไฟล์ภาพยังอยู่) |
| มือหายหลังกางเกง (หน้า/หลัง) | แขน z 0.5/0.6 อยู่หลัง hips (0.95) และขา (1.0/1.1) | แขน z 2.5/2.6: เหนือขาและ hips ใต้เสื้อ (QA "front/back arms behind the shirt" ยังผ่าน) |
| การเคลื่อนไหวแข็ง | ทุกชิ้นขยับพร้อมกันเป๊ะ | `anim8.polish()` (ปิดได้ด้วย `SPRITE_ANIM_POLISH=0`): แขนตามขาช้า 1 เฟรม · หัวตามความสูง/เอียงของลำตัวช้า 1.5 เฟรม · ผมตามหัวช้า 2–3 เฟรม · หน้า/หลังถ่ายน้ำหนัก ±2.2 px · idle หน้า/หลังไหล่ยกตามลมหายใจ · ขาและเท้าไม่แตะ |

ผลตรวจทุกเฟรม (idle + walk, ภาพ 1024): คอโผล่ 0 px ทุกทิศทั้งสองตัว · ไม่มีช่องโหว่ระหว่างหัวกับตัว (ช่องที่พบคือช่องระหว่างขา ซึ่งเป็นปกติ)

**เครื่องมือรอบนี้:** `tools/polish_rig.py` · `tools/review_sheet.py` · `tools/compare_motion.py` (ภาพก่อน/หลังเคลื่อนไหว `previews/polish/before_after_motion.webp`) · `tools/rebuild_exports.sh <id>` (render → verify8 → Motion → atlas8 → atlas_v2 → KTX2 → debug → sheets → qa_character)

**ผลหลังสร้างไฟล์ส่งออกใหม่ทั้งชุด (export, Motion, atlas, atlas_v2 + KTX2, debug rig):**
- `qa_character.py`: MAMA **PASS 99/99** · Alexander 99/100 (ข้อเดียวที่ตกคือ path ภาพการ์ด `assets/Alexander.png` เหมือนเดิม ไม่เกี่ยวกับงานนี้)
- debug rig MAMA: ช่องว่างคอขณะเคลื่อนไหว 0 px ทุกทิศ (เดิม ≤ 25 px) · แขนโผล่พ้นแขนเสื้อ 0 px · ตรา/เท้าผ่านทุกทิศ
- verify8: ลูปต่อเนื่อง ไม่มีเฟรมซ้ำ เท้าแตะพื้น 958–964 ทั้งสองตัว
- รอบแรกของ MAMA ไม่ผ่านอยู่ 1 ข้อ: แขนใกล้โผล่ 1 px ในท่า idle ของ front_right เพราะท่ายกไหล่ จึงจำกัดท่ายกไหล่ไว้เฉพาะมุมหน้า/หลัง แล้วสร้างใหม่
- Studio autotest: Chrome headless และ Safari, Alexander 16/16 และ MAMA 16/16 (UASTC), ความสูงการ์ดตรง manifest, เทียบ 4 ตัว 60 fps (ผล: `characters/mama/qa/studio-*-uastc.json`)

**ขอบบนขา Alexander มุม 3/4 (ทำต่อในรอบเดียวกัน):** `tools/fit_leg_tops.py alexander` (สำรอง `Alexander_8Dir/backup/2026-11-21_before_legtops/`)
- เดิม hips เป็นทรงกระบอกสั้นที่ขอบล่างจางหาย และขาเริ่มด้วยหัวมน จึงเห็นแถบสีอ่อน (พื้นหลังลอดผ่าน) กับรอยขอบเอวใต้เสื้อ
- แก้: ตัด hips ใหม่จาก reference_full ลงถึงเป้า, เติมแถบใต้เสื้อตามคอลัมน์, ส่วนที่มือบังเติมด้วยผ้า (inpaint), ใต้เสื้อเก็บ hips เฉพาะช่วงกว้างของขาในแถวนั้น, ขอบล่าง hips จางหาย (เริ่มหลังจุดที่ขอบบนขาจางหมดแล้ว), ขอบบนขาโค้งเข้าและจางลง · ไม่ขยับขาหรือเท้า
- ใช้กับ front_right, back_right, back_left, front_left เท่านั้น: ด้านข้าง (right/left) มือบังกางเกงในภาพต้นแบบจน hips ที่ตัดใหม่ยื่นออกมาหลังมือ, หน้า/หลังเดิมสะอาดอยู่แล้วและวิธีนี้เพิ่มก้อนจางที่ข้างสะโพก จึงคืนชิ้นเดิมทั้ง 4 ทิศนี้
- ภาพก่อน/หลัง: `Alexander_8Dir/previews/polish/leg_tops_before_after.png` · ยังเห็นขอบ hips เป็นขั้นบันไดเล็กน้อยที่มุมบนนอก (ซ่อนใต้เสื้อเกือบหมด)

**ยังเหลือ:** จุดที่ต้องแก้ภาพด้วยมือ (Pixelmator): เส้นจางใต้ชายเสื้อ MAMA, ลำตัว 3/4 ของ MAMA ที่มีแขนเสื้อติดมา
- ผลหลังแก้ขอบบนขาและสร้าง Alexander ใหม่ทั้งชุด: QA 99/100 (ตกข้อเดียวคือ path ภาพการ์ดเดิม) · debug rig: ช่องว่างคอ 0, แขนโผล่ 0, ตรา/เท้าผ่านทุกทิศ · verify8 ลูปต่อเนื่องครบ · Studio Chrome headless และ Safari: Alexander 16/16 และ MAMA 16/16 (UASTC), เทียบ 4 ตัว 60 fps

## 11. Milo: ข้อกำหนดการสร้างภาพ (2026-11-21)

- เอกสาร: `characters/milo/reference/MILO_IMAGE_SPEC.md` · ผลิตเสร็จแล้ว (ข้อ 12)
- **Master Design มีอยู่แล้ว:** `~/Desktop/PIC/Milo's Cozy 3D Life-Sim Avatar-2.png` → `characters/milo/source/master_design.png` (ชุดเดียวกับ Master ของ MAMA) · ภาพ polished studio light ไม่ใช้เพราะสไตล์ไม่เข้ากัน
- จาก Master: หูฟัง + ห่วงที่หูซ้าย, กระเป๋าอกซ้าย, แว่นกรอบและขาสีดำ (แยกเป็น extra part), เสื้อครีมแขนสั้นพับ, กางเกงพับปลายขา, รองเท้าขาว, ไม่เห็นคอ
- turnaround: รอบ 1 ไม่ผ่าน (สัดส่วน ผม สีกางเกงเพี้ยนจาก Master, ตัวสูง 680–695 px) · **รอบ 2 ผ่าน** (4 แผ่น แผ่นละ 2 ทิศ, 900–907 px) → `characters/milo/reference/turnaround_8dir.webp`
- ขั้นต่อไป: แผ่นชิ้นส่วนรายทิศ (front ก่อน แล้วอีก 7) · ไม่ต้องส่ง neck และ hips
- บทเรียน: แผ่นละ 2 ทิศได้ความละเอียดพอ (~900 px) และย้ำ "Copy the master EXACTLY" + สัดส่วน + สีผม/กางเกง ทำให้ดีไซน์ไม่เลื่อน

## 12. Milo ผลิตเสร็จ 2026-11-23 (ตัวที่ 3) — **ready**

รายละเอียดทั้งหมด: `characters/milo/MILO_PRODUCTION_QA.md` · สำรองก่อนผลิต: `backup/2026-11-23_milo_before_production/`

**ผล:** `qa_character.py milo` PASS 100/100 (ข้อที่ 100 = เห็นตาผ่านเลนส์แว่น เพิ่มหลังรีวิวภาพพบตาหายใน left / front_left / front_right) · Studio autotest Chrome headless + Safari: Milo 16/16 (UASTC), ความสูงการ์ดตรง manifest, 60 fps, เทียบ 5 ตัว 60 fps · Alexander / MAMA ยัง 16/16 · ช่องคอ 0 px (back 6 px), แขนโผล่ 0 px, รองเท้าถูกทิศ 8/8, หูฟัง/กระเป๋าอยู่ข้างเดียวกับภาพเต็มตัวทุกทิศ

**ลำดับที่ใช้จริง**

| ขั้น | เครื่องมือ |
|---|---|
| ตัดชิ้น + ระบุชิ้นจากรูปทรง/สี + ปรับสีให้ตรงแผ่น front ต่อกลุ่ม (ผม เสื้อ กางเกง ผิว) | `tools/prepare_milo_parts.py` |
| วางชิ้นบนภาพเต็มตัว (กลุ่มสี, ระยะตา/เลนส์, เงาผม, composite) + eyes_closed เฉพาะบริเวณตา + แว่น back_right จากตัวเต็ม | `tools/fit_milo_parts.py` |
| ขา + hips → rig_v2 → แว่น (extra part) → calib8 → polish (หัววางบนปก) → fit_leg_tops (`LEGTOP_FILL_GAPS=1`, 8 ทิศ) → calib8 | `tools/build_milo_rigs.sh` (+ `tools/milo_rig_extras.py`) |
| render → verify8 → Motion → atlas → atlas_v2 → KTX2 → debug → sheets → QA | `tools/rebuild_exports.sh milo` |
| ตรวจรับ | `qa_character.py` → `scaffold.py --registry` → Studio autotest Chrome + Safari |

**บทเรียนสำหรับตัวถัดไป**
- **แผ่นละทิศจาก AI มีสเกลต่างกันมาก** (หัว 0.78–1.23 เทียบตัวเต็ม): อย่าคาดว่าชิ้นสเกล 1:1 ให้วัดต่อทิศ · ระยะห่างตา/เลนส์แม่นที่สุดเมื่อเห็นสองข้าง · composite error อย่างเดียวมักให้หัวเล็กเกินไป
- **descent หลายรอบทำให้สเกลไหลสะสม** ถ้าคูณจากค่าปัจจุบัน: ให้คูณจากค่าเริ่มต้นของชิ้น · แว่น (กรอบบาง) อย่าให้ composite descent ขยับ เพราะเป็นส่วนเล็กของ error และไหลไปผิดที่ได้ (left ไป 87 px)
- **ตรวจด้วยภาพทุกทิศหลังทุกขั้น:** ตัวเลขผ่านแต่หูฟังมุม back จมใต้ผม (hair_back ในแผ่นกว้างกว่าตัวเต็มที่ระดับหู) เจอจากภาพและตัวตรวจรายละเอียดข้างเดียว
- **สีระหว่างแผ่นต่างกันได้ 12–18 ระดับ:** ปรับต่อกลุ่มสีตอนตัดชิ้น (mapping เดียวกันกับตัวเต็มและชิ้นของแผ่นนั้น) ได้ห่างจาก front ≤ 5 ระดับโดยไม่วาดใหม่
- **ตัวตรวจที่ต้องปรับต่อตัวละคร:** ตัวที่ไม่มีตราสีทองใช้ตัวตรวจหูฟัง/กระเป๋าใหม่ใน `char_tools.py`; `qa_character.py` รับ `extra_parts` แบบ object ที่มี `directions` (เช่น แว่นไม่มีในมุม back); rigfix_v2 ใช้ไม่ได้กับแขนเสื้อสีเดียวกับเสื้อ
- **Studio อ่าน manifest เฉพาะสถานะ ready/reference/fixture** (`scaffold.py --registry`): ตั้ง `ready` หลัง QA ผ่าน แล้วจึงรัน autotest
- **QA ตัวเลขผ่านไม่ได้แปลว่าภาพถูก:** รอบแรกผ่าน 99/99 แต่ตาซ่อนหลังแว่น 3 ทิศ → ตัวละครที่มีแว่นให้ยึดแว่นกับจุดตาของ head_base และตรวจ "เห็นตาผ่านเลนส์" (มีใน QA แล้ว)
- รันงานยาวแบบคำสั่งเดียวที่รอจนจบ (ไม่แตก process เป็น background) เพื่อให้รู้เมื่อเสร็จ

**ยังเหลือ (ไม่ทำให้ QA ตก):** ขอบ hips จางข้างขาตอนเดินใน 3/4/ข้าง (เหมือน MAMA) · หัว front_left ในแผ่นหันมากกว่าตัวเต็ม · มุม back เห็นท้ายทอยสีผิวเล็กน้อยใต้ผม · ถ้ารัน `fit_milo_parts.py` ใหม่ทั้งชุดต้องทำซ้ำการแก้หัว/ผมมุม back (บันทึกใน `validated_parts/_repairs.json`)


## 13. รอบปรับสัดส่วน 2026-11-24: Alexander + MAMA + Milo

**ปัญหา (วัดจาก rig ท่ายืน, ความสูงหัว / ความสูงทั้งตัว):** แต่ละทิศถูกวางให้ตรงภาพ turnaround ของทิศนั้น แต่ AI วาดหัวแต่ละทิศคนละสเกล หลัง calib8 ทำให้ทุกทิศสูงเท่ากัน หัวจึงโต-เล็กเวลาหันตัว: Milo 0.39–0.46, MAMA 0.36–0.39, Alexander 0.35–0.37 · และมุม 3/4 ของ MAMA / Alexander มีก้อนกางเกงเหลี่ยมข้างขา (ชิ้น hips กว้างกว่าขา; MAMA ไม่เคยผ่าน fit_leg_tops จึงมีขอบล่างแข็งด้วย)

**เครื่องมือใหม่ (ใช้กับตัวไหนก็ได้):**

| ขั้น | ไฟล์ | ทำอะไร |
|---|---|---|
| หัวเท่ากันทุกทิศ | `tools/normalize_heads.py <ตัว> [--target r] [--dry]` | ย่อ/ขยายกลุ่มหัว (head_base + ลูกทั้งหมด: ผม เปลือกตา แว่น) รอบจุดกลางล่างของหัว (คาง/ท้ายทอยบนปก) จนสัดส่วนหัว = ค่ากลางของ 8 ทิศ · ไม่วาดอะไรใหม่ · log `rigs/_heads.json` · ต้องรัน calib8 ต่อ |
| hips อยู่ในแนวขา | `tools/fit_hips_to_legs.py <ตัว> [ทิศ ...]` (ค่าเริ่ม: 4 ทิศ 3/4) | ใช้พิกเซล hips เดิม: ใต้ชายเสื้อเก็บเฉพาะในแนวขา, ขอบนอกลาดจากมุมชายเสื้อไปหาขา (ไม่มีไหล่เหลี่ยม), ส่วนที่ขากว้างกว่าเติมด้วยสีขอบแถวเดียวกัน, จางออกใต้เป้า 3 % · log `rigs/_hips_to_legs.json` · **อย่ารันซ้ำบน hips ที่ทำแล้ว** (เริ่มจากไฟล์สำรอง) |

**ลำดับที่ใช้รอบนี้:** สำรอง → `fit_hips_to_legs.py alexander` / `mama` (Milo ไม่ใช้ — ของเดิมจาก fit_leg_tops + FILL_GAPS ไม่มีก้อนเกิน) → `normalize_heads.py` ทั้ง 3 → `calib8` → `tools/rebuild_exports.sh <ตัว>`

**ผล:**

| ตัว | เป้าสัดส่วนหัว | หลังแก้ (8 ทิศ) | สเกลหัวที่ใช้ | QA | Studio Safari UASTC |
|---|---|---|---|---|---|
| Alexander | 0.355 | 0.355–0.357 | ×0.941–1.022 | 99/100 (ข้อที่ตกคือรูปการ์ด `assets/Alexander.png` ย้ายไป `Web Content/assets/` ในงานที่ยังไม่คอมมิท — ไม่เกี่ยวกับแอนิเมชัน) | 16/16 |
| MAMA | 0.373 | 0.372–0.375 | ×0.945–1.052 | PASS 99/99 | 16/16 |
| Milo | 0.418 | 0.416–0.419 | ×0.829–1.131 | PASS 100/100 | 16/16 |

- Studio Safari: roster ครบ, ความสูงการ์ดตรง manifest ทุกตัว, เทียบ 5 ตัว 59.9 fps (p95 18 ms), overBudgetFrames 0 · ผล `characters/{mama,milo}/qa/studio-safari-uastc.json` (ต้นฉบับ `Alexander_8Dir/integration/results/`) · รอบนี้ไม่ได้ทดสอบ Chrome (ผู้ใช้ขอ Safari อย่างเดียว)
- ภาพ: `characters/milo/previews/proportions_3chars_before.png` (ท่ายืนก่อนแก้) · `proportions_3chars_after.png` (ท่าเดินเฟรม 5 ก่อน/หลัง ทั้ง 3 ตัว)
- สำรอง: `<ตัว>/backup/2026-11-24_before_proportions/` (rigs, validated_parts, export, atlas, atlas_v2, motion, previews, qa, manifest)

**ยังเหลือ / ข้อสังเกต:**
- ความยาวขาต่อความสูงยังต่างกันระหว่างทิศ (Milo 0.29–0.36, Alexander 0.36–0.42) เพราะความยาวเสื้อในภาพแต่ละทิศต่างกัน — ไม่ได้แก้ (ต้องยืดชิ้นขา/เสื้อ = เปลี่ยนรูปทรงงานศิลป์)
- MAMA มุมข้างซ้าย/ขวา มีเงาเข้มเล็ก ๆ ข้างมือที่เอว (มีมาก่อนรอบนี้)
- **ตัวต่อไป:** หลัง fit ให้รัน `normalize_heads.py` ก่อน calib8 ทุกครั้ง และตรวจ `fit_hips_to_legs.py` ในมุม 3/4

## 14. รอบ 2 วันเดียวกัน (2026-11-24): หัว Milo ใหญ่ขึ้น + ขา Alexander / MAMA ต่อกันสนิท

**ผู้ใช้รีวิว:** หัว Milo หลังรอบ 13 (0.418) เล็กไป · ขาตัวอื่นต้องดูประกอบกันสนิท

- **หัว Milo:** `normalize_heads.py milo --target 0.45` (= สัดส่วนมุม front ของ turnaround) → 0.449–0.451 ทุกทิศ, สเกลหัว ×1.136–1.146 จากรอบ 13 → calib8
- **ขา:** เครื่องมือใหม่ `tools/fit_leg_extend.py <ตัว> [ทิศ ...]` (ค่าเริ่ม 8 ทิศ) ใช้กับ Alexander + MAMA
  - ปัญหาเดิมตอนเดิน: hips อยู่นิ่ง ขาแกว่ง → ขอบ hips โผล่ข้างขาเป็นขั้น, หัวขาที่จาง/มนเห็นเป็นแถบ, MAMA ด้านข้าง hips มีเงาดำจากตัวเต็มโผล่ระหว่างขา
  - แก้: ตัดหัวขามน/จางออกที่แถวแรกที่ขากว้างเกือบเต็ม แล้วต่อขาขึ้นด้วยสีเฉลี่ย 12 แถวใต้จุดนั้น (ไม่มีเส้นตั้ง) จนหัวขาอยู่เหนือชายเสื้อ 4 % ของความสูงตัว — ส่วนที่ต่อมีได้เฉพาะใต้เสื้อ (หด 1.5 % กันตอนแกว่ง) หรือใต้ชายเสื้อในแนวขาเอง โดยขอบนอกลาดจากมุมชายเสื้อ และลบมุมนอกให้มน (รัศมี 3 %) · pivot ขาอยู่ที่เดิม · hips เหลือเฉพาะกลางระหว่างขา (หดเข้า 22 % ของความกว้างขา) · ต้นฉบับขาเก็บที่ `_sheet_<ไฟล์>` · log `rigs/_leg_extend.json`
  - **Milo ไม่ใช้:** ลองแล้วเกิดขอบกางเกงแนวแข็งใต้เสื้อ แย่กว่าของเดิม (fit_leg_tops + FILL_GAPS) จึงคืนค่า
- **QA (`char_tools.py` detail_check):** จุดสะท้อนแสงในตา Milo มุม right โตเกิน 40 px หลังขยายหัว ถูกนับเป็นหูฟัง → ตัวตรวจข้าม blob ที่วงรอบ (ห่าง 2–6 px) เกิน 60 % เป็นสีดำเกือบสนิท (อยู่ในตาดำ) ทั้งในเฟรมและภาพต้นแบบ · ตรวจด้วยตาแล้วว่าเป็นจุดสะท้อนในตาจริง
- **ผล:** Milo PASS 100/100 · MAMA PASS 99/99 · Alexander 99/100 (ข้อเดิม: รูปการ์ด `assets/Alexander.png` ย้ายไป `Web Content/assets/`) · Studio Safari UASTC: ทั้ง 3 ตัว 16/16, ความสูงการ์ดตรง, เทียบ 5 ตัว 60 fps, overBudgetFrames 0 (ไม่ได้ทดสอบ Chrome ตามที่ผู้ใช้ขอ)
- ภาพ: `characters/milo/previews/proportions_3chars_round2.png` (ท่าเดินเฟรม 5: เช้านี้ vs ตอนนี้)
- สำรองก่อนรอบนี้: `<ตัว>/backup/2026-11-24_before_legs_milohead/` (rigs + validated_parts) · export ของเช้านี้อยู่ใน `backup/2026-11-24_before_proportions/`
- ยังเหลือ: Milo มุมหน้า 3/4 มีเส้นฝอยจาง ๆ ข้างขาตอนเดิน (มีมาก่อน), MAMA back_left มุมขาขวาบนยังเหลี่ยมเล็กน้อยในบางเฟรม

## 15. Milo ด้านซ้าย: หัวพอดีขึ้น (2026-11-26)

- **ปัญหา (ผู้ใช้รีวิวในเกม):** มุม left หัวดูไม่พอดี — ชิ้นผมในแผ่น left ถูกวาดสูงและฟูกว่าแผ่น right เมื่อ normalize_heads ทำให้ความสูงหัวรวมผมเท่ากันทุกทิศ หน้าด้าน left จึงเล็ก หัวพองไปด้านหลัง (เฉพาะมุมนี้)
- **แก้:** `tools/match_side_head.py --extra-hair 0.799` (เฉพาะ Milo left)
  1. ผมย่อ ×0.93 และวางให้ระยะผมเหนือ head_base และการเยื้องหน้า-หลังเท่ามุม right (ทิศสะท้อน)
  2. head_base / ความสูงตัว = มุม right (0.258 → 0.268)
  3. ผมย่อเพิ่ม ×0.80 รอบจุดกลางล่างของ head_base — ผู้ใช้เลือก ×0.85 จาก `characters/milo/previews/left_hair_variants_2026-11-26.png` แล้วดูใน Studio ขอให้พอดีอีกนิด เลือกแบบ B (×0.94 เพิ่ม) จาก `left_variants2_2026-11-26.png` → รวม ×0.799
  - ไม่สะท้อนภาพ ไม่วาดใหม่ หูฟังยังอยู่หูซ้าย · calib8 ต่อ
- ลองวิธีอัตโนมัติ `tools/fit_hair_to_reference.py` (จับสีผิว/ผมในตัวเต็มแล้วหาสเกลผม) ไม่เวิร์กกับ Milo — เสื้อสีครีมใกล้สีผิว และผมในตัวเต็มกับชิ้นผมทรงต่างกันมาก (IoU < 0.4) · เก็บไว้เป็นเครื่องมือทดลอง ไม่ได้ใช้กับ rig
- **ผล:** QA PASS 100/100 · Studio Safari UASTC: 3 ตัว 16/16, ความสูงการ์ดตรง, เทียบ 5 ตัว 60 fps
- ภาพ: `characters/milo/previews/left_head_fix_2026-11-26.png` · สำรอง: `characters/milo/backup/2026-11-26_before_left_head/`
- **หมายเหตุ Safari autotest:** ถ้าผู้ใช้กำลังใช้ Safari อยู่ ผลอาจมาช้ากว่า 150 วินาทีที่ `browser_tests.sh` รอ (รอบนี้ 141 วินาทีกว่า Milo จะพร้อม) — รอไฟล์ผลต่ออีกสักพักก่อนสรุปว่าไม่ผ่าน
