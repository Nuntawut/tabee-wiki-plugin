---
name: ask-wiki
description: Answer a question about TABEE accreditation, an engineering field, or a specific program from the TABEE wiki, with labels and citations, and optionally save reusable answers (SER drafts, checklists, auditor questions, comparison tables) as new wiki pages. Use for any question about TABEE criteria, PO/TK, SER, evidence, process, timelines, or program readiness.
argument-hint: "<คำถาม>  — e.g. เกณฑ์ข้อ 4 ต้องมีหลักฐานอะไรบ้าง"
---

# /tabee-wiki:ask-wiki — ถาม wiki

> ใช้ในโฟลเดอร์ของ TABEE wiki (มี `CLAUDE.md` และ `wiki/`) ถ้าโฟลเดอร์ปัจจุบันไม่ใช่ ให้บอกผู้ใช้เปิด session ในโฟลเดอร์ wiki หรือสร้าง wiki ใหม่ก่อน (plugin: `/tabee-wiki:tabee-init`) แล้วหยุด

ทำตาม `CLAUDE.md` ข้อ 6.2 คำถาม: **$ARGUMENTS**

## 1. หาหน้าที่เกี่ยวข้อง
1. อ่าน `wiki/index.md` (ตารางสรุปทุกหน้า)
2. ค้นเพิ่มด้วยคำในคำถามและคำพ้อง: `grep -rli "<คำ>" wiki/` — ทุกหน้ามี `aliases` ทั้งไทย อังกฤษ และตัวย่อ (PO8, CQI, G-04 …)
3. อ่านหน้าที่เกี่ยวข้องทั้งหน้า และตามลิงก์ใน `## ความเชื่อมโยง` และ `## ประเด็นที่ยังไม่ชัด` อย่างน้อยหนึ่งชั้น
4. **ไม่ต้องอ่าน `raw/`** ถ้า wiki ตอบได้ ถ้าต้องเปิด `raw/` ให้บอกผู้ใช้ และแนะนำ `/tabee-wiki:ingest` เพื่อให้ความรู้นั้นเข้า wiki

## 2. ตอบ
- ตอบเป็นภาษาไทย ตรงคำถามก่อน แล้วค่อยรายละเอียด
- ทุกข้อเท็จจริงมีป้ายกำกับ (**[ข้อกำหนด]** **[คำแนะนำ]** **[แนวปฏิบัติที่ดี]** **[เว็บไซต์]** **[วิเคราะห์]** **[หลักสูตร]**) และรหัสอ้างอิงที่ยกมาจากหน้า wiki เช่น `` `[D01-TH น.58]` ``
- ระบุหน้า wiki ที่ใช้เป็นลิงก์ไฟล์ เช่น [c4-continuous-improvement](wiki/criteria/c4-continuous-improvement.md)
- ถ้าคำตอบแตะเรื่องที่มีหน้า gap เปิดอยู่ ให้บอกความไม่แน่นอนนั้นและลิงก์ gap
- ห้ามเติมตัวเลขหรือเงื่อนไขที่ wiki ไม่มี (ดู [[g-12]]) ถ้าไม่รู้ ให้บอกว่าไม่รู้
- คำถามเรื่องหลักสูตรใดหลักสูตรหนึ่ง: ต้องรู้ก่อนว่าหลักสูตรไหน (ดู [[programs-overview]] ถ้าไม่ชัดให้ถาม) ตอบจาก `wiki/programs/<code>/` ประกอบกับหน้าสาขาของหลักสูตรนั้น ถ้ายังไม่มีข้อมูล ให้บอกว่าต้อง ingest เอกสารใน `raw/programs/<code>/` ก่อน
- คำถามเรื่องสาขา (เช่น สาขาวิศวกรรมควบคุม การเทียบเคียง): ตอบจาก `wiki/fields/`

## 3. บันทึกคำตอบที่ใช้ซ้ำได้
ถ้าคำตอบเป็นงานที่จะใช้อีก (ร่าง SER ตารางเทียบ เช็กลิสต์ แผนประเมิน คำถามที่ผู้ตรวจน่าจะถาม สรุปสำหรับที่ประชุม) ให้**ถามผู้ใช้หนึ่งครั้ง**ว่าจะบันทึกเป็นหน้าหรือไม่ ถ้าใช่:
1. ถ้าใช้ได้กับทุกหลักสูตร สร้าง `wiki/analyses/<slug>.md` • ถ้าเฉพาะหลักสูตร สร้าง `wiki/programs/<code>/<code>-<slug>.md` พร้อม `program: <code>` (type `program`)
2. frontmatter: `type: analysis` • `question:` คำถามเดิม • `sources:` รวมรหัสจากหน้าที่ใช้ • `confidence:` ต่ำสุดของหน้าที่ใช้ • `updated:` วันนี้
3. ใส่ `## ที่มา` ลิงก์ทุกหน้า wiki ที่ใช้ตอบ และเพิ่มลิงก์กลับจากหน้าหลักที่เกี่ยวข้องอย่างน้อย 1 หน้า (ใน `## ความเชื่อมโยง`) เพื่อไม่ให้เป็นหน้ากำพร้า
4. รัน `python3 scripts/build_index.py && python3 scripts/build_graph.py && python3 scripts/lint.py --quiet` แก้ error
5. ต่อท้าย `wiki/log.md` ประเภท `query` แล้ว `git add -A && git commit -m "query: <หัวข้อ>"`

## 4. ถ้า wiki ตอบไม่ได้
บอกตรง ๆ ว่าขาดอะไร แล้วเสนอ (ก) เปิดหน้า gap ใหม่ หรือ (ข) แหล่งที่ควร ingest เพื่อตอบได้
