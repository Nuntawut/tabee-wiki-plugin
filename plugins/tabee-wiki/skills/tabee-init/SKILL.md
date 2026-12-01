---
name: tabee-init
description: Start a new TABEE accreditation wiki (LLM Wiki, Karpathy style) in a folder from the bundled kit — about 120 pages of TABEE knowledge already checked against the Council of Engineers documents (criteria, PO/TK, process, SER and evidence, open questions), the CLAUDE.md schema, scripts and Obsidian settings — then set up git, optionally download the official PDFs, and add the first program. Use when someone wants to start/set up a TABEE wiki, "เริ่มใช้ TABEE wiki", "ตั้งค่า wiki TABEE", or prepare TABEE accreditation with Claude for the first time.
argument-hint: "[โฟลเดอร์ปลายทาง]  — ว่าง = โฟลเดอร์ปัจจุบัน"
---

# /tabee-wiki:tabee-init — เริ่ม TABEE Wiki

ชุดตั้งต้น (kit) อยู่ที่ `${CLAUDE_PLUGIN_ROOT}/kit` โฟลเดอร์ปลายทาง: **$ARGUMENTS** (ถ้าว่าง ใช้โฟลเดอร์ปัจจุบันของ session)

## 0. ตรวจก่อนเริ่ม
1. ถ้าปลายทางมี `CLAUDE.md` หรือ `wiki/` อยู่แล้ว **หยุด**: บอกผู้ใช้ว่ามี wiki อยู่แล้ว ถ้าต้องการความรู้รุ่นใหม่ให้ใช้ `/tabee-wiki:tabee-update`
2. ถ้าปลายทางมีไฟล์อื่นอยู่ (ไม่ใช่โฟลเดอร์ว่าง) ให้แสดงรายการแล้วถามผู้ใช้ว่าจะสร้าง wiki ในโฟลเดอร์นี้หรือโฟลเดอร์ย่อยใหม่ เช่น `tabee-wiki/`
3. ต้องมี `python3` (3.9 ขึ้นไป) และ `git`: `python3 --version && git --version` ถ้าไม่มี ให้บอกวิธีติดตั้งแล้วหยุด

## 1. คัดลอก kit
```bash
rsync -a --ignore-existing "${CLAUDE_PLUGIN_ROOT}/kit/" "<ปลายทาง>/"
```
(ไม่มี rsync ใช้ `cp -Rn "${CLAUDE_PLUGIN_ROOT}/kit/." "<ปลายทาง>/"`) ไฟล์ `.tabee-kit/manifest.json` ที่คัดลอกมาคือ baseline สำหรับการอัปเดตภายหลัง ห้ามลบ

## 2. ตรวจและเริ่ม git
```bash
cd "<ปลายทาง>" && python3 scripts/build_index.py && python3 scripts/lint.py --quiet
git init -q 2>/dev/null; git add -A && git commit -q -m "init: TABEE wiki kit <version>"
```
อ่าน `<version>` จาก `.tabee-kit/manifest.json` lint ต้องได้ error 0

## 3. PDF ต้นฉบับ (ถามก่อน)
wiki อ้างเลขหน้าจาก PDF ของสภาวิศวกร (D01–D11 ไทยและอังกฤษ ราว 30 MB) ทะเบียนอยู่ใน `raw/pdf/README.md` **ถามผู้ใช้ก่อนดาวน์โหลด** โดยบอกชื่อไฟล์ แหล่ง (downloads.coe.or.th) และขนาดโดยประมาณ ถ้าผู้ใช้ตกลง:
```bash
python3 scripts/fetch_pdfs.py --get
```
ไฟล์ PDF ไม่เก็บใน git (`.gitignore`) ถ้าดาวน์โหลดไม่สำเร็จ ให้บอกผู้ใช้ว่าดาวน์โหลดเองจากหน้า TABEE ของสภาวิศวกรแล้ววางใน `raw/pdf/` ตามชื่อในทะเบียนได้

## 4. เพิ่มหลักสูตรแรก
ถามผู้ใช้: รหัสหลักสูตร (ตัวย่อภาษาอังกฤษ เช่น `ee`, `cpe`) ชื่อหลักสูตรไทย/อังกฤษ สถาบัน แล้วทำตาม skill `/tabee-wiki:new-program` (เลือกหน้าสาขาจาก `wiki/fields/` ตรวจรายชื่อใน `wiki/topics/accredited-programs.md` แล้วรัน `scripts/new_program.py`) ถ้าผู้ใช้ยังไม่พร้อม ข้ามได้

## 5. บอกผู้ใช้ว่าทำอะไรต่อ
- **เปิด session ใหม่ในโฟลเดอร์ wiki** เพื่อให้ Claude โหลด `CLAUDE.md` (กติกาของ wiki) อัตโนมัติ ถ้าทำต่อใน session นี้ ให้อ่าน `<ปลายทาง>/CLAUDE.md` ก่อนแก้ wiki
- เปิดโฟลเดอร์เป็น vault ใน Obsidian เพื่ออ่านและดู Graph view (ตั้งสีตามชั้นไว้แล้ว)
- คำสั่งหลัก: `/tabee-wiki:ingest <ไฟล์>` • `/tabee-wiki:ask-wiki <คำถาม>` • `/tabee-wiki:lint-wiki` • `/tabee-wiki:new-program <code> <ชื่อ>` • `/tabee-wiki:tabee-update`
- เริ่มที่ `wiki/index.md` (ตาราง "เริ่มอ่านจากตรงนี้") และ `wiki/gaps/open-questions.md` (คำถามที่ยังต้องยืนยันกับสภาวิศวกร)
- เอกสารของหลักสูตรวางใน `raw/programs/<code>/` แล้วใช้ `/tabee-wiki:ingest`
- สร้างกราฟ HTML: `python3 scripts/build_graph.py` แล้วเปิด `graph.html`
