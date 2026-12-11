# MAMA — Production QA (V2)

วันที่ 2026-11-18 · character_id `mama` · display `MAMA` · ระบบต้นแบบเท่านั้น

## สถานะสุดท้าย

**Reference V2 ไม่ผ่าน → หยุดก่อนสร้าง Rig ตามข้อกำหนดสุดท้ายของ brief**

ไม่มี rig, animation, atlas หรือ texture ของ MAMA ในรอบนี้ (ไม่ฝืนผลิตจากชิ้นส่วนที่ผิด)

| ผล | เรื่อง |
|---|---|
| ✅ ผ่าน | ดีไซน์ใน turnaround ตรงกับ Master Design และรายละเอียดข้างเดียวถูกด้านครบ 8 ทิศ |
| ❌ ไม่ผ่าน | ความละเอียด: ตัวละครสูง 226–431 px (เกณฑ์ ≥ 600 px) |
| ❌ ไม่ผ่าน | Diagonal parts ไม่ได้วาดตามทิศ: หัว ผม ขา เหมือนกันทั้ง 4 แถว และหัวเป็นหน้าตรงแม้ในมุมหลัง |
| ❌ ไม่ผ่าน | พื้นหลังไม่โปร่งใส (PNG RGB ไม่มี alpha) |

## 1. ผลการตรวจ Reference

### 1.1 ไฟล์

| ไฟล์ | ที่มา | ขนาด | alpha |
|---|---|---|---|
| `source/master_design.png` | `~/Desktop/PIC/Friendly Mama 3D Life-Sim Avatar-1.png` | 1086×1448 | ไม่มี (พื้นขาว) |
| `source/turnaround_8dir.png` | `~/Documents/Sprite Sheet/ChatGPT Image Nov 18, 2026 at 09_10_07 PM-1.png` | 1448×1086 | ❌ |
| `source/parts_sheet_cardinal.png` | `… 09_10_10 PM-2.png` | 1448×1086 | ❌ |
| `source/parts_sheet_diagonal.png` | `… 09_10_11 PM-3.png` | 1448×1086 | ❌ |
| `source/technical_rig_sheet.png` | `… 09_10_13 PM-4.png` | 1448×1086 | ❌ |

- ภาพ V1 ย้ายไป `source_v1/`
- งาน V1 ทั้งหมด (ชิ้นส่วน, ผลซ่อม, preview, rig fit) สำรองไว้ที่ `backup/2026-11-18_mama_v1_reference/`

### 1.2 ความสูงตัวละคร (วัดจากภาพจริง: `qa/v2_figure_heights.json`)

| แผ่น | ความสูง | เกณฑ์ 600 px |
|---|---|---|
| Master Design | 1402 px | ✅ |
| Turnaround (8 ทิศ) | 421–431 px | ❌ |
| Rig sheet: Master / Front-Right | 504 px | ❌ (ใช้เป็นภาพอ้างอิงเท่านั้น) |
| Cardinal parts: ภาพเต็มตัว | 344–348 px | ❌ |
| Diagonal: Assembled Preview | 226–230 px | ❌ |

ตามข้อ 4 ของ brief: ห้ามขยายภาพความละเอียดต่ำแล้วถือว่าผ่าน → **ไม่ผ่าน**

### 1.3 ความเหมือน Master Design

ดู `previews/v2_master_vs_turnaround_head.png`

| รายการ | Turnaround | Parts sheets |
|---|---|---|
| หน้า ตา จมูก แก้มแดง ยิ้มอ้าปาก | ✅ ตรง | ✅ head_base cardinal ตรง |
| ทรงผม | ✅ มุมหน้าใกล้เคียง (ปอยผมปัดขวาจอ) | ⚠️ เป็นปอยกลมจำนวนมาก (คล้ายดอกกะหล่ำ) โดยเฉพาะ hair_back ทุกทิศ และมุมหลังของ turnaround ไม่ตรงกับปอยผมของ Master |
| เสื้อกรมท่า ปก กระดุม กระเป๋าล่าง 2 ข้าง เสื้อในสีอ่อน | ✅ | ✅ torso front/3-4 |
| กางเกงเข้ม รองเท้าขาวทรงเรียบ | ✅ | ✅ |
| ไม่มีนาฬิกา/เข็มขัด/เครื่องประดับเพิ่ม | ✅ | ✅ |

### 1.4 รายละเอียดข้างเดียว (ตามกายวิภาคของตัวละคร)

ดู `previews/v2_turnaround_costume_details.png`

