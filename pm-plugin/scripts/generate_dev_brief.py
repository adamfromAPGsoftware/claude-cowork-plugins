#!/usr/bin/env python3
"""
generate_dev_brief.py — Developer Brief HTML generator for PM Plugin

Reads:
  - data/clients/{slug}/{project-slug}/project-data.json   (action items, decisions, tasks)
  - data/clients/{slug}/{project-slug}/project.json        (project record)
  - data/clients/{slug}/{project-slug}/scope/process-data.json  (if exists)
  - data/clients/{slug}/{project-slug}/scope/materials-summary.json (if exists)
  - data/clients/{slug}/client.json                        (client record)

Outputs:
  - data/clients/{slug}/{project-slug}/handoff/developer-brief.html

Usage:
  python3 generate_dev_brief.py \
    --client-slug acme-corp \
    --project-slug scheduling-plugin
"""

import argparse
import json
import re
import sys
from datetime import datetime
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config, get_brand_tokens, get_client_dir, get_project_dir


# ─── Load config at module level so it fails loudly if config.yaml isn't set up ──

config = load_config()
tokens = get_brand_tokens(config)

LOGO_URL = tokens["COMPANY_LOGO_URL"]
COMPANY_NAME = tokens["COMPANY_NAME"]
COLOR_HIGHLIGHT = tokens["COLOR_HIGHLIGHT"]
COLOR_ACCENT = tokens["COLOR_ACCENT"]
COLOR_BG = tokens["COLOR_BG"]

# Neutral UI colors (not brand-specific)
LIGHT = "#f7f9fc"
WHITE = "#ffffff"
BORDER = "#e2e8f0"
GREY = "#64748b"
DARK = "#0f1825"

FAVICON = f'<link rel="icon" type="image/png" href="{LOGO_URL}">'

OWNER_TAG_PALETTE = [
    ("tag-pink",   "#d63384"),
    ("tag-orange", "#c75000"),
    ("tag-teal",   "#0d9488"),
    ("tag-purple", "#7b2fbe"),
    ("tag-amber",  "#d97706"),
    ("tag-blue",   "#2563EB"),
    ("tag-green",  "#198754"),
    ("tag-health", "#0891b2"),
    ("tag-rose",   "#be185d"),
]

_FLOW_STYLES = {
    "automated_sync":     ("#10B981", "Auto-sync"),
    "api_integration":    ("#10B981", "API"),
    "manual_entry":       ("#EF4444", "Manual"),
    "manual_check":       ("#EF4444", "Manual check"),
    "email_notification": ("#F59E0B", "Email"),
    "csv_export":         ("#F59E0B", "CSV"),
    "verbal":             ("#9CA3AF", "Verbal"),
    "unknown":            ("#9CA3AF", "?"),
}


def _safe_str(v) -> str:
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return ", ".join(_safe_str(i) for i in v)
    if isinstance(v, dict):
        return json.dumps(v)
    return str(v)


# ── Data loaders ──────────────────────────────────────────────────────────────

def load_json(path: Path):
    if not path.exists():
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"  Warning: could not load {path}: {e}", file=sys.stderr)
        return None


# ── Section renderers ─────────────────────────────────────────────────────────

