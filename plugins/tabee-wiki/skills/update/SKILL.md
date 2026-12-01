---
name: update
description: Update an existing TABEE wiki with the newer shared knowledge, schema, scripts and templates bundled in this plugin version, without overwriting program pages or the user's own edits (conflicts are written as .kit-new files and merged with the user). Use after updating the tabee-wiki plugin, or when the user asks to "อัปเดตความรู้ TABEE", "update the TABEE kit", or sync with a newer release.
argument-hint: "[โฟลเดอร์ wiki]  — ว่าง = โฟลเดอร์ปัจจุบัน"
allowed-tools:
  - Bash(python3 scripts/lint.py *)
  - Bash(python3 scripts/build_index.py *)
  - Bash(python3 scripts/build_graph.py *)
  - Bash(git status *)
  - Bash(git log *)
  - Bash(git add *)
  - Bash(git commit *)
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/kit/scripts/kit_update.py" *)
---

# /tabee-wiki:update — อัปเดตความรู้กลางจาก plugin

ความรู้กลาง = ชั้นแกนกลางและชั้นสาขาของ wiki รวม schema สคริปต์ และแม่แบบ ซึ่งแจกจ่ายมาใน kit (ชุดตั้งต้นของ plugin)

kit รุ่นใหม่อยู่ที่ `${CLAUDE_PLUGIN_ROOT}/kit` อาร์กิวเมนต์: **$ARGUMENTS** — คำแรกคือโฟลเดอร์ wiki ที่จะอัปเดต (ว่างหรือ `.` = โฟลเดอร์ปัจจุบัน) ข้อความที่เหลือเป็นคำสั่งเพิ่มเติมของผู้ใช้ ไม่ใช่ส่วนของ path ทุกคำสั่งด้านล่างที่ขึ้นต้นด้วย `scripts/` หรือ `git` ให้รันในโฟลเดอร์ wiki

## 1. ตรวจ
- wiki ต้องมี `CLAUDE.md` และ `wiki/` ถ้าไม่มี ให้แนะนำ `/tabee-wiki:setup`
- เทียบรุ่น: `.tabee-kit/manifest.json` ของ wiki กับ `${CLAUDE_PLUGIN_ROOT}/kit/.tabee-kit/manifest.json` ถ้าเท่ากันให้บอกผู้ใช้ว่าเป็นรุ่นล่าสุดแล้ว
- wiki ที่ไม่มี `.tabee-kit/manifest.json` (สร้างก่อนมี plugin) ทุกไฟล์ที่ต่างจาก kit จะถูกนับเป็น "แก้ในเครื่อง" และได้ไฟล์ `.kit-new` ให้บอกผู้ใช้ล่วงหน้า
- `git status --short` ถ้ามีงานค้าง ให้ commit checkpoint ก่อน: `git add -A && git commit -m "checkpoint: before kit update"`

## 2. ทดลองก่อน (dry run) แล้วแสดงให้ผู้ใช้ดู
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/kit/scripts/kit_update.py" --kit "${CLAUDE_PLUGIN_ROOT}/kit" --project "<wiki>" --dry-run
```
สรุปให้ผู้ใช้: `new` ไฟล์ใหม่ • `updated` ไฟล์ที่จะรับรุ่นใหม่ (ผู้ใช้ไม่ได้แก้) • `kept` ไฟล์ที่ผู้ใช้แก้และ kit ไม่ได้เปลี่ยน (คงของผู้ใช้) • `conflict` ไฟล์ที่ทั้งผู้ใช้และ kit แก้ (จะได้ไฟล์ `.kit-new`) • ไฟล์ที่ kit เลิกใช้

## 3. อัปเดตจริง
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/kit/scripts/kit_update.py" --kit "${CLAUDE_PLUGIN_ROOT}/kit" --project "<wiki>"
```
สคริปต์ไม่แตะ `wiki/programs/<code>/` `wiki/log.md` และตารางใน `programs-overview` และต่อท้าย log ให้เอง

## 4. รวมไฟล์ที่ชนกัน
สำหรับแต่ละ `<file>.kit-new`: แสดง diff กับ `<file>` อธิบายสั้น ๆ ว่า kit เปลี่ยนอะไรและผู้ใช้แก้อะไรไว้ แล้วรวมตามที่ผู้ใช้เลือก (ใช้ของ kit / เก็บของเดิม / รวมทั้งสอง) เสร็จแล้วลบ `.kit-new` ถ้าไม่มีผู้ใช้ให้ถาม ให้คงไฟล์ `.kit-new` ไว้ทั้งหมดและรายงานรายชื่อ (ไฟล์เหล่านี้ไม่เข้า git)

## 5. ตรวจและ commit
```bash
python3 scripts/build_index.py && python3 scripts/build_graph.py && python3 scripts/lint.py --quiet
git add -A && git commit -m "schema: update TABEE kit to <version>"
```
`<version>` คือค่า `version` ใน `.tabee-kit/manifest.json` หลังอัปเดต ข้อความ `wrote …/wiki/index.md` จากสคริปต์เป็นเรื่องปกติแม้สารบัญไม่เปลี่ยน
ถ้า lint พบลิงก์เสียในหน้าของหลักสูตร (เพราะ kit เปลี่ยนชื่อหน้า) ให้แก้ลิงก์ในหน้าของหลักสูตรให้ชี้ไปหน้าใหม่