- **Master Design:**
  - แขนขวา: ตราเฟืองทอง + แถบแดง 2 เส้น
  - อกขวา: ตราทอง-แดง + แถบแดง 2 เส้น
  - อกซ้าย: ป้ายทองแนวนอน + กระเป๋า
- **หลักทิศ** (เหมือน rig_v2 ของ Alexander): `right` = หันขวาจอ เห็นซีกขวาของตัวละคร · `left` = เห็นซีกซ้าย

| ทิศ | turnaround | cardinal / diagonal parts |
|---|---|---|
| front | ✅ ตราแขนซ้ายจอ, ตราอกซ้ายจอ, ป้ายขวาจอ | ❌ **torso และ arm ไม่มีตราแขน** (มีแค่ตราอกและป้าย) |
| front_right | ✅ | ✅ torso ครบ, arm_near มีตราแขน (แขนขวา = near) |
| right | ✅ ตราแขน near + ตราอกที่ขอบหน้า | ⚠️ ตราแขนอยู่บนแขนเสื้อที่**วาดติด torso** ส่วน arm_near ไม่มีตรา |
| back_right | ✅ ตราแขนขวาจอ (แขนขวา near) | ✅ torso + arm_near มีตรา |
| back | ✅ ตราที่แขนเสื้อขวาจอ | ✅ torso |
| back_left | ✅ ขอบแขนไกล (แขนขวา) | ✅ arm_far มีตรา |
| left | ✅ ป้ายทองที่ขอบอก ไม่มีตราแขน | ⚠️ ป้ายถูก แต่แขนเสื้อ near วาดติด torso |
| front_left | ✅ ป้ายขวาจอ, ตราอก + ตราแขนไกลซ้ายจอ | ✅ torso (ไม่มีตราแขนไกล ยอมรับได้เพราะถูกบัง) |

ไม่พบรายละเอียดที่ถูกสะท้อนไปผิดข้างใน turnaround

## 2. ชิ้นส่วนที่ผ่านและไม่ผ่าน

### Cardinal (front, right, back, left)

ชิ้นครบทุกทิศ: head_base, hair_front, hair_back, neck, torso, hips, แขน 2, ขา 2 และ eyes_closed ใน front/right/left/back

| ชิ้น | ผล | หมายเหตุ |
|---|---|---|
| head_base / eyes_closed | ✅ | หันถูกทิศ (right หันขวา, left หันซ้าย) ตรงกับ Master |
| hair_front / hair_back | ⚠️ | ทรงปอยกลมต่างจาก Master (ข้อ 1.3) |
| torso front | ❌ | ไม่มีตราแขนขวา |
| torso right / left | ❌ | แขนเสื้อ near วาดติด torso (ข้อ 5.1 ของ brief: ต้องแยกแขนจริง) และตราแขนของ right อยู่บน torso แทน arm_near |
| torso back | ✅ | |
| arms | ✅ ส่วนใหญ่ | ❌ arm ของ front ไม่มีตรา |
| legs | ✅ | ขาเต็มชิ้น รองเท้า side หันตามทิศ |
| hips | ⚠️ | ทรงกางเกงขาสั้นยาวถึงต้นขา ต้องซ่อนหลังขาได้ |
| eyes_closed back | ❌ | มีหน้าหลับตา**ในทิศหลัง** ซึ่งไม่ควรมี (มองไม่เห็นหน้า) |

### Diagonal (front_right, back_right, back_left, front_left) — ไม่ผ่านทั้งแผ่น

| ปัญหา | รายละเอียด |
|---|---|
| head_base ไม่ตามทิศ | ทั้ง 4 แถวเป็น**หน้าตรงแบบเดียวกัน** รวมถึง back_right/back_left ที่ควรเห็นท้ายทอย |
| eyes_closed | หน้าตรงทั้ง 4 แถว รวม 2 ทิศหลังที่ไม่ควรมี |
| hair_front / hair_back / neck | ภาพเดียวกันทั้ง 4 แถว ไม่ได้หมุนตามทิศ |
| legs | ขาตรงหน้ารองเท้าหันเข้ากล้องทั้ง 4 แถว: back_right/back_left ควรเห็นส้นเท้า, ทุกทิศ 3/4 รองเท้าต้องหันตามทิศ |
| สเกล | แต่ละชิ้นถูกขยายให้เต็มช่องของตัวเอง (หัวกว้าง ~115 px แต่หัวในภาพประกอบกว้าง ~70 px) จึงประกอบกลับแบบ 1:1 ไม่ได้ และสัดส่วนระหว่างชิ้นไม่น่าเชื่อถือ |
| torso / arms | ✅ วาดตามทิศจริงและตราถูกด้าน (ส่วนที่ใช้ได้ของแผ่นนี้) |
| hips | รูปเดียวกันทั้ง 4 แถว เป็นทรงขาสั้นมุมหน้า |