def render_project_overview(project: dict, client: dict) -> str:
    """Render project overview from project.json and client.json."""
    if not project and not client:
        return '<p style="color:#9CA3AF;font-style:italic">No project data found.</p>'

    parts = []

    # Client info
    client_name = escape((client or {}).get("company_name", "") or (client or {}).get("name", ""))
    contact_name = escape((client or {}).get("contact_name", "") or "")
    contact_email = escape((client or {}).get("contact_email", "") or "")
    client_website = (client or {}).get("website", "")

    profile_parts = []
    if client_name:
        profile_parts.append(f'<div class="info-row"><span class="info-label">Client</span><span>{client_name}</span></div>')
    if contact_name:
        label = f'{contact_name}'
        if contact_email:
            label += f' — {contact_email}'
        profile_parts.append(f'<div class="info-row"><span class="info-label">Contact</span><span>{label}</span></div>')
    if client_website:
        profile_parts.append(f'<div class="info-row"><span class="info-label">Website</span>'
                              f'<span><a href="{escape(client_website)}" target="_blank" rel="noopener">{escape(client_website)}</a></span></div>')

    # Project info
    project_name = escape((project or {}).get("name", "") or (project or {}).get("engagement_name", ""))
    project_status = escape((project or {}).get("status", ""))
    project_overview = escape((project or {}).get("overview", "") or "")
    target_outcome = escape((project or {}).get("target_outcome", "") or "")

    if project_name:
        profile_parts.append(f'<div class="info-row"><span class="info-label">Project</span><span>{project_name}</span></div>')
    if project_status:
        profile_parts.append(f'<div class="info-row"><span class="info-label">Status</span><span>{project_status}</span></div>')

    if profile_parts:
        parts.append(f'<div class="info-card">{"".join(profile_parts)}</div>')

    if project_overview:
        parts.append(f'<div class="info-card" style="margin-bottom:16px"><p style="color:{DARK};line-height:1.7">{project_overview}</p></div>')

    if target_outcome:
        parts.append(
            f'<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
            f'padding:12px 16px;margin-bottom:16px;font-weight:600;color:#166534">'
            f'Target outcome: {target_outcome}</div>'
        )

    # Scope from project.json
    in_scope = (project or {}).get("in_scope", []) or []
    out_scope = (project or {}).get("out_of_scope", []) or []

    if in_scope:
        items = "".join(f'<li>{escape(i)}</li>' for i in in_scope)
        parts.append(
            f'<h3 class="subsection-title">In scope</h3>'
            f'<ul class="scope-list in-scope">{items}</ul>'
        )

    if out_scope:
        items = "".join(f'<li>{escape(i)}</li>' for i in out_scope)
        parts.append(
            f'<h3 class="subsection-title">Out of scope</h3>'
            f'<ul class="scope-list out-scope">{items}</ul>'
        )

    return "\n".join(parts) if parts else '<p style="color:#9CA3AF;font-style:italic">No project overview data.</p>'


def render_process_map_section(process_data: dict) -> str:
    """Render a simplified process map from scope/process-data.json."""
    if not process_data:
        return '<p style="color:#9CA3AF;font-style:italic">No process data found — run /pm:scope to generate process-data.json.</p>'

    phases = process_data.get("phases", [])
    if not phases:
        return '<p style="color:#9CA3AF;font-style:italic">No phases in process data.</p>'

    parts = []

    # Summary stats
    total_steps = sum(len(p.get("steps", [])) for p in phases)
    pain_count = len(process_data.get("pain_points", []))
    rules_count = len(process_data.get("business_rules", []))

    parts.append(f'''
    <div class="stats-grid" style="margin-bottom:16px">
      <div class="stat-box"><div class="stat-val">{len(phases)}</div><div class="stat-label">Phases</div></div>
      <div class="stat-box"><div class="stat-val">{total_steps}</div><div class="stat-label">Steps</div></div>
      <div class="stat-box"><div class="stat-val">{pain_count}</div><div class="stat-label">Pain points</div></div>
      <div class="stat-box"><div class="stat-val">{rules_count}</div><div class="stat-label">Business rules</div></div>
    </div>''')

    # Phase list
    for phase in phases:
        phase_name = escape(phase.get("name", ""))
        time_est = escape(phase.get("time_estimate", ""))
        steps = phase.get("steps", [])
        pain_ids = phase.get("pain_points", [])

        pain_badges = "".join(
            f'<span style="font-size:10px;background:#fff1f2;color:#dc2626;border:1px solid #fca5a5;'
            f'padding:1px 6px;border-radius:10px;margin-left:4px">{escape(pid)}</span>'
            for pid in pain_ids
        )

        steps_html = ""
        for step in steps[:8]:  # cap at 8 steps shown per phase
            action = escape(step.get("action", ""))
            tool = step.get("tool_used", "")
            tool_html = f' <span style="font-size:10px;color:#16a34a;background:#f0fdf4;border:1px solid #bbf7d0;padding:1px 5px;border-radius:3px">{escape(tool)}</span>' if tool else ""
            sid = escape(step.get("step_id", ""))
            steps_html += f'<div style="display:flex;align-items:baseline;gap:6px;padding:3px 0;font-size:12px"><span style="font-family:monospace;font-size:10px;color:#94a3b8;min-width:40px">{sid}</span><span>{action}{tool_html}</span></div>'

        if len(steps) > 8:
            steps_html += f'<div style="font-size:11px;color:#94a3b8;padding:3px 0">… and {len(steps)-8} more steps</div>'

        parts.append(f'''
    <div class="zone" style="margin-bottom:16px">
      <div class="zone-title">{phase_name} {pain_badges}</div>
      {f'<div class="zone-subtitle">{time_est}</div>' if time_est else ""}
      <div style="margin-top:10px">{steps_html}</div>
    </div>''')

    # Pain points table
    pain_points = process_data.get("pain_points", [])
    if pain_points:
        rows = ""
        for pp in pain_points:
            pid = escape(pp.get("pain_id", ""))
            desc = escape(pp.get("description", ""))
            phase_id = escape(pp.get("phase_id", ""))
            cost = escape(pp.get("time_cost_daily", ""))
            rows += f'<tr><td style="font-family:monospace;font-size:11px">{pid}</td><td>{desc}</td><td>{phase_id}</td><td style="color:#dc2626;font-weight:600">{cost}</td></tr>'

        parts.append(
            f'<h3 class="subsection-title">Pain Points</h3>'
            f'<table class="data-table"><thead><tr><th>ID</th><th>Description</th><th>Phase</th><th>Daily cost</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
        )

    return "\n".join(parts)


