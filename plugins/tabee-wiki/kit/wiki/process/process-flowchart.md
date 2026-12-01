---
title: แผนภาพลำดับงานการรับรอง
type: process
aliases: [Process Flowchart, แผนภาพกระบวนการรับรอง, Accreditation Flow]
tags: [process]
sources: [D01-TH น.26–27, D01-EN pp.21–22, D01-TH น.30–32, D01-TH น.33]
confidence: high
updated: 2026-12-01
---

# แผนภาพลำดับงานการรับรอง

หน้านี้แสดงลำดับงานของการรับรองหนึ่งรอบเป็นแผนภาพ ตั้งแต่สถาบันเตรียม SER จนถึงผลการรับรอง 5 ประเภท แผนภาพนี้สรุปจากตารางกำหนดเวลาใน [[annual-timeline]] และผลการรับรองใน [[accreditation-outcomes]] ใต้แผนภาพมีตารางบอกว่าแต่ละกล่องมีรายละเอียดอยู่หน้าใด

```mermaid
flowchart TD
    A[สถาบันเตรียม SER และหลักฐาน] --> B[ยื่นคำขอและ SER ผ่านระบบออนไลน์<br/>สัปดาห์ที่ 1 พ.ค.]
    B --> C{คณะทำงานกลั่นกรอง<br/>ตรวจรูปแบบและความครบถ้วน}
    C -- ไม่ผ่าน --> C1[ปฏิเสธการสมัคร<br/>ยื่นใหม่ปีถัดไป]
    C -- ผ่าน --> D[ตอบรับ ชำระค่าคำขอ<br/>แต่งตั้งคณะผู้ตรวจ ก.ค.]
    D --> E[ตรวจเอกสาร ขอคำชี้แจงและเอกสารเพิ่ม<br/>ส.ค.–ต.ค.]
    E --> F[ชำระค่าตรวจประเมิน<br/>ตรวจเยี่ยม 2 วัน พ.ย.–ธ.ค.]
    F --> G[Exit Meeting<br/>Fact finding report และคำชี้แจง]
    G --> H[รายงานผลการตรวจรับรอง ก.พ.]
    H --> I[คณะทำงานกลั่นกรองตรวจทาน มี.ค.]
    I --> J[Decision Meeting ลงคะแนนลับ มี.ค.]
    J --> K[TABEE เห็นชอบ เม.ย.]
    K --> L[คณะกรรมการสภาวิศวกรอนุมัติ<br/>แจ้งผล พ.ค.]
    L --> M{ผลการรับรอง}
    M --> M1[รับรอง 6 ปี<br/>Interim Report ปีที่ 3]
    M --> M2[รับรองแบบมีเงื่อนไข ≤ 3 ปี<br/>ส่งรายงานผลการปรับปรุง]
    M --> M3[รับรองชั่วคราว ≤ 3 ปี<br/>หลักสูตรใหม่]
    M --> M4[รอผลการปรับปรุงแก้ไข 1 ปี<br/>ตรวจซ้ำ]
    M --> M5[ไม่รับรอง / ยกเลิก<br/>อุทธรณ์ได้ใน 30 วัน]
```

## กล่องในแผนภาพกับหน้ารายละเอียด

| กล่อง | ขั้นตอน | ลำดับใน [[annual-timeline]] | หน้ารายละเอียด |
|---|---|---|---|
| A | สถาบันเตรียม SER และหลักฐาน | ก่อนลำดับ 1 | [[pre-application]], [[ser-structure]], [[course-portfolio]], [[lab-portfolio]] |
| B | ยื่นคำขอและ SER ผ่านระบบออนไลน์ | 1 | [[application-submission]] |
| C | คณะทำงานกลั่นกรองตรวจรูปแบบและความครบถ้วน (Initial Review) | 2 | [[application-submission]], [[reporting-and-decision]] (ระดับที่ 1 ของการตรวจสอบความสม่ำเสมอ) |
| C1 | ปฏิเสธการสมัคร ยื่นใหม่ปีถัดไป | — | [[application-submission]] (P5-3) |
| D | ตอบรับ ชำระค่าคำขอ แต่งตั้งคณะผู้ตรวจ | 3–4 | [[fees]], [[actors-and-roles]] |
| E | ตรวจเอกสาร ขอคำชี้แจงและเอกสารเพิ่ม | 5–7 | [[document-review]], [[evidence-criteria-map]] |
| F | ชำระค่าตรวจประเมิน ตรวจเยี่ยม 2 วัน | 8–10 | [[fees]], [[program-visit]], [[visit-schedule-example]], [[visit-day-evidence]] |
| G | Exit Meeting, Fact finding report และคำชี้แจง | 10–12 | [[program-visit]] (Exit Meeting), [[reporting-and-decision]], [[post-accreditation]] |
| H | รายงานผลการตรวจรับรอง | 13 | [[reporting-and-decision]] |
| I | คณะทำงานกลั่นกรองตรวจทาน | 14 | [[reporting-and-decision]] |
| J | Decision Meeting ลงคะแนนลับ | 15 | [[reporting-and-decision]] |
| K | TABEE เห็นชอบ | 16 | [[reporting-and-decision]], [[actors-and-roles]] |
| L | คณะกรรมการสภาวิศวกรอนุมัติ แจ้งผล | 17–18 | [[reporting-and-decision]] |
| M | ผลการรับรอง | — | [[accreditation-outcomes]] |
| M1 | รับรอง 6 ปี, Interim Report ปีที่ 3 | — | [[accreditation-outcomes]], [[post-accreditation]] |
| M2 | รับรองแบบมีเงื่อนไข ≤ 3 ปี | — | [[accreditation-outcomes]], [[post-accreditation]] |
| M3 | รับรองชั่วคราว ≤ 3 ปี (หลักสูตรใหม่) | — | [[accreditation-outcomes]] |
| M4 | รอผลการปรับปรุงแก้ไข 1 ปี ตรวจซ้ำ | — | [[accreditation-outcomes]], [[visit-schedule-example]] (กำหนดการ 1 วัน) |
| M5 | ไม่รับรอง / ยกเลิก อุทธรณ์ได้ใน 30 วัน | — | [[accreditation-outcomes]], [[appeal]] |

## ความเชื่อมโยง
- [[annual-timeline]] — ตาราง 18 ลำดับพร้อมผู้ดำเนินการและกำหนดเวลา ซึ่งเป็นที่มาของแผนภาพ
- [[process-principles]] — หลักการและกระบวนงาน 3 ส่วน (ตรวจเอกสาร ตรวจเยี่ยม รายงานผล)
- [[accreditation-outcomes]] — รายละเอียดผลการรับรองทั้ง 5 ประเภท
- [[obe-logic]] — แผนภาพอีกชุดหนึ่ง ซึ่งแสดงตรรกะ OBE ที่ผู้ตรวจใช้ประเมิน
- [[criteria-process-evidence-map]] — เกณฑ์แต่ละข้อถูกตรวจที่ขั้นใดของกระบวนการ

## ประเด็นที่ยังไม่ชัด
- [[g-03]] — กล่อง B: ช่องทางยื่นคำขอใน D01-EN ฉบับแปลยังเป็นอีเมล
- [[g-07]] — กำหนดการของรอบปีที่จะยื่นจริงยังไม่ประกาศ และกำหนดชำระค่าตรวจประเมินไม่ตรงกัน
