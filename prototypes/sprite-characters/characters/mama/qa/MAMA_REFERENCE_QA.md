> **Superseded (V1 sheets).** V2 sheets + Master Design: see [MAMA_PRODUCTION_QA.md](MAMA_PRODUCTION_QA.md)

# MAMA — Reference Validation (ขั้น 1–3)

วันที่ 2026-11-18 · character_id `mama` · ระบบต้นแบบเท่านั้น ไม่ได้แตะเกมหลักหรือ Alexander

## สรุป

**ภาพชุดนี้ใช้ผลิตได้ แต่ต้องซ่อมก่อน 6 จุด และต้องเติม 1 อย่าง ยังไม่พร้อมเริ่ม rig**

| ผลรวม | ทิศ |
|---|---|
| ใช้ได้ทันที | back, back_left |
| ใช้ได้หลังซ่อมเล็กน้อย | front, right, front_right, back_right |
| ต้องซ่อมหลายจุด | left, front_left |

มีเรื่องเดียวที่ต้องให้ผู้ใช้ตัดสินใจก่อน: **sleeve patch อยู่แขนข้างไหน** (ข้อ 3.1)

## 1. ไฟล์ที่ได้รับ

| ไฟล์ | ขนาด | หมายเหตุ |
|---|---|---|
| `source/turnaround_8dir.png` | 1448×1086 RGB | ตัวละครสูง ~423 px |
| `source/parts_sheet_cardinal.png` | 1448×1086 RGB | ตัวละครสูง ~287 px, ชิ้นส่วนมีป้ายชื่อ |
| `source/parts_sheet_diagonal.png` | 1448×1086 RGB | ตัวละครสูง ~306 px |
| `source/technical_rig_sheet.png` | 1448×1086 RGB | |

- ต้นฉบับ PNG มาจาก `~/Documents/Sprite Sheet/ChatGPT Image Nov 18, 2026 at 07_45_4x PM-1..4.png`
- `reference/*.webp` เป็นสำเนา lossless ตามชื่อใน REFERENCE_SPEC
- พื้นหลังเป็นสีเทาอ่อน ไม่โปร่งใส (ตาม spec ใช้ได้)

## 2. ตรวจตาม REFERENCE_SPEC

| # | ข้อ | ผล | รายละเอียด |
|---|---|---|---|
| 1 | ครบ 8 ทิศ | ✅ | turnaround 8 ทิศ, parts 4+4 ทิศ |
| 2 | parts ตรงกับ turnaround | ⚠️ | รูปร่างตรงกัน แต่ตำแหน่ง patch และตราไม่ตรงกันในหลายทิศ (ข้อ 3) |
| 3 | technical rig sheet ตรงกับภาพจริง | ⚠️ | pivot และลำดับซ้อนใช้ได้ แต่ป้าย near/far **กลับด้าน** (ข้อ 3.4) |
| 4 | torso ไม่มีแขนติด | ⚠️ | ไม่มีแขนติดมาทุกทิศ แต่ torso ด้านข้าง (left/right) มี**แขนเสื้อฝั่ง near** วาดติดมา ส่วนชิ้นแขนก็มีแขนเสื้อของตัวเอง จึงจะซ้อนสองชั้นตอนแกว่ง |
| 5 | ขาเป็นชิ้นเต็ม | ✅ | ทุกทิศเป็นขาเต็มชิ้นรวมรองเท้า ไม่เป็นข้อปล้อง |
| 6 | รองเท้าหันตามทิศ | ⚠️ | ผ่าน 7 ทิศ · **left: `leg_far` รองเท้าหันไปทางขวา** (ตัวละครหันซ้าย) |
| 7 | มี neck | ✅ | มีครบ 8 ทิศ รวมด้านหลัง เชื่อมหัวกับลำตัวได้ใน assembled preview |
| 8 | eyes_closed ในทิศที่เห็นหน้า | ✅ | front/left/right เป็นหน้าเต็ม, front_right/front_left เป็นเส้นเปลือกตา |
| 9 | รายละเอียดข้างเดียวไม่สลับ | ❌ | ตราผิดใน left view และ patch ไม่สม่ำเสมอ (ข้อ 3.1–3.2) |
| — | ความละเอียด ≥ 600 px | ⚠️ | ตัวละครใน parts sheet สูง 287–307 px (Alexander 373 px) ต้องขยาย ~3 เท่าไปเฟรม 875 px ภาพจะนุ่มกว่า Alexander |
| — | layout `standard_v2` | ❌ → แก้แล้ว | เป็น layout 4 คอลัมน์พร้อมป้าย จึงสร้าง `reference/slice_map.json` + `tools/slice_map.py` |

