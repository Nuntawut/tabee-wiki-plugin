# TABEE Wiki — Claude Code plugin

ผู้ช่วยเตรียมรับรองมาตรฐาน **TABEE** (Thailand Accreditation Board for Engineering Education) สำหรับหลักสูตรวิศวกรรมศาสตรบัณฑิตทุกสาขา ทำงานแบบ **LLM Wiki** ตามแนวคิดของ Andrej Karpathy: Claude อ่านเอกสารแล้วเขียนและดูแล wiki เป็นไฟล์ markdown ที่สะสมความรู้ไว้ ทุกข้อความมีป้ายกำกับ (ต้อง / ควร / วิเคราะห์ …) และเลขหน้าอ้างอิงเอกสารสภาวิศวกร เปิดอ่านด้วย Obsidian ได้

## ได้อะไรเมื่อติดตั้ง

- **ความรู้ TABEE พร้อมใช้ ~120 หน้า**: เกณฑ์ 8 ข้อ, PO 11 ข้อ, TK 9 ข้อ, การประเมิน PO, Capstone, กระบวนการรับรองและกำหนดเวลา, ผลการรับรอง, โครงสร้าง SER และหลักฐานรายเกณฑ์, อภิธานศัพท์, ข้อมูลสาขาวิศวกรรมควบคุมและสาขาตามผนวก 5, รายชื่อหลักสูตรที่ TABEE รับรอง 43 รายการ
- **ตรวจกับต้นฉบับแล้ว**: ทุกเลขหน้าตรวจกับ PDF ของสภาวิศวกร D01–D11 ทั้งฉบับไทยและอังกฤษ (ธ.ค. 2569) ยึดฉบับไทยเป็นหลัก จุดที่เอกสารขัดกันบันทึกไว้เป็นหน้า "gap" 27 ข้อ พร้อมคำถามที่ควรยืนยันกับสภาวิศวกร
- **ชั้นหลักสูตร**: แต่ละหลักสูตรมีโฟลเดอร์ของตัวเอง (ข้อมูลหลักสูตร + ตารางความพร้อมรายเกณฑ์) แยกจากความรู้กลางที่ใช้ร่วมกัน ใช้หลายหลักสูตรใน wiki เดียวกันได้
- **Skill 6 ตัว**

| คำสั่ง | ทำอะไร |
|---|---|
| `/tabee-wiki:setup` | สร้าง wiki ใหม่ในโฟลเดอร์ ตั้ง git ดาวน์โหลด PDF (ถามก่อน) และเพิ่มหลักสูตรแรก |
| `/tabee-wiki:new-program <code> <ชื่อ>` | เพิ่มหลักสูตร เช่น `/tabee-wiki:new-program ee วิศวกรรมไฟฟ้า` |
| `/tabee-wiki:ingest <ไฟล์>` | อ่านเอกสาร (PDF, มคอ., รายงานการประชุม, ผลประเมิน PO) แล้วอัปเดตทุกหน้าที่เกี่ยวข้อง |
| `/tabee-wiki:ask-wiki <คำถาม>` | ถาม-ตอบพร้อมแหล่งอ้าง บันทึกคำตอบที่ใช้ซ้ำได้เป็นหน้าใหม่ |
| `/tabee-wiki:lint-wiki [full]` | ตรวจลิงก์เสีย ป้ายผิด ข้อมูลขัดกัน และการปนข้อมูลข้ามหลักสูตร |
| `/tabee-wiki:update` | รับความรู้กลาง (แกนกลางและชั้นสาขา) รุ่นใหม่จาก plugin โดยไม่ทับหน้าของหลักสูตรหรือสิ่งที่แก้เอง |

## ติดตั้ง

