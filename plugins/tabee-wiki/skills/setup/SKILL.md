---
name: setup
description: Start a new TABEE accreditation wiki (LLM Wiki, Karpathy style) in a folder from the bundled kit — about 120 pages of TABEE knowledge already checked against the Council of Engineers documents (criteria, PO/TK, process, SER and evidence, open questions), the CLAUDE.md schema, scripts and Obsidian settings — then set up git, optionally download the official PDFs, and add the first program. Use when someone wants to start/set up a TABEE wiki, "เริ่มใช้ TABEE wiki", "ตั้งค่า wiki TABEE", or prepare TABEE accreditation with Claude for the first time.
argument-hint: "[โฟลเดอร์ปลายทาง]  — ว่าง = โฟลเดอร์ปัจจุบัน"
allowed-tools:
  - Bash(python3 scripts/lint.py *)
  - Bash(python3 scripts/build_index.py *)
  - Bash(python3 scripts/build_graph.py *)
  - Bash(git status *)
  - Bash(git log *)
  - Bash(git add *)
  - Bash(git commit *)
  - Bash(rsync -a --ignore-existing "${CLAUDE_PLUGIN_ROOT}/kit/" *)
  - Bash(git init *)
  - Bash(python3 scripts/new_program.py *)
---

# /tabee-wiki:setup — เริ่ม TABEE Wiki

ชุดตั้งต้น (kit) อยู่ที่ `${CLAUDE_PLUGIN_ROOT}/kit` อาร์กิวเมนต์: **$ARGUMENTS** — คำแรกคือโฟลเดอร์ปลายทาง (ว่างหรือ `.` = โฟลเดอร์ปัจจุบันของ session) ข้อความที่เหลือเป็นคำสั่งเพิ่มเติมของผู้ใช้ ไม่ใช่ส่วนของ path

## 0. ตรวจก่อนเริ่ม
1. ถ้าปลายทางมี `CLAUDE.md` หรือ `wiki/` อยู่แล้ว **หยุด**: บอกผู้ใช้ว่ามี wiki อยู่แล้ว ถ้าต้องการความรู้รุ่นใหม่ให้ใช้ `/tabee-wiki:update`
2. ถ้าปลายทางมีไฟล์อื่นอยู่ (ไม่ใช่โฟลเดอร์ว่าง) ให้แสดงรายการแล้วถามผู้ใช้ว่าจะสร้าง wiki ในโฟลเดอร์นี้หรือโฟลเดอร์ย่อยใหม่ เช่น `tabee-wiki/`
3. ต้องมี Python 3.9 ขึ้นไปและ `git`: `python3 --version && git --version` ถ้าไม่มีคำสั่ง `python3` ให้ลอง `python --version` (พบบ่อยบน Windows) แล้วใช้ `python` แทน `python3` ในทุกคำสั่งต่อจากนี้ ถ้าไม่มี Python หรือ git ให้บอกวิธีติดตั้งแล้วหยุด
4. git ต้องรู้ชื่อผู้ commit: `git config user.name; git config user.email` ค่าที่ตั้งแบบ global ถือว่าใช้ได้ ถ้าค่าใดว่าง ให้ถามผู้ใช้ว่าจะใช้ชื่อและอีเมลอะไร แล้วตั้งเฉพาะ repo นี้หลัง `git init` ด้วย `git config user.name "…"` และ `git config user.email "…"` (ไม่ใส่ `--global`) ห้ามเดาหรือแต่งค่าเอง

## 1. คัดลอก kit
```bash
rsync -a --ignore-existing "${CLAUDE_PLUGIN_ROOT}/kit/" "<ปลายทาง>/"
```
(ไม่มี rsync ใช้ `cp -Rn "${CLAUDE_PLUGIN_ROOT}/kit/." "<ปลายทาง>/"`) ไฟล์ `.tabee-kit/manifest.json` ที่คัดลอกมาคือ baseline สำหรับการอัปเดตภายหลัง ห้ามลบ

## 2. ตรวจและเริ่ม git
```bash
cd "<ปลายทาง>" && python3 scripts/build_index.py && python3 scripts/lint.py --quiet
git init -q 2>/dev/null   # ถ้าเป็น repo อยู่แล้วจะไม่กระทบ
# (ตั้ง user.name / user.email ของ repo ตรงนี้ ถ้าข้อ 0.4 พบว่ายังว่าง)
git add -A && git commit -m "init: TABEE wiki kit <version>"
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
- คำสั่งหลัก: `/tabee-wiki:ingest <ไฟล์>` • `/tabee-wiki:ask-wiki <คำถาม>` • `/tabee-wiki:lint-wiki` • `/tabee-wiki:new-program <code> <ชื่อ>` • `/tabee-wiki:update`
- เริ่มที่ `wiki/index.md` (ตาราง "เริ่มอ่านจากตรงนี้") และ `wiki/gaps/open-questions.md` (คำถามที่ยังต้องยืนยันกับสภาวิศวกร)
- เอกสารของหลักสูตรวางใน `raw/programs/<code>/` แล้วใช้ `/tabee-wiki:ingest` โฟลเดอร์นี้**ไม่ถูกเก็บใน git** เพราะอาจมีข้อมูลส่วนบุคคล ผู้ใช้ต้องสำรองไฟล์เหล่านี้เอง และ wiki จะไม่บันทึกชื่อหรือคะแนนรายบุคคลของนักศึกษา (`CLAUDE.md` ข้อ 4.4)
- สร้างกราฟ HTML: `python3 scripts/build_graph.py` แล้วเปิด `graph.html` (กราฟไม่รวมหน้า index และ log จึงมีจุดน้อยกว่าจำนวนหน้า 2 หน้า และ `graph.html` ไม่เก็บใน git เพราะสร้างใหม่ได้)