### Technical Rig Sheet

| รายการ | ผล | รายละเอียด |
|---|---|---|
| ตารางรายละเอียดข้างเดียว | ✅ | ตรงกับ Master Design |
| near/far คำอธิบายด้านข้าง | ✅ | "แขน/ขาที่เห็นคือ near" |
| ป้าย `arm_screen_left/right`, `leg_screen_left/right` | ❌ | ภาพใหญ่ติดป้าย `arm_screen_right` ที่แขน**ซ้ายจอ** และ `arm_screen_left` ที่แขนขวาจอ (ขาก็เช่นกัน) คือใช้ซ้ายขวาตามกายวิภาคแต่ตั้งชื่อว่า screen ขัดกับ pipeline ที่ screen_left = ฝั่งซ้ายของจอ |
| Layering Order | ⚠️ | ลำดับ "hair_back → head_base → neck → torso" ทำให้หัวอยู่ใต้ลำตัว ขัดกับ "neck อยู่ระหว่างหัวกับลำตัว" ไม่ได้ใส่ hair_front และเป็นภาพหน้าตรงไม่ใช่ภาพ front_right |
| ภาพประกอบ | ⚠️ | จุดหมุนสมเหตุสมผล (คอ ไหล่ สะโพก) |

## 3. ปัญหาที่ซ่อมจากภาพต้นทาง

**ไม่ได้ซ่อมในรอบนี้**

- ปัญหาหลัก (ความละเอียด, หัว/ผม/ขาของ diagonal ที่ไม่ได้วาดตามทิศ) แก้ให้ถูกต้องจากภาพที่มีไม่ได้
- ทำได้เพียงขยายภาพ หรือวาดมุมที่ไม่มีภาพอ้างอิงขึ้นเอง ซึ่ง brief และกฎของ pipeline ห้ามทั้งคู่
- ส่วนที่ซ่อมได้ (ย้ายตราแขน front ไปไว้ที่แขน, แยกแขนเสื้อออกจาก torso ด้านข้าง) ทำบนชิ้นที่ความละเอียดไม่ผ่านไม่คุ้ม และจะถูกแทนที่เมื่อได้ภาพชุดใหม่

## 4. ผลการประกอบชิ้นส่วน 8 ทิศ

ไม่ได้ทำ

- cardinal ขาดเกณฑ์ความละเอียด
- diagonal ไม่มีชิ้นตามทิศ ประกอบให้ตรงกับ turnaround ไม่ได้ ถ้าประกอบไปก็พิสูจน์ได้แค่ว่าไม่ตรง
- เครื่องมือประกอบพร้อมใช้ทันทีเมื่อได้ภาพใหม่ (ข้อ 9)

## 5–8. Rig, Idle/Walk, Texture, Preview Studio

**ไม่ได้ทำ** ตามข้อกำหนด "หาก Reference ไม่ผ่าน ให้หยุดก่อนสร้าง Rig"

## 9. สิ่งที่ต้องการจากฝ่ายภาพ

1. **ทุกแผ่น:** ตัวละครเต็มตัวสูง ≥ 600 px ต่อมุม (แนะนำแผ่นละ 2 ทิศ หรือแผ่น 4096 px) และพื้นหลังโปร่งใสจริง ไม่มีเงาพื้น ไม่มีขอบขาว/เทา
2. **Diagonal parts:** วาดใหม่ตามทิศจริง
   - head_base 3/4 (front_right/front_left) และท้ายทอย (back_right/back_left)
   - hair_front/hair_back ตามทิศ
   - ขาที่รองเท้าหันตามทิศ (มุมหลังเห็นส้น)
   - **ทุกชิ้นสเกลเดียวกับภาพเต็มตัวของทิศนั้น** (ประกอบกลับ 1:1 ได้)
3. **eyes_closed:** เฉพาะ front, front_right, front_left, right, left (ไม่ต้องมีในทิศหลัง)
4. **torso right/left:** ไม่มีแขนเสื้อติด ให้แขนเสื้ออยู่กับชิ้นแขน และตราแขนขวาอยู่บน arm_near ของ right
5. **front:** ตราเฟือง + แถบแดงที่แขนเสื้อขวา (ซ้ายจอ) ตาม Master
6. **ทรงผม:** ยึดปอยผมปัดของ Master Design ทุกทิศ (ไม่ใช่ปอยกลม) โดยเฉพาะ hair_back
7. **Rig sheet:** ป้าย screen_left/right ให้หมายถึงฝั่งของจอ, ลำดับซ้อนหัวอยู่บนคอและลำตัว, ภาพ front_right ใช้กับ layering ของ 3/4