def render_materials_section(materials_summary: dict, materials_dir: Path) -> str:
    """Render materials index from materials-summary.json or directory scan."""
    parts = []

    if materials_summary:
        # Use structured summary if available
        looms = materials_summary.get("looms", []) or []
        docs = materials_summary.get("documents", []) or []
        sheets = materials_summary.get("sheets", []) or []

        if looms:
            rows = ""
            for loom in looms:
                title = escape(loom.get("title", ""))
                url = loom.get("url", "")
                summary = escape(loom.get("summary", "") or "")
                link = f'<a href="{escape(url)}" target="_blank" style="color:#5B4FCF;font-size:11px">↗ Watch</a>' if url else ""
                rows += f'<tr><td>{title}</td><td style="font-size:12px;color:#64748b">{summary}</td><td>{link}</td></tr>'
            parts.append(
                f'<h3 class="subsection-title">Loom Recordings ({len(looms)})</h3>'
                f'<table class="data-table"><thead><tr><th>Title</th><th>Summary</th><th>Link</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
            )

        if docs:
            rows = ""
            for doc in docs:
                name = escape(doc.get("name", "") or doc.get("filename", ""))
                summary = escape(doc.get("summary", "") or "")
                rows += f'<tr><td style="font-family:monospace;font-size:12px">{name}</td><td style="font-size:12px;color:#64748b">{summary}</td></tr>'
            parts.append(
                f'<h3 class="subsection-title">Documents ({len(docs)})</h3>'
                f'<table class="data-table"><thead><tr><th>File</th><th>Summary</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
            )

        if sheets:
            rows = ""
            for sheet in sheets:
                name = escape(sheet.get("name", "") or sheet.get("filename", ""))
                summary = escape(sheet.get("summary", "") or "")
                rows += f'<tr><td style="font-family:monospace;font-size:12px">{name}</td><td style="font-size:12px;color:#64748b">{summary}</td></tr>'
            parts.append(
                f'<h3 class="subsection-title">Sheets ({len(sheets)})</h3>'
                f'<table class="data-table"><thead><tr><th>File</th><th>Summary</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
            )

    elif materials_dir and materials_dir.exists():
        # Fallback: directory scan
        items = [f for f in sorted(materials_dir.rglob("*")) if f.is_file() and not f.name.startswith(".")]
        if items:
            rows = ""
            for item in items:
                rel_path = item.relative_to(materials_dir.parent)
                size_kb = round(item.stat().st_size / 1024, 1)
                rows += (
                    f'<tr>'
                    f'<td style="font-family:monospace;font-size:12px">{escape(str(rel_path))}</td>'
                    f'<td style="font-size:11px;color:{GREY}">{size_kb} KB</td>'
                    f'</tr>'
                )
            parts.append(
                f'<table class="data-table">'
                f'<thead><tr><th>File</th><th>Size</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
            )

    if not parts:
        return '<p style="color:#9CA3AF;font-style:italic">No materials found.</p>'

    return "\n".join(parts)


