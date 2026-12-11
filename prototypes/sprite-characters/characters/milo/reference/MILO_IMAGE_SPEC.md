# Milo — ข้อกำหนดการสร้างภาพ (Image Spec)

วันที่ 2026-11-21 · character_id `milo` · display name `Milo` · ตัวที่ 3 ต่อจาก Alexander และ MAMA

- ใช้คู่กับ `templates/REFERENCE_SPEC.md` และ `templates/REFERENCE_ART_BRIEF.md`
- ขั้นตอนเหมือน MAMA ที่ผ่านแล้ว: **Master Design (มีแล้ว) → turnaround 2 แผ่น → แผ่นชิ้นส่วนแยกทิศ (หน้าตรงก่อน แล้วอีก 7 ทิศ)**
- ต้องผ่านแต่ละขั้นก่อนสั่งขั้นถัดไป ถ้าขั้นไหนไม่ผ่าน ให้แก้เฉพาะขั้นนั้น

---

## 1. Master Design (มีแล้ว)

| ลำดับ | ไฟล์ | ใช้ตัดสิน |
|---|---|---|
| 1 | `source/master_design.png` = `~/Desktop/PIC/Milo's Cozy 3D Life-Sim Avatar-2.png` (1086×1448, ตัวสูง ~1400 px) | **ดีไซน์ทั้งหมด** หน้า ผม แว่น ชุด สี |
| 2 | การ์ด `Web Content/assets/Milo.png` | ยืนยันตัวตนเท่านั้น (อนิเมะครึ่งตัว มุมข้าง) |

- เป็นชุดเดียวกับ Master ของ MAMA (`Friendly Mama 3D Life-Sim Avatar-1.png`) สร้างวันเดียวกัน สไตล์ chibi soft-3D เดียวกัน
- ภาพ `~/Documents/Model/Milo chibi in polished studio light-2.png` (เก็บไว้ที่ `source/candidates/alt_polished_studio_light.png`) **ไม่ใช้** เพราะสไตล์ผมและผิวเป็นแบบสมจริง ไม่เข้ากับ MAMA และ Alexander
- ถ้าภาพไหนขัดกับ Master: **Master ชนะเสมอ** (เช่น ขาแว่นในการ์ดเป็นสีน้ำเงิน แต่ใน Master เป็นสีดำ → ใช้สีดำ)

## 2. ดีไซน์จาก Master (ตรวจจากภาพจริง)

| ส่วน | ใน Master |
|---|---|
| ผม | น้ำตาลเข้มเกือบดำ เป็นปอยดินปั้นใหญ่นุ่ม ฟูที่กลางหัว หน้าม้าปัดคลุมหน้าผากลงมาถึงขอบบนแว่น ปอยข้างยาวถึงกลางหู ท้ายทอยสั้น |
| หน้า | ตาดำกลมมีจุดเงา คิ้วบาง จมูกเล็กสีชมพู ปากเส้นตรงเล็ก สีหน้าเฉย ไม่มีแก้มแดง |
| แว่น | สี่เหลี่ยมมุมมน กรอบหนาสีดำ ขาแว่นสีดำ เลนส์ใส |
| หู | **หูฟังไร้สายสีขาว + ห่วงเงินที่ติ่ง อยู่ที่ขวาจอในมุมหน้า = หูซ้ายของตัวละคร** (ตรงกับการ์ดที่หันซ้ายจอและเห็นหูซ้าย) · หูขวาว่าง |
| เสื้อ | เชิ้ตสีครีม ปกเชิ้ต กระดุมหน้า 3 เม็ดที่เห็น ปล่อยชายเสื้อ ชายเสื้อหน้าโค้ง · **แขนสั้นพับปลาย 1 รอบ** |
| กระเป๋าอก | **อกซ้ายของตัวละคร** (ขวาจอในมุมหน้า) |
| กางเกง | ขายาวทรงตรงสีน้ำตาลเทาเข้ม **พับปลายขา 1 รอบทั้งสองข้าง** |
| รองเท้า | สีขาวล้วน ทรงมน ไม่มีเชือกหรือโลโก้ |
| คอ | ไม่เห็นคอ คางวางบนปกเสื้อ (ตรงกับกติกาหลังรอบเกลา) |
| ของอื่น | ไม่มีนาฬิกา เข็มขัด กระเป๋า หรือสร้อย |
| ความสูง (`world_height`) | 1.75 หน่วยโลก เท่า Alexander (ค่าเริ่มต้น) |

## 3. สไตล์ที่ต้องล็อก (ทุกแผ่น)

- เหมือน Master ทุกอย่าง: chibi soft-3D เนื้อดินปั้น/ไวนิล แสงนุ่ม หัวโตราว 40% ของความสูง
- ผมเป็นปอยดินปั้นใหญ่นุ่มแบบ Master **ไม่ใช่ผมเส้นสมจริง** แบบภาพ polished studio light
- ไม่มีคอให้เห็น คางวางบนปกเสื้อ
- ท่ายืนตรง แขนลงข้างตัวห่างลำตัวเล็กน้อย กำมือหลวม ๆ เท้าห่างกันเล็กน้อย (ท่าเดียวกับ Master)
- พื้นหลังโปร่งใส (หรือขาวล้วน) ไม่มีเงาพื้น ไม่มีตัวหนังสือในตัวภาพ

## 4. รายละเอียดข้างเดียว (ห้ามสะท้อน)

| รายละเอียด | ข้างของตัวละคร | หน้าตรง | หันหลัง |
|---|---|---|---|
| หูฟัง + ห่วงเงิน | ซ้าย | ขวาจอ | ซ้ายจอ |
| กระเป๋าอก | ซ้าย | ขวาจอ | ไม่เห็น |

ทิศที่ต้องเห็นแต่ละอย่างดูข้อ 7

## 5. ขั้นที่ 2 — Turnaround 8 ทิศ (2 แผ่น แผ่นละ 4 ทิศ)

แบ่ง 2 แผ่นเพื่อให้ได้ความละเอียดสูง (MAMA V4 ใช้แบบนี้แล้วผ่าน)

| แผ่น | ทิศ (ซ้าย → ขวา) |
|---|---|
| A | front · front_right (หันไปขวาจอ 45°) · right (หันขวาจอ 90°) · back_right (135°) |
| B | back · back_left (หันหลังไปซ้ายจอ 135°) · left (หันซ้ายจอ 90°) · front_left (45°) |

**แนบตอนสั่ง:** `source/master_design.png` ของ Milo + `characters/mama/source/turnaround_v4_front_half.png` (layout เท่านั้น)

