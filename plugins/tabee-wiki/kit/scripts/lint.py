#!/usr/bin/env python3
"""Lint the TABEE-CPE wiki. Usage: python3 scripts/lint.py [--quiet]

Errors (exit 1): missing frontmatter, missing required keys, broken links,
duplicate slugs. Warnings: orphans, <2 outgoing links, empty sources,
[ข้อกำหนด] without a citation in its section, title/H1 mismatch.
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict

from wikilib import CITE_RE, HEADING_RE, WIKI, load_pages

REQUIRED = ("title", "type", "sources", "updated")
NO_SOURCES_OK = {"index", "log"}
NO_INBOUND_OK = {"index", "log"}
# pages that explain the [หลักสูตร] label itself (not program facts)
LABEL_DOC_OK = {"confidence-levels", "source-hierarchy"}
# CLAUDE.md §3.5 — variants that should not appear in page bodies
NONSTANDARD = ["รายงานการประเมินตนเอง", "ปัญหาวิศวกรรมที่ซับซ้อน", "รับรองอย่างมีเงื่อนไข", "ผู้มีส่วนได้เสีย",
               "สาขาควบคุม", "รูปแบบความรู้", "หลักสูตรเรา", "Exit meeting", "Knowledge profile", "Course portfolio", "ปฎิ"]
TERM_DOC_OK = {"terminology-mapping", "glossary", "log", "index"}  # pages that discuss or quote the variants
# CLAUDE.md §4.4 — things that look like personal data
PII = [(re.compile(r"(?<![\d.])\d{13}(?![\d.])"), "13-digit number"),
       (re.compile(r"[\w.+-]+@(?!coe\.or\.th)[\w-]+(?:\.[\w-]+)+"), "e-mail address")]
ALLOWED = {"confidence": {"high", "medium", "low"}, "priority": {"high", "medium", "low"},
           "status": {"open", "partly", "resolved"}}


def main() -> int:
    quiet = "--quiet" in sys.argv
    pages = load_pages()
    slugs = Counter(p.slug for p in pages)
    by_slug = {p.slug: p for p in pages}
    errors: list[str] = []
    warns: dict[str, list[str]] = defaultdict(list)
    inbound: Counter = Counter()

    program_pages = {p.slug for p in pages if p.folder == "programs" and p.slug != "programs-overview"}

    for slug, n in slugs.items():
        if n > 1:
            errors.append(f"duplicate slug '{slug}' ({n} files)")

    for p in pages:
        rel = p.path.relative_to(WIKI)
        if not p.has_frontmatter:
            errors.append(f"{rel}: no frontmatter")
            continue
        for k in REQUIRED:
            if k not in p.meta:
                errors.append(f"{rel}: missing '{k}'")
        ptype = p.meta.get("type", "")
        if not p.meta.get("sources") and ptype not in NO_SOURCES_OK and p.folder != "programs":
            warns["empty sources"].append(str(rel))

        # layer separation: core pages must not depend on one particular program
        if p.folder not in ("programs", ""):
            leaks = sorted({t for t in p.links if t in program_pages})
            if leaks:
                warns["core/field page links to a specific program"].append(f"{rel}: {', '.join(leaks)}")
            if "[หลักสูตร]" in p.body and p.folder not in ("fields",) and p.slug not in LABEL_DOC_OK:
                warns["[หลักสูตร] label outside programs/"].append(str(rel))
        elif p.folder == "programs" and p.slug != "programs-overview":
            code = p.meta.get("program", "")
            if not code or not p.slug.startswith(f"{code}-"):
                warns["program page without matching 'program:' / slug prefix"].append(str(rel))

        h1 = next((l[2:].strip() for l in p.body.splitlines() if l.startswith("# ")), None)
        if h1 is None:
            warns["no H1"].append(str(rel))
        elif p.meta.get("title") and h1 != p.meta["title"]:
            warns["title != H1"].append(f"{rel}: '{p.meta['title']}' vs '{h1}'")

        out = set()
        for target in p.links:
            if target not in by_slug:
                errors.append(f"{rel}: broken link [[{target}]]")
            elif target != p.slug:
                out.add(target)
                inbound[target] += 1
        if len(out) < 2 and ptype not in NO_SOURCES_OK:
            warns["< 2 outgoing links"].append(str(rel))

        for key, ok in ALLOWED.items():
            if key in p.meta and p.meta[key] not in ok:
                warns["frontmatter value not in schema"].append(f"{rel}: {key}: {p.meta[key]}")
        for n, line in enumerate(p.body.splitlines(), 1):
            for rx, what in PII:
                if "http" not in line and rx.search(line):
                    warns["possible personal data (CLAUDE.md 4.4)"].append(f"{rel}:{n}: {what}")
        if p.slug not in TERM_DOC_OK:
            for n, line in enumerate(p.body.splitlines(), 1):
                if "http" in line:
                    continue
                for term in NONSTANDARD:
                    if term in line:
                        warns["nonstandard term (CLAUDE.md 3.5)"].append(f"{rel}:{n}: {term}")

        # [ข้อกำหนด] must have a citation on its line or somewhere in its section
        section: list[str] = []
        for line in p.body.splitlines() + ["# END"]:
            if HEADING_RE.match(line):
                if any("[ข้อกำหนด]" in l for l in section) and not any(CITE_RE.search(l) for l in section):
                    warns["[ข้อกำหนด] section without citation"].append(f"{rel}: '{section[0][:60]}'")
                section = [line]
            else:
                section.append(line)

    for p in pages:
        if inbound[p.slug] == 0 and p.meta.get("type") not in NO_INBOUND_OK and p.slug not in NO_INBOUND_OK:
            warns["orphan (no inbound links)"].append(str(p.path.relative_to(WIKI)))

    types = Counter(p.meta.get("type", "?") for p in pages)
    print(f"pages: {len(pages)}  |  " + ", ".join(f"{t}={n}" for t, n in sorted(types.items())))
    print(f"links: {sum(inbound.values())} resolved")
    print(f"errors: {len(errors)}")
    for e in errors:
        print(f"  ERROR {e}")
    for kind, items in warns.items():
        print(f"warn: {kind}: {len(items)}")
        if not quiet:
            for i in items:
                print(f"  - {i}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
