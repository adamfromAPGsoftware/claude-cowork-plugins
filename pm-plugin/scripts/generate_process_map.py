#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_process_map.py — Process map HTML generator (BPMN edition).

Reads data/clients/{slug}/{project-slug}/scope/process-data.json and generates:
  - scope/process-map.html  — BPMN-style SVG diagram + reference tables (two tabs)

Usage:
  python3 generate_process_map.py \
    --client-slug {slug} \
    --project-slug {project-slug}

Output written to: data/clients/{slug}/{project-slug}/scope/process-map.html
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from html import escape

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config, get_brand_tokens, get_project_dir


# ─── Load config at module level so it fails loudly if config.yaml isn't set up ──

config = load_config()
tokens = get_brand_tokens(config)

LOGO_URL = tokens["COMPANY_LOGO_URL"]
COLOR_HIGHLIGHT = tokens["COLOR_HIGHLIGHT"]

# Light theme palette
PAGE_BG = "#f1f5f9"
SURFACE = "#ffffff"
SURFACE_2 = "#f8fafc"
BORDER = "#e2e8f0"
BORDER_STRONG = "#cbd5e1"
TEXT = "#1e293b"
TEXT_MUTED = "#64748b"
TEXT_LIGHT = "#94a3b8"
ACCENT = "#2563eb"
ARROW_COLOR = "#94a3b8"

# Legacy aliases (used in table renderers)
APG_DARK = PAGE_BG
APG_MID = SURFACE
APG_TEXT = TEXT
APG_MUTED = TEXT_MUTED

NUM_CHARS = "⓪①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"


def load_process_data(client_slug: str, project_slug: str) -> dict:
    project_dir = get_project_dir(config, client_slug, project_slug)
    path = project_dir / "scope" / "process-data.json"
    if not path.exists():
        print(f"ERROR: process-data.json not found at {path}", file=sys.stderr)
        sys.exit(1)
    with open(path) as f:
        return json.load(f)


# ── ELK graph builder ───────────────────────────────────────────────────────

def build_phase_elk_graph(phase: dict) -> dict:
    """Transform one phase into an ELK graph for client-side layout."""
    phase_id = phase["phase_id"]
    steps = phase.get("steps", [])
    decision_nodes = phase.get("decision_nodes", [])

    decision_map = {d["node_id"]: d for d in decision_nodes}
    step_ids = [s["step_id"] for s in steps]
    steps_by_id = {s["step_id"]: s for s in steps}

    # Collect ALL branch targets across ALL decisions in this phase
    all_phase_targets: set = set()
    for d in decision_nodes:
        for b in d.get("branches", []):
            t = b.get("target_step")
            if t:
                all_phase_targets.add(t)

    def find_merge_point(decision_id: str):
        """First step after this decision that is NOT any phase branch target."""
        if decision_id not in step_ids:
            return None
        pos = step_ids.index(decision_id)
        for i in range(pos + 1, len(step_ids)):
            if step_ids[i] not in all_phase_targets:
                return step_ids[i]
        return None

    # Build ELK nodes
    elk_nodes = []
    elk_edges = []
    added_edges: set = set()

    def add_edge(src: str, tgt: str, label: str = "") -> None:
        key = (src, tgt, label)
        if key in added_edges:
            return
        added_edges.add(key)
        edge: dict = {
            "id": f"e-{src}-{tgt}-{len(added_edges)}",
            "sources": [src],
            "targets": [tgt],
        }
        if label:
            edge["labels"] = [{"text": label, "width": len(label) * 7 + 12, "height": 18}]
        elk_edges.append(edge)

    # Start / end event nodes
    start_id = f"{phase_id}-start"
    end_id = f"{phase_id}-end"
    elk_nodes.append({"id": start_id, "width": 32, "height": 32, "nodeType": "start"})
    elk_nodes.append({"id": end_id, "width": 32, "height": 32, "nodeType": "end"})

    # Step nodes
    for step in steps:
        sid = step["step_id"]
        if step.get("is_decision_node") and sid in decision_map:
            elk_nodes.append({
                "id": sid,
                "width": 60,
                "height": 60,
                "nodeType": "gateway",
                "data": {
                    "step_id": sid,
                    "question": decision_map[sid].get("question", ""),
                },
            })
        else:
            elk_nodes.append({
                "id": sid,
                "width": 200,
                "height": 80,
                "nodeType": "task",
                "data": {
                    "step_id": sid,
                    "action": step.get("action", ""),
                    "tool_used": step.get("tool_used", ""),
                    "manual_effort": step.get("manual_effort", ""),
                },
            })

    # Spine: steps NOT in all_phase_targets
    spine = [s for s in steps if s["step_id"] not in all_phase_targets]

    # Sequential spine edges
    if spine:
        add_edge(start_id, spine[0]["step_id"])
        for i in range(len(spine) - 1):
            curr = spine[i]
            nxt = spine[i + 1]
            if not curr.get("is_decision_node"):
                add_edge(curr["step_id"], nxt["step_id"])
        # Last spine step → end (only if not a decision)
        if not spine[-1].get("is_decision_node"):
            add_edge(spine[-1]["step_id"], end_id)
    else:
        add_edge(start_id, end_id)

    # Decision branch edges
    for d in decision_nodes:
        did = d["node_id"]
        merge_step = find_merge_point(did)
        merge_target = merge_step if merge_step else end_id

        for b in d.get("branches", []):
            target = b.get("target_step")
            label = b.get("label", "")
            if not target:
                continue
            add_edge(did, target, label)

            target_step = steps_by_id.get(target)
            if target_step and target_step.get("is_decision_node") and target in decision_map:
                # Sub-decision: its merge will handle connecting terminals onward.
                sub_merge = find_merge_point(target)
                sub_target = sub_merge if sub_merge else end_id
                if sub_target != merge_target:
                    add_edge(sub_target, merge_target)
            else:
                # Regular step: connect directly to merge point
                if target != merge_target:
                    add_edge(target, merge_target)

    return {
        "id": phase_id,
        "layoutOptions": {
            "elk.algorithm": "layered",
            "elk.direction": "RIGHT",
            "elk.spacing.nodeNode": "28",
            "elk.layered.spacing.nodeNodeBetweenLayers": "48",
            "elk.edgeRouting": "ORTHOGONAL",
            "elk.padding": "[top=20,left=20,right=20,bottom=20]",
            "elk.layered.mergeEdges": "true",
            "elk.layered.crossingMinimization.strategy": "LAYER_SWEEP",
        },
        "children": elk_nodes,
        "edges": elk_edges,
        "meta": {
            "phase_id": phase_id,
            "name": phase.get("name", ""),
            "time_estimate": phase.get("time_estimate", ""),
            "trigger": phase.get("trigger", ""),
            "output": phase.get("output", ""),
            "pain_points": phase.get("pain_points", []),
            "business_rules": phase.get("business_rules", []),
            "frequency_override": phase.get("frequency_override", ""),
            "sequence": phase.get("sequence", 0),
        },
    }