def render_action_items_section(project_data: dict) -> str:
    if not project_data:
        return '<p style="color:#9CA3AF;font-style:italic">No project data yet — run /pm:sync to extract action items from meetings.</p>'

    action_items = project_data.get("action_items", []) or []
    if not action_items:
        return '<p style="color:#9CA3AF;font-style:italic">No action items recorded yet.</p>'

    # Filter to open items
    open_items = [a for a in action_items if a.get("status", "open") not in ("done", "wont_do", "cancelled")]
    all_items = action_items

    rows = ""
    for a in all_items:
        aid = escape(str(a.get("id", "")))
        summary = escape(a.get("summary", "") or a.get("description", ""))
        owner = escape(a.get("owner", "") or "")
        status = escape(a.get("status", "open"))
        due = escape(a.get("due", "") or "")
        status_color = {"done": "#16a34a", "open": "#2563eb", "in_progress": "#d97706", "blocked": "#dc2626"}.get(
            a.get("status", "open"), "#64748b"
        )
        rows += (
            f'<tr>'
            f'<td style="font-size:11px;color:{GREY}">{aid}</td>'
            f'<td>{summary}</td>'
            f'<td>{owner}</td>'
            f'<td style="white-space:nowrap">{due}</td>'
            f'<td><span style="color:{status_color};font-size:11px;font-weight:600">{status}</span></td>'
            f'</tr>'
        )

    return (
        f'<p style="font-size:12px;color:{GREY};margin-bottom:12px">{len(open_items)} open of {len(all_items)} total</p>'
        f'<table class="data-table">'
        f'<thead><tr><th>ID</th><th>Action</th><th>Owner</th><th>Due</th><th>Status</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>'
    )


def render_decisions_section(project_data: dict) -> str:
    if not project_data:
        return '<p style="color:#9CA3AF;font-style:italic">No project data yet — run /pm:sync to extract decisions from meetings.</p>'

    decisions = project_data.get("decisions", []) or []
    if not decisions:
        return '<p style="color:#9CA3AF;font-style:italic">No decisions recorded yet.</p>'

    rows = ""
    for d in decisions:
        did = escape(str(d.get("id", "")))
        dsum = escape(d.get("summary", ""))
        dby = escape(d.get("decided_by", ""))
        ddate = escape(d.get("date", ""))
        rows += f'<tr><td style="font-size:11px;color:{GREY}">{did}</td><td>{dsum}</td><td>{dby}</td><td style="white-space:nowrap">{ddate}</td></tr>'

    return (
        f'<table class="data-table">'
        f'<thead><tr><th>ID</th><th>Decision</th><th>Decided by</th><th>Date</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>'
    )


def render_tasks_section(project_data: dict) -> str:
    if not project_data:
        return '<p style="color:#9CA3AF;font-style:italic">No project data yet.</p>'

    tasks = project_data.get("tasks", []) or []
    if not tasks:
        return '<p style="color:#9CA3AF;font-style:italic">No tasks recorded yet.</p>'

    open_tasks = [t for t in tasks if t.get("status", "open") not in ("done", "wont_do", "cancelled")]

    rows = ""
    for t in tasks:
        tid = escape(str(t.get("id", "")))
        title = escape(t.get("title", "") or t.get("summary", ""))
        assignee = escape(t.get("assignee", "") or t.get("owner", "") or "")
        status = escape(t.get("status", "open"))
        priority = escape(t.get("priority", "") or "")
        status_color = {"done": "#16a34a", "open": "#2563eb", "in_progress": "#d97706", "blocked": "#dc2626"}.get(
            t.get("status", "open"), "#64748b"
        )
        rows += (
            f'<tr>'
            f'<td style="font-size:11px;color:{GREY}">{tid}</td>'
            f'<td>{title}</td>'
            f'<td>{assignee}</td>'
            f'<td style="font-size:11px">{priority}</td>'
            f'<td><span style="color:{status_color};font-size:11px;font-weight:600">{status}</span></td>'
            f'</tr>'
        )

    return (
        f'<p style="font-size:12px;color:{GREY};margin-bottom:12px">{len(open_tasks)} open of {len(tasks)} total</p>'
        f'<table class="data-table">'
        f'<thead><tr><th>ID</th><th>Task</th><th>Assignee</th><th>Priority</th><th>Status</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>'
    )