**เครื่องมือที่พร้อมใช้เมื่อได้ภาพใหม่** (ทำไว้ในรอบ V1 แล้ว ทุกตัวเป็นแบบ generic):
- `tools/slice_map.py`: ตัดชิ้นตาม slice map ของตัวละคร
- `tools/assemble_preview.py`: assembled preview, ตรวจ near/far, และ `RIG=1` เขียน `rigs_v2/`
- `tools/fit_generic.py`
- `tools/char_tools.py`: Motion ตามชื่อตัวละคร, debug rig + ตรวจตรา
- `tools/ktx2/`: ตัวเข้ารหัส KTX2 ย้ายเข้าโปรเจกต์แล้ว (ต้องใช้ node จาก `~/.cache/codex-runtimes/.../node`)
- `tools/repair_mama.py` เป็นของภาพ V1 เท่านั้น

## 10. สถานะสุดท้ายของ MAMA

- `character.json`:
  - `status: in_production`
  - `reference_status.verdict: FAIL`
  - `asymmetric_details` = 3 รายการตาม Master Design
- `registry.json`: mama = in_production (Studio แสดงเป็นตัวที่ยังไม่มี asset)
- `qa_character.py mama`:
  - กลุ่ม B (มีแผ่นภาพครบ) ผ่าน
  - กลุ่ม C/D ไม่ผ่าน เพราะไม่มี rig/atlas ตรงตามความจริง
  - `assets/Mama.png` ไม่พบ เพราะ repo ย้าย assets ไป `Web Content/assets/` (เป็นมาก่อนรอบนี้)
- **ไม่ได้แตะ:** เกมหลัก, ระบบกระดาน, Asset/Rig ของ Alexander

## ภาคผนวก A — Front View Production Sheet (ตรวจ 2026-11-18)

- **ไฟล์:** `~/Downloads/MAMA Front View Sprite Production Sheet.png` → สำเนาที่ `source/candidates/front_view_production_sheet_2026-11-18.png`
- **ขนาด:** 1536×1024 RGBA
- **ผล: ยังไม่ผ่าน** (ป้าย "Production-Ready" ในภาพไม่ตรงกับไฟล์จริง)

| เกณฑ์ | ที่ภาพเขียนไว้ | วัดจากไฟล์จริง | ผล |
|---|---|---|---|
| ไฟล์ชิ้นส่วนแยก | head_base.png 648×648, torso.png 648×736 ฯลฯ | เป็นภาพแผ่นเดียว ไม่มีไฟล์ชิ้นส่วน | ❌ |
| ขนาดชิ้นส่วน | 648 px (หัว), 912 px (ขา) | หัว 170×159, torso 217×202, ขา 92×195 px (ราว 0.58 เท่าของหัวใน preview จึงเทียบได้กับตัวสูงประมาณ 480 px) | ❌ < 600 |
| Assembled preview | 1402×1448 | วาดสูง 827 px (เป็นภาพ Master ที่ย่อ) | ใช้เป็นภาพอ้างอิงได้ ไม่ใช่ชิ้นส่วน |
| พื้นหลังโปร่งใส | "PNG with Alpha" | alpha 184–252 ทั้งภาพ ไม่มีพิกเซลโปร่งใสเลย | ❌ |
| ตราแขนขวา | ตรงกับ Master | ชิ้น arm_screen_left: เฟือง ✅ / torso และ preview: **วงแหวนเปล่า** | ❌ |
| ตราอกขวา | ตรงกับ Master | torso และ preview: **เฟือง** (Master เป็นวงล้อ 3 ก้าน) | ❌ |
| ป้ายอกซ้าย + กระเป๋า | | ✅ | ✅ |
| หน้า (head_base, eyes_closed) | | ตรงกับ Master: ตา จมูก แก้ม ยิ้มอ้าปาก | ✅ |
| hair_back | | ปอยกลมทั้งก้อน และใน "ลำดับการซ้อนทับ" ชิ้นนี้ไปค้างข้างหัวเหมือนมวย | ⚠️ |
| ลำดับซ้อน | 6 hair_back อยู่เหนือ 5 head_base | hair_back ต้องอยู่**หลัง** head_base | ❌ |
| แยกแขนจาก torso, ขาเต็มชิ้น, neck แยก | | ✅ แนวทางถูก | ✅ |
| จุดหมุน | ค่าตัวอย่าง | ภาพเขียนเองว่าเป็นค่าตัวอย่าง จึงไม่ใช้ | ℹ️ |