# ── Table renderers (reference tab) ────────────────────────────────────────

def render_rules_table(rules: list) -> str:
    if not rules:
        return ""
    rows = ""
    for r in rules:
        enforced = escape(r.get("enforced_by", ""))
        auto_badge = '<span class="auto-tag">Automatable</span>' if r.get("automatable") else ""
        rows += (
            f'<tr>'
            f'<td><strong>{escape(r.get("rule_id",""))}</strong></td>'
            f'<td>{escape(r.get("phase_id",""))}</td>'
            f'<td>{escape(r.get("rule",""))}</td>'
            f'<td>{enforced} {auto_badge}</td>'
            f'</tr>'
        )
    return (
        f'<section class="ref-section" id="business-rules">'
        f'<h2>Business Rules</h2>'
        f'<table class="data-table">'
        f'<thead><tr><th>ID</th><th>Phase</th><th>Rule</th><th>Enforced by</th></tr></thead>'
        f'<tbody>{rows}</tbody>'
        f'</table></section>'
    )


def render_pain_table(pain_points: list) -> str:
    if not pain_points:
        return ""
    sorted_pp = sorted(pain_points, key=lambda p: p.get("time_cost_daily", ""), reverse=True)
    rows = ""
    for pp in sorted_pp:
        quote = pp.get("verbatim_quote", "")
        quote_html = f'<br><em class="quote">"{escape(quote)}"</em>' if quote else ""
        rows += (
            f'<tr id="pp-{escape(pp.get("pain_id",""))}">'
            f'<td><strong>{escape(pp.get("pain_id",""))}</strong></td>'
            f'<td>{escape(pp.get("phase_id",""))}</td>'
            f'<td>{escape(pp.get("description",""))}{quote_html}</td>'
            f'<td class="time-cell">{escape(pp.get("time_cost_daily",""))}</td>'
            f'</tr>'
        )
    return (
        f'<section class="ref-section" id="pain-points">'
        f'<h2>Pain Points</h2>'
        f'<table class="data-table">'
        f'<thead><tr><th>ID</th><th>Phase</th><th>Description</th><th>Daily cost</th></tr></thead>'
        f'<tbody>{rows}</tbody>'
        f'</table></section>'
    )


def render_tools_table(tools: list) -> str:
    if not tools:
        return ""
    rows = ""
    for t in tools:
        gaps = ", ".join(t.get("integration_gaps", [])) or "None identified"
        rows += (
            f'<tr>'
            f'<td><strong>{escape(t.get("name",""))}</strong></td>'
            f'<td>{escape(t.get("role",""))}</td>'
            f'<td class="muted">{escape(gaps)}</td>'
            f'</tr>'
        )
    return (
        f'<section class="ref-section" id="tools-observed">'
        f'<h2>Tools Observed</h2>'
        f'<table class="data-table">'
        f'<thead><tr><th>Tool</th><th>Role in process</th><th>Integration gaps</th></tr></thead>'
        f'<tbody>{rows}</tbody>'
        f'</table></section>'
    )


# ── HTML assembly ───────────────────────────────────────────────────────────

