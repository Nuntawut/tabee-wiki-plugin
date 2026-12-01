#!/usr/bin/env python3
"""Update the shared TABEE knowledge (core + fields pages, scripts, templates, schema) in this
wiki from a newer kit, without touching program pages or the user's own edits.

Usage: python3 <kit>/scripts/kit_update.py --kit <kit> --project <wiki folder> [--dry-run]

Rules per file in the kit manifest:
  * not in project            → copy (new page/script)
  * identical to kit          → nothing to do
  * unchanged since install   → overwrite with the kit version
  * edited locally, kit same  → keep yours
  * edited locally AND in kit → keep yours, write the kit version next to it as <file>.kit-new
Never touched: wiki/programs/<code>/, wiki/log.md (an entry is appended), raw/ documents of programs.
The baseline (hashes at install/update) lives in .tabee-kit/manifest.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # overridden by --project
SKIP = {"wiki/log.md", "wiki/index.md", "wiki/programs/programs-overview.md"}
# settings the user or Obsidian rewrites — never raise a conflict for these
LOCAL_CONFIG = (".obsidian/", ".gitignore")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--project", default=None, help="wiki folder to update (default: parent of this script)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    global ROOT
    if a.project:
        ROOT = Path(a.project).expanduser().resolve()
    BASELINE = ROOT / ".tabee-kit" / "manifest.json"
    if not (ROOT / "CLAUDE.md").exists() or not (ROOT / "wiki").is_dir():
        sys.exit(f"{ROOT} is not a TABEE wiki (no CLAUDE.md / wiki/)")
    kit = Path(a.kit).expanduser().resolve()
    kit_manifest = json.loads((kit / ".tabee-kit" / "manifest.json").read_text())
    base = json.loads(BASELINE.read_text()) if BASELINE.exists() else {"version": "?", "files": {}}
    if kit_manifest["version"] == base.get("version"):
        print(f"already at kit version {base['version']}")
    new_base = dict(base.get("files", {}))
    report = {"new": [], "updated": [], "conflict": [], "kept": [], "same": [], "skipped": []}

    for rel, ksha in sorted(kit_manifest["files"].items()):
        if rel in SKIP or rel.startswith(".tabee-kit/"):
            report["skipped"].append(rel)
            continue
        src, dst = kit / rel, ROOT / rel
        if not dst.exists():
            report["new"].append(rel)
            if not a.dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            new_base[rel] = ksha
            continue
        psha, bsha = sha(dst), base.get("files", {}).get(rel)
        if psha == ksha:                      # already identical
            report["same"].append(rel)
            new_base[rel] = ksha
        elif psha == bsha:                    # untouched locally, kit changed → take kit
            report["updated"].append(rel)
            if not a.dry_run:
                shutil.copy2(src, dst)
            new_base[rel] = ksha
        elif ksha == bsha or rel.startswith(LOCAL_CONFIG):
            report["kept"].append(rel)        # edited locally, kit unchanged → keep yours
        else:                                 # both changed → let the user merge
            report["conflict"].append(rel)
            if not a.dry_run:
                shutil.copy2(src, dst.with_name(dst.name + ".kit-new"))
            new_base[rel] = ksha              # next update compares against this kit version

    removed = sorted(set(base.get("files", {})) - set(kit_manifest["files"]))
    for k in ("new", "updated", "conflict", "kept"):
        print(f"{k:9} {len(report[k])}")
        for r in report[k]:
            print(f"   {r}")
    print(f"same      {len(report['same'])}")
    print(f"removed   {len(removed)}  (no longer in kit; left in place, review manually)")
    for r in removed:
        print(f"   {r}")
    print("legend: kept = edited locally and unchanged in kit (yours is kept)")
    if a.dry_run:
        print("\n(dry run — nothing written)")
        return 0

    BASELINE.parent.mkdir(exist_ok=True)
    BASELINE.write_text(json.dumps({"version": kit_manifest["version"], "files": new_base}, indent=1, ensure_ascii=False))
    log = ROOT / "wiki" / "log.md"
    with log.open("a", encoding="utf-8") as f:
        f.write(f"\n## [{date.today().isoformat()}] schema | อัปเดตความรู้กลางจาก kit {base.get('version')} → {kit_manifest['version']}\n"
                f"- ใหม่ {len(report['new'])} • อัปเดต {len(report['updated'])} • ชนกับการแก้ในเครื่อง {len(report['conflict'])} (ไฟล์ `.kit-new`)\n")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_index.py")], check=False)
    if report["conflict"]:
        print("\nconflicts: compare each <file> with <file>.kit-new, merge, then delete the .kit-new file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