## 3. ปัญหาที่พบ

### 3.1 Sleeve patch ไม่อยู่ข้างเดียวกันทุกทิศ (ต้องตัดสินใจ)

brief และ technical rig sheet บอกว่าอยู่ **แขนขวาของตัวละคร** แต่ภาพส่วนใหญ่วางไว้ที่**แขนซ้าย**

ตรวจด้วยตาจากภาพขยาย ใช้หลักทิศเดียวกับ Alexander: `right` = หันไปทางขวาของจอ และเห็นซีกซ้ายของตัวละคร

| ทิศ | turnaround | parts sheet (ภาพเต็มตัว / ชิ้นส่วน) | ข้างที่วาด |
|---|---|---|---|
| front | แขนเสื้อฝั่งขวาของจอ | torso: ฝั่งขวาของจอ | **ซ้าย** ❌ |
| front_right | ขอบแขนไกล | ไม่มี | **ซ้าย** ❌ |
| right | แขน near | ภาพเต็มตัว: มี / torso และแขน: ไม่มี | **ซ้าย** ❌ |
| back_right | แขน near | arm_near มี patch | ขวา ✅ |
| back | ไม่มี | ไม่มี | — |
| back_left | แขน near | ไม่มี | **ซ้าย** ❌ (turnaround) |
| left | แขน near | torso (แขนเสื้อที่ติดมา) มี | ขวา ✅ |
| front_left | แขน near | ภาพเต็มตัว: มี / ชิ้นส่วน: ไม่มี | **ซ้าย** ❌ |
| rig sheet ภาพใหญ่ (front_right) | — | แขน near | ขวา ✅ |

**ทางเลือก:**
- **A.** ยึด brief (แขนขวา): ย้าย patch ใน front, front_right และเพิ่มใน `arm_near` ของ left
  - ใช้ decal patch จากแผ่นเดียวกัน ไม่สะท้อนภาพ
  - turnaround ใช้เป็นภาพเทียบตำแหน่งชิ้นส่วนได้ แต่ห้ามใช้เป็นหลักฐานเรื่องข้างของ patch
- **B.** ยึดภาพส่วนใหญ่ (แขนซ้าย): ซ่อมน้อยกว่า แต่ขัดกับ brief และ rig sheet

### 3.2 ตราอก

- ✅ อยู่ที่อกซ้ายของตัวละครใน front, front_right, front_left
- ❌ **left view:** turnaround และ torso ของ cardinal left มีตราที่ขอบอก ซึ่งเป็นอก**ขวา** ต้องลบออกจาก torso
- ⚠️ **right view:** ควรเห็นตราที่ขอบอก (อกซ้าย) แต่ไม่ได้วาดไว้ ไม่บังคับต้องซ่อม

### 3.3 หน้าใน front_right / front_left หายไป

- `head_base` ของ front_right และ front_left เป็น**หัวเปล่า** ไม่มีตา คิ้ว ปาก
- assembled preview จึงออกมาไม่มีหน้า (ดู `previews/assembled_front_right.png`, `assembled_front_left.png`)
- **ต้องเติม:** ตัดตา คิ้ว ปาก จากภาพเต็มตัวของแผงเดียวกัน (สเกลเดียวกัน) ไปวางบน head_base ไม่วาดใหม่จากการเดา

### 3.4 ป้าย near/far

- **rig sheet** ภาพใหญ่ front_right (หูอยู่ซ้ายของจอ ตัวหันไปขวา):
  - แขนที่ใหญ่และไม่ถูกบังอยู่ฝั่ง**ซ้าย**ของจอ
  - แต่ป้ายเขียน `arm_near (screen_right arm)` และคำอธิบาย Naming Conventions ก็เขียนแบบเดียวกัน
  - เป็นปัญหาเดียวกับที่ Alexander เคยเจอ (ภาพจริงถูก ป้ายผิด)
  - หลักที่ใช้: front_right/back_left → near = ฝั่งซ้ายของจอ · front_left/back_right → near = ฝั่งขวาของจอ
