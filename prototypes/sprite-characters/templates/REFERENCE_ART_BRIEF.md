# ข้อกำหนดแนะนำสำหรับสั่งภาพอ้างอิง (Reference Art Brief)

ใช้คู่กับ [REFERENCE_SPEC.md](REFERENCE_SPEC.md):
- **REFERENCE_SPEC:** ภาพที่ได้ต้องมีอะไรบ้าง
- **ไฟล์นี้:** ควรสั่งสร้างภาพอย่างไร (layout, prompt และเช็กลิสต์ก่อนส่งเข้าผลิต)

เขียนเมื่อ 2026-11-18 จากการเทียบแผ่นภาพของ Alexander (ผ่าน) กับ MAMA V2 (ไม่ผ่าน)

---

## 0. ทำไมต้องมีไฟล์นี้

| | Alexander (ผ่าน) | MAMA V2 (ไม่ผ่าน) |
|---|---|---|
| รูปแบบแผ่น | 2×2 ช่อง แต่ละช่องมีตัวเต็ม 1 ตัว ชิ้นส่วนวางข้าง ๆ สเกลเดียวกัน **ไม่มีตัวหนังสือ** | ตาราง 4 แถว × 11 ช่อง มีหัวข้อทุกช่อง |
| ชิ้นส่วนแนวทแยง | วาดใหม่ทุกทิศ: มุมหลังเห็นท้ายทอย ขาเอียงตามมุม | หัว ผม ขา และหน้าหลับตาเหมือนกันทั้ง 4 แถว มุมหลังยังเป็นหน้าตรง |
| สเกลชิ้นส่วน | เท่าภาพเต็มตัว ประกอบกลับ 1:1 ได้ | ขยายแต่ละชิ้นให้เต็มช่อง สัดส่วนเพี้ยน |
| ความสูงตัวละคร | ~370 px (แผ่นชิ้นส่วน), ~500 px (turnaround) | 226–431 px |

**บทเรียน:**
- ตาราง + ป้ายชื่อ ทำให้ AI วาด "ไอคอนต้นแบบ" ครั้งเดียวแล้วก๊อปซ้ำทุกแถว
- ภาพที่ AI ทำได้ดีคือ **ตัวละครจริงที่หันตามทิศ แล้วแยกชิ้นวางข้างตัว** แบบแผ่นของ Alexander
- ป้ายชื่อในภาพ (near/far, screen_left/right) ผิดทั้งใน Alexander และ MAMA → **ห้ามเชื่อป้ายในภาพ** ให้ระบุข้อมูลเหล่านี้เป็นข้อความใน `character.json` แทน

---

## 1. เกณฑ์ขนาด (แทนเกณฑ์ 600 px เดิม)

เกณฑ์ ≥ 600 px เดิมเข้มเกินจริง เพราะ Alexander เองก็สูงแค่ ~370 px ในแผ่นชิ้นส่วน

| แผ่น | ขั้นต่ำ (ผ่าน) | แนะนำ |
|---|---|---|
| turnaround 8 ทิศ | ตัวเต็มสูง ≥ 450 px | ≥ 600 px |
| parts cardinal / diagonal | ตัวเต็มสูง ≥ 350 px และชิ้นส่วน**สเกลเดียวกับตัวเต็ม** | ≥ 500 px (แผ่นละ 2 ทิศ) |
| technical rig sheet | ไม่มีเกณฑ์ (ใช้ดูจุดหมุนเท่านั้น) | — |

**ข้อห้าม**
- ห้ามขยายภาพเล็กให้ผ่านเกณฑ์ (upscale ไม่นับ)
- ห้ามนับภาพประกอบย่อ (thumbnail / assembled preview) เป็นตัวเต็ม

---

## 2. Layout ที่ต้องใช้ (เลียนแบบแผ่นของ Alexander)

**ทุกแผ่น**
- พื้นหลังขาวหรือเทาอ่อนสีเดียว
  - ไม่ต้องโปร่งใส: AI ส่วนใหญ่ทำ alpha จริงไม่ได้ pipeline ตัดพื้นหลังเอง
  - ห้ามมีเงาพื้น ห้ามไล่สี ห้ามมีลายพื้น
