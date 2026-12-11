# MAMA — ข้อกำหนดภาพชิ้นส่วน (Parts Spec)

วันที่ 2026-11-19 · character_id `mama` · ใช้คู่กับ `templates/REFERENCE_SPEC.md`

เอกสารนี้ใช้สั่งทำภาพชิ้นส่วนของ MAMA ให้ผ่าน QA ตั้งแต่รอบแรก

## 1. ภาพอ้างอิงที่อนุมัติแล้ว

| ลำดับความสำคัญ | ไฟล์ | ใช้ตัดสินเรื่อง |
|---|---|---|
| 1 | `source/master_design.png` (Friendly Mama 3D Life-Sim Avatar-1.png, 1086×1448) | ดีไซน์ทั้งหมด: หน้า ผมด้านหน้า เสื้อผ้า ตรา สี |
| 2 | `source/turnaround_8dir.png` = turnaround V4 (front half + back half ต่อกัน, 1672×1882) · `reference/turnaround_8dir.webp` | สัดส่วน ท่ายืน มุมหัน ทรงผมด้านหลัง ข้าง และ 3/4 ตำแหน่งตราในทุกทิศ |

- ไฟล์ต้นฉบับ turnaround V4: `source/turnaround_v4_front_half.png` และ `source/turnaround_v4_back_half.png` (จาก `~/Downloads/ChatGPT Image Nov 19, 2026 at 06_06_57 PM-1.png` และ `06_06_59 PM-2.png`)
- ผู้ใช้ยอมรับทรงผมปอยกลมนุ่มด้านหลังและด้านข้างแล้ว (2026-11-19)
- ถ้าขัดกัน **Master ชนะเสมอ**

### ผลตรวจ turnaround V4 (`qa/turnaround_v4_measure.json`)

| ทิศ | สูง (px) | กว้าง (px) | เส้นเท้า y |
|---|---|---|---|
| front | 810 | 366 | 859 |
| front_right | 810 | 329 | 859 |
| right | 813 | 299 | 859 |
| back_right | 810 | 331 | 859 |
| back | 789 | 341 | 854 |
| back_left | 791 | 319 | 856 |
| left | 795 | 293 | 858 |
| front_left | 791 | 334 | 856 |

- ทุกทิศ ≥ 600 px ✅
- หน้าตรงกับ Master ✅ (`previews/turnaround_v4_heads_vs_master.png`)
- ตราอยู่ถูกข้างครบ 8 ทิศ ✅ (`previews/turnaround_v4_costume_details.png`)
- แผ่นครึ่งหลังเล็กกว่าครึ่งหน้า 2.5% (≈791 vs 810 px) ไม่กระทบงาน เพราะ pipeline ปรับทุกทิศให้สูงเท่ากันอยู่แล้ว (calib8 → 875 px)

## 2. รูปแบบไฟล์ที่ต้องส่ง

**แบบที่ต้องการ (A): ไฟล์ PNG แยกชิ้น วางบน canvas ตำแหน่งจริง**

```
reference/parts/<direction>/<part>.png
```

- ทุกไฟล์ของทิศเดียวกันมี **ขนาด canvas เท่ากัน** และชิ้นส่วนวาง**ตรงตำแหน่งจริง**
  - เอาทุกไฟล์ซ้อนกันตามลำดับชั้น (ข้อ 5) แล้วต้องได้ภาพเต็มตัวตรงกับ turnaround ทิศนั้น
  - แบบเดียวกับการ export layer จาก PSD
- canvas แนะนำ 1024×1024 หรือใหญ่กว่า
  - ตัวละครสูง **≥ 800 px** (สเกลเดียวกับ turnaround V4)
  - เท้าแตะเส้นเดียวกันทุกทิศ
- ส่ง `<direction>/_assembled.png` (ทุกชิ้นซ้อนแล้ว) มาด้วย เพื่อตรวจว่าประกอบครบ

**แบบที่รับได้ (B): Parts sheet ต่อทิศ (หนึ่งแผ่นต่อทิศ หรือแผ่นละ 2 ทิศ)**

- ภาพเต็มตัวและทุกชิ้น **สเกลเดียวกัน 1:1** ห้ามขยายชิ้นให้เต็มช่อง
- ภาพเต็มตัวสูง ≥ 800 px
- พื้นหลังโปร่งใส
- ป้ายชื่ออยู่**นอก**ตัวชิ้น ห่างอย่างน้อย 20 px ไม่มีเส้นโยง