```
Character turnaround of Milo from the attached master design, 4 views in one row, left to right:
<A: front, front-right 45 degrees (turned toward screen-right), right profile (facing screen-right), back-right 135 degrees>
<B: back, back-left 135 degrees, left profile (facing screen-left), front-left 45 degrees (turned toward screen-left)>.
Use the attached MAMA sheet ONLY for layout, camera height, spacing and rendering style, not for her design.
Same chibi soft-3D style and lighting as the master. Every figure the same height (at least 800 px), feet on one common
ground line, neutral standing pose, arms down. Transparent or plain white background, no ground shadow, no text, no labels.
Keep everything exactly as the master: big soft clay hair locks (not realistic strands), black rectangular glasses with
black temples, cream short-sleeve shirt with folded cuffs worn untucked, dark brown-grey trousers with folded hems,
plain white shoes, no visible neck.
One-sided details, by the character's own body (never mirror them):
- white earbud + small silver hoop: character's LEFT ear only. Front view: screen-right. Back view: screen-left.
  Seen in the left profile, hidden in the right profile.
- chest pocket: character's LEFT chest. Front view: screen-right.
Glasses: in profiles show the frame front edge and the black temple arm running to the ear; in back views only the
temple tips beside the ears may show. Hair from behind: short nape, fluffy soft locks on top, same colour as the master.
```

**ตรวจ**
- [ ] ทุกทิศสูง ≥ 800 px เท้าแตะเส้นเดียวกัน
- [ ] หูฟังและกระเป๋าอกอยู่ตามตารางข้อ 7 ทุกทิศ
- [ ] ผมเป็นปอยดินปั้นแบบ Master ปลายขากางเกงพับ แขนเสื้อพับ
- [ ] ผมด้านหลังและด้านข้างไปทางเดียวกับ Master (ถ้า Master ไม่เห็น ให้ผู้ใช้ยืนยันจาก turnaround แล้วบันทึก)
- [ ] ด้านข้างและ 3/4: รองเท้าทั้งสองข้างชี้ไปทางที่หัน · มุมหลังเห็นส้น
- [ ] หน้าตรงกับ Master (pipeline จะวัดซ้ำ)

ผ่านแล้ว: `source/turnaround_a.png`, `source/turnaround_b.png` แล้ว pipeline ต่อเป็น `reference/turnaround_8dir.webp`

## 6. ขั้นที่ 3 — แผ่นชิ้นส่วน (แผ่นละ 1 ทิศ, 8 แผ่น)

**สั่ง front ก่อน 1 แผ่น** ตรวจผ่านแล้วค่อยสั่งอีก 7 ทิศ

**แนบตอนสั่ง:** `source/master_design.png` + turnaround แผ่นที่มีทิศนั้น + ตัวอย่าง layout `characters/mama/source/candidates/parts_7dir_2026-11-19/front_right.png`

**Layout ของแต่ละแผ่น (เหมือน MAMA)**
- ซ้าย: ตัวเต็มของทิศนั้น สูง ≥ 800 px
- ขวา: ชิ้นส่วนของทิศเดียวกัน **สเกลเท่าตัวเต็ม 1:1** วางห่างกัน ≥ 20 px ไม่ซ้อนกัน
- พื้นหลังโปร่งใสจริง (alpha = 0 นอกชิ้น) ไม่มีตัวหนังสือ

**ชิ้นที่ต้องมี**

| ชิ้น | ข้อกำหนด |
|---|---|
| `head_base` | หัวเปล่า: ผิว หน้า หู **พร้อมหูฟังและห่วงหูที่หูซ้าย** · **ไม่มีแว่น ไม่มีผม** · ทิศหลังเป็นท้ายทอย |
| `eyes_closed` | หัวเหมือน head_base ทุกพิกเซล ต่างแค่ตาปิด · เฉพาะ front, front_right, front_left, right, left |
| `hair_front` | หน้าม้าและผมด้านหน้า ปลายหน้าม้าจบที่ขอบบนแว่น |
| `hair_back` | ผมด้านหลังและกลางหัว (ซ้อนหลัง head_base) |
| `glasses` | **ชิ้นแยก** กรอบและขาสีดำ · **เลนส์โปร่งใส (alpha 0)** เพื่อให้เห็นตาและการกะพริบ · ไม่มีในทิศ back (back_left/back_right ส่งเฉพาะถ้าเห็นขาแว่น) |
| `torso` | เสื้อจากปกถึงชายเสื้อ พร้อมกระเป๋าอกซ้าย **ไม่มีแขนและไม่มีแขนเสื้อ** ในทุกทิศยกเว้น front/back |
| `arm` × 2 | แขนเต็มพร้อมแขนเสื้อสั้นของข้างนั้น บนสุดเป็นทรงมน (หมุน ±30° แล้วไม่เห็นขอบ) |
| `leg` × 2 | ขาเต็มตั้งแต่ใต้ชายเสื้อถึงรองเท้า พร้อมปลายขาพับ **ส่วนบนเป็นทรงตรงเรียบ ไม่ทำหัวมนหรือรอยเข่า** |
| `neck` | ไม่ต้องส่ง (pipeline ทำตัวอุดเอง ดีไซน์ไม่มีคอให้เห็น) |
| `hips` | ไม่ต้องส่ง (pipeline ตัดจากตัวเต็ม บทเรียน MAMA และ Alexander) |

```
Exploded parts sheet for 2D rigging of Milo, <DIRECTION> view, matching the attached turnaround view exactly.
Layout like the attached example sheet: the full assembled figure on the left (at least 800 px tall), and on the right
that SAME view's separated parts at EXACTLY the same scale as the full figure, spaced apart, never overlapping.
Parts: bald head_base with face and ears (the white earbud and silver hoop stay on the LEFT ear), the same head with
eyes closed (only if the face is visible), hair_front, hair_back, glasses as a separate part with fully transparent
lenses, torso WITHOUT arms and WITHOUT sleeves, two complete arms each with its own short sleeve, two complete legs
with shoes whose tops are plain straight cuts (no rounded caps).
No neck part and no hips part. Draw every part from this view's own angle; do not reuse parts from another view.
<side / 3/4: both shoes point the way the character faces> <back views: back of the head, no face, heels visible>.
Truly transparent background, no shadows, no text, no labels.
```

**ตรวจแต่ละแผ่น**
- [ ] ตัวเต็มสูง ≥ 800 px ชิ้นส่วนสเกลเดียวกัน (pipeline วัด 0.96–1.04)
- [ ] พื้นหลังโปร่งใสจริง ไม่มีฝุ่น alpha หรือขอบเทา
- [ ] head_base ไม่มีแว่นและผม · หูฟังอยู่ข้างที่ถูก (ข้อ 7)
- [ ] glasses เลนส์โปร่ง ไม่ติดตาหรือผิวมาด้วย
- [ ] torso ไม่มีแขนเสื้อ (ยกเว้น front/back)
- [ ] ขาบนเรียบ ไม่มีหัวมน · รองเท้าหันถูกทิศ
- [ ] ชิ้นของทิศนี้ไม่เหมือนทิศอื่นทุกพิกเซล

วางไฟล์ที่ `source/candidates/parts_<direction>_<วันที่>.png`

## 7. หูฟัง แว่น และกระเป๋าอก: เห็นตรงไหนในแต่ละทิศ