- **ห้ามมีตัวหนังสือ, ป้ายชื่อ, ตาราง, เส้นกรอบ, หัวเรื่อง หรือลูกศร** ในแผ่น turnaround และแผ่นชิ้นส่วน
- แสงมาจากทิศเดียวกันทุกช่อง สไตล์ chibi soft-3D แบบ Alexander
- ทุกทิศยืนเท้าแตะเส้นพื้นระดับเดียวกัน และสูงเท่ากัน

**turnaround_8dir:** 2 แถว × 4 ตัว ลำดับเดียวกับ `Alexander_8Dir/source_v2/turnaround_8dir.webp`

**parts_sheet:** ช่องละ 1 ทิศ
- ซ้าย = ตัวเต็มของทิศนั้น
- ขวา = ชิ้นส่วนของทิศเดียวกัน **ขนาดเท่าตัวเต็ม** วางกระจาย ไม่ซ้อนกัน มีช่องว่างรอบชิ้น ≥ 20 px
- แบบมาตรฐาน: 1 แผ่น 4 ทิศ (2×2) เหมือน Alexander
- แบบความละเอียดสูง (แนะนำ): 1 แผ่น 2 ทิศ (ซ้าย-ขวา) → cardinal 2 แผ่น + diagonal 2 แผ่น
  - ตั้งชื่อ `parts_sheet_cardinal_a.webp` / `_b`, `parts_sheet_diagonal_a.webp` / `_b`

**ลำดับชิ้นในแต่ละช่อง** (ตามแผ่น Alexander): head_base, eyes_closed, hair_front, hair_back, neck, torso, แขน 2, hips, ขา 2

---

## 3. สิ่งที่แต่ละทิศต้องเห็น (ใช้ตรวจภาพที่ได้)

| ทิศ | head_base | eyes_closed | hair_front / hair_back | ขาและรองเท้า |
|---|---|---|---|---|
| front | หน้าตรง | ✅ ต้องมี | มุมหน้า | ปลายรองเท้าหันเข้ากล้อง |
| front 3/4 (2 ทิศ) | หน้าเอียง 3/4 เห็นหูข้างเดียว | ✅ ต้องมี (หน้า 3/4) | หมุนตามทิศ | ปลายรองเท้าเฉียงไปทางที่หัน |
| side (2 ทิศ) | ด้านข้าง เห็นจมูกโผล่ | ✅ ต้องมี (ด้านข้าง) | ด้านข้าง | รองเท้า**ทั้งสองข้าง**ชี้ไปทางที่หัน |
| back 3/4 (2 ทิศ) | **ท้ายทอย** เห็นแก้ม/หูขอบเดียว ไม่เห็นตา | ❌ ไม่ต้องมี | มุมหลังเฉียง | เห็น**ส้นรองเท้า** |
| back | ท้ายทอยล้วน | ❌ ไม่ต้องมี | มุมหลัง | เห็นส้นรองเท้า |

**กฎตรวจเร็ว:** ถ้าชิ้นของทิศหนึ่งดูเหมือนกับอีกทิศทุกพิกเซล แปลว่าก๊อป → ไม่ผ่าน

**ชิ้นที่ห้ามมีของติดมา**
- torso ทุกทิศ: ไม่มีแขนและ**ไม่มีแขนเสื้อ**ติดมา แขนเสื้ออยู่กับชิ้นแขน ตราแขนอยู่บนชิ้นแขน
- hips: สั้น หรือส่วนล่างซ่อนหลังขาได้ (ไม่ใช่กางเกงขาสั้นยาวถึงเข่า)
- neck: ยาวลงไปใต้ปกเสื้อ

---

## 4. ข้อมูลที่เขียนเป็นข้อความ (ไม่ต้องให้ AI วาดป้าย)

กรอกใน `characters/<id>/character.json` ก่อนสั่งภาพ แล้วนำไปใส่ใน prompt

**รายละเอียดข้างเดียว** (`asymmetric_details`): ระบุตามร่างกายของตัวละคร เช่น "ตราเฟือง: แขนเสื้อ**ขวาของตัวละคร**"