**ข้อห้ามทั้งสองแบบ**
- ห้ามใช้พื้นหลังสี หรือ alpha ที่ไม่ใช่ 0 นอกตัวชิ้น
- ห้ามมีเงาพื้น ขอบขาว หรือขอบเทา
- ห้ามใช้ JPEG
- ห้ามใช้ชิ้นจากทิศอื่นซ้ำ: หัว ผม ขาต้องวาดตามทิศจริง (ปัญหาของ diagonal sheet V2)
- ห้ามเขียนว่า "Production-Ready", "PNG with Alpha" หรือขนาดในภาพ ถ้าไฟล์จริงไม่เป็นแบบนั้น

## 3. รายชื่อชิ้นต่อทิศ

| ทิศ | หัว | ลำตัว | แขน | ขา | eyes_closed |
|---|---|---|---|---|---|
| front | head_base, hair_front, hair_back, neck | torso, hips | arm_screen_left, arm_screen_right | leg_screen_left, leg_screen_right | ✅ |
| back | เหมือนกัน (head_base = ท้ายทอย + หู) | torso, hips | arm_screen_left, arm_screen_right | leg_screen_left, leg_screen_right | ❌ |
| front_right, front_left | head_base (หน้า 3/4), hair_front, hair_back, neck | torso, hips | arm_near, arm_far | leg_near, leg_far | ✅ |
| back_right, back_left | head_base (ท้ายทอย 3/4 + หู), hair_front, hair_back, neck | torso, hips | arm_near, arm_far | leg_near, leg_far | ❌ |
| right, left | head_base (หน้าด้านข้าง), hair_front, hair_back, neck | torso, hips | arm_near, arm_far | leg_near, leg_far | ✅ |

- `screen_left/right` = ฝั่งซ้าย/ขวา**ของจอ** (ไม่ใช่ของตัวละคร)
- `near` = ชิ้นที่ใกล้กล้อง
- **near อยู่ฝั่งไหนของจอ และเป็นซีกไหนของตัวละคร** (หลักเดียวกับ Alexander `rig_v2`):

| ทิศ | near อยู่ฝั่งจอ | near = ซีกของตัวละคร |
|---|---|---|
| front_right | ซ้าย | ขวา |
| front_left | ขวา | ซ้าย |
| back_right | ขวา | ขวา |
| back_left | ซ้าย | ซ้าย |
| right (หันขวาจอ) | — | ขวา |
| left (หันซ้ายจอ) | — | ซ้าย |

- front: screen_left = ซีกขวาของตัวละคร · back: screen_left = ซีกซ้ายของตัวละคร

## 4. รายละเอียดข้างเดียว: อยู่บนชิ้นไหนในแต่ละทิศ

**จาก Master:**
- **แขนขวา:** ตราเฟืองทองมีกากบาท + แถบแดง 2 เส้น
- **อกขวา:** ตราวงล้อ 3 ก้าน ทอง-แดง + แถบแดง 2 เส้น
- **อกซ้าย:** ป้ายทองแนวนอน + กระเป๋าอก
- **ทุกทิศ:** กระเป๋าล่าง 2 ข้าง กระดุม 3 เม็ด เสื้อในสีอ่อน

| ทิศ | ตราแขนขวา (อยู่บนชิ้น) | ตราอกขวา | ป้ายอกซ้าย |
|---|---|---|---|
| front | **arm_screen_left** | torso ฝั่งซ้ายจอ | torso ฝั่งขวาจอ |
| front_right | **arm_near** | torso | torso (ด้านที่ถอยไป) |
| right | **arm_near** | torso ขอบหน้าอก | ไม่เห็น |
| back_right | **arm_near** | ไม่เห็น | ไม่เห็น |
| back | arm_screen_right (ถ้าเห็นตามแนว turnaround V4 ไม่ต้องมี) | ไม่เห็น | ไม่เห็น |
| back_left | arm_far (ถูกบัง ไม่ต้องมี) | ไม่เห็น | ไม่เห็น |
| left | ไม่เห็น | ไม่เห็น | torso ขอบหน้าอก |
| front_left | arm_far (ขอบที่เห็น) | torso ฝั่งซ้ายจอ | torso ฝั่งขวาจอ |

**ห้าม mirror ชิ้นที่มีตรา** QA จะตรวจทุกเฟรม

## 5. กติกาการวาดชิ้นส่วน (บทเรียนจาก Alexander และ MAMA รอบก่อน)