- ภาพเปรียบเทียบ: `previews/front_sheet_vs_master_emblems.png` (ซ้าย Master, ขวาแผ่นนี้)
- **ที่ต้องการเพื่อให้ผ่าน:**
  - ไฟล์ PNG แยกรายชิ้นตามขนาดที่ภาพนี้ระบุ (หัว 648 px ฯลฯ) ซึ่งจะทำให้ตัวสูงราว 1400 px ผ่านเกณฑ์
  - alpha โปร่งใสจริง
  - ตราแขนเป็นเฟือง และตราอกเป็นวงล้อ 3 ก้าน ตาม Master ทั้งบน torso และ arm
  - hair_back อยู่หลัง head_base

## ภาคผนวก B — Turnaround V3 (ตรวจ 2026-11-19)

- **ไฟล์:** `~/Downloads/MAMA Character Turnaround Sheet.png` → สำเนาที่ `source/candidates/turnaround_v3_2026-11-19.png`
- **ขนาด:** 1448×1086 RGB, พื้นขาวเรียบ, layout 4×2 ไม่มีป้าย
- **ผล:** ดีไซน์ผ่าน · ความละเอียดยังไม่ผ่าน

| เกณฑ์ | ผล | รายละเอียด |
|---|---|---|
| ครบ 8 ทิศ ลำดับถูก | ✅ | front, front_right, right, back_right / back, back_left, left, front_left |
| หน้าเหมือน Master | ✅ | ตา จมูก แก้ม ยิ้มอ้าปาก ผมด้านหน้าใกล้เคียงมาก (`previews/turnaround_v3_master_vs_front_head.png`) |
| ตราแขนขวา (เฟือง + แถบแดง) | ✅ | front/front_right ซ้ายจอ, right แขน near, back_right ขวาจอ, front_left ขอบแขนไกล, left/back_left ไม่เห็น |
| ตราอกขวา (วงล้อ 3 ก้าน) | ✅ | front, front_right, front_left, right (ขอบอก) |
| ป้ายทอง + กระเป๋าอกซ้าย | ✅ | front, front_right, front_left, left (ขอบอก) |
| ไม่มีรายละเอียดผิดข้าง | ✅ | (`previews/turnaround_v3_costume_details.png`) |
| พื้นหลัง | ✅ | turnaround ใช้พื้นสีเรียบได้ตาม REFERENCE_SPEC (ชิ้นส่วนต้องโปร่งใส) |
| **ความสูงตัวละคร** | ❌ | **498–511 px** (เกณฑ์ ≥ 600) |
| ความสูงเท่ากันทุกทิศ | ⚠️ | แถวบน 498–500 แถวล่าง 509–511 px (ต่าง 2.5%) |
| ผมด้านหลัง/ข้าง | ✅ | ปอยกลมนุ่ม — **ผู้ใช้ยอมรับ 2026-11-19** ใช้ turnaround V3 เป็นต้นแบบทรงผมด้านหลัง ข้าง และ 3/4 |
| ขอบภาพ | ⚠️ | แถวบนผมเหลือที่ว่างแค่ 8 px จากขอบภาพ |
| back: ตราแขน | ℹ️ | มองไม่เห็นที่แขนเสื้อขวา (ขวาจอ) ยอมรับได้ เพราะตราอยู่ด้านนอกแขน |

**ที่ต้องแก้:** สั่ง gen ใหม่ด้วย canvas ใหญ่ขึ้น เช่น 2896×2172 หรือแผ่นละ 4 ทิศเรียงแถวเดียว ให้ตัวละครสูง ≥ 600 px และเว้นขอบบนล่าง ใช้ภาพนี้เป็นต้นแบบได้เลยเพราะดีไซน์ถูกแล้ว

## ภาคผนวก C — Turnaround V4 (ตรวจ 2026-11-19): **อนุมัติ**

- **ไฟล์:** 2 แผ่น แผ่นละ 4 ทิศ (1672×941 RGB พื้นขาว) ต่อกันเป็น `source/turnaround_8dir.png` (1672×1882) และ `reference/turnaround_8dir.webp`
- **ความสูง:** 789–813 px ✅ (`qa/turnaround_v4_measure.json`)
- **ดีไซน์:**
  - หน้าตรงกับ Master ✅ (`previews/turnaround_v4_heads_vs_master.png`)
  - ผมตามที่ผู้ใช้ยอมรับ ✅
- **ตรา:**
  - ตราเฟืองแขนขวา: front/front_right/right/back_right/front_left ✅
  - วงล้อ 3 ก้านอกขวา: front/front_right/right/front_left ✅
  - ป้ายอกซ้าย: front/front_right/left/front_left ✅
  - ไม่มีจุดผิดข้าง (`previews/turnaround_v4_costume_details.png`)
