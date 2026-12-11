# Alexander — 8-Direction Character Asset & Animation

## สถานะปัจจุบัน: Rig V2 (10 พ.ย. 2026)
ไฟล์ใน `rigs/`, `export/`, `atlas/`, `motion/` และ `Animation_Manifest.json` เป็นของ **Rig V2** สร้างจาก asset ชุด `source_v2/`
รายงานผล: [QA_Report_v3.md](reports/QA_Report_v3.md) (ตรวจ asset ชุดนี้ครั้งแรก: [QA_Report_v2.md](reports/QA_Report_v2.md))
งานรอบก่อน (rig v1 จากภาพชุดแรก) สำรองไว้ใน `backup/2026-11-10_before_rig_v2/` และบันทึกไว้ในส่วนล่างของไฟล์นี้

```
source_v2/               ภาพชุดใหม่: parts_sheet_cardinal, parts_sheet_diagonal, turnaround_8dir
validated_parts_raw/     ชิ้นที่ตัดจาก sheet ตรง ๆ (ทิศ right mirror ให้หันขวาแล้ว)
validated_parts/<ทิศ>/   ชิ้นที่ใช้จริงหลังซ่อม: reference_full, head_base, hair_front, hair_back, neck, torso, hips,
                         arm_near, arm_far, leg_a, leg_b, eyes_closed  (+ _repairs.json บอกว่าซ่อม/สร้างชิ้นไหน)
rigs_v2/, rigs_v2_before/ ผลประกอบชิ้นส่วนเทียบภาพเต็มตัว (หลังซ่อม / ก่อนซ่อม)
rigs/<ทิศ>.json          Rig V2 ที่ใช้ทำ animation (arm_/leg_ left/right ตามฝั่งจอ + role near/far)
previews/                assembled preview, before/after, walk/idle cycles, ซูมสะโพก
export/, atlas/, motion/ ผลลัพธ์ 16 ท่า (เหมือนโครงสร้างเดิม)
```

สร้างใหม่ทั้งหมด (~3.5 นาที):
```bash
cd prototypes/Alexander_8Dir/tools && .venv/bin/python build_v2.py
```
ลำดับ: slice_v2 → repair_v2 → fit_v2 (ก่อน/หลังซ่อม) → recon_qa_v2 → rig_v2 → calib8 → render8 → verify8 → motn8 → atlas8

---

# (ประวัติ) Rig v1 จากภาพชุดแรก

Crystal Dice: Guardians & Rogues · ชุด sprite ของ Alexander สำหรับเดิน 8 ทิศในฉาก 3D (สไตล์ chibi soft-3D)
โฟลเดอร์นี้แยกจากโค้ดเกม ไม่ได้แก้ไฟล์เกม ไม่ได้เชื่อม Supabase และไม่ได้แตะงานเดิมใน `prototypes/alexander-2d/`

ผลตรวจทั้งหมดอยู่ใน [QA_Report.md](reports/QA_Report.md)

## โครงสร้างไฟล์

```
source/        ภาพอ้างอิง 3 ภาพ (parts sheet มุม 3/4, parts sheet หน้า/ข้าง/หลัง, turnaround 8 ทิศ)
parts/<ทิศ>/   ชิ้นส่วนของแต่ละทิศ (ตัดจาก sheet พร้อมขอบโปร่งใส)
               head_base, hair_front, hair_back, torso, arm_left, arm_right, leg_left, leg_right, reference_full
               + ชิ้นที่สร้างเพิ่ม: eyes_closed และ neck (5 ทิศที่เห็นหน้า), leg_*_ext (ขาต่อขอบบน), hips (ชิ้นสะโพก)
               back_left/*_mirrored_from_back_right.png = ชุดหัวที่ mirror มาจาก back_right
rigs/<ทิศ>.json  ตำแหน่ง, สเกล, จุดหมุน, ลำดับชั้นของแต่ละชิ้น (rigs/_fit/ = ภาพตอนวางชิ้นส่วน)
motion/        Apple Motion 16 ไฟล์: Alexander_idle_<ทิศ>.motn, Alexander_walk_<ทิศ>.motn
export/<ท่า>/  PNG sequence 1024×1024 RGBA, 16 ท่า (idle 48 เฟรม, walk 20 เฟรม) + _verification.json
atlas/         sprite sheet 16 ไฟล์ (alexander_<ท่า>.png, 8 คอลัมน์, ช่องละ 221×456 ใน V2)
web-test/      index.html (Three.js 0.170) + serve.mjs
qa/            ภาพตรวจงาน: ชิ้นส่วน, rig เทียบภาพอ้างอิง, ท่ายืน, ท่า idle, ท่าเดิน
tools/         สคริปต์ Python ทั้งหมด (build_all8.py สร้างทุกอย่างใหม่จาก source/)
Animation_Manifest.json
reports/QA_Report.md
```

ชื่อท่า: `idle_front`, `idle_front_right`, `idle_right`, `idle_back_right`, `idle_back`, `idle_back_left`, `idle_left`, `idle_front_left`
และ `walk_` ตามด้วยทิศแบบเดียวกัน

**ความหมายของทิศ** คือทิศที่ตัวละครหันบนจอ: `front` = หันเข้ากล้อง, `right` = หันไปทางขวาของจอ, `back` = หันหลังให้กล้อง
ส่วน `arm_left`/`leg_left` คือชิ้นที่อยู่**ทางซ้ายของจอ**ในภาพ sheet (ไม่ใช่แขนซ้ายของตัวละคร)