### แขนและแขนเสื้อ
- แขนเสื้อสั้นเป็น**ส่วนของชิ้นแขน**ในทุกทิศ (แขนเสื้อแกว่งไปกับแขน)
- torso จบที่ตะเข็บไหล่ ให้แขนเสื้อทับได้ 10–15 px
- **torso ห้ามมีแขนหรือแขนเสื้อวาดติดมา** โดยเฉพาะ right/left
- ด้านข้างต้องส่ง arm_far แยกมาด้วย (ซ่อนหลังลำตัวในท่ายืน)
- จุดหมุนไหล่ = กึ่งกลางหัวไหล่ใต้แขนเสื้อ ปลายแขนเสื้อด้านบนต้องเป็นทรงมนพอที่จะหมุน ±30° แล้วไม่เห็นขอบ

### ขาและสะโพก
- ขาเป็นชิ้นเต็มจากใต้เอวถึงรองเท้า ส่วนบนเลยเข้าใต้ hips 15–20 px
- **รองเท้าหันไปทางที่ตัวละครหัน** ทุกทิศ:
  - side และ 3/4: ปลายรองเท้าชี้ไปด้านหน้าของตัวละคร
  - back_*: เห็นส้นรองเท้า
- `hips` = ขอบเอวกางเกงแบบสั้น ห้ามเป็นทรงกางเกงขาสั้น เพราะขาบังส่วนล่างไม่หมดตอนเดิน

### หัวและผม
- `head_base` = หัวเปล่า (ผิว หน้า หู) ตามทิศจริง
  - ทิศที่เห็นหน้าต้องมีตา คิ้ว จมูก แก้มแดง ปากยิ้มอ้า ตาม Master
  - ทิศหลังต้องเป็นท้ายทอย
- `hair_front`, `hair_back` แยกชิ้น
  - hair_back อยู่**หลัง** head_base
  - hair_front อยู่บนสุด
  - ทรงตาม turnaround V4
- `neck` ยาวลงไปใต้ปกเสื้อ 15 px และต่อท้ายทอยต่อเนื่อง (ไม่ให้เห็นช่องว่างตอนหันหัว)
- `eyes_closed` = head_base ทั้งหัวแบบหลับตา
  - **canvas และตำแหน่งเดียวกับ head_base ทุกพิกเซล** ต่างกันแค่ดวงตา
  - ส่งเฉพาะ front, front_right, front_left, right, left

## 6. ลำดับชั้น (ล่าง → บน) ที่ rig จะใช้

| ทิศ | ลำดับ |
|---|---|
| front | hair_back → arm_screen_left/right → leg_screen_left/right → hips → neck → torso → head_base → hair_front |
| back | arm_screen_left/right → leg_screen_left/right → hips → neck → torso → hair_front → head_base → hair_back |
| front_right / front_left | hair_back → arm_far → leg_far → leg_near → hips → neck → torso → arm_near → head_base → hair_front |
| back_right / back_left | arm_far → leg_far → leg_near → hips → neck → torso → arm_near → hair_front → head_base → hair_back |
| right / left | arm_far → leg_far → leg_near → hips → neck → torso → arm_near → hair_back → head_base → hair_front |

## 7. สิ่งที่ QA จะตรวจเมื่อได้ไฟล์

1. ครบทุกชิ้นตามข้อ 3, ชื่อไฟล์ตรง, PNG มี alpha โปร่งใสจริง (พิกเซลนอกชิ้น alpha = 0)
2. ตัวละครสูง ≥ 800 px และสเกลทุกชิ้นตรงกับภาพประกอบ (แบบ A: ซ้อนแล้วตรง turnaround; แบบ B: fit ที่สเกล 0.96–1.04)
3. Assembled preview 8 ทิศเทียบ turnaround V4: ไม่มีรู คอไม่ขาด ไม่มีชิ้นเกิน
4. ตราและป้ายอยู่บนชิ้นตามข้อ 4 ไม่ถูกสะท้อน
5. near/far และ screen_left/right ตรงกับตำแหน่งจริงในภาพ (ไม่เชื่อชื่อไฟล์อย่างเดียว)
6. รองเท้าหันตามทิศ, torso ไม่มีแขนเสื้อติด, hips ไม่โผล่ใต้ขา
7. eyes_closed ซ้อนบน head_base แล้วตรงกันทุกพิกเซล ยกเว้นดวงตา

## 8. ผลตรวจชิ้นส่วนมุมหน้า (front) รอบแรก และข้อกำหนดที่เพิ่ม (2026-11-19)