- **ข้อสังเกต:** แผ่นครึ่งหลังเล็กกว่า 2.5% ไม่กระทบงาน (calib8 ปรับทุกทิศให้สูงเท่ากัน)
- **ขั้นต่อไป:** สร้างชิ้นส่วนตาม `reference/MAMA_PARTS_SPEC.md` แล้วตรวจตามข้อ 7 ของ spec ก่อนเริ่ม rig
- **สำรองก่อนเปลี่ยน:** `backup/2026-11-19_before_turnaround_v4/` · แผ่น V2 ย้ายไป `source_v2/`

## ภาคผนวก D — Parts มุมหน้า (ตรวจ 2026-11-19): ผ่านแบบมีเงื่อนไข

- **ไฟล์:** `source/candidates/parts_front_2026-11-19.png`
- **ผ่าน:**
  - ความละเอียด (ตัวสูง 956 px)
  - alpha จริง
  - ไม่มีขอบขาว
  - หน้าตรงกับ Master
  - ตราทุกชิ้นอยู่ถูกข้าง
  - torso ไม่มีแขนเสื้อ
  - eyes_closed ใช้ canvas เดียวกับ head_base
- **แก้ได้เอง:**
  - ฝุ่น alpha / alpha 246–254
  - ปากของ eyes_closed
  - ปรับสเกลรายชิ้นตามที่วัดได้ (หัว 0.89, ขา 1.08)
- **ไม่ผ่าน:** ขาสั้นและ hips แคบ ประกอบแล้วเกิดช่องว่างช่วงสะโพก/ต้นขา 60–70 px
- รายละเอียดและข้อกำหนดที่เพิ่มอยู่ใน `reference/MAMA_PARTS_SPEC.md` ข้อ 8

## ภาคผนวก E — Parts มุมหน้า รอบ 2 (2026-11-19): ยังไม่ผ่าน (เหลือ hips)

- **ไฟล์:** `source/candidates/parts_front_v2_2026-11-19.png`
- **ผ่าน หรือแก้ได้:** ทุกชิ้น ยกเว้น hips และความยาวขา
- **hips:** เป็นแถบบาง ประกอบแล้วดูเหมือนเข็มขัด และมีช่องว่างช่วงเป้า
- สาเหตุส่วนหนึ่งมาจากข้อกำหนดเดิมของเราที่เขียนว่า "ขอบเอวแบบสั้น" แก้แล้วใน `reference/MAMA_PARTS_SPEC.md` ข้อ 8.2
- ภาพผลประกอบ: `previews/parts_front_v2_assembled.png`

## ภาคผนวก F — ขา + hips รอบ 3 (2026-11-19): ไม่ผ่าน · เสนอให้ตัด hips จากภาพเต็มตัว

- **ขารอบ 3:** ยาวเกินประมาณ 50% (เทียบที่รองเท้ากว้างเท่ากัน) และรองเท้าผ้าใบมีเชือกผูกไม่ตรงกับ Master
- **ทางเลือก:** ใช้ขารอบ 2 + hips ที่ตัดจากภาพเต็มตัวของแผ่นรอบ 2 ประกอบแล้วไม่มีเข็มขัดและไม่มีช่องว่าง
- รายละเอียดอยู่ใน `reference/MAMA_PARTS_SPEC.md` ข้อ 8.3

## ภาคผนวก G — มุมหน้าผ่าน (2026-11-19)

- **ไฟล์:** `validated_parts/front/` (11 ชิ้น + reference_full) และ `rigs_v2/front.json`
- **ตรวจผ่าน Rig ของ Alexander:** ศูนย์กลางตรงกับภาพเต็มตัว ≤ 0.5 px, หน้า ผม ตรา และ hips ถูกต้อง, eyes_closed สะอาด
- ภาพ: `previews/front_rig_assembled.png`
- **สถานะ:** front 1/8 ทิศ · รอแผ่นอีก 7 ทิศก่อนทำ rig และแอนิเมชัน

## ภาคผนวก H — แผ่นชิ้นส่วน 7 ทิศ (2026-11-19): ผ่านแบบมีเงื่อนไข

- **ไฟล์:** `source/candidates/parts_7dir_2026-11-19/` (front_right, right, back_right, back, back_left, left, front_left)
- **ผ่าน:**
  - ตัวสูง 1017–1054 px
  - alpha จริง
  - ชิ้นครบ
  - ตราและป้ายถูกด้านทุกทิศ
  - รองเท้าหันตามทิศ
  - มุมหลังไม่มี eyes_closed
