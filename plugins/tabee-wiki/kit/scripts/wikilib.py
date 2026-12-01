"""Shared helpers for the TABEE-CPE wiki scripts (no third-party deps)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"

# [[slug]], [[slug#heading]], [[slug|text]], and [[slug\|text]] (escaped pipe inside tables)
LINK_RE = re.compile(r"\[\[([^\]|#\\]+)(?:#[^\]|\\]*)?(?:\\?\|[^\]]*)?\]\]")
CITE_RE = re.compile(r"`\[[A-Z][A-Z0-9]*[-\s′'][^`]*\]`|`\[(?:D\d\d|W\d\d|I\d\d)[^`]*\]`")
HEADING_RE = re.compile(r"^#{1,6}\s")


@dataclass
class Page:
    path: Path
    slug: str
    meta: dict = field(default_factory=dict)
    body: str = ""
    has_frontmatter: bool = False

    @property
    def folder(self) -> str:
        rel = self.path.relative_to(WIKI)
        return rel.parts[0] if len(rel.parts) > 1 else ""

    @property
    def links(self) -> list[str]:
        return [m.strip() for m in LINK_RE.findall(self.body)]


def _parse_value(raw: str):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [_unquote(x.strip()) for x in inner.split(",") if x.strip()]
    return _unquote(raw)


def _unquote(s: str) -> str:
    """Remove one pair of matching surrounding quotes only."""
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        return s[1:-1]
    return s


def parse(path: Path) -> Page:
    text = path.read_text(encoding="utf-8")
    page = Page(path=path, slug=path.stem)
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            page.has_frontmatter = True
            key = None
            for line in text[4:end].splitlines():
                stripped = line.strip()
                if key and stripped.startswith("- "):  # YAML block list item
                    if not isinstance(page.meta.get(key), list):
                        page.meta[key] = []
                    page.meta[key].append(stripped[2:].strip().strip("'\""))
                elif ":" in line and not line.startswith((" ", "-")):
                    k, v = line.split(":", 1)
                    key = k.strip()
                    if " #" in v and not v.strip().startswith("["):
                        v = v.split(" #")[0]
                    page.meta[key] = _parse_value(v)
            page.body = text[end + 4 :].lstrip("\n")
            return page
    page.body = text
    return page


def load_pages() -> list[Page]:
    return [parse(p) for p in sorted(WIKI.rglob("*.md"))]


def summary_line(page: Page, limit: int = 140) -> str:
    """First prose paragraph after the H1."""
    seen_h1 = False
    for line in page.body.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("# "):
            seen_h1 = True
            continue
        if not seen_h1:
            continue
        if s.startswith(("#", "|", ">", "```", "-", "*", "<")):
            if s.startswith("#"):
                break
            continue
        s = LINK_RE.sub(lambda m: m.group(0).split("|")[-1].strip("[]") if "|" in m.group(0) else m.group(1), s)
        s = re.sub(r"\*\*|`", "", s)
        return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"
    return ""