- **ไฟล์:** `~/Downloads/MAMA Chibi Character Parts Sheet.png` → `source/candidates/parts_front_2026-11-19.png` (1448×1086 RGBA, แบบ B)
- **ภาพผลประกอบ:**
  - `previews/parts_front_assembled_raw.png`: ซ้ายคือภาพเต็มตัวบนแผ่น, กลางคือชิ้นที่ประกอบ, ขวาสีม่วงคือส่วนที่ขาด
  - ตัวเลขดิบอยู่ที่ `qa/parts_front_fit_check.json`

| เรื่อง | ผล | วัดได้ |
|---|---|---|
| ภาพเต็มตัว | ✅ | สูง 956 px |
| alpha โปร่งใสจริง | ✅ แก้ได้ | นอกชิ้นเป็น 0 แต่มีฝุ่น alpha 1–26 กระจาย และในชิ้นเป็น 246–254 (ไม่ถึง 255) → ตั้ง <40 = 0, >235 = 255 |
| ขอบขาว | ✅ | ขอบชิ้นมีพิกเซลเกือบขาวแค่ 13 px |
| หน้า (head_base) | ✅ | ตรงกับ Master |
| eyes_closed | ✅ / ⚠️ | canvas ตรงกับ head_base (IoU 0.994, ไม่ต้องเลื่อน) แต่ปากต่างกันเล็กน้อย → ใช้เฉพาะส่วนตาของ eyes_closed |
| torso แบบไม่มีแขนเสื้อ | ✅ | ตามข้อ 5; วงล้อ 3 ก้านอยู่ซ้ายจอ, ป้ายทองและกระเป๋าอยู่ขวาจอ, กระดุม 3 เม็ด, กระเป๋าล่าง 2 ข้าง |
| arm_screen_left มีตราเฟือง + แถบแดง | ✅ | front: ซ้ายจอ = แขนขวาของตัวละคร |
| hair_front | ✅ | วางลงตรงกับภาพเต็มตัว |
| hair_back | ⚠️ | ถูกบังเกือบหมดในมุมหน้า จับตำแหน่งอัตโนมัติไม่ได้ จะวางเองตอนทำ rig |
| **สเกลไม่เท่ากัน** | ⚠️ | วัดจากระยะห่างตา: ชุดหัว 0.89 · ความกว้างรองเท้า: ขา 1.08 · ชายเสื้อ: torso 0.97 → ปรับเป็นรายชิ้นได้ แต่ควรวาดเป็น 1:1 |
| **ขาสั้น / hips แคบ** | ❌ | ตอนประกอบเกิดช่องว่างระหว่างชายเสื้อกับขาประมาณ 60–70 px (ส่วนที่ขาด 15,797 px ในช่วงสะโพก, 9,414 px ในช่วงขา) |

**ตัวเลขของปัญหาขา/สะโพก** (สเกลของภาพเต็มตัวสูง 956 px):
- ในภาพเต็มตัว เห็นกางเกงตั้งแต่ชายเสื้อถึงขอบรองเท้า **264 px** และกว้างรวมสองขา **206–226 px**
- ชิ้น leg ส่วนที่เป็นกางเกงยาวแค่ ~197 px และ hips กว้างแค่ ~154 px

**ข้อกำหนดที่เพิ่มสำหรับทุกทิศ:**
1. **ขา:** ส่วนกางเกงของชิ้น leg ต้องยาว ≥ 31% ของความสูงตัวละคร (front: ≥ 300 px ที่ตัวสูง 956 px) คือยาวจากใต้ชายเสื้อขึ้นไปซ้อนใต้ hips อีก 20 px
2. **hips:** กว้างเท่ากางเกงรวมสองขาที่ระดับชายเสื้อ (front ≈ 22% ของความสูงตัว = 210 px) ส่วนสูงพอแค่ขอบเอว
3. **สเกลเดียวกันทุกชิ้น:** ระยะห่างตาบน head_base ต้องเท่ากับในภาพเต็มตัว และรองเท้าบนชิ้นขาต้องกว้างเท่าในภาพเต็มตัว (คลาดได้ ±4%)
4. **eyes_closed:** ต่างจาก head_base **เฉพาะดวงตา** (ปาก แก้ม ผิวเหมือนกันทุกพิกเซล)
5. **alpha:** เนื้อชิ้นต้องเป็น 255 และนอกชิ้นต้องเป็น 0 (ไม่มีฝุ่น alpha)
6. **ทิศอื่นทำตามรูปแบบของแผ่น front นี้ได้เลย:** torso ไม่มีแขนเสื้อ, แขนเสื้ออยู่กับชิ้นแขน, ป้ายอยู่ใต้ชิ้น

### 8.1 การตัดสินใจ (ผู้ใช้, 2026-11-19)