def render_meetings_section(project_data: dict, meetings_dir: Path) -> str:
    rows_html = ""

    if project_data:
        meetings = project_data.get("meetings", []) or []
        for m in meetings:
            mdate = escape(m.get("date", ""))
            title = escape(m.get("title", ""))
            rel = escape(m.get("relevance", ""))
            fathom = m.get("fathom_url", "")
            link_html = (
                f'<a href="{escape(fathom)}" target="_blank" rel="noopener" '
                f'style="color:#5B4FCF;font-size:12px">↗ Recording</a>'
            ) if fathom else ""
            rows_html += f'<tr><td style="white-space:nowrap">{mdate}</td><td>{title}</td><td>{rel}</td><td>{link_html}</td></tr>'

    elif meetings_dir and meetings_dir.exists():
        for folder in sorted(meetings_dir.iterdir()):
            if folder.is_dir():
                date_title = folder.name
                rows_html += f'<tr><td colspan="4" style="font-size:12px;color:{GREY}">{escape(date_title)}</td></tr>'

    if not rows_html:
        return '<p style="color:#9CA3AF;font-style:italic">No meetings synced yet — run /pm:sync to process meeting transcripts.</p>'

    return (
        f'<table class="data-table">'
        f'<thead><tr><th>Date</th><th>Title</th><th>Relevance</th><th>Link</th></tr></thead>'
        f'<tbody>{rows_html}</tbody></table>'
    )


# ── CSS ───────────────────────────────────────────────────────────────────────