- **ข้อสังเกต:**
  - torso ใน back_right / back_left / front_left มีแขนเสื้อติด
  - eyes_closed ของ right / left ส่งมาเกินจำนวนตาที่เห็น
  - ฝุ่น alpha
- รายละเอียดอยู่ใน `reference/MAMA_PARTS_SPEC.md` ข้อ 9

---

## ผลการผลิต 8 ทิศ (2026-11-19) — **MAMA: ready**

### 4. การประกอบชิ้นส่วน 8 ทิศ

`tools/prepare_mama_parts.py` (front) และ `tools/prepare_mama_7dir.py` (7 ทิศ)

| ขั้น | วิธี |
|---|---|
| ตั้งชื่อชิ้น | ตัดจาก alpha แล้วตั้งชื่อตามตำแหน่งในแผ่น (แขนและขาวางตามฝั่งจอ) |
| near/far | ตามกฎ rig_v2 |
| ลำตัว แขน ขา | วางด้วยการเทียบ "พื้นที่สี" (กรมท่า, กางเกง, ผิว, ขาว) กับภาพเต็มตัว ชิ้นที่ถูกบังบางส่วนไม่ถูกลงโทษ |
| head_base | SIFT จากจุดเด่นบนหน้า (front_right, right, back_left, front_left) หรือผิวที่โผล่ (left, back, back_right) |
| ผม | fit ตามเงาผม (hair_back อยู่หลังหัวในทิศหน้า และอยู่บนหัวในทิศหลัง) |
| แขน near ทิศข้าง | หมุนท่ายืนรอบหัวไหล่ (left 24°, right 15°) ให้ห้อยตรงแบบภาพเต็มตัว |

`tools/fit_mama_legs.py`
- hips ตัดจากภาพเต็มตัวลงไปใต้ยอดเป้า
- รูที่มือบังกางเกงในภาพเต็มตัวเติมด้วยผ้า
- ขาขยับและเอียงให้ตรงเงา
- ขอบบนของขาเว้าและไล่ alpha

**ผลประกอบ** (`previews/rigs_v2_check.png`): ส่วนต่างกับภาพเต็มตัว 6.1–10.8% ของพื้นที่ตัว (ส่วนใหญ่เป็นเส้นขอบ)

### 5. Rig

ใช้ `rig_v2` → `rigfix_v2` → `calib8` ของ Alexander (ไม่ได้แก้ไฟล์ Alexander)

- **near/far:** ตรงตามตารางในข้อกำหนดทุกทิศ
- **คอ:** วางเหนือกึ่งกลางปกเสื้อ
  - nape_patch ของ rigfix ตัดเหลือแค่แนวคอ (`tools/trim_nape_patch.py`) เพราะของเดิมติดหูและแก้มมา ทำให้เห็นหูซ้อนตอนหัวขยับ
- **ซ่อมเพิ่ม:**
  - back_left: กลับ leg_far เพราะรองเท้าชี้ผิดทาง
  - front_right และ left: เลื่อนจุดหมุนหัวไหล่ลงในแขนเสื้อ (18% / 22%) แขนจึงไม่โผล่ตอนแกว่ง
- **Debug rig:** `previews/debug_rig/<ทิศ>.png` และ `_all.png` แสดงชื่อชิ้น จุดหมุน ลำดับชั้น และสีของแขนขา near/far

### 6. Idle / Walk

`render8` → `verify8` (export/_verification.json)

| ท่า | เฟรม | loop | เท้า |
|---|---|---|---|
| idle × 8 | 48 | ✅ | นิ่งสนิท (shoe band change 0), แตะพื้นที่ y = 960 |
| walk × 8 | 20 | ✅ | stride: side 301–305, 3/4 168–181, front/back 0 (ยกเท้าอยู่กับที่) |

- **ตรวจละเอียด** (`previews/acceptance_v2.json`):
  - ช่องคอตอนเคลื่อนไหว ≤ 25 px (เกณฑ์ 128 px)
  - แขนโผล่จากแขนเสื้อ 0 px
  - รองเท้าหันถูกทิศครบ
  - สีทองบนผ้าอยู่ฝั่งเดียวกับภาพเต็มตัวทุกทิศ
- **ภาพ:**
  - `previews/walk_cycles.png`, `idle_cycles.png`
  - `previews/necks_after_fix.png` (ตรวจด้วยตา: ไม่เห็นหูซ้อน และตราทุกจุดอยู่ถูกข้าง)
- **Apple Motion:** `motion/MAMA_<ท่า>_<ทิศ>.motn` 16 ไฟล์

### 7. Texture