- **parts sheet:**

| ทิศ | arm near/far | leg near/far | หลักฐาน |
|---|---|---|---|
| front_right | ✅ | ✅ | ตำแหน่งที่ fit + ทดสอบลำดับซ้อน |
| back_left | ✅ | ✅ | |
| back_right | ✅ | ⚠️ น่าจะสลับ | `leg_near` fit ที่ฝั่งซ้ายของจอ, far-on-top ให้ค่าดีกว่าเล็กน้อย |
| front_left | ❌ สลับ | ❌ น่าจะสลับ | ชิ้น `arm_near` เป็นแขนฝั่งซ้ายของจอ (มือชี้ลงซ้ายแบบเดียวกับ front_right) fit ที่ฝั่งซ้าย และ far-on-top ดีกว่าทั้งแขนและขา: แผงนี้วางชิ้นเหมือน front_right โดยไม่กลับ near/far |
| left / right | ✅ | ✅ | near-on-top ดีกว่าชัดเจน (แขน 8.2 vs 10.5, 7.1 vs 10.2) |
| front / back | screen_left/right ✅ | ✅ | ทุกชิ้น fit อยู่ฝั่งจอตามชื่อ |

- ค่าทดสอบลำดับซ้อนของขาต่างกันน้อย (0.1–0.3)
- จะยืนยันซ้ำด้วยภาพ debug rig ตอนทำ rig ตามกฎ "ห้ามสลับจากชื่อไฟล์อย่างเดียว"

### 3.5 อื่น ๆ

- **ภาพเต็มตัวใน cardinal LEFT:** หันไปทาง**ขวา** (ซ้ำกับ right) ส่วนชิ้นส่วนด้านล่างหันซ้ายถูกแล้ว
  - left จึงใช้ turnaround (ย่อให้สเกลเท่า parts) เป็นเป้า fit
- **hips:**
  - front/back/side เป็นทรงกางเกงขาสั้นยาวถึงต้นขา ส่วน 3/4 เป็นทรงสั้น
  - ท่ายืนถูกขาบังหมด แต่ต้องเช็คตอนเดิน (บทเรียน Alexander "สะโพกโผล่เหมือนกางเกงขาสั้น")
- **แขนเสื้อซ้อนสองชั้น:** torso ทุกทิศมีแขนเสื้อสั้นติดมา และชิ้นแขนก็มีแขนเสื้อ
  - ท่ายืนตรงกันพอดี แต่ตอนแกว่งแขนอาจเห็นสองชั้น
  - ต้องตัดสินตอนทำ rig ว่าจะลบแขนเสื้อจาก torso หรือให้ชิ้นแขนบัง
- **ขอบขาวรอบชิ้น** ใน assembled preview: มาจากการตัดพื้นหลังสีเทาอ่อน (เครื่องมือ ไม่ใช่ภาพ) ต้องปรับ matte ก่อนทำ validated_parts

## 4. Assembled preview

`previews/assembled_<ทิศ>.png` และ `assembled_all.png` แต่ละแถวมี 4 ช่อง:
1. เป้า fit
2. ผลประกอบ
3. ภาพความต่าง ×3
4. turnaround ที่ย่อให้สูงเท่ากัน

| ทิศ | เป้า fit | mean diff (0–255) | สังเกตจากภาพ |
|---|---|---|---|
| front | sheet figure | 19.7 | ประกอบได้ใกล้ภาพ, คอมีช่องสีม่วงเล็กน้อย |
| back | sheet figure | 17.4 | ใกล้ภาพที่สุด |
| left | turnaround | 26.1 | ตัวถูก, หัว/ผมเลื่อนเล็กน้อย |
| right | sheet figure | 22.6 | **กลุ่มหัวยัง fit ไม่ลง** (ผมเลื่อนซ้าย หน้าโผล่ต่ำ) ต้องวางมือก่อนทำ rig |
| front_right | sheet figure | 23.4 | ตัวถูก, **ไม่มีหน้า** (3.3) |
| back_right | sheet figure | 26.6 | arm_far วางไม่ลงตัว |
| back_left | sheet figure | 19.7 | ใกล้ภาพ |
| front_left | sheet figure | 26.8 | ตัวถูก, **ไม่มีหน้า**, near/far สลับ |