CSS = f"""
html {{ scroll-behavior: smooth; }}
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: {LIGHT}; font-family: 'Inter', -apple-system, sans-serif;
       color: {DARK}; min-height: 100vh; }}

/* ── HEADER ── */
.apg-header {{ background: {DARK}; color: #fff; padding: 20px 32px;
              display: flex; align-items: center; gap: 16px;
              border-bottom: 3px solid {COLOR_HIGHLIGHT}; margin-left: 210px; }}
.apg-header .logo {{ font-size: 20px; font-weight: 800; color: #fff; }}
.apg-header .subtitle {{ font-size: 13px; color: #9CA3AF; margin-top: 2px; }}

/* ── SIDEBAR NAV ── */
.sidebar-nav {{ position: fixed; top: 0; left: 0; width: 210px; height: 100vh;
               background: rgba(15,24,37,0.97); padding: 20px 0; z-index: 100;
               overflow-y: auto; border-right: 1px solid #1e293b; }}
.sidebar-nav .nav-header {{ padding: 12px 16px; font-size: 10px; font-weight: 700;
                            text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; }}
.sidebar-nav a {{ display: block; padding: 8px 16px; font-size: 12px; font-weight: 500;
                  color: #94a3b8; text-decoration: none; border-left: 3px solid transparent;
                  transition: all 0.15s; }}
.sidebar-nav a:hover {{ color: #e2e8f0; background: rgba(255,255,255,0.04); }}
.sidebar-nav a.active {{ color: {COLOR_HIGHLIGHT}; border-left-color: {COLOR_HIGHLIGHT};
                         background: rgba(125,255,0,0.06); font-weight: 600; }}
.sidebar-toggle {{ display: none; position: fixed; top: 12px; left: 12px; z-index: 200;
                   background: {DARK}; color: {COLOR_HIGHLIGHT}; border: 1px solid #1e293b;
                   border-radius: 6px; padding: 8px 10px; cursor: pointer; font-size: 16px; }}

/* ── MAIN CANVAS ── */
.main-canvas {{ margin-left: 210px; }}
.section-block {{ background: #fff; border: 1px solid {BORDER}; border-radius: 12px;
                  padding: 28px 28px 24px; margin: 20px 24px; }}
.section-title {{ font-size: 20px; font-weight: 800; color: {DARK};
                  margin-bottom: 18px; padding-bottom: 12px;
                  border-bottom: 2px solid {BORDER}; }}
.subsection-title {{ font-size: 14px; font-weight: 700; color: {DARK};
                     margin: 18px 0 10px; }}

/* ── STATS GRID ── */
.stats-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
               gap: 12px; margin-bottom: 18px; }}
.stat-box {{ background: {LIGHT}; border: 1px solid {BORDER}; border-radius: 10px;
             padding: 14px 12px; text-align: center; }}
.stat-val {{ font-size: 24px; font-weight: 800; color: {DARK}; letter-spacing: -0.03em;
             margin-bottom: 2px; }}
.stat-label {{ font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em;
               color: {GREY}; }}

/* ── INFO CARD ── */
.info-card {{ background: {LIGHT}; border: 1px solid {BORDER}; border-radius: 8px;
              padding: 14px 16px; margin-bottom: 16px; }}
.info-row {{ display: flex; gap: 12px; padding: 5px 0; font-size: 13px;
             border-bottom: 1px solid {BORDER}; }}
.info-row:last-child {{ border-bottom: none; }}
.info-label {{ font-weight: 600; color: {GREY}; min-width: 130px; flex-shrink: 0; }}

/* ── DATA TABLE ── */
.data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 12px; }}
.data-table th {{ background: {LIGHT}; font-weight: 700; font-size: 11px;
                  text-transform: uppercase; letter-spacing: .05em; color: {GREY};
                  padding: 8px 12px; text-align: left; border-bottom: 2px solid {BORDER}; }}
.data-table td {{ padding: 8px 12px; border-bottom: 1px solid {BORDER};
                  vertical-align: top; line-height: 1.5; color: {DARK}; }}
.data-table tr:last-child td {{ border-bottom: none; }}

/* ── SCOPE LISTS ── */
.scope-list {{ padding-left: 0; list-style: none; margin-bottom: 12px; }}
.scope-list li {{ padding: 7px 12px 7px 28px; position: relative; font-size: 13px;
                   line-height: 1.5; border-bottom: 1px solid {BORDER}; }}
.scope-list li:last-child {{ border-bottom: none; }}
.scope-list li::before {{ position: absolute; left: 8px; top: 8px; }}
.in-scope li::before {{ content: "✓"; color: #10B981; font-weight: 700; }}
.out-scope li::before {{ content: "✗"; color: #EF4444; font-weight: 700; }}

/* ── PROCESS MAP ── */
.zone {{ border-radius: 14px; padding: 20px 22px 24px; margin-bottom: 20px;
         background: #fff; border: 1px solid {BORDER};
         box-shadow: 0 1px 8px rgba(15,24,37,0.06); position: relative; }}
.zone-title {{ font-size: 17px; font-weight: 800; margin-bottom: 3px; color: {DARK}; }}
.zone-subtitle {{ font-size: 11px; color: {GREY}; margin-bottom: 14px; }}

@media (max-width: 768px) {{
  .sidebar-nav {{ transform: translateX(-100%); transition: transform 0.2s; }}
  .sidebar-nav.open {{ transform: translateX(0); }}
  .sidebar-toggle {{ display: block; }}
  .apg-header, .main-canvas {{ margin-left: 0; }}
}}
"""

SCROLL_SPY_JS = """
(function() {
  var sections = document.querySelectorAll('.section-block[id]');
  var navLinks = document.querySelectorAll('.sidebar-nav a');
  if (!sections.length || !navLinks.length) return;
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        navLinks.forEach(function(l) { l.classList.remove('active'); });
        var active = document.querySelector('.sidebar-nav a[data-target="' + entry.target.id + '"]');
        if (active) active.classList.add('active');
      }
    });
  }, { rootMargin: '-10% 0px -70% 0px' });
  sections.forEach(function(s) { observer.observe(s); });
  navLinks.forEach(function(link) {
    link.addEventListener('click', function(e) {
      e.preventDefault();
      var target = document.getElementById(this.getAttribute('data-target'));
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      document.getElementById('sidebarNav').classList.remove('open');
    });
  });
})();
"""


# ── HTML assembler ────────────────────────────────────────────────────────────