| ทิศ | หูซ้าย (หูฟัง + ห่วง) | แว่น | กระเป๋าอกซ้าย |
|---|---|---|---|
| front | เห็นที่**ขวาจอ** | เต็มหน้า | ขวาจอ |
| front_right | หูซ้ายอยู่ด้านไกล **ไม่เห็น** | 3/4 ขาแว่นข้างขวาเห็นไปถึงหูขวา | เห็น (ด้านที่ถอยไป) |
| right | ไม่เห็น | ด้านข้าง เห็นขาแว่นขวาไปถึงหูขวา | ไม่เห็น |
| back_right | ไม่เห็น | อาจเห็นปลายขาแว่นขวาข้างหู | ไม่เห็น |
| back | เห็นที่**ซ้ายจอ** (เล็ก) | ไม่เห็น | ไม่เห็น |
| back_left | เห็น (หูซ้ายเป็นด้านใกล้) | อาจเห็นปลายขาแว่นซ้าย | ไม่เห็น |
| left | เห็นเต็ม | ด้านข้าง ขาแว่นซ้ายพาดไปถึงหูซ้ายเหนือหูฟัง | ขอบหน้าอก |
| front_left | เห็น (ด้านใกล้) | 3/4 ขาแว่นซ้ายเห็นไปถึงหูซ้าย | เห็นชัด |

**near/far** (หลักเดียวกับ MAMA และ Alexander):

| ทิศ | near อยู่ฝั่งจอ | near = ซีกของตัวละคร |
|---|---|---|
| front_right | ซ้าย | ขวา |
| front_left | ขวา | ซ้าย |
| back_right | ขวา | ขวา |
| back_left | ซ้าย | ซ้าย |
| right | — | ขวา |
| left | — | ซ้าย |

## 8. ลำดับชั้นที่ rig จะใช้ (ล่าง → บน)

| ทิศ | ลำดับ |
|---|---|
| front | hair_back → hips → legs → arms → neck → torso → head_base → eyes_closed → hair_front → **glasses** |
| back | hips → legs → arms → neck → torso → hair_front → head_base → hair_back |
| front 3/4 | hair_back → arm_far → hips → leg_far → leg_near → neck → torso → arm_near → head_base → eyes_closed → hair_front → **glasses** |
| back 3/4 | arm_far → hips → leg_far → leg_near → neck → torso → arm_near → (glasses ถ้ามี) → hair_front → head_base → hair_back |
| side | arm_far → hips → leg_far → leg_near → neck → torso → arm_near → hair_back → head_base → eyes_closed → hair_front → **glasses** |

- `glasses` เป็น `extra_parts` ลูกของ `head_base` หมุนและขยับไปกับหัว ไม่แกว่งเอง
- หน้าม้าต้องจบเหนือขอบแว่น เพื่อให้แว่นอยู่บนสุดได้โดยไม่ตัดผม

## 9. สิ่งที่ pipeline จะตรวจเมื่อได้ไฟล์

1. ความสูงจริงจาก bounding box (ไม่เชื่อตัวเลขที่เขียนในภาพ)
2. alpha โปร่งใสจริง และล้างฝุ่น alpha
3. สเกลรายชิ้นเทียบตัวเต็ม และประกอบกลับเทียบ turnaround (ไม่มีรู ไม่มีชิ้นเกิน)
4. หูฟังและกระเป๋าอกอยู่ซีกซ้ายของตัวละครทุกทิศตามข้อ 7 ไม่ถูกสะท้อน (`asymmetric_details` ใน `character.json`)
5. near/far ตรงกับตำแหน่งจริงในภาพ ไม่เชื่อชื่อไฟล์อย่างเดียว
6. แว่นเลนส์โปร่ง ตากะพริบมองเห็นผ่านเลนส์
7. หลังประกอบ rig: คอไม่โผล่ ขอบบนขาไม่เห็น แขนไม่โผล่พ้นแขนเสื้อ (ตัวตรวจเดียวกับรอบเกลา)

## 10. สรุปไฟล์ที่ต้องส่งตามลำดับ

| ขั้น | ไฟล์ | จำนวน |
|---|---|---|
| 1 | `source/master_design.png` | ✅ มีแล้ว |
| 2 | `source/turnaround_a.png`, `source/turnaround_b.png` | 2 |
| 3a | `source/candidates/parts_front_<วันที่>.png` | 1 (ตรวจก่อน) |
| 3b | `source/candidates/parts_<direction>_<วันที่>.png` อีก 7 ทิศ | 7 |

เริ่มที่ขั้นที่ 2 (turnaround) ได้เลย ส่งทีละขั้น ผมจะตรวจและบันทึกผลต่อท้ายเอกสารนี้แบบเดียวกับ MAMA

---

## 11. ผลตรวจ turnaround รอบ 1 (2026-11-21): ไม่ผ่าน (แก้รอบเดียวน่าจะพอ)

- **ไฟล์:** `~/Downloads/ChatGPT Image Nov 21, 2026 at 05_16_01 PM-1.png` (แผ่น A) และ `05_16_03 PM-2.png` (แผ่น B) → `source/candidates/turnaround_a_2026-11-21.png`, `turnaround_b_2026-11-21.png` (2172×724 RGB พื้นขาว)
- **ภาพเทียบ:** `previews/turnaround_v1_vs_master.png`

| ตรวจ | ผล |
|---|---|
| ลำดับทิศ A: front, front_right, right, back_right · B: back, back_left, left, front_left | ✅ |
| หูฟัง + ห่วงหูซ้ายครบ 8 ทิศ (front ขวาจอ, back ซ้ายจอ, left/back_left/front_left เห็น, right/front_right/back_right ไม่เห็น) | ✅ |
| กระเป๋าอกซ้าย (front ขวาจอ, front_left ขวาจอ) | ✅ |
| แว่นดำ, ปลายขาแว่นในมุมหลังเฉียง, ไม่มีแว่นในมุมหลัง | ✅ |
| แขนเสื้อพับ, ปลายขากางเกงพับ, รองเท้าขาว, รองเท้าด้านข้างชี้ตามทิศ | ✅ |
| ไม่เห็นคอ | ✅ |
| เท้าแตะเส้นเดียวกัน ความสูงเท่ากันในแผ่น (A 695 px, B 680 px) | ✅ |
| **ความสูง ≥ 800 px** | ❌ 680–695 px (เกินเกณฑ์ขั้นต่ำของ template 450/แนะนำ 600 แต่ต่ำกว่าที่กำหนดใน spec นี้) |
| **สัดส่วนเทียบ Master** | ❌ หัวโตขึ้นราว 10–15% ขาสั้นลง ตัวป้อมกว่า Master |
| **ผม** | ❌ สีอ่อนกว่า เป็นลอนหยิกฟูกว่า และหน้าม้าตกลงมาทับขอบบนแว่น · Master เป็นปอยใหญ่เรียบ สีเข้มเกือบดำ หน้าม้าจบเหนือแว่น |
| **กางเกง** | ❌ น้ำตาลช็อกโกแลต (≈ RGB 83,64,55) · Master เทาอมน้ำตาลเข้ม (≈ 68,60,61) |
| เส้นพื้นสีดำใต้เท้า | ⚠️ ตัดออกได้ แต่รอบหน้าไม่ต้องมี |

**สรุป:** ข้างของรายละเอียดถูกทั้งหมด แต่ดีไซน์เลื่อนจาก Master 3 จุด (สัดส่วน ผม สีกางเกง) ตามกติกา Master ชนะ จึงยังไม่ใช้เป็นต้นแบบของแผ่นชิ้นส่วน

