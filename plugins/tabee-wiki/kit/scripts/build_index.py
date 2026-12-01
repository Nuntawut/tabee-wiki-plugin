#!/usr/bin/env python3
"""Regenerate wiki/index.md from page frontmatter. Usage: python3 scripts/build_index.py

Only the block between the AUTO-INDEX markers is rewritten, so hand-written
text above it (start-here guide) is preserved.
"""
from __future__ import annotations

from datetime import date

from wikilib import WIKI, load_pages, summary_line

START, END = "<!-- AUTO-INDEX:START -->", "<!-- AUTO-INDEX:END -->"

SECTIONS = [
    ("topics", "ภาพรวม (topics)"),
    ("criteria", "เกณฑ์การรับรอง (criteria)"),
    ("outcomes", "ผลลัพธ์การศึกษาและแบบความรู้ (outcomes)"),
    ("process", "กระบวนการรับรอง (process)"),
    ("evidence", "SER และหลักฐาน (evidence)"),
    ("terms", "คำศัพท์ (terms)"),
    ("analyses", "งานวิเคราะห์ที่บันทึกไว้ (analyses)"),
    ("fields", "สาขาวิศวกรรม (fields)"),
    ("programs", "หลักสูตร (programs)"),
    ("gaps", "ช่องว่างและคำถามค้าง (gaps)"),
    ("sources", "แหล่งข้อมูล (sources)"),
]


def sort_key(p):
    s = p.slug
    # keep po-01..po-11, tk-1..tk-9, g-01..g-21 in natural order after other pages
    head, _, tail = s.rpartition("-")
    return (tail.isdigit(), head, int(tail) if tail.isdigit() else 0, s)


def render(pages) -> str:
    lines = [START, "", f"_สร้างอัตโนมัติด้วย `scripts/build_index.py` เมื่อ {date.today().isoformat()} — {len(pages)} หน้า_", ""]
    by_folder: dict[str, list] = {}
    for p in pages:
        if p.slug in ("index", "log"):
            continue
        by_folder.setdefault(p.folder, []).append(p)
    for folder, heading in SECTIONS:
        items = sorted(by_folder.pop(folder, []), key=sort_key)
        if not items:
            continue
        lines += [f"## {heading}", "", "| หน้า | สรุป | ความแน่นอน |", "|---|---|---|"]
        for p in items:
            title = p.meta.get("title", p.slug).replace("|", "\\|")
            extra = p.meta.get("confidence", "")
            if p.meta.get("type") == "gap" and p.meta.get("priority"):
                extra = f"{p.meta.get('priority', '')} · {p.meta.get('status', '')}"
            summ = summary_line(p).replace("|", "\\|")
            lines.append(f"| [[{p.slug}\\|{title}]] | {summ} | {extra} |")
        lines.append("")
    for folder, items in by_folder.items():  # anything unexpected
        lines += [f"## {folder or '(root)'}", ""] + [f"- [[{p.slug}]]" for p in items] + [""]
    lines.append(END)
    return "\n".join(lines)


def main() -> None:
    index = WIKI / "index.md"
    text = index.read_text(encoding="utf-8")
    block = render(load_pages())
    if START in text and END in text:
        pre, rest = text.split(START, 1)
        post = rest.split(END, 1)[1]
        text = pre + block + post
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    index.write_text(text, encoding="utf-8")
    print(f"wrote {index}")


if __name__ == "__main__":
    main()
