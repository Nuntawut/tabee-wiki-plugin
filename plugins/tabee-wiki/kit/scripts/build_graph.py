#!/usr/bin/env python3
"""Build graph.html — an interactive, self-contained (offline) link graph of the wiki.

Usage: python3 scripts/build_graph.py   →  writes graph.html at the project root
"""
from __future__ import annotations

import json
from collections import Counter

from wikilib import ROOT, WIKI, load_pages, summary_line

SKIP = {"index", "log"}  # hub pages that link to everything would collapse the layout

GROUPS = [
    ("topics", "ภาพรวม"),
    ("criteria", "เกณฑ์"),
    ("outcomes", "PO / TK"),
    ("process", "กระบวนการ"),
    ("evidence", "หลักฐาน / SER"),
    ("terms", "คำศัพท์"),
    ("analyses", "งานวิเคราะห์"),
    ("fields", "สาขา"),
    ("programs", "หลักสูตร"),
    ("gaps", "ช่องว่าง"),
    ("sources", "แหล่งข้อมูล"),
]


def short_label(p) -> str:
    for a in p.meta.get("aliases") or []:
        if isinstance(a, str) and 0 < len(a) <= 14:
            return a
    t = p.meta.get("title", p.slug)
    return t if len(t) <= 18 else t[:17] + "…"


def main() -> None:
    pages = [p for p in load_pages() if p.slug not in SKIP]
    slugs = {p.slug for p in pages}
    edges: set[tuple[str, str]] = set()
    for p in pages:
        for t in p.links:
            if t in slugs and t != p.slug:
                edges.add(tuple(sorted((p.slug, t))))
    degree: Counter = Counter()
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1

    nodes = [
        {
            "id": p.slug,
            "label": short_label(p),
            "title": p.meta.get("title", p.slug),
            "group": p.folder,
            "type": p.meta.get("type", ""),
            "confidence": p.meta.get("confidence", ""),
            "priority": p.meta.get("priority", ""),
            "summary": summary_line(p, 260),
            "path": str(p.path.relative_to(ROOT)),
            "deg": degree[p.slug],
        }
        for p in pages
    ]
    data = {"nodes": nodes, "edges": sorted(edges), "groups": GROUPS}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "graph.html"
    out.write_text(TEMPLATE.replace("/*__DATA__*/null", payload), encoding="utf-8")
    print(f"wrote {out}  ({len(nodes)} nodes, {len(edges)} edges)")