### 11.1 Prompt แก้ (รอบ 2)

แนะนำแผ่นละ **2 ทิศ** (4 แผ่น: front+front_right · right+back_right · back+back_left · left+front_left) ภาพแนวนอนจะได้ตัวสูง ≥ 850 px

```
Character turnaround of Milo, 2 views side by side: <VIEW 1> and <VIEW 2>.
Copy the attached master design EXACTLY - it is the only design authority:
- SAME PROPORTIONS as the master: head (hair top to chin) about 38% of total height, trousers about 28%; do not make the
  head bigger or the legs shorter
- SAME HAIR as the master: very dark brown, almost black (not medium brown), a few large smooth soft clay locks with one
  big swoop over the forehead (not small wavy curls), bangs ending ABOVE the top of the glasses frame, never covering it
- trousers dark charcoal brown-grey exactly like the master (not chocolate brown), hems folded once
- black rectangular glasses, cream short-sleeve shirt with folded cuffs, untucked, chest pocket on the character's LEFT
- white earbud + silver hoop on the character's LEFT ear only (front view: screen-right; back view: screen-left)
Every figure at least 850 px tall, both feet on the same level, neutral standing pose, arms down.
Plain white background. No ground line, no shadow, no text, no labels.
```

แนบ: `source/master_design.png` + แผ่นรอบ 1 ที่มีทิศนั้น (บอกว่า "keep these angles, fix the design to match the master")

## 12. ผลตรวจ turnaround รอบ 2 (2026-11-21): ผ่าน ✅

- **ไฟล์:** `~/Downloads/ChatGPT Image Nov 21, 2026 at 07_20_50…55 PM-1…4.png` → `source/candidates/turnaround_v2_2026-11-21/` (เก็บทั้ง `sheet_N.png` และชื่อทิศ) · 4 แผ่น แผ่นละ 2 ทิศ 1672×941 RGB พื้นขาว
- **รวมเป็น** `source/turnaround_8dir.png` และ `reference/turnaround_8dir.webp` (2080×1882, 2 แถว × 4 ช่องตามลำดับ pipeline) · ตัวเลขวัด: `qa/turnaround_v2_measure.json`
- **ภาพเทียบ Master:** `previews/turnaround_v2_vs_master.png`

| ตรวจ | ผล |
|---|---|
| ความสูง | ✅ 900–907 px ทุกทิศ (≥ 850) · เส้นเท้า y 921–924 ตรงกันทุกแผ่น |
| หูฟัง + ห่วงหูซ้าย | ✅ front ขวาจอ · back ซ้ายจอ · back_left, left, front_left เห็น · right, front_right, back_right ไม่เห็น |
| กระเป๋าอกซ้าย | ✅ front ขวาจอ · front_left ขวาจอ · front_right ด้านที่ถอยไป · left ขอบอก |
| แว่น | ✅ กรอบและขาดำ · ด้านข้างเห็นขาแว่นถึงหู · back_* เห็นปลายขาแว่น · back ไม่เห็น |
| ผม | ✅ ปอยใหญ่เรียบแบบ Master สีเข้ม (≈ RGB 52–56,36–41,30–37 · Master 64,49,49 เข้มกว่านิดและอุ่นกว่า ยอมรับได้) · ปอยชี้ที่กลางหัวตรงกันทุกทิศ |
| กางเกง | ✅ ≈ RGB 67–73,54–61,48–56 ใกล้ Master (68,60,61) · ปลายขาพับทุกทิศ |
| แขนเสื้อพับ, ชายเสื้อปล่อย, รองเท้าขาว, รองเท้าชี้ตามทิศ, ส้นในมุมหลัง | ✅ |
| ไม่เห็นคอ | ✅ |
| ไม่มีเส้นพื้น ไม่มีตัวหนังสือ | ✅ |

**ข้อสังเกต (ไม่ถึงขั้นแก้):**
- หัวยังใหญ่กว่า Master ราว 5–8% และจมูกชมพูชัดกว่า เป็นความต่างระดับสไตล์ ไม่กระทบ rig (pipeline ปรับทุกทิศให้สูงเท่ากันอยู่แล้ว)
- หน้าม้าจบที่ขอบบนแว่นพอดี ปอยข้างซ้ายจอแตะมุมกรอบเล็กน้อยในมุมหน้า ในแผ่นชิ้นส่วนให้หน้าม้าจบเหนือกรอบ (ตามข้อ 6)

**ขั้นต่อไป:** แผ่นชิ้นส่วน front (ข้อ 6) แนบ `source/master_design.png` + `source/candidates/turnaround_v2_2026-11-21/front_front_right.png` + ตัวอย่าง layout `characters/mama/source/candidates/parts_7dir_2026-11-19/front_right.png` แล้วแทน `<DIRECTION>` ใน prompt ด้วย `front`

## 13. ผลตรวจแผ่นชิ้นส่วน front รอบ 1 (2026-11-23): ผ่านบางส่วน — ต้องแก้ผม

ไฟล์ `source/candidates/parts_front_2026-11-23.png` (1086×1448, RGBA) · ภาพตรวจ `previews/parts_front_check.png`

| ข้อ | ผล | วัดได้ |
|---|---|---|
| ตัวเต็มสูง ≥ 800 px | ✅ | 962 px |
| พื้นหลังโปร่งใสจริง | ✅ | มีฝุ่น alpha 1–30 ราว 61k px (pipeline ล้างได้) |
| head_base ไม่มีผม/แว่น · หูฟังหูซ้าย (ขวาจอ) | ✅ | |
| eyes_closed | ✅ (ใช้ได้) | ไม่เหมือนทุกพิกเซล ต่างราว 7 % ที่ขอบ → pipeline จะย้ายเฉพาะบริเวณตาไปวางบน head_base |
| glasses ชิ้นแยก เลนส์ alpha 0 | ✅ | กลางเลนส์ alpha 0 ทั้งสองข้าง |
| torso ไม่มีแขนเสื้อ · กระเป๋าซ้าย (ขวาจอ) | ✅ | |
| arm × 2 บนมน พร้อมแขนเสื้อพับ | ✅ | |
| leg × 2 บนตรง รองเท้าหันหน้า | ✅ | กว้าง 1.05 เท่าของขาในตัวเต็ม (fit ได้) |
| สเกลชิ้นหัว | ⚠️ | ระยะตา 103 px ต่อ 124 px ในตัวเต็ม (0.83) · หัวกว้าง 0.92 · แว่น 0.83 → หัว แว่น และตาสอดคล้องกันเอง แต่ตาชิดกว่าตัวเต็ม/turnaround เล็กน้อย; pipeline ขยายทั้งกลุ่มหัวได้ |
| **hair_back** | ❌ | วาดเป็น**ผมด้านหลังหัว** (ก้อนลอนกลมมองจากข้างหลัง) ไม่ใช่ชั้นผมหลังของมุม front |
| **hair_front** | ❌ | ก้อนผมปัดข้างก้อนเดียว ไม่ตรงกับทรงในตัวเต็ม (ผมคลุมทั้งสองข้างถึงระดับหู) · ประกอบกลับแล้วไม่ได้ทรงเดิม |

