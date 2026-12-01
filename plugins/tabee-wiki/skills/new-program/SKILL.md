---
name: new-program
description: Add a new engineering program (e.g. EE, ME, CE, ChE, IE) to the TABEE wiki — create wiki/programs/<code>/ (profile + readiness) and raw/programs/<code>/ from templates, link it to its engineering field page, register it in programs-overview, check the TABEE accredited list, log and commit. Use when the user says "เพิ่มหลักสูตร", "new program", "ทำของสาขา…ด้วย", or wants to use the wiki for another program.
argument-hint: "<code> <ชื่อหลักสูตรภาษาไทย>  — e.g. ee วิศวกรรมไฟฟ้า"
---

# /tabee-wiki:new-program — เพิ่มหลักสูตรเข้า wiki

> ใช้ในโฟลเดอร์ของ TABEE wiki (มี `CLAUDE.md` และ `wiki/`) ถ้าโฟลเดอร์ปัจจุบันไม่ใช่ ให้บอกผู้ใช้เปิด session ในโฟลเดอร์ wiki หรือสร้าง wiki ใหม่ก่อน (plugin: `/tabee-wiki:tabee-init`) แล้วหยุด

ทำตาม `CLAUDE.md` ข้อ 1–2.1 อาร์กิวเมนต์: **$ARGUMENTS**

## 1. เก็บข้อมูลที่ต้องใช้
- `code` (คำแรกของอาร์กิวเมนต์): ตัวย่อภาษาอังกฤษตัวเล็ก ไม่ซ้ำกับใน `wiki/programs/` ถ้าไม่ได้ให้มาหรือซ้ำ ให้เสนอรหัสแล้วถามผู้ใช้
- ชื่อหลักสูตรไทย (ส่วนที่เหลือของอาร์กิวเมนต์) และชื่ออังกฤษ สถาบัน/คณะ ถ้าไม่รู้ให้ใส่ "ยังไม่ระบุ" — **ห้ามเดา**
- สาขาตามสภาวิศวกร: เปิด [[fields-overview]] [[regulated-fields]] [[certificate-fields]] เลือกหน้า `field-…` ที่ตรง ถ้ายังไม่มีหน้าของสาขานั้น ให้ถามผู้ใช้ว่าจะสร้างหน้าสาขาก่อน (อ่านผนวก 5 ของ `raw/pdf/D01-TH.pdf` และผนวก 5–6 ของ D01-EN สำหรับสาขาวิศวกรรมควบคุม แล้วเขียน `wiki/fields/field-<ชื่อ>.md` ตาม `field-computer-engineering` เป็นต้นแบบ) หรือใช้ `fields-overview` ชั่วคราว
- ตรวจ [[accredited-programs]] ว่ามีหลักสูตรนี้ในรายชื่อหรือไม่ ถ้ามีหลายรายการที่อาจตรง ให้ถามผู้ใช้ว่าตรงกับลำดับใด

## 2. สร้างโครง
```bash
git status --short   # ถ้ามีงานค้าง ให้ commit checkpoint ก่อน
python3 scripts/new_program.py --code <code> --name-th "<ชื่อไทย>" --name-en "<ชื่ออังกฤษ>" \
  --field <field-slug> --institution "<สถาบัน>" --accredited "<ผลตรวจรายชื่อ เช่น ลำดับ 25 รับรอง 1 พ.ย. 2567 – 31 ต.ค. 2573 [W01 §หลักสูตรที่ TABEE รับรอง]>"
```
สคริปต์จะสร้าง `wiki/programs/<code>/<code>-profile.md`, `<code>-readiness.md`, `raw/programs/<code>/` และเพิ่มแถวในตารางของ [[programs-overview]]

## 3. ตรวจและบันทึก
1. เปิดหน้า profile ที่สร้าง ถ้าข้อมูลจากรายชื่อหลักสูตรที่รับรองยืนยันได้ ให้ใส่ป้าย [เว็บไซต์] และรหัส `[W01 §หลักสูตรที่ TABEE รับรอง]`
2. `python3 scripts/build_index.py && python3 scripts/build_graph.py && python3 scripts/lint.py --quiet` แก้ error
3. ต่อท้าย `wiki/log.md`:
   ```
   ## [YYYY-MM-DD] program | เพิ่มหลักสูตร <code> <ชื่อ>
   - สร้าง: [[<code>-profile]], [[<code>-readiness]] • สาขา: [[<field-slug>]]
   - สถานะในรายชื่อ TABEE: ...
   ```
4. `git add -A && git commit -m "program: add <code> (<ชื่อ>)"`

## 4. บอกผู้ใช้ขั้นต่อไป
วางเอกสารของหลักสูตรใน `raw/programs/<code>/` (มคอ.2, รายงานการประชุมหลักสูตร/IAC, ผลประเมิน PO/CLO, ผลสำรวจ, หนังสือแจ้งผลรับรองครั้งก่อน) แล้วใช้ `/tabee-wiki:ingest raw/programs/<code>/<ไฟล์>` ทีละไฟล์