**หลักตรวจข้าง** (เรขาคณิต ไม่ขึ้นกับชื่อทิศ)
- หน้าตรง: ข้างขวาของตัวละครอยู่**ซ้ายจอ**
- หันไปทางขวาจอ: เห็นซีก**ขวา**ของตัวละคร
- หันไปทางซ้ายจอ: เห็นซีก**ซ้าย**ของตัวละคร
- หันหลัง: ข้างขวาของตัวละครอยู่**ขวาจอ**

**near/far**
- ชิ้นที่ใหญ่กว่าและไม่ถูกบังคือ near
- ผู้ผลิตกำหนดเองตอนตัดชิ้น ไม่ต้องเชื่อป้ายในภาพ

**technical_rig_sheet:** ยังส่งได้เพื่อดูจุดหมุน แต่ถ้าป้ายในภาพขัดกับ `character.json` ให้ยึด `character.json`

---

## 5. Prompt ตัวอย่าง

**ทุกครั้งต้องแนบ**
1. Master Design ของตัวละคร (ภาพหลักเรื่องหน้าตาและชุด)
2. แผ่นของ Alexander ประเภทเดียวกัน จาก `Alexander_8Dir/source_v2/` (บอก AI ว่า "ใช้แค่ layout ห้ามเอาหน้าตาหรือชุดมา")

**วิธีสร้าง**
- สร้างทีละแผ่น อย่าขอ 4 แผ่นในคำสั่งเดียว
- ถ้ามีทิศไหนผิด ให้สั่งแก้เฉพาะทิศนั้น

ใช้ prompt ภาษาอังกฤษ (โมเดลภาพทำตามได้แม่นกว่า) แล้วแทน `<…>` ด้วยข้อมูลของตัวละคร

### 5.1 turnaround_8dir

```
Character turnaround sheet of <NAME> from the attached master design.
Use the attached Alexander sheet ONLY for layout, size, pose and rendering style; do not copy his face, hair or clothes.
Chibi soft-3D style, 8 directions in 2 rows of 4, same order as the layout reference.
Neutral standing pose, arms straight down a little away from the body, feet on one common ground line,
every figure the same height and at least 600 px tall.
Plain white background, no ground shadow, no text, no labels, no frames.
One-sided details (character's own body sides): <DETAILS, e.g. gold gear patch with two red stripes on the character's RIGHT sleeve; badge on the character's RIGHT chest; gold name bar on the character's LEFT chest>.
Facing the viewer the character's right is on screen-left; in back views it is on screen-right. Never mirror these details.
```

### 5.2 parts_sheet_cardinal (front / side / back / side)

```
Exploded parts sheet for 2D rigging of <NAME>, matching the attached turnaround exactly.
Use the attached Alexander parts sheet ONLY as the layout template: 4 panels in a 2x2 grid
(front, right-facing side, back, left-facing side). In each panel: the full assembled figure on the left,
and that SAME direction's separated parts on the right, drawn at EXACTLY the same scale as the full figure.
Parts per panel: bald head_base, closed-eyes face (front and side panels only), hair_front, hair_back, neck,
torso WITHOUT arms and WITHOUT sleeves, two complete arms with their sleeves, short hips, two complete legs with shoes.
Side panels: both shoes point the way the character faces.
Plain white background, generous spacing, no text, no labels, no table, no frames, no shadows.
One-sided details: <DETAILS>. Sleeve details belong on the arm part, not on the torso.
```

### 5.3 parts_sheet_diagonal (2 front 3/4 + 2 back 3/4)

ถ้าลองแล้ว AI ยังก๊อปชิ้นซ้ำ ให้แยกเป็น 2 แผ่น: แผ่น a = ทิศหน้าเฉียง 2 ทิศ, แผ่น b = ทิศหลังเฉียง 2 ทิศ