**สรุป:** เก็บ head_base, eyes_closed, glasses, torso, arms, legs ไว้ใช้ได้ สั่งใหม่เฉพาะผม 2 ชิ้น

**Prompt แก้ (แนบแผ่นนี้ + `front_front_right.png`)**
```
Using the attached parts sheet, redraw ONLY the two hair parts for the FRONT view of Milo; keep everything else as is.
The hair must be split from the full figure on the left of the sheet, same scale, same shapes, seen from the front:
- hair_front: the front layer exactly as it looks on the full figure: the swept fringe over the forehead and the hair
  that falls down both sides of the face to ear level. The fringe ends just above the glasses frame.
- hair_back: the part of the hair seen BEHIND the head in the front view only: the outer volume around the top and
  both sides that shows around the head outline. It is NOT the back of the head seen from behind.
Placing hair_back, then the bald head, then hair_front must rebuild the full figure's hair exactly.
Truly transparent background, no shadows, no text.
```

## 14. ผลตรวจแผ่นชิ้นส่วน front รอบ 2 (2026-11-23): ผ่าน ✅

ไฟล์ `source/candidates/parts_front_v2_2026-11-23.png` (AI วาดใหม่ทั้งแผ่น ใช้แผ่นนี้แทนรอบ 1 ทั้งหมด)
ภาพตรวจ `previews/parts_front_v2_assembly.png` (ตำแหน่งตามที่หาได้) และ `previews/parts_front_v2_assembly_fit.png` (hair_back ขยายแนวนอน 1.18)
ตัวตรวจ `qa/assemble_head_check.py <sheet> <out.png>` (ตั้ง `SX=` เพื่อขยาย hair_back)

| ข้อ | ผล | วัดได้ |
|---|---|---|
| ตัวเต็ม | ✅ | สูง 970 px |
| hair_back | ✅ | เป็นเงาผมด้านหลังทรงกลมของมุม front (ไม่ใช่ท้ายทอยแล้ว) |
| hair_front | ✅ | หน้าม้าปัดเฉียง จบเหนือกรอบแว่น |
| ประกอบหัวกลับ (hair_back → head_base → hair_front → glasses) เทียบตัวเต็ม | ✅ | IoU เงาหัว 0.885 ที่ขนาดจริง · 0.914 เมื่อขยาย hair_back แนวนอน 1.18 · ผมของตัวเต็มถูกคลุม 84 % → 89 % |
| แว่นตรงกับตา | ✅ | ระยะเลนส์และระยะตาให้สเกลเดียวกัน (1.202 / 1.206) จุดกลางห่างกัน 0.5 px |
| เลนส์ alpha 0 | ✅ | |
| หูฟังหูซ้าย · กระเป๋าซ้าย · ขาบนตรง · แขนบนมน | ✅ | |

**สิ่งที่ pipeline ต้องทำตอน fit**
- กลุ่มหัวทั้งหมด (head_base, eyes_closed, hair ×2, glasses) ขยาย **×1.20** ให้เท่าตัวเต็ม · ตัวเสื้อ แขน ขา ใช้ราว ×0.93 (ขาชิ้นกว้าง 115 ต่อ 108 px ในตัวเต็ม)
- hair_back ใช้ `sx_fit` ≈ 1.18 ให้กว้างเท่าผมในตัวเต็ม (ขยายจากภาพเดิม ไม่ได้วาดเพิ่ม)
- ส่วนที่ยังขาด: ผมดำด้านหลังแก้มใต้หูทั้งสองข้างในตัวเต็ม ไม่มีในชิ้นใด → ยอมรับ (เห็นแค่ขอบเล็ก ๆ)
- eyes_closed ใช้เฉพาะบริเวณตาวางทับ head_base
- ฝุ่น alpha ราว 63k px → ล้างตอนตัดชิ้น

**ขั้นต่อไป:** สั่งอีก 7 ทิศ ทีละแผ่น ด้วย prompt ข้อ 6 + ประโยคเรื่องผมจากข้อ 13 (hair_back = ผมที่เห็นหลังหัวในมุมนั้น ไม่ใช่ท้ายทอย)

## 15. Prompt แผ่นชิ้นส่วน front_right (2026-11-23)

แนบ: `source/master_design.png` · `source/candidates/turnaround_v2_2026-11-21/front_front_right.png` · `source/candidates/parts_front_v2_2026-11-23.png` (layout + สเกล + สไตล์)
ไฟล์ที่ได้: `source/candidates/parts_front_right_<วันที่>.png`

## 16. ผลตรวจแผ่นชิ้นส่วน front_right รอบ 1 (2026-11-23): ไม่ผ่าน — สไตล์หน้าเพี้ยน

ไฟล์ `source/candidates/parts_front_right_2026-11-23.png` (1536×1024 RGBA, ตัวเต็มสูง 958 px) · ภาพเทียบ `previews/parts_front_right_vs_turnaround.png` (turnaround · ตัวเต็มแผ่นนี้ · head_base แผ่นนี้ · head_base แผ่น front)

| ข้อ | ผล |
|---|---|
| ด้านใกล้/ไกล: หูใกล้ไม่มีหูฟัง · ขาแว่นขวาพาดไปหูซ้ายจอ · กระเป๋าขวาจอ · รองเท้าชี้หน้าขวา | ✅ |
| torso ไม่มีแขนเสื้อ · ขาบนตรง · แขนบนมน · พื้นหลังโปร่งใส | ✅ |
| **ตา** | ❌ ตาสีน้ำตาลมีตาขาว ไฮไลต์ และเส้นเปลือกตา (แบบอนิเมะ) ทั้งในตัวเต็มและ head_base · Master, turnaround และแผ่น front เป็น**ตาจุดดำเงา** |
| **ผม** | ❌ ฟูยุ่งและเป็นเส้นแหลมมากกว่า turnaround · ปอยหน้าม้าลงมาแตะขอบบนแว่น |
| ห่วงหูซ้ายโผล่ใต้คาง | ⚠️ turnaround มุมนี้ไม่เห็น |

ชิ้นตัว (torso แขน ขา) ใช้ได้ แต่ทั้งแผ่นต้องวาดใหม่ให้หน้าเข้าชุดกับทิศอื่น

**Prompt แก้:** ใช้ prompt ข้อ 15 เดิม + แนบ `parts_front_v2_2026-11-23.png` และเติมย่อหน้า STYLE LOCK ต่อท้าย
```
STYLE LOCK (copy from the attached FRONT parts sheet and the turnaround, not a new style):
- eyes are simple solid glossy BLACK dots with one small white highlight, no iris colour, no eye whites, no eyelid
  lines or lashes; eyebrows short dark-brown rounded strokes; small pink round nose; short straight mouth line
- hair is the same smooth chunky clay locks as the turnaround front_right figure, not spiky or shaggy strands;
  the fringe ends ABOVE the glasses frame and never touches it
- the left-ear hoop is hidden in this view (far side)
```

## 17. ผลตรวจแผ่นชิ้นส่วน front_right รอบ 2 (2026-11-23): เนื้อหาผ่าน — พื้นหลังไม่โปร่งใส