## วิธีใช้ในเกม (อ่านจาก Animation_Manifest.json)
- ทุกท่าใช้ช่องขนาดเท่ากัน (`frame_width` × `frame_height`) และใช้ `feet_anchor` เดียวกัน เปลี่ยนท่าหรือเปลี่ยนทิศแล้วเท้าไม่กระโดด
- ใน Three.js: `sprite.center.set(feet_anchor[0], 1 - feet_anchor[1])`
- `ground_stride_px_per_cycle` คือระยะที่เท้าที่เหยียบพื้นเลื่อนไปใน 1 รอบเดิน (หน่วย px ของ atlas)
  ถ้าเปลี่ยนจังหวะเดินตามความเร็วด้วยสูตร `รอบ/วินาที = ความเร็วแนวนอนบนจอ ÷ stride` เท้าจะไม่ไถล (หน้าเว็บทดสอบใช้วิธีนี้)
  ท่าเดินหน้า/หลังยกเท้าอยู่กับที่ จึงมีค่า stride เป็น 0
- เลือกทิศจากเวกเตอร์การเดินบนจอ แบ่งเป็นช่องละ 45° เริ่มที่ 0° = ลงจอ (front) และวนตามเข็มนาฬิกาไปทางขวา
  ควรมีช่วงกันสั่นเล็กน้อย (หน้าเว็บใช้ 4° และหน่วงอย่างน้อย 0.15 วินาทีก่อนเปลี่ยนทิศ)

## หน้าเว็บทดสอบ
```bash
node prototypes/Alexander_8Dir/web-test/serve.mjs
```
เปิด `http://127.0.0.1:4191/web-test/`
- คลิกพื้นเพื่อเดินไปช่องนั้น หรือใช้ WASD/ลูกศร (ทิศตามจอ กดสองปุ่มพร้อมกันเพื่อเดินทแยง)
- หยุดแล้วเปลี่ยนเป็น Idle ที่หันทิศล่าสุด
- ปุ่ม 8 ทิศใช้ดู Idle ของแต่ละทิศ ปุ่ม Walk ใช้ดูท่าเดินอยู่กับที่
- ปรับความสูงตัวละคร ความเร็ว และสีพื้นหลังได้ (ใช้ Magenta/Green ตรวจขอบโปร่งใส)
- ช่องสถานะแสดงท่า เฟรม จังหวะเดิน และจำนวนครั้งที่เปลี่ยนทิศ

## Apple Motion
ไฟล์ `motion/*.motn` ตั้งค่า 1024×1024, 24 fps, พื้นหลังโปร่งใส 1 ชิ้น = 1 เลเยอร์ และ Anchor Point อยู่ที่ข้อต่อ
keyframe ถูก bake ทุกเฟรมจาก rig ตัวเดียวกับที่ใช้ render PNG (ใช้รูปแบบเวลา `N 120000 1 0` ที่ Motion อ่านได้จริง)
Claude เปิดไฟล์และตรวจใน Motion ได้ แต่กดเมนู Share/Export ไม่ได้ **ภาพใน `export/` จึง render จาก rig ด้วย Python**
ถ้าต้องการภาพจาก Motion เอง: เปิดไฟล์ → File → Share → Export Image Sequence → PNG → Render: Color + Alpha
แล้วบันทึกไปที่โฟลเดอร์ไหนก็ได้ จากนั้นตรวจด้วย:
```bash
cd prototypes/Alexander_8Dir/tools && python -c "import verify8, json; print(json.dumps(verify8.check('x', '<โฟลเดอร์ที่ export>'), indent=1))"
```

## สร้างใหม่ทั้งหมด
```bash
cd prototypes/Alexander_8Dir/tools
python3 -m venv .venv && .venv/bin/pip install pillow numpy scipy opencv-python-headless
.venv/bin/python build_all8.py
```
ใช้เวลาประมาณ 4 นาที ผลลัพธ์ออกมาเหมือนเดิมทุกครั้ง ทดสอบรันตั้งแต่ต้นแล้ว

ลำดับใน `build_all8.py`: slice8 → fit8 → headfit → mirror_head → layer8 → polish8 → neck8 → eyelids8 → legfix8 → calib8 → render8 → verify8 → motn8 → atlas8 → fitcompare
- `layer8.py` ตั้งลำดับซ้อนแขน/ขา: front_right/back_left = ชิ้นฝั่งซ้ายของจออยู่ใกล้กล้อง, front_left/back_right = ชิ้นฝั่งขวา
  ด้านข้าง: แขนชิ้นใหญ่อยู่ด้านนอก ชิ้นเล็กอยู่ด้านใน และห้อยตรงจากไหล่
- `neck8.py` เพิ่มชิ้นคอ (ไม่ใส่ในด้านหลัง 3 ทิศ)
- `polish8.py` ปรับขนาดเสื้อด้วยมือใน front_right / front_left / back_left
- `fit_init.py` เก็บตำแหน่งเริ่มต้นที่วางเองสำหรับมุม 3/4 และด้านข้าง (ถ้าวางอัตโนมัติล้วน หัวและผมจะเลื่อนผิดที่)
- แก้ท่าทางได้ที่ `anim8.py` (หน่วยเป็น px ของเฟรม 1024 ใช้กับทุกทิศเหมือนกัน)

## 2026-11-21 polish round
Head seated on the collar (no visible neck, as in the design), nape_patch removed from rigs/, front/back arms above the legs,
overlap / follow-through added in `tools/anim8.py` (`polish()`, off with `SPRITE_ANIM_POLISH=0`). All exports rebuilt.
Backup: `backup/2026-11-21_before_polish/`. Details: `prototypes/sprite-characters/NINE_CHARACTER_PIPELINE.md` section 10.
