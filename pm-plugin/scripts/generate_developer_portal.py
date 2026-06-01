#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_developer_portal.py — Developer portal generator for PM plugin.

Generates a developer-facing portal hub from project data.

Steps:
  1. Generates developer-portal/index.html — a clean hub page with:
       - Project overview and key stats
       - Links to generated deliverables (process-map.html, automation-approach.html, etc.)
       - Session/meeting list with recording links
       - No pricing, no ROI figures

Usage:
  python3 generate_developer_portal.py \
    --client-slug {slug} \
    --project-slug {project-slug}

Output:
  data/clients/{slug}/{project-slug}/handoff/developer-portal/index.html
"""

import argparse
import json
import sys
from datetime import datetime
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config, get_brand_tokens, get_client_dir, get_project_dir


# ─── Load config at module level so it fails loudly if config.yaml isn't set up ──

config = load_config()
tokens = get_brand_tokens(config)

COMPANY_NAME = tokens["COMPANY_NAME"]
LOGO_URL = tokens["COMPANY_LOGO_URL"]
COLOR_HIGHLIGHT = tokens["COLOR_HIGHLIGHT"]
COLOR_ACCENT = tokens["COLOR_ACCENT"]
COLOR_BG = tokens["COLOR_BG"]

# Neutral UI colors
GREY = "#64748b"
LIGHT = "#f7f9fc"
BORDER = "#e2e8f0"
DARK = "#0f1825"
LIME_TEXT = "#166534"


# ── Data loaders ──────────────────────────────────────────────────────────────

def load_json(path: Path):
    if not path.exists():
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None


def load_meeting_metadata(meetings_dir: Path) -> list[dict]:
    """Load metadata.json files from meetings folder."""
    meetings = []
    if not meetings_dir.exists():
        return meetings
    for meta_path in sorted(meetings_dir.glob("*/metadata.json")):
        try:
            with open(meta_path) as f:
                meta = json.load(f)
            meetings.append(meta)
        except Exception:
            pass
    return meetings


def _fmt_date(raw: str) -> str:
    try:
        return datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").strftime("%d %b %Y")
    except (ValueError, TypeError):
        pass
    try:
        return datetime.strptime(raw[:10], "%Y-%m-%d").strftime("%d %b %Y")
    except (ValueError, TypeError):
        return escape(str(raw)) if raw else ""


def _fmt_duration(seconds: int) -> str:
    if not seconds:
        return ""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    if h:
        return f"{h}h {m}m"
    return f"{m}m"


# ── Hub page generator ────────────────────────────────────────────────────────

def generate_hub_page(
    project: dict,
    client: dict,
    project_data: dict,
    project_dir: Path,
    meeting_meta: list[dict],
    available_files: list[str],
) -> str:
    company = escape((client or {}).get("company_name") or (client or {}).get("name") or "Client")
    project_name = escape((project or {}).get("name") or (project or {}).get("engagement_name") or "Project")
    generated = datetime.now().strftime("%d %b %Y")

    # Stats
    meetings_list = (project_data or {}).get("meetings", []) or []
    n_meetings = len(meetings_list) or len(meeting_meta)
    action_items = (project_data or {}).get("action_items", []) or []
    open_actions = [a for a in action_items if a.get("status", "open") not in ("done", "wont_do", "cancelled")]
    tasks = (project_data or {}).get("tasks", []) or []
    open_tasks = [t for t in tasks if t.get("status", "open") not in ("done", "wont_do", "cancelled")]

    # Meeting cards from project-data.json meetings list
    session_cards_html = ""
    _meta_by_url: dict = {}
    for m in meeting_meta:
        url = m.get("fathom_url") or m.get("share_url") or ""
        if url:
            _meta_by_url[url] = m

    meeting_sources = meetings_list if meetings_list else [
        {"title": m.get("title", ""), "date": m.get("date", ""), "fathom_url": m.get("fathom_url") or m.get("share_url") or ""}
        for m in meeting_meta
    ]

    for i, m in enumerate(meeting_sources):
        s_num = i + 1
        s_date = _fmt_date(m.get("date", ""))
        s_title = escape(m.get("title", f"Meeting {s_num}"))
        fathom_url = m.get("fathom_url", "") or m.get("share_url", "")
        relevance = escape(m.get("relevance", ""))

        meta = _meta_by_url.get(fathom_url, {})
        duration = _fmt_duration(meta.get("duration_seconds", 0))
        duration_html = f'<span class="session-duration">{duration}</span>' if duration else ""

        fathom_btn = ""
        if fathom_url:
            fathom_btn = f'<a href="{escape(fathom_url)}" target="_blank" rel="noopener" class="fathom-btn">&#9654; Watch Recording</a>'

        session_cards_html += f"""
    <div class="session-card">
      <div class="session-card-head">
        <span class="session-badge">Meeting {s_num}</span>
        <span class="session-date">{s_date}</span>
        {duration_html}
      </div>
      <div class="session-title">{s_title}</div>
      {"<div class='session-summary'>" + relevance + "</div>" if relevance else ""}
      {fathom_btn}
    </div>"""

    # Deliverable links
    page_defs = [
        ("../proposal.html", "📄", "Proposal", "Project scope, timeline, and pricing."),
        ("../scope/process-map.html", "🗺️", "Process Map", "Interactive BPMN-style map of the current process."),
        ("../automation/automation-approach.html", "⚙️", "Automation Approach", "Phase collapse, time savings, and build plan."),
        ("developer-brief.html", "📋", "Developer Brief", "Full reference: project overview, decisions, tasks, and materials."),
    ]

    deliverable_links_html = ""
    for href, icon, label, desc in page_defs:
        # Resolve relative path from portal dir to check if file exists
        target_path = project_dir / "handoff" / "developer-portal" / href
        target_path = target_path.resolve()
        file_exists = target_path.exists()
        card_style = "" if file_exists else ' style="opacity:0.5;pointer-events:none"'
        status_badge = "" if file_exists else ' <span style="font-size:10px;color:#94a3b8">(not yet generated)</span>'

        deliverable_links_html += f"""
    <a href="{href}" target="_blank" class="deliverable-card"{card_style}>
      <div class="deliverable-icon">{icon}</div>
      <div>
        <div class="deliverable-label">{label}{status_badge}</div>
        <div class="deliverable-desc">{desc}</div>
      </div>
      <span class="deliverable-arrow">&rarr;</span>
    </a>"""

    # Project status
    status = escape((project or {}).get("status", ""))
    overview = escape((project or {}).get("overview", "") or "")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{company} — Developer Portal</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
:root {{
  --bg: {LIGHT};
  --card: #ffffff;
  --border: {BORDER};
  --highlight: {COLOR_HIGHLIGHT};
  --highlight-text: {LIME_TEXT};
  --muted: {GREY};
  --fg: {DARK};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--bg);
  color: var(--fg);
  font-size: 15px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}}
a {{ color: inherit; text-decoration: none; }}

/* Nav */
.nav {{
  position: sticky; top: 0; z-index: 100;
  background: rgba(247,249,252,0.94);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
  padding: 0 24px;
}}
.nav-inner {{
  max-width: 960px; margin: 0 auto;
  display: flex; align-items: center; justify-content: space-between;
  height: 60px;
}}
.nav-title {{ font-size: 14px; font-weight: 700; color: var(--fg); }}
.nav-badge {{
  font-size: 11px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.06em; color: var(--highlight-text);
  background: rgba(125,255,0,0.12); border: 1px solid rgba(125,255,0,0.3);
  padding: 3px 10px; border-radius: 20px;
}}

/* Hero */
.hero {{
  background: {DARK}; color: #fff; padding: 48px 24px;
  border-bottom: 3px solid var(--highlight);
}}
.hero-inner {{ max-width: 960px; margin: 0 auto; }}
.hero-label {{
  font-size: 11px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: var(--highlight); margin-bottom: 12px;
}}
.hero-title {{ font-size: 32px; font-weight: 900; letter-spacing: -0.03em; margin-bottom: 8px; }}
.hero-sub {{ font-size: 15px; color: rgba(255,255,255,0.6); margin-bottom: 24px; max-width: 640px; }}
.hero-stats {{
  display: flex; gap: 32px; margin-top: 24px; flex-wrap: wrap;
}}
.hero-stat-val {{ font-size: 24px; font-weight: 800; color: var(--highlight); }}
.hero-stat-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: rgba(255,255,255,0.5); }}

/* Container */
.container {{ max-width: 960px; margin: 0 auto; padding: 40px 24px; }}

/* Section */
.section {{ margin-bottom: 48px; }}
.section-label {{
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: var(--highlight-text); margin-bottom: 8px;
}}
.section-heading {{ font-size: 22px; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 6px; }}
.section-sub {{ font-size: 14px; color: var(--muted); margin-bottom: 24px; }}

/* Session cards */
.sessions-grid {{
  display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}}
.session-card {{
  background: var(--card); border: 1px solid var(--border);
  border-radius: 12px; padding: 20px;
}}
.session-card-head {{
  display: flex; align-items: center; gap: 8px;
  margin-bottom: 10px; flex-wrap: wrap;
}}
.session-badge {{
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.06em; background: {DARK}; color: var(--highlight);
  padding: 3px 8px; border-radius: 4px;
}}
.session-date {{ font-size: 12px; color: var(--muted); }}
.session-duration {{ font-size: 12px; color: var(--muted); margin-left: auto; }}
.session-title {{ font-size: 15px; font-weight: 700; margin-bottom: 6px; }}
.session-summary {{ font-size: 13px; color: var(--muted); margin-bottom: 10px; line-height: 1.5; }}
.fathom-btn {{
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 12px; font-weight: 700;
  background: var(--highlight); color: {DARK};
  padding: 7px 14px; border-radius: 6px; margin-top: 4px;
  transition: opacity 0.15s;
}}
.fathom-btn:hover {{ opacity: 0.85; }}

/* Deliverable cards */
.deliverables-list {{ display: flex; flex-direction: column; gap: 12px; }}
.deliverable-card {{
  display: flex; align-items: center; gap: 16px;
  background: var(--card); border: 1px solid var(--border);
  border-radius: 12px; padding: 18px 20px;
  transition: border-color 0.15s, box-shadow 0.15s;
}}
.deliverable-card:hover {{
  border-color: var(--highlight); box-shadow: 0 2px 12px rgba(125,255,0,0.1);
}}
.deliverable-icon {{ font-size: 24px; flex-shrink: 0; }}
.deliverable-label {{ font-size: 15px; font-weight: 700; margin-bottom: 2px; }}
.deliverable-desc {{ font-size: 13px; color: var(--muted); line-height: 1.4; }}
.deliverable-arrow {{ font-size: 18px; color: var(--muted); margin-left: auto; flex-shrink: 0; }}

/* Footer */
.footer {{
  border-top: 1px solid var(--border); padding: 24px;
  text-align: center; font-size: 12px; color: var(--muted);
}}

@media (max-width: 640px) {{
  .hero {{ padding: 32px 20px; }}
  .hero-title {{ font-size: 24px; }}
  .hero-stats {{ gap: 20px; }}
  .sessions-grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>

<nav class="nav">
  <div class="nav-inner">
    <span class="nav-title">{company} — {project_name}</span>
    <span class="nav-badge">Developer Portal</span>
  </div>
</nav>

<div class="hero">
  <div class="hero-inner">
    <div class="hero-label">Developer Portal</div>
    <div class="hero-title">{company}</div>
    {f'<div class="hero-sub">{overview}</div>' if overview else ""}
    <div class="hero-stats">
      <div class="hero-stat">
        <div class="hero-stat-val">{n_meetings}</div>
        <div class="hero-stat-label">Meetings</div>
      </div>
      <div class="hero-stat">
        <div class="hero-stat-val">{len(open_actions)}</div>
        <div class="hero-stat-label">Open actions</div>
      </div>
      <div class="hero-stat">
        <div class="hero-stat-val">{len(open_tasks)}</div>
        <div class="hero-stat-label">Open tasks</div>
      </div>
      {f'<div class="hero-stat"><div class="hero-stat-val">{status}</div><div class="hero-stat-label">Status</div></div>' if status else ""}
    </div>
  </div>
</div>

<div class="container">

  <div class="section">
    <div class="section-label">Deliverables</div>
    <h2 class="section-heading">Project Files</h2>
    <p class="section-sub">Generated deliverables for this project — open any file to explore.</p>
    <div class="deliverables-list">
      {deliverable_links_html.strip()}
    </div>
  </div>

  {"" if not session_cards_html else f'''
  <div class="section">
    <div class="section-label">Meetings</div>
    <h2 class="section-heading">Recording Links</h2>
    <p class="section-sub">All {n_meetings} meetings — click to watch recordings.</p>
    <div class="sessions-grid">
      {session_cards_html.strip()}
    </div>
  </div>'''}

</div>

<div class="footer">
  {company} &middot; {project_name} &middot; Developer Portal &middot; {generated}
</div>

</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Developer Portal generator")
    parser.add_argument("--client-slug", required=True, help="Client slug")
    parser.add_argument("--project-slug", required=True, help="Project slug")
    args = parser.parse_args()

    client_slug = args.client_slug
    project_slug = args.project_slug

    print(f"Developer portal — {client_slug} / {project_slug}")

    client_dir = get_client_dir(config, client_slug)
    project_dir = get_project_dir(config, client_slug, project_slug)

    client = load_json(client_dir / "client.json") or {}
    project = load_json(project_dir / "project.json") or {}
    project_data = load_json(project_dir / "project-data.json")
    meeting_meta = load_meeting_metadata(client_dir / "meetings")

    # Ensure output dir
    out_dir = project_dir / "handoff" / "developer-portal"
    out_dir.mkdir(parents=True, exist_ok=True)

    hub_html = generate_hub_page(
        project=project,
        client=client,
        project_data=project_data,
        project_dir=project_dir,
        meeting_meta=meeting_meta,
        available_files=[],
    )

    hub_path = out_dir / "index.html"
    hub_path.write_text(hub_html, encoding="utf-8")

    print(f"  Generated: {hub_path}")

    result = {
        "status": "ok",
        "client_slug": client_slug,
        "project_slug": project_slug,
        "output_dir": str(out_dir),
        "generated": [str(hub_path)],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