ไฟล์ `source/candidates/parts_front_right_v2_2026-11-23.png` (1536×1024 **RGB ไม่มี alpha**) · ภาพตรวจ `previews/parts_front_right_v2_vs_turnaround.png`, `previews/parts_front_right_v2_keyed.png`

| ข้อ | ผล |
|---|---|
| ตาจุดดำเงา คิ้ว จมูก ปาก ตรงกับ turnaround/แผ่น front | ✅ |
| ด้านใกล้/ไกล หูฟัง ขาแว่น กระเป๋า รองเท้า · ชิ้นครบ 11 ชิ้น · torso ไม่มีแขนเสื้อ · ขาบนตรง | ✅ |
| ผม | ⚠️ ยังฟูกว่า turnaround เล็กน้อย และหน้าม้าแตะขอบบนแว่น → ยอมรับ (แว่นอยู่ชั้นบนสุด เลนส์โปร่งจึงเห็นผมผ่านเลนส์แบบในตัวเต็ม) |
| ห่วงหูซ้ายโผล่เล็กน้อยใต้คาง | ⚠️ ยอมรับ |
| **พื้นหลัง** | ❌ ลายตารางหมากรุกถูกวาดลงไปในภาพ (ไม่ใช่โปร่งใสจริง) · ลองลบด้วยสคริปต์แล้วชิ้นแยกได้ 11 ชิ้น เลนส์ใสถูก แต่**รองเท้าขาวถูกกินเป็นรอยหยัก** เพราะสีใกล้ลายพื้นหลัง |

**แก้:** ลบพื้นหลังใน Pixelmator Pro (Remove Background) แล้ว Export PNG ที่มี alpha → `source/candidates/parts_front_right_v2_alpha_2026-11-23.png` ตรวจว่ารองเท้าขาวครบ และเลนส์แว่นกับช่องระหว่างขาโปร่ง
สั่งทิศต่อไปให้ย้ำ "real alpha channel PNG, do NOT draw a checkerboard"

### 17b. หลังลบพื้นหลังใน Pixelmator (2026-11-23): ผ่าน ✅

- `parts_front_right_v2_alpha_2026-11-23.png`: export จาก Pixelmator (Remove Background) RGBA · ชิ้นครบ 11 · รองเท้าขาวครบ · เลนส์ใส
- เหลือ 3 จุดที่ Remove Background ทำพลาด ซ่อมด้วยพิกเซลจากภาพต้นฉบับ (ไม่ได้วาดเพิ่ม) → **`parts_front_right_v2_clean_2026-11-23.png` ใช้ไฟล์นี้**
  1. เส้นตาปิดข้างใกล้ใน eyes_closed โปร่ง (546 px) และจุดเล็ก ๆ ในชิ้นอื่น → คืน RGB เดิม alpha 255 (รวม 7,815 px ที่ขอบใน)
  2. กรอบแว่นโปร่งครึ่งหนึ่ง (33 % ของพิกเซลกรอบ alpha < 200) → พิกเซลที่มืดในภาพเดิมตั้งเป็นทึบ (เหลือ 11 % ที่เป็นขอบ anti-alias)
  3. เงาจางข้างขาไกล (x 1260–1322, 7,461 px) และฝุ่น alpha 13k px → ลบ
- ภาพตรวจ `previews/parts_front_right_v2_clean_check.png`

## 18. Prompt แผ่นชิ้นส่วน right (2026-11-23)

แนบ: `source/master_design.png` · `source/candidates/turnaround_v2_2026-11-21/right_back_right.png` (ตัวซ้าย = right) · `source/candidates/parts_front_right_v2_clean_2026-11-23.png` (layout + สเกล + สไตล์)
prompt = แบบ front_right + STYLE LOCK + บังคับ alpha จริง (ข้อความเต็มในแชต 2026-11-23)

## 19. ผลตรวจแผ่นชิ้นส่วน right รอบ 1 (2026-11-23): ผ่าน ✅

ไฟล์ `source/candidates/parts_right_2026-11-23.png` (1448×1086 RGBA alpha จริง) → ล้างฝุ่น alpha แล้วเป็น **`parts_right_clean_2026-11-23.png`** · ภาพตรวจ `previews/parts_right_vs_turnaround.png`, `previews/parts_right_check.png`

| ข้อ | ผล |
|---|---|
| ตัวเต็มตรงกับ turnaround right (ทรงผม สัดส่วน แว่น รองเท้า) | ✅ ใกล้มาก สูง 1049 px |
| ตาจุดดำเงา · หูขวาไม่มีหูฟัง · ไม่เห็นกระเป๋า · รองเท้าชี้ขวา | ✅ |
| ชิ้นครบ 11 · ไม่มีรูโปร่งในชิ้น · พื้นหลังโปร่งใสจริง (ไม่ต้องใช้ Pixelmator) | ✅ |
| hair ×2 | ✅ ชิ้นใหญ่ = hair_back (ท้ายทอย + กลางหัว เว้าตรงหน้า) · ชิ้นเล็ก = hair_front (หน้าม้า + จอน) — ระบุจากรูปทรง ไม่ใช่ลำดับในแผ่น |
| torso | ✅ ไม่มีแขนเสื้อ มีรอยรูแขน (ทึบ) ซึ่ง arm_near จะบัง |
| glasses | ⚠️ เลนส์ด้านข้างเป็นแผ่นบางสีขาวโปร่งครึ่ง ยอมรับ (มุมข้างไม่ต้องเห็นตาผ่านเลนส์) |

## 20. Prompt แผ่นชิ้นส่วน back_right (2026-11-23)

แนบ: `source/master_design.png` · `source/candidates/turnaround_v2_2026-11-21/right_back_right.png` (ตัวขวา = back_right) · `source/candidates/parts_right_clean_2026-11-23.png` (layout + สเกล + สไตล์)
มุมหลัง: ไม่มี eyes_closed · hair_back = ผมท้ายทอยชั้นบนสุด · hair_front = ปลายผมหน้าที่โผล่พ้นขอบหัว (ชั้นล่าง) · glasses ส่งเฉพาะถ้าเห็นปลายขาแว่นขวา (ข้อความเต็มในแชต 2026-11-23)

## 21. ผลตรวจแผ่นชิ้นส่วน back_right รอบ 1 (2026-11-23): ผ่าน ✅

ไฟล์ `source/candidates/parts_back_right_2026-11-23.png` (1254×1254 RGBA alpha จริง) → ล้างฝุ่นแล้วเป็น **`parts_back_right_clean_2026-11-23.png`** · ภาพตรวจ `previews/parts_back_right_vs_turnaround.png`, `previews/parts_back_right_check.png`