- ขาและ hips ของ front จะ **gen ใหม่** ไม่ใช่ให้ pipeline ต่อเอง
- ชิ้นอื่นของแผ่น front ใช้ต่อได้ตามข้อ 8

**Prompt สำหรับ gen ชิ้นขา + hips ใหม่ (front):**

> MAMA chibi soft-3D, front view (0°), separated rig parts on a fully transparent background, same scale as the full-body figure (figure 956 px tall).
> - `leg_screen_left` and `leg_screen_right`: full dark trouser legs from the waist down to the white shoes. The trouser part is at least 300 px long, wide straight cut matching the full-body figure, and the top edge is plain fabric that tucks 20 px under the hips. The shoes face the camera and are 124 px wide.
> - `hips`: dark trouser waistband only, about 210 px wide (same as both trouser legs together at the shirt hem) and about 50–60 px tall. It is not shorts.
> - No labels touching the parts, no shadows, alpha 255 inside the parts and 0 outside.

### 8.2 ผลตรวจ front รอบ 2 (2026-11-19) และแก้ข้อกำหนด hips

- **ไฟล์:** `~/Downloads/Chibi MAMA Character Rig Parts Sheet.png` → `source/candidates/parts_front_v2_2026-11-19.png` (1448×1086 RGBA)
- **ภาพผลประกอบ:** `previews/parts_front_v2_assembled.png` · ตำแหน่งที่วาง: `qa/parts_front_v2_fit.json`

| เรื่อง | ผล | วัดได้ |
|---|---|---|
| ภาพเต็มตัว | ✅ | สูง 1051 px |
| alpha | ✅ แก้ได้ | นอกชิ้นเป็น 0 แต่มีฝุ่น alpha < 40 อยู่ 83,793 px และในชิ้นเป็น 242–253 |
| หน้า / ผม / ตรา | ✅ | ตรงกับ Master; ตราเฟืองอยู่ที่แขนเสื้อ**ของ torso** ฝั่งซ้ายจอ, วงล้อ 3 ก้าน, ป้าย และกระเป๋าถูกที่ |
| แขนเสื้ออยู่บน torso (ไม่ได้อยู่กับชิ้นแขน) | ⚠️ ใช้ได้เฉพาะ front/back | แขนอยู่ใต้ torso และขยับน้อย จึงทำแบบ Alexander ได้ แต่ **side และ 3/4 ต้องให้แขนเสื้อและตราอยู่บนชิ้นแขน** ตามข้อ 5 |
| eyes_closed | ⚠️ แก้ได้ | ส่งมาเป็นเส้นหลับตา 2 เส้น + คิ้ว 2 เส้น ไม่ได้อยู่บน canvas หัว → จะวางเส้นหลับตาตรงตำแหน่งตาของ head_base |
| สเกล | ⚠️ แก้ได้ | วัดจากระยะห่างตา: ชุดหัว 1/1.09 · รองเท้า: ขา 1.02 · torso 0.98 |
| ขา | ดีขึ้น | กางเกงยาว 270 px (รอบแรก ~197 px) แต่เกณฑ์ ≥ 31% = 326 px |
| **hips** | ❌ | เป็นแถบบาง 224×51 px ประกอบแล้ว**ดูเหมือนเข็มขัด** (brief ห้ามเพิ่มเข็มขัด) และยังมี**ช่องว่างระหว่างขาช่วงเป้า** (ส่วนที่ขาด 4,478 px ในช่วงสะโพก) |

**แก้ข้อกำหนด hips:** ข้อ 5 และข้อ 8 เดิมเขียนว่า "ขอบเอวแบบสั้น" ซึ่งผิด ทำให้ได้ทรงเข็มขัด ให้ใช้ข้อนี้แทนทุกทิศ

- `hips` = **กางเกงช่วงบน (สะโพกถึงเป้า)** เป็นผ้าเรียบชิ้นเดียว
  - ขอบบนซ่อนใต้ชายเสื้อ 10–15 px
  - ขอบล่างเลยเป้าลงไป 20–30 px
  - **ไม่มีขอบเอว เข็มขัด หรือเส้นแบ่ง**
- ขนาด (front, ตัวสูง 1051 px): กว้าง ≈ 230 px (เท่ากางเกงช่วงบนในภาพเต็มตัว), สูง ≈ 100–110 px
- ลำดับชั้น: hips อยู่**หลัง**ขาทั้งสอง (ขาทับส่วนล่างของ hips) จึงไม่โผล่เหมือนกางเกงขาสั้นตอนเดิน
- ขา: ขอบบนของกางเกงต้องขึ้นไปซ้อนบน hips 20 px (front ≥ 326 px ที่ตัวสูง 1051 px)

