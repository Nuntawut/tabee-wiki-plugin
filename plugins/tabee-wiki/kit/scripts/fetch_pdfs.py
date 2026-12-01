#!/usr/bin/env python3
"""Download the official TABEE PDFs listed in raw/pdf/README.md and verify sha256.

Usage: python3 scripts/fetch_pdfs.py            # list what is missing (no download)
       python3 scripts/fetch_pdfs.py --get      # download missing files (current versions, ~30 MB)
       python3 scripts/fetch_pdfs.py --get --all  # also older duplicate uploads used for comparison
       python3 scripts/fetch_pdfs.py --get D05-TH.pdf D05-EN.pdf
Rows in the registry table: | file | pages | `sha256-prefix` | url |
"""
from __future__ import annotations

import hashlib
import re
import sys
import urllib.parse
import urllib.request

from wikilib import ROOT

PDF_DIR = ROOT / "raw" / "pdf"
# older duplicate uploads — only fetched with --all
OPTIONAL = {"D01-TH-2568.pdf", "D07-20260327.pdf"}
ROW = re.compile(r"^\|\s*(\S+\.pdf)\s*\|\s*([^|]*)\|\s*`?([0-9a-f]{8,64})?`?\s*\|\s*(https?://\S+?)\s*\|\s*$")


def registry():
    for line in (PDF_DIR / "README.md").read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            yield m.group(1), (m.group(3) or ""), m.group(4)


def quote_url(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    query = urllib.parse.urlencode(urllib.parse.parse_qsl(parts.query), safe="/")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, urllib.parse.quote(parts.path), query, ""))


def main() -> int:
    get = "--get" in sys.argv
    only = {a for a in sys.argv[1:] if a.endswith(".pdf")}
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    missing = 0
    for name, sha, url in registry():
        if only and name not in only:
            continue
        if not only and name in OPTIONAL and "--all" not in sys.argv:
            continue
        dest = PDF_DIR / name
        if dest.exists() and (not sha or hashlib.sha256(dest.read_bytes()).hexdigest().startswith(sha)):
            print(f"ok      {name}")
            continue
        missing += 1
        if not get:
            print(f"missing {name}")
            continue
        try:
            req = urllib.request.Request(quote_url(url), headers={"User-Agent": "Mozilla/5.0 (tabee-wiki)"})
            data = urllib.request.urlopen(req, timeout=180).read()
            if data[:5] != b"%PDF-":
                raise ValueError("response is not a PDF")
            got = hashlib.sha256(data).hexdigest()
            if sha and not got.startswith(sha):
                print(f"WARN    {name}: sha256 {got[:16]} ≠ registry {sha} (the site may have replaced the file)")
            dest.write_bytes(data)
            print(f"saved   {name}  {len(data) / 1e6:.2f} MB")
        except Exception as e:  # keep going with the other files
            print(f"FAIL    {name}: {e}")
    if not get and missing:
        print(f"\n{missing} file(s) missing — run with --get to download")
    return 0


if __name__ == "__main__":
    sys.exit(main())