def build_html(data: dict) -> str:
    company = escape(data.get("company_name", "Client"))
    process_name = escape(data.get("process_name", "Process"))
    process_owner = escape(data.get("process_owner", ""))
    frequency = escape(data.get("frequency", ""))
    total_time = escape(data.get("total_time_estimate", ""))
    generated_at = data.get("generated_at", date.today().isoformat())[:10]

    phases = data.get("phases", [])
    rules = data.get("business_rules", [])
    pain_points = data.get("pain_points", [])
    tools = data.get("tools_observed", [])

    pain_map = {pp["pain_id"]: pp for pp in pain_points}

    phase_graphs = [build_phase_elk_graph(p) for p in phases]
    phases_json = json.dumps(phase_graphs, ensure_ascii=False)

    pain_map_json = json.dumps({
        pid: pp.get("description", "") for pid, pp in pain_map.items()
    }, ensure_ascii=False)

    total_pain_time = sum(
        int("".join(c for c in pp.get("time_cost_daily", "0") if c.isdigit()) or "0")
        for pp in pain_points
    )

    sub_parts = []
    if process_owner:
        sub_parts.append(f"Owner: {process_owner}")
    if frequency:
        sub_parts.append(frequency)
    header_sub = " · ".join(sub_parts)

    rules_html = render_rules_table(rules)
    pain_html = render_pain_table(pain_points)
    tools_html = render_tools_table(tools)

    pain_stat = (
        f'<div class="stat"><span class="stat-label">Time lost daily</span>'
        f'<span class="stat-value" style="color:#ef4444">~{total_pain_time} min</span></div>'
        if total_pain_time else ""
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{company} — {process_name} Process Map</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Inter, system-ui, sans-serif; background: {PAGE_BG}; color: {TEXT}; height: 100vh; display: flex; flex-direction: column; overflow: hidden; }}