**Prompt แก้ hips + ขา (front):**

> MAMA chibi soft-3D, front view (0°), rig parts on a fully transparent background, same scale as the full-body figure (figure 1051 px tall).
> - `hips`: the upper part of the dark trousers from the waist to just below the crotch, one plain piece of fabric about 230 px wide and 105 px tall. No waistband, no belt, no seam line; the top edge is hidden under the shirt.
> - `leg_screen_left` and `leg_screen_right`: dark trouser legs at least 326 px long plus the white shoes. The top edge is plain fabric that overlaps the hips by 20 px. The shoes face the camera and are 130 px wide.
> - Alpha 255 inside the parts and 0 outside, no shadows.

ชิ้นอื่นของแผ่นนี้ใช้ได้แล้ว: head_base, hair_front, hair_back, neck, torso, แขน 2 ข้าง, เส้นหลับตา

### 8.3 ผลตรวจขา + hips รอบ 3 (2026-11-19) และทางเลือกที่ใช้ภาพจริง

- **ไฟล์:** `~/Downloads/__Separated Dark Trousers and Sneakers__.png` → `source/candidates/legs_hips_front_v3_2026-11-19.png` (1312×1199 RGBA, alpha จริง)
- **ผล: ไม่ผ่าน** (`previews/legs_hips_v3_vs_front_figure.png` ย่อให้รองเท้ากว้างเท่าภาพเต็มตัวรอบ 2 แล้ว)

| เรื่อง | วัดได้ |
|---|---|
| ไม่มีภาพเต็มตัวในแผ่นเดียวกัน | ตรวจสเกล 1:1 ไม่ได้ ใช้รองเท้าเทียบแทน |
| ขายาวเกิน | กางเกงยาว 3.9 เท่าของความกว้างรองเท้า (ภาพเต็มตัว 2.6 เท่า) → ยาวเกินประมาณ 50% ตัวจะสูงขึ้นและไม่เป็น chibi |
| รองเท้าเปลี่ยนดีไซน์ | เป็นผ้าใบมีเชือกผูกและพื้นลาย แต่ Master เป็นรองเท้าขาวทรงเรียบ |
| สไตล์ | ผ้าและรองเท้าดูสมจริง ไม่ใช่ soft-3D แบบดินปั้นของ MAMA |
| hips | ไม่มีเข็มขัด ✅ แต่เป็นทรงกางเกงในขาสั้น และสเกลไม่ตรง |

**ทางเลือกที่ใช้ภาพจริง (ทดลองแล้ว):**
- ใช้ขาจากแผ่นรอบ 2
- **ตัด hips จากกางเกงช่วงบนในภาพเต็มตัวของแผ่นรอบ 2 เอง** (สเกลเดียวกันพอดี) แล้วต่อขอบบน 14 px ที่ซ่อนใต้ชายเสื้อด้วยแถวผ้าเรียบแถวแรกใต้ชายเสื้อ
- ได้ hips 235×90 px (`previews/front_hips_cut_from_figure.png`)
- ผลประกอบ: `previews/parts_front_v2_hips_from_figure.png`
  - ไม่มีเข็มขัด ไม่มีช่องว่างช่วงเป้า
  - ส่วนที่ขาดช่วงสะโพกลดจาก 4,478 → 3,424 px (ที่เหลือเป็นเส้นขอบบาง ๆ)
  - ส่วนที่ขาดช่วงหัวมาจาก hair_back ที่ยังไม่ได้วางเอง
- **ใช้กับทุกทิศได้:** ภาพเต็มตัวทุกทิศเห็นกางเกงช่วงบนอยู่แล้ว ฝ่ายภาพจึงไม่ต้องวาด hips แยก แต่ขาต้องยาวพอที่ขอบบนจะขึ้นไปซ้อนใต้ hips อย่างน้อย 20 px

### 8.4 มุมหน้า: ชิ้นส่วนจริงพร้อมแล้ว (2026-11-19)

**การตัดสินใจของผู้ใช้:** ตัด hips จากภาพเต็มตัวของแต่ละแผ่น ฝ่ายภาพไม่ต้องวาด hips อีกในทุกทิศ