| ข้อ | ผล |
|---|---|
| ตัวเต็มตรงกับ turnaround back_right (ผม เสื้อ แขน ขา ส้นรองเท้า) | ✅ สูง 999 px |
| ไม่เห็นหน้า · ไม่มี eyes_closed · หูขวา (ขวาจอ) ไม่มีหูฟัง · ไม่มีกระเป๋า | ✅ |
| ชิ้น 10 ชิ้น: head_base, hair_back (ท้ายทอย ชั้นบน), hair_front (ปลายผมหน้า ชั้นล่าง), glasses, torso (รูแขนขวาจอ), arm ×2, leg ×2 | ✅ |
| พื้นหลังโปร่งใสจริง · ไม่มีรูในชิ้น (รูในตัวเต็มคือช่องเลนส์แว่นที่ x 374–386 ถูกต้อง) | ✅ |
| glasses | ⚠️ ชิ้นเป็นแค่ขาแว่นโค้ง แต่ในตัวเต็มเห็นขาแว่น**และมุมกรอบหน้า** → ตอน fit ให้ตัดแว่นส่วนที่เห็นจากตัวเต็ม (x ≈ 360–402, y ≈ 378–448) แทน |

## 22. Prompt แผ่นชิ้นส่วน back (2026-11-23)

แนบ: `source/master_design.png` · `source/candidates/turnaround_v2_2026-11-21/back_back_left.png` (ตัวซ้าย = back) · `source/candidates/parts_back_right_clean_2026-11-23.png` (layout + สเกล + สไตล์)
มุมหลังตรง: หูซ้าย + หูฟัง + ห่วง อยู่**ซ้ายจอ** · หูขวาขวาจอไม่มีหูฟัง · ไม่มีแว่น ไม่มี eyes_closed · torso ไม่มีแขนเสื้อ (ให้เหมือนแผ่น front) (ข้อความเต็มในแชต 2026-11-23)

## 23. ผลตรวจแผ่นชิ้นส่วน back รอบ 1 (2026-11-23): ไม่ผ่าน — ผมเพี้ยน + ไม่มี alpha

ไฟล์ `source/candidates/parts_back_2026-11-23.png` (1536×1024 **RGB พื้นขาว ไม่มี alpha**) · ภาพเทียบ `previews/parts_back_vs_turnaround.png`

| ข้อ | ผล |
|---|---|
| หูฟัง + ห่วงที่หูซ้ายจอ · หูขวาว่าง · ไม่มีหน้า/แว่น · ส้นรองเท้า · ชิ้นครบ 9 (ไม่มี eyes_closed/glasses ถูกต้อง) | ✅ |
| torso ไม่มีแขนเสื้อ · ขาบนตรง · แขนบนมน | ✅ |
| **ผม** | ❌ เป็นปอยแหลมยุ่งปลายชี้ แผ่ออกด้านข้าง ต่างจาก turnaround back และแผ่น back_right (ปอยกลมมนก้อนใหญ่) → หมุนจาก back_right มา back แล้วทรงผมจะเปลี่ยนให้เห็น |
| **พื้นหลัง** | ❌ พื้นขาวทึบ ไม่มี alpha (ลบด้วยสีขาวไม่ได้เพราะรองเท้าขาว) |

**แก้:** สั่งใหม่ด้วย prompt ข้อ 22 + แนบ `parts_back_right_clean_2026-11-23.png` และเปลี่ยนบรรทัดผมใน STYLE LOCK เป็น
```
- hair: copy the BACK of the hair from the attached turnaround back figure and the BACK_RIGHT parts sheet:
  big ROUNDED chunky clay locks with blunt rounded ends, compact rounded silhouette, NO pointed or spiky tips,
  no strands flaring out at the sides
```

## 24. ผลตรวจแผ่นชิ้นส่วน back รอบ 2 (2026-11-23): เนื้อหาผ่าน — พื้นหลังลายตาราง (RGB)

ไฟล์ `source/candidates/parts_back_v2_2026-11-23.png` (1536×1024 **RGB** ลายตารางวาดในภาพ) · ภาพเทียบ `previews/parts_back_v2_vs_turnaround.png`

| ข้อ | ผล |
|---|---|
| ผมเป็นปอยกลมมนก้อนใหญ่ ทรงกลมกระชับ เข้าชุดกับ turnaround และ back_right | ✅ |
| หูฟัง + ห่วงหูซ้ายจอ · หูขวาว่าง · ไม่มีหน้า/แว่น · ส้นรองเท้า · ชิ้นครบ 9 | ✅ |
| ปอยม้วนบนกลางหัวแบบ turnaround หายไป | ⚠️ ยอมรับ (มองจากหลังตรงแทบไม่เห็น) |
| พื้นหลัง | ❌ ลายตาราง → ลบใน Pixelmator แล้ว Export PNG เป็น `parts_back_v2_alpha_2026-11-23.png` แล้วตรวจซ้ำแบบ 17b |

### 24b. หลังลบพื้นหลัง (2026-11-23): ผ่าน ✅

- `parts_back_v2_alpha_2026-11-23.png` (Downloads: "Chibi Back-View Character Asset Sheet.png") RGBA alpha จริง · ภาพเดียวกับ v2 (ต่างมัธยฐาน 5 ระดับสี)
- ชิ้นครบ 9 · รองเท้าขาวครบ · ไม่มีเงาจาง · รูในชิ้นมีแค่ช่องในห่วงหู (x 70–84 และ 487–500) ซึ่งถูกต้อง · ไม่ต้องซ่อมพิกเซล
- ล้างฝุ่น alpha 50k px → **`parts_back_v2_clean_2026-11-23.png` ใช้ไฟล์นี้** · ภาพตรวจ `previews/parts_back_v2_alpha_check.png`

## 25. Prompt แผ่นชิ้นส่วน back_left (2026-11-23)

แนบ: `source/master_design.png` · `turnaround_v2_2026-11-21/back_back_left.png` (ตัวขวา = back_left) · `parts_back_right_clean_2026-11-23.png` (มุมกลับด้าน ใช้ layout/สไตล์ **ห้ามสะท้อน**) · `parts_back_v2_clean_2026-11-23.png` (หูฟังจากด้านหลัง)
near = ซ้ายจอ = ซีกซ้ายของตัวละคร → หูซ้ายพร้อมหูฟัง + ห่วง **เห็น** · หูขวาไม่เห็น · ปลายขาแว่นซ้ายถ้าเห็น (ข้อความเต็มในแชต 2026-11-23)

## 26. ผลตรวจแผ่นชิ้นส่วน back_left รอบ 1 (2026-11-23): ผ่าน ✅

ไฟล์ `source/candidates/parts_back_left_2026-11-23.png` (1536×1024 RGBA alpha จริง) → **`parts_back_left_clean_2026-11-23.png`** · ภาพเทียบ `previews/parts_back_left_vs_turnaround.png`

| ข้อ | ผล |
|---|---|
| ตัวเต็มตรงกับ turnaround back_left · สูง 976 px | ✅ |
| หูซ้าย (ใกล้ ซ้ายจอ) มีหูฟัง + ห่วง ทั้งตัวเต็มและ head_base · ไม่ได้สะท้อนจาก back_right | ✅ |
| ผมปอยกลมมนแบบแผ่น back | ✅ (ปอยม้วนบนหัวหายเหมือนแผ่น back — ยอมรับ) |
| glasses = ขาแว่นซ้าย + มุมกรอบ ตรงกับตัวเต็ม | ✅ |
| torso รูแขนซ้ายจอ · แขน ขา ส้นรองเท้า · ชิ้นครบ 10 | ✅ |
| head_base มีเศษกรอบแว่นติดมา (231 px ดำที่ขอบซ้าย) | ⚠️ ลบออกแล้ว 467 px (เฉพาะส่วนที่ไม่ใช่ผิว) เหลือรอยบากเล็กที่ขอบหัวเหนือหู ซึ่ง hair_back และหูบังอยู่ |
| ฝุ่น alpha 36k px | ล้างแล้ว |