- ค่า diff เป็นสเกล 0–255 เฉลี่ยบนพื้นที่ตัวละคร เทียบตรงกับค่า 2.9–5.3 ของ Alexander ไม่ได้ (คนละหน่วย)
- ใช้ดูแนวโน้มระหว่างทิศเท่านั้น
- การวางเป็นแบบอัตโนมัติ (template match + coordinate descent) ยังไม่ได้ปรับมือ
- ตัวเลขดิบอยู่ใน `qa/reference_validation.json`

## 5. รายการงานก่อนเริ่ม rig

| # | ประเภท | งาน | ทิศ |
|---|---|---|---|
| 1 | ตัดสินใจ | patch แขนขวา (A) หรือแขนซ้าย (B) | — |
| 2 | ซ่อม | ย้าย/เพิ่ม patch ตามข้อ 1 (decal จากแผ่นเดียวกัน ไม่ mirror) | front, front_right, left (+ ตามทางเลือก) |
| 3 | ซ่อม | ลบตราออกจาก torso ด้านซ้าย | left |
| 4 | ซ่อม | ลบแขนเสื้อที่ติด torso ด้านข้าง ให้ arm_near เป็นชิ้นแขนเสื้อเดียว | left, right |
| 5 | ซ่อม | `leg_far` รองเท้ากลับทิศ (ใช้ขา near เป็นต้นแบบ ปรับเงาให้เป็นขาไกล) | left |
| 6 | ซ่อม | สลับชื่อ near/far ตามภาพจริง แล้วยืนยันด้วย debug rig | front_left (แขน+ขา), back_right (ขา) |
| 7 | เติม | หน้า (ตา คิ้ว ปาก) บน head_base จากภาพเต็มตัวของแผงเดียวกัน | front_right, front_left |
| 8 | เครื่องมือ | ปรับ matte ให้ไม่มีขอบขาว, วางกลุ่มหัวของ right ใหม่ | ทุกทิศ / right |

**ทางเลือกที่ดีกว่าสำหรับข้อ 2–7:** ขอฝ่ายภาพแก้แผ่น parts + turnaround ให้ patch/ตราสม่ำเสมอ ใส่หน้าใน head_base 3/4 และขยายภาพให้ตัวละครสูง ≥ 600 px จะได้คุณภาพดีกว่าซ่อมเองและไม่ต้องขยาย 3 เท่า

## 6. ไฟล์ที่สร้างในขั้นนี้

```
characters/mama/            (เปลี่ยนชื่อจาก mamasan; สำรองเดิมไว้ที่ backup/2026-11-18_renamed_mamasan_to_mama/)
├─ source/                 4 PNG ต้นฉบับ
├─ reference/              4 WebP lossless + slice_map.json
├─ validated_parts_raw/<ทิศ>/  ชิ้นที่ตัดจากแผ่น (ยังไม่ซ่อม) + sheet_figure + turnaround + _slices.json
├─ previews/               parts_contact.png, slice_boxes_*.png, assembled_<ทิศ>.png, assembled_all.png
├─ qa/                     reference_validation.json, MAMA_REFERENCE_QA.md (ไฟล์นี้), qa_report.json
└─ character.json          id mama, MAMA, in_production, asymmetric_details, sheet layout
tools/slice_map.py         ตัดชิ้นจาก slice map ของตัวละคร (ไม่ผูกกับ layout ของ Alexander)
tools/assemble_preview.py  assembled preview + ตรวจ near/far/screen side + holes
tools/.venv/               Python env ของ pipeline (gitignored)
```

- `scaffold.py` map id ในเกม `mamasan` → `mama` เพื่อไม่ให้สร้างโฟลเดอร์ mamasan ซ้ำ
- `registry.json` มี `mama` สถานะ `in_production`
- **QA (`qa_character.py mama`):** กลุ่ม B (reference) ผ่าน
  - กลุ่ม C/D ไม่ผ่าน เพราะยังไม่มี rig/atlas ซึ่งตรงกับสถานะจริง
  - `assets/Mama.png` ไม่พบ เพราะ repo ย้าย assets ไป `Web Content/assets/` (เป็นมาก่อนรอบนี้)