- **สร้างด้วย** `tools/prepare_mama_parts.py front` จากแผ่นรอบ 2 (`source/candidates/parts_front_v2_2026-11-19.png`)
- **ผลลัพธ์:**
  - `validated_parts/front/`: ใช้ชื่อแบบ Alexander (arm_near = arm_screen_left, arm_far = arm_screen_right, leg_a/b = leg_screen_left/right) · `_repairs.json` บันทึกการซ่อมทุกจุด
  - `rigs_v2/front.json`: รูปแบบ Alexander (x, y = จุดหมุนในพิกัด reference_full)
- **ตรวจด้วย Rig ของ Alexander** (`Alexander_8Dir/tools/rig8.py`, ไม่ได้แก้ไฟล์): `previews/front_rig_assembled.png` (ภาพเต็มตัว | rig | rig หลับตา | ส่วนต่าง)
  - จุดศูนย์กลางตรงกับภาพเต็มตัว (ต่างกัน ≤ 0.5 px)
  - ส่วนต่างที่เหลือเป็นเส้นขอบ: ขาในภาพเต็มตัวกางออกเล็กน้อย, ขอบ hair_back
  - eyes_closed: เส้นหลับตาวางตรงตา ไม่เหลือไฮไลต์ของตาเปิด
- **ซ่อม/ปรับ:**
  - ล้าง alpha
  - ชุดหัว ×1.092 (ระยะห่างตา)
  - hips ตัดจากภาพเต็มตัว (ขอบใต้ชายเสื้อ 14 px ต่อด้วยแถวผ้าแถวแรก)
  - eyes_closed สร้างบน head_base
  - hair_back วางเองหลังหัว
- **ยังไม่ทำ** (ต้องมีครบ 8 ทิศก่อน): rig_v2 / calib8 / render8 / atlas

**สำหรับ 7 ทิศที่เหลือ:** ส่งแผ่นแบบเดียวกับแผ่น front รอบ 2 คือภาพเต็มตัว + ชิ้นส่วนสเกลเดียวกัน พื้นโปร่งใส ไม่ต้องมี hips และไม่ต้องมีป้าย

### 8.5 ปรับขาให้ซ้อนกับ hips พอดี (2026-11-19)

**ผู้ใช้ขอ:** ให้ขาซ้อนกับ hips พอดีเหมือนตัดขาให้เว้าเข้า

**ทำด้วย** `tools/fit_mama_legs.py front` (ใช้ภาพเต็มตัวเป็นตัวกำหนด ไม่ได้วาดใหม่)
1. **ขยับขาให้ตรงเงากางเกงในภาพเต็มตัว** (เลื่อนขึ้นลงได้ไม่เกิน ±10 px เพื่อให้เท้าอยู่บนพื้น)
   - leg_screen_left: +4 px, ลงล่าง 6 px
   - leg_screen_right: −9 px, ลงล่าง 2 px, เอียง −2°
2. **ตัด hips ใหม่จากภาพเต็มตัว ลงไปถึงยอดเป้า + 34 px** (อยู่หลังขา)
   - ส่วนที่ซ่อนใต้ชายเสื้อเติมแนวตั้ง**รายคอลัมน์**ตามแนวชายเสื้อจริง
   - เพราะการเติมแถวซ้ำแบบเดิมทำให้เห็นเส้นลายข้างสะโพกตอนชายเสื้อโค้งขึ้น
3. **ขอบบนของขาเว้าเข้าทั้งสองมุม** (รัศมี 34% ของความกว้าง) และไล่ alpha 28 px ให้กลืนเข้ากับ hips

**ผล:**
- ส่วนต่างช่วงล่าง: ขาด 5,083 → 3,585 px, เกิน 6,474 → 5,310 px
- `previews/front_legs_fit.png`: ก่อน | หลัง | ส่วนต่าง
- `previews/front_walk_legs_check.png`: ท่าเดินเฟรม 0/5/10/15 ไม่เห็นขอบเหลี่ยม และไม่มีช่องว่างช่วงเป้า
- **ยังเหลือเล็กน้อย:** ขอบนอกของ hips ใต้ชายเสื้อมีเส้นจางๆ และขาในภาพเต็มตัวกางออกเล็กน้อย (ขอบนอกยังเกินอยู่บาง ๆ)

**การทดลองนี้รัน rig_v2 + calib8 ของ Alexander กับ front แล้ว** (`rigs/front.json`)
- ใช้ตรวจท่าเดินเท่านั้น
- ยังไม่ได้ render/export จนกว่าจะครบ 8 ทิศ

**สำรองก่อนแก้:** `backup/2026-11-19_before_turnaround_v4/validated_parts_front_before_legfit/`, `rigs_v2_front_before_legfit.json` · ขาจากแผ่นต้นทาง: `validated_parts/front/_sheet_leg_a.png`, `_sheet_leg_b.png`