/* ── HEADER ── */
.header {{ background: {SURFACE}; border-bottom: 1px solid {BORDER}; padding: 14px 32px;
  display: flex; align-items: center; justify-content: space-between; flex-shrink: 0; z-index: 10;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
.header-left {{ display: flex; align-items: center; gap: 14px; }}
.logo {{ height: 32px; }}
.header-title {{ font-size: 16px; font-weight: 600; color: {TEXT}; }}
.header-sub {{ font-size: 11px; color: {TEXT_MUTED}; margin-top: 2px; }}
.header-meta {{ text-align: right; font-size: 11px; color: {TEXT_MUTED}; }}
.header-meta strong {{ color: {ACCENT}; }}

/* ── STATS BAR ── */
.stats-bar {{ background: {SURFACE}; border-bottom: 1px solid {BORDER};
  padding: 10px 32px; display: flex; gap: 28px; flex-wrap: wrap; flex-shrink: 0; }}
.stat {{ display: flex; flex-direction: column; gap: 1px; }}
.stat-label {{ font-size: 10px; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.05em; }}
.stat-value {{ font-size: 16px; font-weight: 700; color: {TEXT}; }}
.stat-value.accent {{ color: {ACCENT}; }}

/* ── TABS ── */
.tab-bar {{ background: {SURFACE}; border-bottom: 1px solid {BORDER};
  display: flex; gap: 0; flex-shrink: 0; }}
.tab-btn {{ background: none; border: none; border-bottom: 2px solid transparent;
  color: {TEXT_MUTED}; font-family: Inter, sans-serif; font-size: 13px; font-weight: 500;
  padding: 10px 24px; cursor: pointer; transition: all 0.15s; }}
.tab-btn:hover {{ color: {TEXT}; }}
.tab-btn.active {{ color: {ACCENT}; border-bottom-color: {ACCENT}; font-weight: 600; }}

/* ── DIAGRAM TAB ── */
#tab-diagram {{ flex: 1; position: relative; overflow: hidden; background: {PAGE_BG}; }}
#diagram-container {{ width: 100%; height: 100%; cursor: grab; }}
#diagram-container:active {{ cursor: grabbing; }}
#diagram-svg {{ display: block; }}

/* ── SPINNER ── */
.spinner {{ position: absolute; inset: 0; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 16px; z-index: 5; background: {PAGE_BG}; }}
.spinner-ring {{ width: 40px; height: 40px; border: 3px solid {BORDER};
  border-top-color: {ACCENT}; border-radius: 50%; animation: spin 0.8s linear infinite; }}
.spinner-text {{ font-size: 13px; color: {TEXT_MUTED}; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}

/* ── ZOOM CONTROLS ── */
.zoom-controls {{ position: absolute; bottom: 20px; right: 20px;
  display: flex; flex-direction: column; gap: 6px; z-index: 20; }}
.zoom-btn {{ width: 36px; height: 36px; background: {SURFACE}; border: 1px solid {BORDER};
  border-radius: 8px; color: {TEXT}; font-size: 18px; font-weight: 300;
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: all 0.15s; line-height: 1; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
.zoom-btn:hover {{ background: {PAGE_BG}; color: {ACCENT}; border-color: {ACCENT}; }}

/* ── LEGEND ── */
.legend {{ position: absolute; bottom: 20px; left: 20px; z-index: 20;
  background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px;
  padding: 10px 14px; display: flex; flex-direction: column; gap: 7px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
.legend-item {{ display: flex; align-items: center; gap: 8px; font-size: 11px; color: {TEXT_MUTED}; }}
.l-task {{ width: 18px; height: 12px; background: #eff6ff; border: 1.5px solid #3b82f6; border-radius: 3px; flex-shrink: 0; }}
.l-gateway {{ width: 14px; height: 14px; background: #fffbeb; border: 1.5px solid #d97706; transform: rotate(45deg); flex-shrink: 0; }}
.l-start {{ width: 12px; height: 12px; background: #dcfce7; border: 1.5px solid #16a34a; border-radius: 50%; flex-shrink: 0; }}
.l-end {{ width: 12px; height: 12px; background: #fee2e2; border: 2px solid #dc2626; border-radius: 50%; flex-shrink: 0; }}

/* ── TOOLTIP ── */
#tooltip {{ position: fixed; display: none; z-index: 100; pointer-events: none;
  background: {SURFACE}; border: 1px solid {BORDER_STRONG}; border-radius: 10px;
  padding: 12px 16px; max-width: 280px; box-shadow: 0 4px 20px rgba(0,0,0,0.12); }}
.tt-id {{ font-size: 10px; color: {TEXT_MUTED}; font-family: monospace; font-weight: 700;
  background: {PAGE_BG}; padding: 2px 6px; border-radius: 4px; display: inline-block; margin-bottom: 6px; }}
.tt-action {{ font-size: 13px; color: {TEXT}; line-height: 1.4; margin-bottom: 6px; }}
.tt-tool {{ font-size: 11px; color: #16a34a; }}
.tt-effort {{ font-size: 11px; margin-top: 4px; color: {TEXT_MUTED}; }}
.tt-question {{ font-size: 13px; color: #b45309; font-style: italic; }}

/* ── REFERENCE TAB ── */
#tab-reference {{ flex: 1; overflow-y: auto; padding: 32px; display: none; background: {PAGE_BG}; }}
.ref-section {{ margin-bottom: 40px; }}
.ref-section h2 {{ font-size: 18px; font-weight: 600; color: {TEXT}; margin-bottom: 16px;
  padding-bottom: 8px; border-bottom: 1px solid {BORDER}; }}
.data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; max-width: 900px;
  background: {SURFACE}; border-radius: 10px; overflow: hidden; border: 1px solid {BORDER}; }}
.data-table th {{ text-align: left; padding: 10px 14px; background: {SURFACE_2};
  color: {TEXT_MUTED}; font-weight: 600; font-size: 11px; text-transform: uppercase;
  letter-spacing: 0.05em; border-bottom: 1px solid {BORDER}; }}
.data-table td {{ padding: 10px 14px; border-bottom: 1px solid {BORDER};
  vertical-align: top; line-height: 1.5; color: {TEXT}; }}
.data-table tr:last-child td {{ border-bottom: none; }}
.data-table tr:hover td {{ background: {SURFACE_2}; }}
.time-cell {{ white-space: nowrap; color: #dc2626; font-weight: 600; }}
.muted {{ color: {TEXT_MUTED}; }}
.quote {{ color: {TEXT_MUTED}; font-size: 12px; }}
.auto-tag {{ font-size: 11px; background: #eff6ff; color: {ACCENT};
  border: 1px solid #bfdbfe; padding: 2px 8px; border-radius: 10px; margin-left: 6px; }}
</style>
</head>
<body>

<header class="header">
  <div class="header-left">
    <img src="{LOGO_URL}" alt="Logo" class="logo">
    <div>
      <div class="header-title">{company} — {process_name}</div>
      {f'<div class="header-sub">{header_sub}</div>' if header_sub else ""}
    </div>
  </div>
  <div class="header-meta">
    Process Map &nbsp;·&nbsp; Generated <strong>{generated_at}</strong>
  </div>
</header>

<div class="stats-bar">
  <div class="stat"><span class="stat-label">Phases</span><span class="stat-value accent">{len(phases)}</span></div>
  <div class="stat"><span class="stat-label">Total time</span><span class="stat-value">{total_time}</span></div>
  <div class="stat"><span class="stat-label">Business rules</span><span class="stat-value">{len(rules)}</span></div>
  <div class="stat"><span class="stat-label">Pain points</span><span class="stat-value">{len(pain_points)}</span></div>
  {pain_stat}
</div>

<div class="tab-bar">
  <button class="tab-btn active" onclick="showTab('diagram', this)">Process Diagram</button>
  <button class="tab-btn" onclick="showTab('reference', this)">Reference</button>
</div>

<div id="tab-diagram">
  <div class="spinner" id="spinner">
    <div class="spinner-ring"></div>
    <div class="spinner-text">Laying out diagram…</div>
  </div>
  <div id="diagram-container"></div>
  <div class="zoom-controls">
    <button class="zoom-btn" onclick="zoomBy(1.25)" title="Zoom in">+</button>
    <button class="zoom-btn" onclick="fitDiagram()" title="Fit to view" style="font-size:13px">⊡</button>
    <button class="zoom-btn" onclick="zoomBy(0.8)" title="Zoom out">−</button>
  </div>
  <div class="legend">
    <div class="legend-item"><div class="l-task"></div> Task</div>
    <div class="legend-item"><div class="l-gateway"></div> Decision</div>
    <div class="legend-item"><div class="l-start"></div> Phase start</div>
    <div class="legend-item"><div class="l-end"></div> Phase end</div>
  </div>
</div>

<div id="tab-reference">
  {rules_html}
  {pain_html}
  {tools_html}
</div>

<div id="tooltip"></div>

<script src="https://cdn.jsdelivr.net/npm/elkjs@0.9.3/lib/elk.bundled.js"></script>
<script>
const PHASES = {phases_json};
const PAIN_MAP = {pain_map_json};

// ── Tab switching ──────────────────────────────────────────────────────────
function showTab(name, btn) {{
  document.getElementById('tab-diagram').style.display = name === 'diagram' ? 'block' : 'none';
  document.getElementById('tab-reference').style.display = name === 'reference' ? 'block' : 'none';
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
}}

// ── SVG utilities ─────────────────────────────────────────────────────────
const SVG_NS = 'http://www.w3.org/2000/svg';

function svgEl(tag, attrs, text) {{
  const el = document.createElementNS(SVG_NS, tag);
  if (attrs) Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v));
  if (text !== undefined) el.textContent = text;
  return el;
}}

function wrapText(text, maxChars) {{
  const words = text.split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {{
    if (cur.length + w.length + 1 > maxChars) {{
      if (cur) lines.push(cur);
      cur = w;
    }} else {{
      cur = cur ? cur + ' ' + w : w;
    }}
  }}
  if (cur) lines.push(cur);
  return lines;
}}

// ── Zoom / pan state ───────────────────────────────────────────────────────
let svgEl_ = null;
let viewRoot = null;
let totalW = 0, totalH = 0;
let transform = {{ x: 0, y: 0, scale: 1 }};
let dragging = false;
let dragStart = {{ x: 0, y: 0, tx: 0, ty: 0 }};

function applyTransform() {{
  if (viewRoot) {{
    viewRoot.setAttribute('transform',
      `translate(${{transform.x}},${{transform.y}}) scale(${{transform.scale}})`);
  }}
}}

function zoomBy(factor) {{
  const container = document.getElementById('diagram-container');
  const cx = container.clientWidth / 2;
  const cy = container.clientHeight / 2;
  const newScale = Math.min(Math.max(transform.scale * factor, 0.1), 4);
  const ratio = newScale / transform.scale;
  transform.x = cx - ratio * (cx - transform.x);
  transform.y = cy - ratio * (cy - transform.y);
  transform.scale = newScale;
  applyTransform();
}}

function fitDiagram() {{
  const container = document.getElementById('diagram-container');
  const cw = container.clientWidth - 60;
  const ch = container.clientHeight - 60;
  const scale = Math.min(cw / totalW, ch / totalH, 1);
  transform.scale = scale;
  transform.x = (container.clientWidth - totalW * scale) / 2;
  transform.y = 30;
  applyTransform();
}}

function setupZoomPan(svg) {{
  svgEl_ = svg;
  const container = document.getElementById('diagram-container');

  container.addEventListener('wheel', e => {{
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.12 : 0.89;
    const rect = container.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const newScale = Math.min(Math.max(transform.scale * factor, 0.1), 4);
    const ratio = newScale / transform.scale;
    transform.x = mx - ratio * (mx - transform.x);
    transform.y = my - ratio * (my - transform.y);
    transform.scale = newScale;
    applyTransform();
  }}, {{ passive: false }});

  container.addEventListener('mousedown', e => {{
    if (e.button !== 0) return;
    dragging = true;
    dragStart = {{ x: e.clientX, y: e.clientY, tx: transform.x, ty: transform.y }};
    e.preventDefault();
  }});
  window.addEventListener('mousemove', e => {{
    if (!dragging) return;
    transform.x = dragStart.tx + (e.clientX - dragStart.x);
    transform.y = dragStart.ty + (e.clientY - dragStart.y);
    applyTransform();
  }});
  window.addEventListener('mouseup', () => {{ dragging = false; }});
}}

// ── Tooltip ───────────────────────────────────────────────────────────────
const tooltip = document.getElementById('tooltip');

function showTooltip(e, html) {{
  tooltip.innerHTML = html;
  tooltip.style.display = 'block';
  positionTooltip(e);
}}

function hideTooltip() {{ tooltip.style.display = 'none'; }}

function positionTooltip(e) {{
  const tw = tooltip.offsetWidth, th = tooltip.offsetHeight;
  let x = e.clientX + 16, y = e.clientY - 8;
  if (x + tw > window.innerWidth - 10) x = e.clientX - tw - 16;
  if (y + th > window.innerHeight - 10) y = window.innerHeight - th - 10;
  tooltip.style.left = x + 'px';
  tooltip.style.top = y + 'px';
}}

document.addEventListener('mousemove', e => {{
  if (tooltip.style.display === 'block') positionTooltip(e);
}});

// ── Node rendering ─────────────────────────────────────────────────────────
function renderTask(g, node, ox, oy) {{
  const x = ox + node.x, y = oy + node.y;
  const w = node.width, h = node.height;
  const d = node.data || {{}};

  g.appendChild(svgEl('rect', {{
    x, y, width: w, height: h, rx: 8,
    fill: '#ffffff', stroke: '#e2e8f0', 'stroke-width': 1.5
  }}));

  g.appendChild(svgEl('rect', {{
    x, y: y + 6, width: 4, height: h - 12, rx: 2, fill: '#3b82f6'
  }}));

  const idBg = svgEl('rect', {{
    x: x + 10, y: y + 7, width: d.step_id ? d.step_id.length * 7 + 10 : 30,
    height: 15, rx: 3, fill: '#f1f5f9'
  }});
  g.appendChild(idBg);
  g.appendChild(svgEl('text', {{
    x: x + 15, y: y + 18,
    'font-family': 'Inter, monospace', 'font-size': '10', 'font-weight': '600',
    fill: '#64748b'
  }}, d.step_id || ''));

  const lines = wrapText(d.action || '', 24);
  const lineH = 15;
  const textH = lines.length * lineH;
  const textY = y + (h - textH) / 2 + 6;
  lines.forEach((line, i) => {{
    g.appendChild(svgEl('text', {{
      x: x + w / 2, y: textY + i * lineH,
      'font-family': 'Inter, sans-serif', 'font-size': '12', 'font-weight': '500',
      fill: '#1e293b', 'text-anchor': 'middle'
    }}, line));
  }});

  if (d.tool_used) {{
    const toolLines = wrapText(d.tool_used, 28);
    toolLines.slice(0, 1).forEach(tl => {{
      g.appendChild(svgEl('text', {{
        x: x + w / 2, y: y + h - 7,
        'font-family': 'Inter, sans-serif', 'font-size': '10', 'font-weight': '400',
        fill: '#94a3b8', 'text-anchor': 'middle'
      }}, tl));
    }});
  }}

  const hitRect = svgEl('rect', {{
    x, y, width: w, height: h, rx: 8,
    fill: 'transparent', style: 'cursor:pointer'
  }});
  hitRect.addEventListener('mouseenter', e => {{
    showTooltip(e, `<div class="tt-id">${{d.step_id}}</div>
      <div class="tt-action">${{d.action || ''}}</div>
      ${{d.tool_used ? `<div class="tt-tool">🔧 ${{d.tool_used}}</div>` : ''}}
      ${{d.manual_effort ? `<div class="tt-effort">Effort: ${{d.manual_effort}}</div>` : ''}}`);
  }});
  hitRect.addEventListener('mouseleave', hideTooltip);
  g.appendChild(hitRect);
}}

function renderGateway(g, node, ox, oy) {{
  const cx = ox + node.x + node.width / 2;
  const cy = oy + node.y + node.height / 2;
  const hw = node.width / 2;
  const hh = node.height / 2;
  const d = node.data || {{}};

  const pts = `${{cx}},${{cy - hh}} ${{cx + hw}},${{cy}} ${{cx}},${{cy + hh}} ${{cx - hw}},${{cy}}`;
  g.appendChild(svgEl('polygon', {{
    points: pts, fill: '#fffbeb', stroke: '#d97706', 'stroke-width': 1.5
  }}));

  const question = d.question || '';
  if (question) {{
    const qLines = wrapText(question, 22);
    qLines.forEach((ql, i) => {{
      g.appendChild(svgEl('text', {{
        x: cx, y: cy + hh + 14 + i * 13,
        'font-family': 'Inter, sans-serif', 'font-size': '10', 'font-weight': '500',
        fill: '#92400e', 'text-anchor': 'middle'
      }}, ql));
    }});
  }}

  const hitSize = Math.max(node.width, node.height) + 10;
  const hit = svgEl('rect', {{
    x: cx - hitSize/2, y: cy - hitSize/2,
    width: hitSize, height: hitSize,
    fill: 'transparent', style: 'cursor:default'
  }});
  hit.addEventListener('mouseenter', e => {{
    showTooltip(e, `<div class="tt-id">${{d.step_id}}</div><div class="tt-question">${{question}}</div>`);
  }});
  hit.addEventListener('mouseleave', hideTooltip);
  g.appendChild(hit);
}}

function renderEvent(g, node, ox, oy, type) {{
  const cx = ox + node.x + node.width / 2;
  const cy = oy + node.y + node.height / 2;
  const r = node.width / 2;
  const isEnd = type === 'end';

  g.appendChild(svgEl('circle', {{
    cx, cy, r,
    fill: isEnd ? '#fee2e2' : '#dcfce7',
    stroke: isEnd ? '#dc2626' : '#16a34a',
    'stroke-width': isEnd ? 2.5 : 1.5
  }}));

  if (isEnd) {{
    g.appendChild(svgEl('circle', {{
      cx, cy, r: r - 5,
      fill: 'none', stroke: '#dc2626', 'stroke-width': 1.5
    }}));
  }}
}}

// ── Edge rendering ─────────────────────────────────────────────────────────
function renderEdge(g, edge, ox, oy, painMap) {{
  if (!edge.sections || !edge.sections.length) return;
  const sec = edge.sections[0];
  if (!sec.startPoint) return;

  const pts = [sec.startPoint, ...(sec.bendPoints || []), sec.endPoint]
    .filter(Boolean)
    .map(p => `${{ox + p.x}},${{oy + p.y}}`)
    .join(' ');

  g.appendChild(svgEl('polyline', {{
    points: pts,
    fill: 'none',
    stroke: '#94a3b8',
    'stroke-width': 1.5,
    'marker-end': 'url(#arrowhead)'
  }}));

  if (edge.labels && edge.labels.length) {{
    const lbl = edge.labels[0];
    const text = lbl.text || '';
    const lx = ox + (lbl.x !== undefined ? lbl.x + lbl.width / 2 : sec.startPoint.x);
    const ly = oy + (lbl.y !== undefined ? lbl.y + lbl.height / 2 : sec.startPoint.y);

    const lower = text.toLowerCase();
    let fillColor = '#64748b';
    let bgColor = '#f8fafc';
    let borderColor = '#cbd5e1';
    if (lower.startsWith('yes') || lower === 'y') {{ fillColor = '#15803d'; bgColor = '#f0fdf4'; borderColor = '#86efac'; }}
    else if (lower.startsWith('no') || lower === 'n') {{ fillColor = '#dc2626'; bgColor = '#fff1f2'; borderColor = '#fca5a5'; }}
    else {{ fillColor = '#b45309'; bgColor = '#fffbeb'; borderColor = '#fcd34d'; }}

    const tw = text.length * 7 + 12;
    g.appendChild(svgEl('rect', {{
      x: lx - tw/2, y: ly - 9, width: tw, height: 18, rx: 4,
      fill: bgColor, stroke: borderColor, 'stroke-width': 1
    }}));
    g.appendChild(svgEl('text', {{
      x: lx, y: ly + 4,
      'font-family': 'Inter, sans-serif', 'font-size': '10', 'font-weight': '600',
      fill: fillColor, 'text-anchor': 'middle'
    }}, text));
  }}
}}

// ── Phase band rendering ───────────────────────────────────────────────────
const HEADER_H = 52;
const BAND_PAD = 24;
const NUM_CHARS = '⓪①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮';

function renderPhaseBand(g, layout, meta, yOff) {{
  const bw = layout.width + BAND_PAD * 2;
  const bh = layout.height + HEADER_H + BAND_PAD * 2;
  const isDotted = !!meta.frequency_override;
  const seq = meta.sequence || 0;
  const numChar = NUM_CHARS[seq] || seq;

  g.appendChild(svgEl('rect', {{
    x: 0, y: yOff, width: bw, height: bh, rx: 10,
    fill: '#ffffff', stroke: isDotted ? '#cbd5e1' : '#e2e8f0',
    'stroke-width': 1,
    'stroke-dasharray': isDotted ? '6,4' : 'none',
  }}));

  g.appendChild(svgEl('rect', {{
    x: 0, y: yOff, width: bw, height: HEADER_H, rx: 10,
    fill: '#f8fafc', stroke: 'none'
  }}));
  g.appendChild(svgEl('rect', {{
    x: 0, y: yOff + HEADER_H - 1, width: bw, height: 1,
    fill: '#e2e8f0', stroke: 'none'
  }}));
  g.appendChild(svgEl('rect', {{
    x: 0, y: yOff + HEADER_H - 10, width: bw, height: 10,
    fill: '#f8fafc', stroke: 'none'
  }}));

  g.appendChild(svgEl('text', {{
    x: 18, y: yOff + 34,
    'font-family': 'Inter, sans-serif', 'font-size': '20', 'font-weight': '700',
    fill: '#1e293b'
  }}, numChar));

  g.appendChild(svgEl('text', {{
    x: 50, y: yOff + 24,
    'font-family': 'Inter, sans-serif', 'font-size': '14', 'font-weight': '600',
    fill: '#1e293b'
  }}, meta.name || ''));

  if (meta.frequency_override) {{
    g.appendChild(svgEl('text', {{
      x: 50, y: yOff + 42,
      'font-family': 'Inter, sans-serif', 'font-size': '11', 'font-weight': '400',
      fill: '#64748b'
    }}, meta.frequency_override));
  }}

  if (meta.time_estimate) {{
    g.appendChild(svgEl('text', {{
      x: bw - 14, y: yOff + 32,
      'font-family': 'Inter, sans-serif', 'font-size': '12', 'font-weight': '500',
      fill: '#64748b', 'text-anchor': 'end'
    }}, meta.time_estimate));
  }}

  if (meta.pain_points && meta.pain_points.length) {{
    let badgeX = bw - 14;
    const badgeY = yOff + HEADER_H - 16;
    [...meta.pain_points].reverse().forEach(pid => {{
      const bw2 = pid.length * 7 + 14;
      badgeX -= bw2 + 4;
      const bg = svgEl('rect', {{
        x: badgeX, y: badgeY - 9, width: bw2, height: 18, rx: 9,
        fill: '#fff1f2', stroke: '#fca5a5', 'stroke-width': 1,
        style: 'cursor:pointer'
      }});
      const label = svgEl('text', {{
        x: badgeX + bw2/2, y: badgeY + 4,
        'font-family': 'Inter, sans-serif', 'font-size': '10', 'font-weight': '600',
        fill: '#dc2626', 'text-anchor': 'middle', style: 'cursor:pointer'
      }}, pid);
      const desc = PAIN_MAP[pid] || pid;
      bg.addEventListener('mouseenter', e => showTooltip(e, `<div class="tt-id">${{pid}}</div><div class="tt-action">${{desc}}</div>`));
      bg.addEventListener('mouseleave', hideTooltip);
      bg.addEventListener('click', () => {{
        document.querySelectorAll('.tab-btn').forEach((b, i) => {{
          b.classList.toggle('active', i === 1);
        }});
        showTab('reference', document.querySelectorAll('.tab-btn')[1]);
        setTimeout(() => {{
          const row = document.getElementById('pp-' + pid);
          if (row) row.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        }}, 100);
      }});
      label.addEventListener('click', e => bg.dispatchEvent(new MouseEvent('click')));
      g.appendChild(bg);
      g.appendChild(label);
    }});
  }}
}}

// ── Main diagram renderer ─────────────────────────────────────────────────
const PHASE_GAP = 60;
let diagramLayouts = [];

async function init() {{
  const elk = new ELK();
  const layouts = [];

  for (const phase of PHASES) {{
    try {{
      const layout = await elk.layout(phase);
      layouts.push({{ layout, meta: phase.meta }});
    }} catch (err) {{
      console.error('ELK layout error for phase', phase.id, err);
    }}
  }}

  diagramLayouts = layouts;
  renderDiagram(layouts);
  document.getElementById('spinner').style.display = 'none';
}}

function renderDiagram(layouts) {{
  const container = document.getElementById('diagram-container');

  let yOffset = 0;
  const bounds = [];

  for (const {{layout, meta}} of layouts) {{
    const bw = layout.width + BAND_PAD * 2;
    const bh = layout.height + HEADER_H + BAND_PAD * 2;
    bounds.push({{ yOffset, bw, bh, layout, meta }});
    yOffset += bh + PHASE_GAP;
  }}

  totalW = Math.max(...bounds.map(b => b.bw), 200);
  totalH = yOffset - PHASE_GAP;

  const svg = svgEl('svg', {{
    id: 'diagram-svg',
    width: container.clientWidth,
    height: container.clientHeight,
    style: 'font-family: Inter, sans-serif;'
  }});

  const defs = svgEl('defs');
  const marker = svgEl('marker', {{
    id: 'arrowhead', markerWidth: '10', markerHeight: '7',
    refX: '9', refY: '3.5', orient: 'auto'
  }});
  marker.appendChild(svgEl('polygon', {{
    points: '0 0, 10 3.5, 0 7', fill: '#94a3b8'
  }}));
  defs.appendChild(marker);
  svg.appendChild(defs);

  viewRoot = svgEl('g', {{ id: 'viewRoot' }});
  svg.appendChild(viewRoot);

  for (const b of bounds) {{
    const g = svgEl('g');
    const ox = 0;
    const oy = b.yOffset;
    const nodeOX = ox + BAND_PAD;
    const nodeOY = oy + HEADER_H + BAND_PAD;

    renderPhaseBand(g, b.layout, b.meta, oy);

    for (const node of b.layout.children || []) {{
      if (node.nodeType === 'task') renderTask(g, node, nodeOX, nodeOY);
      else if (node.nodeType === 'gateway') renderGateway(g, node, nodeOX, nodeOY);
      else if (node.nodeType === 'start') renderEvent(g, node, nodeOX, nodeOY, 'start');
      else if (node.nodeType === 'end') renderEvent(g, node, nodeOX, nodeOY, 'end');
    }}

    for (const edge of b.layout.edges || []) {{
      renderEdge(g, edge, nodeOX, nodeOY);
    }}

    viewRoot.appendChild(g);
  }}

  for (let i = 0; i < bounds.length - 1; i++) {{
    const curr = bounds[i];
    const next = bounds[i + 1];
    const cx = curr.bw / 2;
    const fromY = curr.yOffset + curr.bh;
    const toY = next.yOffset;
    const midY = fromY + (toY - fromY) / 2;

    const g = svgEl('g');

    g.appendChild(svgEl('line', {{
      x1: cx, y1: fromY, x2: cx, y2: toY - 6,
      stroke: '#cbd5e1', 'stroke-width': 1.5, 'marker-end': 'url(#arrowhead)'
    }}));

    const triggerText = next.meta.trigger || '';
    if (triggerText) {{
      const tlines = wrapText(triggerText, 40);
      const lbg = svgEl('rect', {{
        x: cx - 140, y: midY - 10 - (tlines.length - 1) * 8,
        width: 280, height: tlines.length * 16 + 8, rx: 6,
        fill: '#f8fafc', stroke: '#e2e8f0', 'stroke-width': 1
      }});
      g.appendChild(lbg);
      tlines.forEach((tl, ti) => {{
        g.appendChild(svgEl('text', {{
          x: cx, y: midY + ti * 16 - (tlines.length - 1) * 8,
          'font-family': 'Inter, sans-serif', 'font-size': '11', 'font-weight': '400',
          fill: '#64748b', 'text-anchor': 'middle'
        }}, tl));
      }});
    }}

    viewRoot.appendChild(g);
  }}

  container.appendChild(svg);
  setupZoomPan(svg);
  fitDiagram();
}}

// Boot
window.addEventListener('load', init);

// Handle resize
window.addEventListener('resize', () => {{
  if (svgEl_) {{
    const c = document.getElementById('diagram-container');
    svgEl_.setAttribute('width', c.clientWidth);
    svgEl_.setAttribute('height', c.clientHeight);
  }}
}});
</script>
</body>
</html>'''


def main():
    parser = argparse.ArgumentParser(description="Generate BPMN process map HTML from process-data.json")
    parser.add_argument("--client-slug", required=True)
    parser.add_argument("--project-slug", required=True)
    args = parser.parse_args()

    data = load_process_data(args.client_slug, args.project_slug)
    html = build_html(data)

    project_dir = get_project_dir(config, args.client_slug, args.project_slug)
    output_dir = project_dir / "scope"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "process-map.html"
    output_path.write_text(html, encoding="utf-8")
    print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()