| tier | ตัวสูง | หน่วยความจำ GPU | ไฟล์ |
|---|---|---|---|
| sd | 273 px | 100 MB RGBA+mips | `atlas_v2/<tier>/mama_<ท่า>.{png,webp,uastc.ktx2}` |
| hd | 437 px | 246 MB RGBA+mips | (ไฟล์ชุดเดียวกัน) |

- `atlas_v2/manifest.json`: 16 ท่าต่อ tier
- KTX2 UASTC 32 ไฟล์ (26 MB) เข้ารหัสด้วย `tools/ktx2/encode_dir.sh`
- ตัวเข้ารหัสย้ายเข้าโปรเจกต์แล้ว
- **`qa_character.py mama`:** **PASS 99/99**

### 8. Preview Studio

| ทดสอบ | Chrome headless (GPU) | Safari |
|---|---|---|
| MAMA 16/16 ช่องถูกท่าถูกทิศ | ✅ KTX2 UASTC | ✅ KTX2 UASTC |
| ความสูงการ์ดตรงกับ manifest | ✅ 1.8176 | ✅ |
| fps / p95 | 60 / 17.3 ms | 60 / 18 ms |
| โหมดเทียบ 4 ตัว (Alexander, MAMA, qa_short, qa_tint) | 60 fps | 60 fps |
| Alexander ยังผ่านเหมือนเดิม | ✅ 16/16 | ✅ 16/16 |

- ผลดิบอยู่ที่ `qa/studio-chromeheadless-uastc.json`, `qa/studio-safari-uastc.json` (สำเนาจาก `Alexander_8Dir/integration/results/` ซึ่งไฟล์เดิมถูกเขียนทับด้วยผลรอบนี้)
- ภาพหน้าจอ: `previews/studio_grid.jpg`, `previews/studio_compare.jpg`

### 9. ปัญหาที่เหลือ

1. **ตำแหน่งชิ้นวางแบบอัตโนมัติ:** ส่วนต่างกับภาพเต็มตัว 6–11% (front 8%)
   - ส่วนใหญ่เป็นเส้นขอบ
   - back_left: hair_back ล้นขวาบนเล็กน้อย
   - right: แขน near สั้นกว่าในภาพเต็มตัวเล็กน้อย
   - ถ้าต้องการให้เนียนขึ้น ปรับมือได้ใน `rigs_v2/<ทิศ>.json`
2. **torso มีแขนเสื้อติดใน back_right, back_left, front_left** (จากแผ่นภาพ)
   - ตรวจแล้วไม่โผล่ตอนเดิน
   - ถ้าวาดใหม่ควรให้ไม่มีแขนเสื้อติดเหมือนทิศอื่น
3. **ภาพสะโพกที่ซ่อนใต้ชายเสื้อ** เติมด้วยผ้าจากภาพเต็มตัว อาจเห็นเส้นจางๆ ที่ขอบนอกตอนเดิน
4. **ตัวตรวจตราใช้สีทองบนผ้ากรมท่าเป็นเกณฑ์** (ปรับจากของ Alexander ใน `tools/char_tools.py`)
   - ยังแยกตราแขน ตราอก และป้ายออกจากกันไม่ได้
   - ส่วนนี้ยืนยันด้วยตาจากภาพเฟรมจริงแล้ว
5. **ภาพการ์ด:** ชี้ไปที่ `Web Content/assets/Mama.png` (ที่อยู่ใหม่ของ repo) ส่วน roster ในเกมยังใช้ id `mamasan`

### 10. สถานะสุดท้าย

- **MAMA = `ready`** ใน `character.json` และ `registry.json`
- **ผ่าน:** QA 99/99 และ Studio ทั้ง Chrome และ Safari
- **ไม่ได้แตะ:** เกมหลัก, ระบบกระดาน, Asset/Rig ของ Alexander
- **ไม่ได้สร้าง:** run และ board action

## อัปเดต 2026-11-21 — รอบเกลา (คอ, ลำดับชั้น, การเคลื่อนไหว)
หัวเลื่อนลงให้วางบนปกเสื้อ (ไม่มีคอตามดีไซน์), เอา nape_patch ออกจาก rig, แขนหน้า/หลังอยู่เหนือขา, เพิ่ม overlap / follow-through ใน anim8 · สร้างไฟล์ส่งออกใหม่ทั้งชุด · QA PASS 99/99 · ช่องว่างคอ 0 px · Studio Chrome/Safari 16/16, 60 fps · รายละเอียดใน `NINE_CHARACTER_PIPELINE.md` ข้อ 10 · สำรองที่ `sprite-characters/backup/2026-11-21_mama_before_polish/`