ต้องมี [Claude Code](https://claude.com/claude-code), `python3` (3.9+) และ `git` • ถ้าจะให้ Claude อ่าน PDF แล้วเครื่องไม่มี `pdftoppm` ให้ติดตั้ง `python3 -m pip install pymupdf`

```
/plugin marketplace add <owner>/<repo>
/plugin install tabee-wiki@tabee-tools
```

แทน `<owner>/<repo>` ด้วยที่อยู่ GitHub ของ repo นี้ ถ้า repo เป็น private ผู้ติดตั้งต้องมีสิทธิ์อ่านและล็อกอิน git ในเครื่องไว้ (เช่น `gh auth login`)

ทดสอบจากเครื่องโดยไม่ผ่าน GitHub: `/plugin marketplace add ./path/to/tabee-wiki-plugin`

## เริ่มใช้

1. สร้างโฟลเดอร์ว่าง เปิด Claude Code ในโฟลเดอร์นั้น แล้วพิมพ์ `/tabee-wiki:setup`
2. เปิด session ใหม่ในโฟลเดอร์เดิม (เพื่อให้ Claude โหลดกติกาใน `CLAUDE.md`)
3. วางเอกสารของหลักสูตรใน `raw/programs/<code>/` แล้วใช้ `/tabee-wiki:ingest` ทีละไฟล์
4. ถามได้เลย เช่น `/tabee-wiki:ask-wiki เกณฑ์ข้อ 4 ต้องเตรียมหลักฐานอะไร`
5. เปิดโฟลเดอร์เป็น vault ใน Obsidian เพื่ออ่านและดูกราฟ

โครงสร้าง wiki ที่ได้

```
CLAUDE.md            กติกาของ wiki (Claude อ่านทุก session)
raw/                 เอกสารดิบ ห้ามแก้: pdf/ (ของสภาวิศวกร) web/ programs/<code>/ (ของหลักสูตร)
wiki/                เขียนโดย Claude
  criteria/ outcomes/ process/ evidence/ terms/ gaps/ topics/ sources/   ← แกนกลาง ใช้ทุกหลักสูตร
  fields/            ← ข้อมูลเฉพาะสาขา
  programs/<code>/   ← ข้อมูลของแต่ละหลักสูตร
scripts/             lint, สร้างสารบัญ, กราฟ, เพิ่มหลักสูตร, ดาวน์โหลด PDF, อัปเดต kit
```

## ข้อควรทราบ

- **ไม่ใช่เอกสารทางการ** ของสภาวิศวกร wiki เป็นการถอดความพร้อมเลขหน้า ก่อนอ้างอิงใน SER ให้เปิดต้นฉบับตามเลขหน้าเสมอ และตรวจหน้า gap ของเรื่องนั้น
- **PDF ของสภาวิศวกรไม่ได้แนบมากับ plugin** สคริปต์ดาวน์โหลดจากเว็บไซต์สภาวิศวกรโดยตรงพร้อมตรวจ checksum
- **เอกสารของหลักสูตรไม่ถูกเก็บใน git** โฟลเดอร์ `raw/programs/` อยู่ใน `.gitignore` เพราะอาจมีข้อมูลส่วนบุคคล ให้สำรองเอง ส่วนหน้า wiki ของหลักสูตร (`wiki/programs/`) อยู่ใน git และถูกกำหนดให้เก็บเฉพาะผลรวม ไม่เก็บชื่อหรือคะแนนรายบุคคล ถ้า push ขึ้น GitHub ก็ยังควรตั้ง repo เป็น private
- **คำสั่งที่ skill รันได้โดยไม่ถามซ้ำ** ระหว่างที่ skill ทำงาน: สคริปต์ของ wiki (`scripts/lint.py`, `build_index.py`, `build_graph.py`, `new_program.py`, `kit_update.py`), `git status/log/add/commit` และการคัดลอก kit ตอน setup คำสั่งอื่น รวมถึงการดาวน์โหลด PDF ยังถามตามปกติ
- **ยังไม่ได้ทดสอบบน Windows** คำสั่งใช้ `python3` ถ้าเครื่องมีแต่ `python` skill จะสลับให้
- เอกสารบางฉบับมีข้อความขัดกัน (เช่น เงื่อนไขผลการรับรอง กำหนดส่ง Course Portfolio) ดู `wiki/gaps/open-questions.md`

## สำหรับผู้ดูแล plugin

ความรู้ใน `plugins/tabee-wiki/kit/` และ skill 4 ตัว (ingest, ask-wiki, lint-wiki, new-program) สร้างจาก wiki ต้นฉบับด้วยสคริปต์ export ซึ่งตัดโฟลเดอร์หลักสูตรออก ล้าง log สร้างสารบัญใหม่ lint และตรวจข้อมูลส่วนตัวก่อนส่งออก อย่าแก้ไฟล์เหล่านี้ใน repo นี้โดยตรง ให้แก้ที่ wiki ต้นฉบับแล้ว export ใหม่ ส่วน `setup` และ `update` แก้ใน repo นี้

```bash
python3 scripts/export_kit.py --dest <repo>/plugins/tabee-wiki/kit --skills-dest <repo>/plugins/tabee-wiki/skills --version 1.0.1   # รันใน wiki ต้นฉบับ
```

จากนั้นแก้ `version` ใน `plugins/tabee-wiki/.claude-plugin/plugin.json` ให้ตรงกัน (ถ้าไม่เปลี่ยน ผู้ใช้จะไม่ได้รับอัปเดต) ตรวจด้วย `claude plugin validate ./plugins/tabee-wiki` แล้ว commit และ push ผู้ใช้อัปเดตด้วย `/plugin marketplace update tabee-tools` แล้ว `/tabee-wiki:update` ในแต่ละ wiki

## License

MIT — ดู `LICENSE` (ไม่ครอบคลุมเอกสารของสภาวิศวกรซึ่งเป็นลิขสิทธิ์ของสภาวิศวกร)