TEMPLATE = r"""<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TABEE Wiki Graph</title>
<style>
:root {
  --bg: #f7f7f5; --panel: #ffffff; --text: #1d1d1b; --muted: #6b6b66;
  --line: rgba(60,60,55,0.13); --line-hi: rgba(40,40,35,0.55); --border: #e3e2dd;
  --g-topics:#2f6fdf; --g-criteria:#d0453a; --g-outcomes:#e08a1e; --g-process:#2a9d74;
  --g-evidence:#8a55c9; --g-terms:#7a7a72; --g-programs:#d6339b; --g-fields:#0f9488; --g-analyses:#4f5bd5; --g-gaps:#b8932a; --g-sources:#2a9bb8;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg:#141413; --panel:#1e1e1c; --text:#ecebe6; --muted:#9b9a93;
    --line: rgba(220,220,210,0.10); --line-hi: rgba(240,240,230,0.55); --border:#2e2e2b;
    --g-topics:#6b9bf0; --g-criteria:#ee6f64; --g-outcomes:#f0a646; --g-process:#4cc095;
    --g-evidence:#ad84e6; --g-terms:#a5a59c; --g-programs:#ee63b8; --g-fields:#3cc4b4; --g-analyses:#8a93f0; --g-gaps:#d8b44c; --g-sources:#4cc0dd;
  }
}
* { box-sizing: border-box; }
html, body { margin:0; height:100%; background:var(--bg); color:var(--text);
  font: 14px/1.45 -apple-system, BlinkMacSystemFont, "Sukhumvit Set", "Noto Sans Thai", "Segoe UI", sans-serif; }
#app { display:flex; height:100%; }
#stage { flex:1; position:relative; min-width:0; }
canvas { display:block; width:100%; height:100%; cursor:grab; }
canvas.dragging { cursor:grabbing; }
#side { width:340px; max-width:42vw; background:var(--panel); border-left:1px solid var(--border);
  display:flex; flex-direction:column; overflow:hidden; }
#side header { padding:14px 16px 10px; border-bottom:1px solid var(--border); }
#side h1 { font-size:15px; margin:0 0 8px; font-weight:650; }
#search { width:100%; padding:7px 10px; border:1px solid var(--border); border-radius:8px;
  background:var(--bg); color:var(--text); font:inherit; }
#legend { padding:10px 16px; border-bottom:1px solid var(--border); display:grid;
  grid-template-columns:1fr 1fr; gap:4px 10px; }
#legend label { display:flex; align-items:center; gap:7px; cursor:pointer; user-select:none; font-size:13px; }
#legend input { display:none; }
#legend .dot { width:11px; height:11px; border-radius:50%; flex:none; }
#legend label.off { color:var(--muted); }
#legend label.off .dot { opacity:.25; }
#legend .n { color:var(--muted); font-size:12px; margin-left:auto; }
#info { padding:14px 16px; overflow:auto; flex:1; }
#info .hint { color:var(--muted); }
#info h2 { font-size:16px; margin:0 0 6px; line-height:1.35; }
#info .meta { color:var(--muted); font-size:12px; margin-bottom:10px; display:flex; flex-wrap:wrap; gap:6px; }
#info .chip { border:1px solid var(--border); border-radius:99px; padding:1px 8px; }
#info p { margin:0 0 12px; }
#info code { font-size:12px; color:var(--muted); word-break:break-all; }
#info h3 { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); margin:14px 0 6px; }
#info ul { list-style:none; margin:0; padding:0; }
#info li { padding:3px 0; cursor:pointer; display:flex; gap:8px; align-items:baseline; }
#info li:hover { text-decoration:underline; }
#info li .dot { width:8px; height:8px; border-radius:50%; flex:none; transform:translateY(-1px); }
#stats { position:absolute; left:12px; bottom:10px; color:var(--muted); font-size:12px; pointer-events:none; }
#btns { position:absolute; left:12px; top:12px; display:flex; gap:6px; }
#btns button { background:var(--panel); color:var(--text); border:1px solid var(--border); border-radius:8px;
  padding:5px 10px; font:inherit; font-size:12px; cursor:pointer; }
@media (max-width: 720px) {
  #app { flex-direction:column; }
  #side { width:auto; max-width:none; height:46%; border-left:none; border-top:1px solid var(--border); }
}
</style>
</head>
<body>
<div id="app">
  <div id="stage">
    <canvas id="c"></canvas>
    <div id="btns"><button id="fit">จัดให้พอดี</button><button id="labels">ป้ายชื่อ: อัตโนมัติ</button></div>
    <div id="stats"></div>
  </div>
  <aside id="side">
    <header>
      <h1>TABEE-CPE Wiki — กราฟความเชื่อมโยง</h1>
      <input id="search" placeholder="ค้นหา เช่น PO8, Capstone, G-04 …" autocomplete="off">
    </header>
    <div id="legend"></div>
    <div id="info"><p class="hint">คลิกจุดเพื่อดูรายละเอียดและหน้าที่เชื่อมกัน • ลากจุดเพื่อจัดตำแหน่ง • ลากพื้นหลังเพื่อเลื่อน • scroll เพื่อซูม • คลิกที่ว่างเพื่อยกเลิก</p></div>
  </aside>
</div>
<script>
const DATA = /*__DATA__*/null;
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const groupColor = g => css('--g-' + g) || '#888';
const nodes = DATA.nodes, byId = new Map(nodes.map(n => [n.id, n]));
const edges = DATA.edges.map(([a, b]) => ({ a: byId.get(a), b: byId.get(b) }));
nodes.forEach(n => { n.nb = new Set(); });
edges.forEach(e => { e.a.nb.add(e.b); e.b.nb.add(e.a); });
const hidden = new Set();
const groupIndex = Object.fromEntries(DATA.groups.map(([g], i) => [g, i]));

// ---- initial layout: clusters on a ring, by group ----
const G = DATA.groups.length;
nodes.forEach((n, i) => {
  const ang = (groupIndex[n.group] ?? 0) / G * Math.PI * 2;
  n.x = Math.cos(ang) * 320 + (Math.random() - .5) * 120;
  n.y = Math.sin(ang) * 320 + (Math.random() - .5) * 120;
  n.vx = n.vy = 0;
  n.r = 3.5 + Math.sqrt(n.deg) * 1.35;
});

// ---- force simulation (no libraries) ----
let alpha = 1;
const drag = { node: null, pan: false, sx: 0, sy: 0, moved: false };
function tick() {
  const vis = nodes.filter(n => !hidden.has(n.group));
  for (let i = 0; i < vis.length; i++) {
    const p = vis[i];
    for (let j = i + 1; j < vis.length; j++) {
      const q = vis[j];
      let dx = q.x - p.x, dy = q.y - p.y, d2 = dx * dx + dy * dy + 0.01;
      if (d2 > 250000) continue;
      const f = 900 / d2 * alpha, d = Math.sqrt(d2);
      dx /= d; dy /= d;
      p.vx -= dx * f; p.vy -= dy * f; q.vx += dx * f; q.vy += dy * f;
    }
  }
  for (const e of edges) {
    if (hidden.has(e.a.group) || hidden.has(e.b.group)) continue;
    const dx = e.b.x - e.a.x, dy = e.b.y - e.a.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
    const k = (d - 70) * 0.012 * alpha / d;
    e.a.vx += dx * k; e.a.vy += dy * k; e.b.vx -= dx * k; e.b.vy -= dy * k;
  }
  for (const n of vis) {
    n.vx -= n.x * 0.004 * alpha; n.vy -= n.y * 0.004 * alpha;   // gravity to centre
    if (n === drag.node) { n.vx = n.vy = 0; continue; }
    n.vx *= 0.82; n.vy *= 0.82; n.x += n.vx; n.y += n.vy;
  }
  alpha = Math.max(alpha * 0.985, drag.node ? 0.3 : 0.004);
}
for (let i = 0; i < 260; i++) tick();

// ---- view / canvas ----
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
let W = 0, H = 0, dpr = 1, view = { x: 0, y: 0, k: 1 };
function resize() {
  dpr = window.devicePixelRatio || 1;
  W = cv.clientWidth; H = cv.clientHeight;
  cv.width = W * dpr; cv.height = H * dpr;
}
function fit() {
  const vis = nodes.filter(n => !hidden.has(n.group));
  if (!vis.length) return;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  vis.forEach(n => { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x); y1 = Math.max(y1, n.y); });
  const k = Math.min(W / (x1 - x0 + 120), H / (y1 - y0 + 120), 2.5);
  view = { k, x: W / 2 - (x0 + x1) / 2 * k, y: H / 2 - (y0 + y1) / 2 * k };
}
const toWorld = (sx, sy) => [(sx - view.x) / view.k, (sy - view.y) / view.k];
let selected = null, hover = null, query = '', labelMode = 0; // 0 auto,1 all,2 none
const matches = n => query && (n.label + ' ' + n.title + ' ' + n.id).toLowerCase().includes(query);

function draw() {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  ctx.translate(view.x, view.y); ctx.scale(view.k, view.k);
  const focus = selected || hover;
  const lit = focus ? new Set([focus, ...focus.nb]) : null;
  const anyMatch = query && nodes.some(matches);
  // edges
  ctx.lineWidth = 1 / view.k;
  for (const e of edges) {
    if (hidden.has(e.a.group) || hidden.has(e.b.group)) continue;
    const on = focus && (e.a === focus || e.b === focus);
    if (focus && !on) { ctx.strokeStyle = css('--line'); ctx.globalAlpha = .35; }
    else { ctx.strokeStyle = on ? css('--line-hi') : css('--line'); ctx.globalAlpha = 1; }
    if (on) ctx.lineWidth = 1.6 / view.k;
    ctx.beginPath(); ctx.moveTo(e.a.x, e.a.y); ctx.lineTo(e.b.x, e.b.y); ctx.stroke();
    if (on) ctx.lineWidth = 1 / view.k;
  }
  ctx.globalAlpha = 1;
  // nodes
  for (const n of nodes) {
    if (hidden.has(n.group)) continue;
    let a = 1;
    if (lit && !lit.has(n)) a = .15;
    if (anyMatch && !matches(n)) a = Math.min(a, .15);
    ctx.globalAlpha = a;
    ctx.fillStyle = groupColor(n.group);
    ctx.beginPath(); ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2); ctx.fill();
    if (n === selected || (anyMatch && matches(n))) {
      ctx.strokeStyle = css('--text'); ctx.lineWidth = 2 / view.k; ctx.stroke();
    }
  }
  // labels
  ctx.textAlign = 'center'; ctx.textBaseline = 'top';
  const fs = 11.5 / view.k;
  ctx.font = `${fs}px -apple-system, "Sukhumvit Set", "Noto Sans Thai", sans-serif`;
  for (const n of nodes) {
    if (hidden.has(n.group)) continue;
    const always = (lit && lit.has(n)) || (anyMatch && matches(n));
    const auto = labelMode === 1 || (labelMode === 0 && (n.deg >= 30 || view.k > 1.6));
    if (!(always || (auto && !lit && !anyMatch))) continue;
    if (labelMode === 2 && !always) continue;
    ctx.globalAlpha = 1;
    const y = n.y + n.r + 2 / view.k;
    ctx.lineWidth = 3 / view.k; ctx.strokeStyle = css('--bg'); ctx.strokeText(n.label, n.x, y);
    ctx.fillStyle = css('--text'); ctx.fillText(n.label, n.x, y);
  }
  ctx.globalAlpha = 1;
}
function loop() { if (alpha > 0.005 || drag.node) tick(); draw(); requestAnimationFrame(loop); }

// ---- interaction ----
function pick(sx, sy) {
  const [wx, wy] = toWorld(sx, sy);
  let best = null, bd = Infinity;
  for (const n of nodes) {
    if (hidden.has(n.group)) continue;
    const d = Math.hypot(n.x - wx, n.y - wy);
    if (d < Math.max(n.r + 3 / view.k, 7 / view.k) && d < bd) { best = n; bd = d; }
  }
  return best;
}
const pos = ev => { const r = cv.getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; };
cv.addEventListener('pointerdown', ev => {
  const [sx, sy] = pos(ev); cv.setPointerCapture(ev.pointerId);
  drag.sx = sx; drag.sy = sy; drag.moved = false;
  drag.node = pick(sx, sy); drag.pan = !drag.node; cv.classList.add('dragging');
  if (drag.node) alpha = Math.max(alpha, .3);
});
cv.addEventListener('pointermove', ev => {
  const [sx, sy] = pos(ev);
  if (drag.node) { const [wx, wy] = toWorld(sx, sy); drag.node.x = wx; drag.node.y = wy; drag.moved = true; }
  else if (drag.pan) { view.x += sx - drag.sx; view.y += sy - drag.sy; drag.sx = sx; drag.sy = sy; drag.moved = true; }
  else { const h = pick(sx, sy); if (h !== hover) { hover = h; cv.title = h ? h.title : ''; } }
});
cv.addEventListener('pointerup', ev => {
  if (!drag.moved) select(pick(...pos(ev)));
  drag.node = null; drag.pan = false; cv.classList.remove('dragging');
});
cv.addEventListener('pointerleave', () => { hover = null; });
cv.addEventListener('wheel', ev => {
  ev.preventDefault();
  const [sx, sy] = pos(ev), f = Math.exp(-ev.deltaY * 0.0015);
  const k = Math.min(Math.max(view.k * f, .15), 6);
  view.x = sx - (sx - view.x) * k / view.k; view.y = sy - (sy - view.y) * k / view.k; view.k = k;
}, { passive: false });

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const groupName = Object.fromEntries(DATA.groups);
function select(n) {
  selected = n;
  const info = document.getElementById('info');
  if (!n) { info.innerHTML = '<p class="hint">คลิกจุดเพื่อดูรายละเอียดและหน้าที่เชื่อมกัน • ลากจุดเพื่อจัดตำแหน่ง • ลากพื้นหลังเพื่อเลื่อน • scroll เพื่อซูม</p>'; return; }
  const nb = [...n.nb].sort((a, b) => (groupIndex[a.group] - groupIndex[b.group]) || a.id.localeCompare(b.id));
  const chips = [groupName[n.group], n.type, n.confidence && ('confidence: ' + n.confidence), n.priority && ('priority: ' + n.priority), n.deg + ' ลิงก์']
    .filter(Boolean).map(c => `<span class="chip">${esc(c)}</span>`).join('');
  info.innerHTML = `<h2>${esc(n.title)}</h2><div class="meta">${chips}</div>
    <p>${esc(n.summary || '')}</p><code>${esc(n.path)}</code>
    <h3>เชื่อมกับ ${nb.length} หน้า</h3><ul>${nb.map(m =>
      `<li data-id="${esc(m.id)}"><span class="dot" style="background:${groupColor(m.group)}"></span><span>${esc(m.title)}</span></li>`).join('')}</ul>`;
  info.querySelectorAll('li').forEach(li => li.onclick = () => { const m = byId.get(li.dataset.id); select(m); centerOn(m); });
}
function centerOn(n) { view.x = W / 2 - n.x * view.k; view.y = H / 2 - n.y * view.k; }

// legend
const legend = document.getElementById('legend');
const counts = {}; nodes.forEach(n => counts[n.group] = (counts[n.group] || 0) + 1);
DATA.groups.forEach(([g, name]) => {
  const l = document.createElement('label');
  l.innerHTML = `<input type="checkbox" checked><span class="dot" style="background:${groupColor(g)}"></span>${esc(name)}<span class="n">${counts[g] || 0}</span>`;
  l.querySelector('input').onchange = ev => {
    ev.target.checked ? hidden.delete(g) : hidden.add(g);
    l.classList.toggle('off', !ev.target.checked);
    if (selected && hidden.has(selected.group)) select(null);
    alpha = Math.max(alpha, .5); updateStats();
  };
  legend.appendChild(l);
});
document.getElementById('search').addEventListener('input', ev => {
  query = ev.target.value.trim().toLowerCase();
  const hits = nodes.filter(n => !hidden.has(n.group) && matches(n));
  if (hits.length === 1) { select(hits[0]); centerOn(hits[0]); }
});
document.getElementById('fit').onclick = fit;
const lb = document.getElementById('labels'), lbNames = ['ป้ายชื่อ: อัตโนมัติ', 'ป้ายชื่อ: ทั้งหมด', 'ป้ายชื่อ: ซ่อน'];
lb.onclick = () => { labelMode = (labelMode + 1) % 3; lb.textContent = lbNames[labelMode]; };
function updateStats() {
  const v = nodes.filter(n => !hidden.has(n.group)).length;
  const e = edges.filter(e => !hidden.has(e.a.group) && !hidden.has(e.b.group)).length;
  document.getElementById('stats').textContent = `${v} หน้า • ${e} เส้นเชื่อม (ไม่รวม index/log)`;
}
window.addEventListener('resize', () => { resize(); });
resize(); fit(); updateStats(); loop();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