def build_html(project: dict, client: dict, project_data: dict,
               process_data: dict, materials_summary: dict,
               materials_dir: Path, meetings_dir: Path,
               company: str, project_name: str, generated: str) -> str:

    sections = [
        ("project-overview", "Project Overview"),
        ("process-map", "Current Process Map"),
        ("action-items", "Action Items"),
        ("tasks", "Tasks"),
        ("decisions", "Key Decisions"),
        ("meetings", "Meeting Context"),
        ("materials", "Reference Materials"),
    ]

    nav_links = "".join(
        f'<a href="#{sid}" data-target="{sid}">{slabel}</a>'
        for sid, slabel in sections
    )
    sidebar_html = (
        f'<nav class="sidebar-nav" id="sidebarNav">'
        f'<div class="nav-header">Developer Brief</div>'
        + nav_links
        + f'</nav>'
        f'<button class="sidebar-toggle" id="sidebarToggle" '
        f'onclick="document.getElementById(\'sidebarNav\').classList.toggle(\'open\')">'
        f'&#9776;</button>'
    )

    header_html = f"""
    <div class="apg-header">
      <img src="{LOGO_URL}" alt="{COMPANY_NAME}" style="height:38px;width:auto;display:block;border-radius:8px">
      <div>
        <div class="logo">{COMPANY_NAME}</div>
        <div class="subtitle">Developer Brief</div>
      </div>
      <div style="margin-left:auto;text-align:right">
        <div style="font-weight:700;font-size:16px;color:#fff">{escape(company)}</div>
        <div style="font-size:12px;color:#9CA3AF">{escape(project_name)} &middot; {generated}</div>
      </div>
    </div>"""

    def section_block(sid, title, content):
        return (
            f'<div class="section-block" id="{sid}">'
            f'<div class="section-title">{title}</div>'
            + content
            + f'</div>'
        )

    blocks = [
        section_block("project-overview", "Project Overview", render_project_overview(project, client)),
        section_block("process-map", "Current Process Map", render_process_map_section(process_data)),
        section_block("action-items", "Action Items", render_action_items_section(project_data)),
        section_block("tasks", "Tasks", render_tasks_section(project_data)),
        section_block("decisions", "Key Decisions", render_decisions_section(project_data)),
        section_block("meetings", "Meeting Context", render_meetings_section(project_data, meetings_dir)),
        section_block("materials", "Reference Materials", render_materials_section(materials_summary, materials_dir)),
    ]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(company)} — Developer Brief</title>
{FAVICON}
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
{sidebar_html}
{header_html}
<div class="main-canvas">
{"".join(blocks)}
<div style="height:60px"></div>
</div>
<script>{SCROLL_SPY_JS}</script>
</body>
</html>"""


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate developer brief HTML")
    parser.add_argument("--client-slug", required=True, help="e.g. acme-corp")
    parser.add_argument("--project-slug", required=True, help="e.g. scheduling-plugin")
    args = parser.parse_args()

    client_slug = args.client_slug
    project_slug = args.project_slug

    client_dir = get_client_dir(config, client_slug)
    project_dir = get_project_dir(config, client_slug, project_slug)

    print(f"Loading data for {client_slug} / {project_slug}...")

    client = load_json(client_dir / "client.json") or {}
    project = load_json(project_dir / "project.json") or {}
    project_data = load_json(project_dir / "project-data.json")
    process_data = load_json(project_dir / "scope" / "process-data.json")
    materials_summary = load_json(project_dir / "scope" / "materials-summary.json")

    materials_dir = client_dir / "materials"
    meetings_dir = client_dir / "meetings"

    print(f"  client.json:          {'ok' if client else 'missing'}")
    print(f"  project.json:         {'ok' if project else 'missing'}")
    print(f"  project-data.json:    {'ok' if project_data else 'not found (ok)'}")
    print(f"  process-data.json:    {'ok' if process_data else 'not found (ok)'}")
    print(f"  materials-summary.json: {'ok' if materials_summary else 'not found (ok)'}")
    print()

    company = (
        client.get("company_name") or
        client.get("name") or
        project.get("client_company") or
        client_slug
    )
    project_name = (
        project.get("name") or
        project.get("engagement_name") or
        project_slug
    )
    generated = datetime.now().strftime("%d %b %Y")

    html = build_html(
        project=project,
        client=client,
        project_data=project_data,
        process_data=process_data,
        materials_summary=materials_summary,
        materials_dir=materials_dir,
        meetings_dir=meetings_dir,
        company=company,
        project_name=project_name,
        generated=generated,
    )

    out_dir = project_dir / "handoff"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "developer-brief.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Developer brief written to: {out_path}")


if __name__ == "__main__":
    main()