## 27. Prompt แผ่นชิ้นส่วน left (2026-11-23)

แนบ: `source/master_design.png` · `turnaround_v2_2026-11-21/left_front_left.png` (ตัวซ้าย = left) · `parts_right_clean_2026-11-23.png` (มุมกลับด้าน ใช้ layout/สไตล์ **ห้ามสะท้อน**) · `parts_back_left_clean_2026-11-23.png` (หูฟัง + ห่วงหูซ้าย)
หันซ้ายจอ เห็นซีกซ้าย: หูซ้ายพร้อมหูฟัง + ห่วง · ขาแว่นซ้ายพาดไปหูซ้ายเหนือหูฟัง · กระเป๋าอกซ้ายเห็นที่ขอบหน้าอก · มี eyes_closed (ข้อความเต็มในแชต 2026-11-23)

## 28. ผลตรวจแผ่นชิ้นส่วน left รอบ 1 (2026-11-23): ผ่าน ✅ (มีข้อสังเกต)

ไฟล์ `source/candidates/parts_left_2026-11-23.png` (1536×1024 RGBA alpha จริง) → **`parts_left_clean_2026-11-23.png`** · ภาพเทียบ `previews/parts_left_vs_turnaround.png`

| ข้อ | ผล |
|---|---|
| หันซ้ายจอ · หูซ้ายมีหูฟัง + ห่วง ใน**ตัวเต็ม head_base และ eyes_closed** · ไม่ได้สะท้อนจาก right | ✅ |
| ตาจุดดำ · ขาแว่นซ้ายพาดไปหูเหนือหูฟัง · เลนส์โปร่ง | ✅ |
| กระเป๋าอกเห็นที่หน้าอก (ทั้งตัวเต็มและ torso) · รูแขน | ✅ |
| ผมปอยกลมมน · ชิ้นครบ 11 · ไม่มีรูในชิ้น | ✅ |
| ลำตัวในตัวเต็มผอมกว่า turnaround เล็กน้อย และ**ไม่มีกระดุม**ที่ขอบหน้าเสื้อ (แผ่น right มี) | ⚠️ ยอมรับ (ขนาด sprite เล็ก) — ถ้าเห็นชัดตอนเดินค่อยแก้ใน Pixelmator |

## 29. Prompt แผ่นชิ้นส่วน front_left (2026-11-23)

แนบ: `source/master_design.png` · `turnaround_v2_2026-11-21/left_front_left.png` (ตัวขวา = front_left) · `parts_front_right_v2_clean_2026-11-23.png` (มุมกลับด้าน ใช้ layout/สไตล์ **ห้ามสะท้อน**) · `parts_left_clean_2026-11-23.png` (หูฟัง + กระเป๋า)
near = ขวาจอ = ซีกซ้าย: หูซ้ายพร้อมหูฟัง + ห่วง **เห็น** · หูขวาไม่เห็น · ขาแว่นซ้ายถึงหูซ้าย · กระเป๋าอกซ้ายเห็นชัดฝั่งขวาจอ · กระดุมหน้าเสื้อ (ข้อความเต็มในแชต 2026-11-23)

## 30. ผลตรวจแผ่นชิ้นส่วน front_left รอบ 1 (2026-11-23): ผ่าน ✅

ไฟล์ `source/candidates/parts_front_left_2026-11-23.png` (1536×1024 RGBA alpha จริง) → **`parts_front_left_clean_2026-11-23.png`** · ภาพเทียบ `previews/parts_front_left_vs_turnaround.png`

| ข้อ | ผล |
|---|---|
| ตรงกับ turnaround front_left · สูง 965 px | ✅ |
| หูซ้าย (ใกล้ ขวาจอ) มีหูฟัง + ห่วง ในตัวเต็ม head_base eyes_closed · ไม่ได้สะท้อนจาก front_right | ✅ |
| ตาจุดดำ · แว่น 3/4 ขาซ้ายถึงหู เลนส์โปร่ง · กระเป๋าอกขวาจอชัด · มีกระดุม · รองเท้าชี้หน้าซ้าย | ✅ |
| ชิ้นครบ 11 · ไม่มีรูในชิ้น (รูในตัวเต็ม = ช่องเลนส์) | ✅ |

## 31. สรุปแผ่นชิ้นส่วนครบ 8 ทิศ (2026-11-23)

| ทิศ | ไฟล์ที่ใช้ (`source/candidates/`) |
|---|---|
| front | `parts_front_v2_2026-11-23.png` |
| front_right | `parts_front_right_v2_clean_2026-11-23.png` |
| right | `parts_right_clean_2026-11-23.png` |
| back_right | `parts_back_right_clean_2026-11-23.png` |
| back | `parts_back_v2_clean_2026-11-23.png` |
| back_left | `parts_back_left_clean_2026-11-23.png` |
| left | `parts_left_clean_2026-11-23.png` |
| front_left | `parts_front_left_clean_2026-11-23.png` |

**สีระหว่างแผ่นไม่เท่ากัน (มัธยฐานจากตัวเต็ม)**

| ทิศ | ผม RGB | เสื้อ RGB |
|---|---|---|
| front | 66 50 45 | 235 211 191 |
| front_right | 66 49 42 | 244 224 204 |
| right | 63 45 39 | 236 210 189 |
| back_right | 68 52 46 | 236 214 195 |
| back | 78 54 43 | 248 224 200 |
| back_left | 78 55 45 | 244 219 196 |
| left | 81 57 47 | 246 216 190 |
| front_left | 84 59 48 | 251 223 196 |

ผมของ back, back_left, left, front_left สว่างกว่าราว 12–18 ระดับ → ตอนตัดชิ้นให้ปรับสีผม เสื้อ กางเกง ผิว ของทุกทิศให้ตรงกับแผ่น front (ปรับ levels ต่อกลุ่มสี ไม่ได้วาดใหม่) ไม่งั้นตอนหมุนตัวสีผมจะกระโดด

**สิ่งที่ pipeline ต้องจำ:** กลุ่มหัวแผ่น front ขยาย ×1.20 · hair_back front `sx_fit` ≈ 1.18 · แว่น back_right ตัดจากตัวเต็ม · eyes_closed ใช้เฉพาะบริเวณตา · มุมหลังไม่มี eyes_closed · back ไม่มีแว่น

## 32. ผลิตเสร็จ (2026-11-23): Milo = ready

QA PASS 100/100 (รวมข้อเห็นตาผ่านเลนส์) · Studio Chrome + Safari 16/16 · รายละเอียด `characters/milo/MILO_PRODUCTION_QA.md` (สเกลจริงต่อทิศ, การซ่อม 5 จุด, ข้อสังเกตที่เหลือ)
