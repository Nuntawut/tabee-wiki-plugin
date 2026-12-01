---
name: lint-wiki
description: Health-check the TABEE wiki — run the lint script, then look for contradictions between pages, gaps that can be closed, stale pages and missing concept pages; fix the clear-cut issues, rebuild index and graph, log, and commit. Use when the user says "lint", "ตรวจ wiki", "เช็คความถูกต้อง", or after manual edits in Obsidian.
argument-hint: "[full]  — default is quick; 'full' also reads pages to find contradictions"
---

# /tabee-wiki:lint-wiki — ตรวจสุขภาพ wiki

> ใช้ในโฟลเดอร์ของ TABEE wiki (มี `CLAUDE.md` และ `wiki/`) ถ้าโฟลเดอร์ปัจจุบันไม่ใช่ ให้บอกผู้ใช้เปิด session ในโฟลเดอร์ wiki หรือสร้าง wiki ใหม่ก่อน (plugin: `/tabee-wiki:tabee-init`) แล้วหยุด

ทำตาม `CLAUDE.md` ข้อ 6.3 โหมด: **$ARGUMENTS** (ว่าง = quick, `full` = ตรวจเชิงเนื้อหาด้วย)

## 1. ตรวจเชิงโครงสร้าง (ทุกโหมด)
```bash
python3 scripts/lint.py
```
- **error** (ลิงก์เสีย ไม่มี frontmatter key ขาด slug ซ้ำ): แก้ทุกข้อ ลิงก์เสียให้ชี้ไปหน้าที่ถูก ถ้าไม่มีหน้าที่ถูก ให้ถามผู้ใช้ว่าจะสร้างหน้าหรือเอาลิงก์ออก
- **คำเตือน**: แก้ที่ชัดเจน (หน้ากำพร้า → เพิ่มลิงก์เข้าจากหน้าที่เกี่ยวข้อง • ลิงก์ออก < 2 → เพิ่ม `## ความเชื่อมโยง` • title ≠ H1 → ทำให้ตรงกัน)
- คำเตือนที่รู้อยู่แล้วว่าเป็น false positive: หน้า gap ที่กล่าวถึงป้าย [ข้อกำหนด] ในข้อแนะนำ [วิเคราะห์] และ [[evidence-levels]] ไม่ต้องแก้

## 2. ตรวจเชิงเนื้อหา (โหมด `full`)
อ่านแล้วเทียบ อย่าเดา:
1. **ตัวเลขขัดกัน**: เทียบ [[key-numbers]] กับหน้าที่มีตัวเลขเดียวกัน (หน่วยกิต 120/30/45 จำนวนการประเมิน PO กำหนดเวลา ค่าธรรมเนียม ระยะเวลารับรอง) ใช้ `grep -rn "<ตัวเลข>" wiki/`
2. **ป้ายกำกับผิด**: [ข้อกำหนด] ที่ไม่มีเลขหน้า • ข้อความ "ควร/พึง/should" ที่ติดป้าย [ข้อกำหนด] • ข้อความที่ไม่มีคำบังคับแต่ติด [ข้อกำหนด]
3. **การรั่วข้ามชั้น**: ข้อมูลหรือตัวอย่างของหลักสูตร/สาขาใดสาขาหนึ่งในหน้าแกนกลาง (สคริปต์ตรวจลิงก์และป้าย [หลักสูตร] ให้แล้ว ให้อ่านหาถ้อยคำเช่น "หลักสูตรเรา" ด้วย) • หน้าของหลักสูตรที่ไม่อยู่ในตาราง [[programs-overview]]
4. **gap ที่ปิดได้**: อ่าน `wiki/gaps/` ที่ `status: open` แล้วดูว่าแหล่งที่ ingest หลังวันที่ของ gap ตอบได้หรือยัง (ดู `wiki/log.md`)
5. **หน้าเก่า**: หน้าที่ `updated` เก่ากว่าการ ingest แหล่งที่อยู่ใน `sources:` ของหน้านั้น
6. **แนวคิดที่ควรมีหน้า**: คำที่ปรากฏ ≥ 5 หน้าแต่ไม่มีหน้าของตัวเองหรือไม่อยู่ใน `aliases` ของหน้าใด
7. **ความสอดคล้องข้ามหน้า**: PO ↔ TK (ตาราง TK ในหน้า PO ตรงกับรายการ PO ในหน้า TK) • เกณฑ์ ↔ ส่วนของ SER

## 3. แก้และรายงาน
- แก้เองเฉพาะที่ถูกต้องชัดเจน เรื่องที่ต้องตัดสินใจ (ข้อขัดแย้งของแหล่ง การรวม/แตกหน้า) ให้รายงานผู้ใช้ หรือเปิดหน้า gap
- หน้าที่แก้ ให้ปรับ `updated:` เป็นวันนี้
- รัน `python3 scripts/build_index.py && python3 scripts/build_graph.py && python3 scripts/lint.py --quiet`

## 4. บันทึกและ commit
ต่อท้าย `wiki/log.md`:
```
## [YYYY-MM-DD] lint | quick|full
- ผล: N หน้า ลิงก์ N error N คำเตือน N
- แก้: [[...]] (สิ่งที่แก้)
- ต้องให้มนุษย์ตัดสิน: ...
```
ถ้ามีไฟล์เปลี่ยน: `git add -A && git commit -m "lint: <สรุป>"`

## 5. รายงานผู้ใช้
ตัวเลขสรุป • สิ่งที่แก้แล้ว • สิ่งที่ต้องตัดสินใจ (เรียงตามความสำคัญ) • gap ที่น่าจะปิดได้