## 9. ผลตรวจแผ่นชิ้นส่วน 7 ทิศ (2026-11-19)

- **ไฟล์:** `~/Downloads/ChatGPT Image Nov 19, 2026 at 07_28_44…55 PM-1…7.png` → `source/candidates/parts_7dir_2026-11-19/`
  - เก็บไว้ทั้งชื่อเดิม `sheet_N.png` และชื่อทิศ
  - ทุกแผ่น 1448×1086 RGBA และมี alpha โปร่งใสจริง
- **ภาพ:**
  - ภาพรวม: `previews/parts_7dir_overview_1-4.png`, `_5-7.png`
  - torso, แขน, ขาแบบซูม: `previews/parts_7dir_details.png`
  - กล่องของทุกชิ้น: `qa/parts_7dir_components.json`

| แผ่น | ทิศ | ตัวสูง | ชิ้น | ตราและป้าย | แขนเสื้อ | รองเท้า | eyes_closed |
|---|---|---|---|---|---|---|---|
| 1 | front_right | 1053 | ครบ (ไม่มี hips ตามที่ตกลง) | ✅ ตราเฟืองบนชิ้นแขนฝั่งซ้ายจอ (แขนขวา = near), วงล้อและป้ายบน torso | ✅ อยู่บนชิ้นแขน | ✅ | เส้นหลับตา 2 + คิ้ว 2 |
| 2 | right | 1049 | ครบ | ✅ ตราเฟืองบน arm_near, วงล้อที่ขอบอก | ✅ torso ไม่มีแขนเสื้อ | ✅ ปลายชี้ขวา | ⚠️ 2 เส้น (มุมข้างเห็นตาเดียว ใช้เส้นที่ตรงตา) |
| 3 | back_right | 1031 | ครบ | ✅ ตราเฟืองบนชิ้นแขนฝั่งขวาจอ (แขนขวา = near) | ⚠️ torso มีแขนเสื้อ 2 ข้าง | ✅ เห็นส้น | — (ถูก) |
| 4 | back | 1017 | ครบ | ✅ ไม่เห็นตรา (ตรงกับ turnaround V4) | torso มีแขนเสื้อ (ใช้ได้กับหน้าและหลัง) | ✅ | — |
| 5 | back_left | 1041 | ครบ | ✅ ไม่เห็นตรา (แขนขวาเป็น far) | ⚠️ torso มีแขนเสื้อ 2 ข้าง | ✅ | — |
| 6 | left | 1041 | ครบ | ✅ ป้ายทองที่ขอบอก, แขนไม่มีตรา | ✅ torso ไม่มีแขนเสื้อ | ✅ ปลายชี้ซ้าย | ⚠️ 4 เส้น (ใช้เส้นที่ตรงตา) |
| 7 | front_left | 1054 | ครบ | ✅ ตราเฟืองบนชิ้นแขนฝั่งซ้ายจอ (แขนขวา = far), วงล้อซ้ายจอ, ป้ายขวาจอ | ⚠️ torso มีแขนเสื้อ | ✅ | เส้นหลับตา 2 + คิ้ว 2 |

- ทุกแผ่นวางแขนและขา**ตามฝั่งจอ** (ชิ้นซ้ายในแผ่นคือฝั่งซ้ายของจอ) ซึ่งตรงกับตำแหน่งตราทุกทิศ
- **alpha:** เนื้อชิ้น ≥ 252 (p5) และมีฝุ่น alpha < 40 อยู่ 41k–110k px ต่อแผ่น → ล้างแบบเดียวกับ front
- **แขนเสื้อติด torso ใน 3/4** (back_right, back_left, front_left) ใช้ได้แบบ Alexander:
  - แขน near อยู่หน้า torso และแขนเสื้อของชิ้นแขนทับแขนเสื้อของ torso (จัดตำแหน่งแบบ rigfix_v2)
  - แขน far อยู่หลัง
  - ต้องตรวจในท่าเดินว่าไม่เห็นแขนเสื้อสองชั้น
- **สรุป: ผ่านแบบมีเงื่อนไขทั้ง 7 แผ่น** ใช้เริ่มเตรียมชิ้นส่วนและ rig ครบ 8 ทิศได้
- **สิ่งที่ต้องทำต่อ:**
  - ล้าง alpha
  - วัดสเกลรายชิ้น
  - ตัด hips จากภาพเต็มตัว
  - fit ขา
  - สร้าง eyes_closed
  - วาง hair_back เอง