```
Exploded parts sheet for the four 3/4 (45 degree) directions of <NAME>, matching the attached turnaround exactly.
Use the attached Alexander diagonal parts sheet ONLY as the layout template (2x2 panels, full figure left, parts right, same scale).
EVERY PANEL MUST BE DRAWN FROM ITS OWN ANGLE — do not reuse the same head, hair or legs between panels.
Front 3/4 panels: head turned 45 degrees showing one ear, closed-eyes face also at 45 degrees, toes angled toward the facing direction.
Back 3/4 panels: back of the head (no eyes, no face, no closed-eyes part), hair seen from behind at 45 degrees, heels of the shoes visible.
Parts per panel: head_base, (closed-eyes face only for front 3/4), hair_front, hair_back, neck,
torso without arms or sleeves, near arm and far arm with sleeves, short hips, near leg and far leg with shoes.
All parts at exactly the same scale as that panel's full figure.
Plain white background, no text, no labels, no table, no frames, no shadows.
One-sided details: <DETAILS>.
```

### 5.4 technical_rig_sheet (ไม่บังคับ)

```
Technical rig reference of <NAME> in the front 3/4 view, matching the turnaround.
Show the separated parts slightly apart and mark pivot points with small dots only:
head pivot under the chin, neck base, shoulders, hip joints (arms and legs are single pieces, no elbow or knee joints).
No part names, no arrows with words. Plain white background.
```

---

## 6. เช็กลิสต์ก่อนส่งเข้าแชทผลิต (ผู้ใช้ตรวจเองได้ใน 5 นาที)

- [ ] ภาพเต็มตัวในแผ่นชิ้นส่วนสูงพอ (≥ 350 px; ดูคร่าว ๆ: ตัวเต็มสูงเกินครึ่งความสูงของช่อง)
- [ ] ไม่มีตัวหนังสือ, ตาราง หรือกรอบในแผ่น turnaround และแผ่นชิ้นส่วน
- [ ] มุมหลังเฉียงเห็นท้ายทอย ไม่มีหน้าตรง และไม่มีหน้าหลับตา
- [ ] หัวและผมของ 4 ทิศเฉียงไม่เหมือนกันทุกช่อง
- [ ] รองเท้าด้านข้างทั้งคู่ชี้ไปทางที่หัน มุมหลังเห็นส้น
- [ ] torso ไม่มีแขนเสื้อติด ตราแขนอยู่บนชิ้นแขน
- [ ] ตราและป้ายอยู่ข้างเดียวกับ Master Design ทุกทิศ (ใช้หลักในข้อ 4)
- [ ] ทรงผมทุกทิศตรงกับ Master Design

ผ่านครบแล้ว ให้วางไฟล์ใน `characters/<id>/reference/` แล้วเปิดแชทผลิต

---

## 7. ภาคผนวก: สิ่งที่ต้องย้ำเพิ่มสำหรับ MAMA ชุดถัดไป

สรุปจาก `characters/mama/qa/MAMA_PRODUCTION_QA.md` ข้อ 9 (เกณฑ์ 600 px ในเอกสารนั้นให้ใช้ข้อ 1 ของไฟล์นี้แทน)

**ส่วนที่ใช้ต่อได้**
- turnaround V2 ตรงกับ Master Design และตราอยู่ถูกข้างครบ 8 ทิศ ใช้แนบเป็นภาพอ้างอิงตอนสั่งแผ่นชิ้นส่วนได้
- ถ้าความสูง ≥ 450 px อาจไม่ต้องสร้างใหม่ (ตอนนี้วัดได้ 421–431 px ขาดอีกเล็กน้อย)

**รายละเอียดข้างเดียวของ MAMA**
- ตราเฟืองทอง + แถบแดง 2 เส้น: แขนเสื้อขวาของตัวละคร
- ตราทอง-แดง + แถบแดง 2 เส้น: อกขวาของตัวละคร
- ป้ายทองแนวนอน + กระเป๋า: อกซ้ายของตัวละคร

**ย้ำใน prompt**
- ทรงผมเป็นปอยปัดแบบ Master Design ไม่ใช่ปอยกลมคล้ายดอกกะหล่ำ โดยเฉพาะ hair_back
- front: ต้องเห็นตราเฟืองที่แขนเสื้อฝั่งซ้ายจอ
- torso ด้านข้าง: ไม่มีแขนเสื้อติด และตราแขนอยู่บนชิ้นแขน
- แผ่นแนวทแยง: แยกเป็น 2 แผ่น (หน้าเฉียง / หลังเฉียง) ตั้งแต่แรก เพราะรอบที่แล้ว AI ก๊อปชิ้นซ้ำ
