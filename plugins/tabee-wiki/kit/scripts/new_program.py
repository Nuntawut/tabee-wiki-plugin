#!/usr/bin/env python3
"""Scaffold a program layer: wiki/programs/<code>/ + raw/programs/<code>/ from templates/program/.

Usage:
  python3 scripts/new_program.py --code ee --name-th "วิศวกรรมไฟฟ้า" --name-en "Electrical Engineering" \
      --field field-electrical-engineering [--institution "..."] [--accredited "..."] [--force]

Existing files are never overwritten unless --force. The program is added to the
table between the PROGRAMS markers in wiki/programs/programs-overview.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date

from wikilib import ROOT, WIKI

TEMPLATES = ROOT / "templates" / "program"
OVERVIEW = WIKI / "programs" / "programs-overview.md"
START, END = "<!-- PROGRAMS:START -->", "<!-- PROGRAMS:END -->"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, help="short lowercase code, e.g. ee, sut-cpe")
    ap.add_argument("--name-th", required=True)
    ap.add_argument("--name-en", default="ยังไม่ระบุ")
    ap.add_argument("--field", default="fields-overview", help="slug of the field page in wiki/fields/")
    ap.add_argument("--institution", default="ยังไม่ระบุ")
    ap.add_argument("--accredited", default="ยังไม่ยืนยัน (ตรวจจากรายชื่อใน accredited-programs)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--relink", action="store_true", help="program exists: only switch its field page to --field")
    a = ap.parse_args()

    code = a.code.strip().lower()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", code):
        sys.exit("code must be lowercase letters/digits separated by '-'")
    if not (WIKI / "fields" / f"{a.field}.md").exists():
        print(f"warning: wiki/fields/{a.field}.md does not exist yet — create it or pass another --field")

    values = {
        "{{code}}": code, "{{CODE}}": code.upper(), "{{name_th}}": a.name_th, "{{name_en}}": a.name_en,
        "{{field}}": a.field, "{{institution}}": a.institution, "{{accredited}}": a.accredited,
        "{{date}}": date.today().isoformat(),
    }
    pdir = WIKI / "programs" / code
    if a.relink:
        ov = OVERVIEW.read_text(encoding="utf-8")
        m = re.search(rf"^\| `{re.escape(code)}` \|[^|]*\|[^|]*\| \[\[([^\]]+)\]\] \|", ov, flags=re.M)
        if not m:
            sys.exit(f"program '{code}' is not registered in programs-overview")
        old = m.group(1)
        targets = [OVERVIEW] + sorted(pdir.glob("*.md"))
        n = 0
        for f in targets:
            t = f.read_text(encoding="utf-8")
            if f == OVERVIEW:
                new = "\n".join(l.replace(f"[[{old}]]", f"[[{a.field}]]") if l.startswith(f"| `{code}` |") else l for l in t.split("\n"))
            else:
                new = t.replace(f"[[{old}]]", f"[[{a.field}]]")
            if new != t:
                f.write_text(new, encoding="utf-8"); n += 1
        print(f"relinked {code}: [[{old}]] → [[{a.field}]] in {n} file(s)")
        return 0
    pdir.mkdir(parents=True, exist_ok=True)
    raw = ROOT / "raw" / "programs" / code
    raw.mkdir(parents=True, exist_ok=True)
    (raw / ".gitkeep").touch()

    for tpl in sorted(TEMPLATES.glob("*.md")):
        out = pdir / f"{code}-{tpl.stem}.md"
        if out.exists() and not a.force:
            print(f"skip   {out.relative_to(ROOT)} (exists)")
            continue
        text = tpl.read_text(encoding="utf-8")
        for k, v in values.items():
            text = text.replace(k, v)
        out.write_text(text, encoding="utf-8")
        print(f"wrote  {out.relative_to(ROOT)}")

    # register in programs-overview
    ov = OVERVIEW.read_text(encoding="utf-8")
    row = (f"| `{code}` | {a.name_th} | {a.institution} | [[{a.field}]] | "
           f"[[{code}-profile]] | [[{code}-readiness]] |")
    pre, rest = ov.split(START, 1)
    block, post = rest.split(END, 1)
    lines = [l for l in block.strip("\n").splitlines() if l.strip()]
    lines = [l for l in lines if not l.startswith(f"| `{code}` |")]
    header, body = lines[:2], lines[2:]
    body = sorted(body + [row])
    OVERVIEW.write_text(pre + START + "\n" + "\n".join(header + body) + "\n" + END + post, encoding="utf-8")
    print(f"listed {code} in {OVERVIEW.relative_to(ROOT)}")
    print(f"raw folder: {raw.relative_to(ROOT)}/  — put program documents here, then /ingest")
    return 0


if __name__ == "__main__":
    sys.exit(main())
