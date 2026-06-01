#!/usr/bin/env python3
"""
generate_handoff.py — Developer Handoff Package generator for PM Plugin

Produces HTML (and optionally PDF) artifacts for the handoff/ folder:
  - meeting-extractions.html  — Relevant transcript segments with recording links
  - resource-index.html       — Materials catalog (Looms, sheets, docs)

Usage:
  python3 generate_handoff.py \\
    --client-slug acme-corp \\
    --project-slug scheduling-plugin \\
    --output meeting-summary

  --output accepts: meeting-summary | resource-index | all
"""

import argparse
import json
import sys
from datetime import datetime
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config, get_brand_tokens, get_client_dir, get_project_dir

# ── WeasyPrint (optional) ─────────────────────────────────────────────────────
try:
    import weasyprint
    HAS_WEASYPRINT = True
except (ImportError, OSError, Exception):
    HAS_WEASYPRINT = False


# ─── Load config at module level so it fails loudly if config.yaml isn't set up ──

config = load_config()
tokens = get_brand_tokens(config)

LOGO_URL = tokens["COMPANY_LOGO_URL"]
COMPANY_NAME = tokens["COMPANY_NAME"]
COLOR_HIGHLIGHT = tokens["COLOR_HIGHLIGHT"]
COLOR_ACCENT = tokens["COLOR_ACCENT"]
COLOR_BG = tokens["COLOR_BG"]

# Neutral UI colors
GREY = "#64748b"
LIGHT = "#f7f9fc"
BORDER = "#e2e8f0"
DARK = "#0f1825"
LIME_TEXT = "#166534"
WHITE = "#ffffff"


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


# ── Print CSS ─────────────────────────────────────────────────────────────────

PRINT_CSS = f"""
@page {{
  size: A4 portrait;
  margin: 20mm 16mm 18mm;
  @bottom-center {{
    content: counter(page) " / " counter(pages);
    font-size: 10px;
    color: {GREY};
    font-family: 'Inter', -apple-system, sans-serif;
  }}
}}
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: 'Inter', -apple-system, sans-serif;
  color: {DARK};
  font-size: 12px;
  line-height: 1.6;
  background: #fff;
}}
h1 {{ font-size: 22px; font-weight: 800; color: {DARK}; margin-bottom: 6px; }}
h2 {{ font-size: 16px; font-weight: 700; color: {DARK}; margin: 18px 0 10px;
     padding-bottom: 6px; border-bottom: 2px solid {BORDER}; page-break-after: avoid; }}
h3 {{ font-size: 13px; font-weight: 700; color: {DARK}; margin: 14px 0 8px; page-break-after: avoid; }}
p {{ margin-bottom: 8px; line-height: 1.7; }}
a {{ color: #5B4FCF; text-decoration: none; }}
.page-header {{
  background: {DARK};
  color: #fff;
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  border-bottom: 3px solid {COLOR_HIGHLIGHT};
  margin-bottom: 20px;
}}
.page-header img {{ width: 36px; height: 36px; border-radius: 6px; }}
.page-header .title {{ font-size: 18px; font-weight: 800; }}
.page-header .subtitle {{ font-size: 11px; color: #9CA3AF; margin-top: 2px; }}
.section {{ margin-bottom: 20px; page-break-inside: avoid; }}
.section-title {{
  font-size: 15px; font-weight: 800; color: {DARK};
  margin-bottom: 12px; padding-bottom: 8px;
  border-bottom: 2px solid {BORDER};
}}
.subsection-title {{ font-size: 12px; font-weight: 700; color: {DARK}; margin: 12px 0 6px; }}
.data-table {{
  width: 100%; border-collapse: collapse; font-size: 11px; margin-bottom: 10px;
}}
.data-table th {{
  background: {LIGHT}; font-weight: 700; font-size: 9px;
  text-transform: uppercase; letter-spacing: .05em; color: {GREY};
  padding: 6px 10px; text-align: left; border-bottom: 2px solid {BORDER};
}}
.data-table td {{
  padding: 6px 10px; border-bottom: 1px solid {BORDER};
  vertical-align: top; line-height: 1.4; color: {DARK};
}}
.data-table tr:last-child td {{ border-bottom: none; }}
.tool-tag {{
  display: inline-block; font-size: 9px; font-weight: 600;
  background: #f0fdf4; color: {LIME_TEXT}; border: 1px solid #bbf7d0;
  padding: 1px 7px; border-radius: 12px; margin: 1px;
}}
.segment-card {{
  border: 1px solid {BORDER}; border-radius: 8px; padding: 12px 16px; margin-bottom: 12px;
  page-break-inside: avoid;
}}
.segment-header {{
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 8px; gap: 10px;
}}
.segment-time {{
  font-size: 11px; font-weight: 700; color: {LIME_TEXT};
  background: #f0fdf4; border: 1px solid #bbf7d0;
  padding: 2px 8px; border-radius: 4px; white-space: nowrap;
}}
.segment-speakers {{ font-size: 10px; color: {GREY}; }}
.segment-summary {{ font-size: 12px; font-weight: 600; color: {DARK}; margin-bottom: 6px; }}
.segment-quote {{
  font-size: 11px; color: #374151; font-style: italic;
  background: {LIGHT}; border-left: 3px solid {COLOR_HIGHLIGHT};
  padding: 4px 8px; margin-bottom: 3px; line-height: 1.5;
}}
.fathom-link {{
  display: inline-block; margin-top: 6px; font-size: 10px; font-weight: 600;
  color: #5B4FCF; border: 1px solid #a5b4fc; border-radius: 4px; padding: 2px 8px;
}}
.meeting-section {{
  margin-bottom: 20px; page-break-inside: avoid;
}}
.meeting-title-bar {{
  background: {DARK}; color: #fff; padding: 8px 14px; border-radius: 6px 6px 0 0;
  display: flex; justify-content: space-between; align-items: center;
}}
.meeting-title-bar .mtb-title {{ font-size: 13px; font-weight: 700; }}
.meeting-title-bar .mtb-date {{ font-size: 10px; color: #9CA3AF; }}
.meeting-body {{
  border: 1px solid {BORDER}; border-top: none;
  border-radius: 0 0 6px 6px; padding: 12px 14px;
}}
.no-segments {{
  font-size: 11px; color: {GREY}; font-style: italic; padding: 6px 0;
}}
.loom-card {{
  border: 1px solid {BORDER}; border-radius: 6px; padding: 10px 12px; margin-bottom: 8px;
  page-break-inside: avoid;
}}
.loom-title {{ font-size: 12px; font-weight: 700; color: {DARK}; margin-bottom: 4px; }}
.loom-meta {{ font-size: 10px; color: {GREY}; margin-bottom: 4px; }}
.loom-summary {{ font-size: 11px; color: #374151; line-height: 1.5; }}
.loom-tools {{ margin-top: 6px; }}
.relevance-badge {{
  display: inline-block; font-size: 9px; font-weight: 700;
  padding: 1px 7px; border-radius: 10px; letter-spacing: .4px; text-transform: uppercase;
}}
.relevance-high {{ background: #D1FAE5; color: #065F46; }}
.relevance-medium {{ background: #FEF3C7; color: #92400e; }}
.relevance-low {{ background: #F3F4F6; color: #6B7280; }}
.relevance-none {{ background: #F3F4F6; color: #9CA3AF; }}
"""


# ── HTML shell ────────────────────────────────────────────────────────────────

def html_doc(title: str, subtitle: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{PRINT_CSS}</style>
</head>
<body>
<div class="page-header">
  <img src="{LOGO_URL}" alt="{COMPANY_NAME}">
  <div>
    <div class="title">{escape(title)}</div>
    <div class="subtitle">{escape(subtitle)}</div>
  </div>
</div>
{body}
</body>
</html>"""


def write_artifact(path: Path, html: str, label: str):
    """Write HTML and optionally PDF via WeasyPrint."""
    html_path = path.with_suffix(".html")
    html_path.write_text(html, encoding="utf-8")
    print(f"  ok {label} -> {html_path.name}")

    if HAS_WEASYPRINT:
        pdf_path = path.with_suffix(".pdf")
        try:
            weasyprint.HTML(string=html, base_url=str(path.parent)).write_pdf(str(pdf_path))
            size_kb = round(pdf_path.stat().st_size / 1024, 1)
            print(f"  ok {label} PDF -> {pdf_path.name} ({size_kb} KB)")
        except Exception as e:
            print(f"  PDF generation failed: {e}", file=sys.stderr)
    else:
        print(f"  WeasyPrint not installed; HTML only (pip install weasyprint for PDF)")


# ── Meeting Summary ───────────────────────────────────────────────────────────

def generate_meeting_summary(client_slug: str, project_slug: str, out_dir: Path):
    extractions_dir = out_dir / "meeting-extractions"
    if not extractions_dir.exists() or not any(extractions_dir.glob("*.json")):
        print("  No meeting extraction JSONs found in handoff/meeting-extractions/", file=sys.stderr)
        print("  Run /pm:sync and then extract segments before running this.", file=sys.stderr)
        return

    extraction_files = sorted(extractions_dir.glob("*.json"))
    body_parts = []
    total_segments = 0
    meetings_with_content = 0
    fathom_links = []

    for ef in extraction_files:
        data = load_json(ef)
        if not data:
            continue

        folder = data.get("meeting_folder", ef.stem)
        meeting_date = data.get("meeting_date", "")
        title = data.get("meeting_title", folder)
        fathom = data.get("fathom_url", "")
        rel = data.get("relevance", "none")
        segments = data.get("relevant_segments", []) or []

        if segments:
            meetings_with_content += 1
            total_segments += len(segments)

        rel_class = f"relevance-{rel}" if rel in ("high", "medium", "low", "none") else "relevance-none"
        rel_badge = f'<span class="relevance-badge {rel_class}">{escape(rel)}</span>'

        meeting_link_html = (
            f'<a href="{escape(fathom)}" style="font-size:10px;color:#5B4FCF">↗ Fathom</a>'
        ) if fathom else ""

        segments_html = ""
        if segments:
            for seg in segments:
                start = escape(seg.get("start_time", ""))
                end_t = escape(seg.get("end_time", ""))
                speakers = ", ".join(seg.get("speakers", []))
                summary = escape(seg.get("topic_summary", ""))
                quotes = seg.get("key_quotes", []) or []
                fl = seg.get("fathom_link", "")

                quotes_html = "".join(
                    f'<div class="segment-quote">{escape(q)}</div>' for q in quotes[:3]
                )
                fathom_btn = (
                    f'<a href="{escape(fl)}" class="fathom-link">↗ Watch ({start})</a>'
                ) if fl else ""

                if fl:
                    fathom_links.append(
                        f"- [{meeting_date} — {title} ({start})]({fl}) — {seg.get('topic_summary','')}"
                    )

                segments_html += f"""
                <div class="segment-card">
                  <div class="segment-header">
                    <div class="segment-time">{start} – {end_t}</div>
                    <div class="segment-speakers">{escape(speakers)}</div>
                  </div>
                  <div class="segment-summary">{summary}</div>
                  {quotes_html}
                  {fathom_btn}
                </div>"""
        else:
            segments_html = '<div class="no-segments">No relevant segments for this project.</div>'

        fathom_header_link = (
            f'<a href="{escape(fathom)}" style="font-size:10px;color:#9CA3AF;margin-left:8px">↗ Full recording</a>'
        ) if fathom else ""

        body_parts.append(f"""
        <div class="meeting-section">
          <div class="meeting-title-bar">
            <div class="mtb-title">{escape(title)}</div>
            <div style="display:flex;align-items:center;gap:10px">
              {rel_badge}
              <span class="mtb-date">{escape(meeting_date)}</span>
              {fathom_header_link}
            </div>
          </div>
          <div class="meeting-body">{segments_html}</div>
        </div>""")

    summary_bar = (
        f'<div style="background:{DARK};color:#fff;padding:10px 16px;border-radius:6px;'
        f'margin-bottom:16px;font-size:12px">'
        f'<strong>{total_segments} relevant segments</strong> across '
        f'<strong>{meetings_with_content}</strong> of {len(extraction_files)} meetings</div>'
    )

    now = datetime.now().strftime("%d %B %Y")
    body_parts.append(
        f'<p style="font-size:10px;color:{GREY};margin-top:20px;text-align:right">'
        f'Generated {now} by {COMPANY_NAME}</p>'
    )

    project_slug_display = project_slug.replace("-", " ").title()
    html = html_doc(
        title=f"Meeting Extractions — {project_slug_display}",
        subtitle=f"Relevant discussion segments · {client_slug}",
        body=summary_bar + "\n".join(body_parts),
    )
    write_artifact(out_dir / "meeting-extractions", html, "Meeting Extractions")

    # Also write meeting-links.md
    links_path = out_dir / "meeting-links.md"
    links_md = f"# Meeting Links — {project_slug}\n\nTimestamped deep links for relevant segments.\n\n"
    links_md += "\n".join(fathom_links) if fathom_links else "_No segments with recording links found._"
    links_path.write_text(links_md, encoding="utf-8")
    print(f"  ok Meeting Links -> meeting-links.md ({len(fathom_links)} links)")


# ── Resource Index ────────────────────────────────────────────────────────────

def generate_resource_index(client_slug: str, project_slug: str, out_dir: Path):
    client_dir = get_client_dir(config, client_slug)
    project_dir = get_project_dir(config, client_slug, project_slug)
    materials_dir = client_dir / "materials"

    loom_index_path = materials_dir / "looms" / "loom-index.json"

    body_parts = []

    # ── Loom recordings ────────────────────────────────────────────────────
    looms = load_json(loom_index_path) or []
    if looms:
        loom_cards = ""
        looms_dir = materials_dir / "looms"
        for loom in looms:
            lid = loom.get("id", "")
            title = loom.get("title", lid)
            url = loom.get("url", "")
            loom_date = loom.get("date", "")

            analysis = load_json(looms_dir / f"{lid}.analysis.json") or {}
            summary = escape(analysis.get("summary", ""))
            duration = escape(str(analysis.get("duration_estimate", "") or ""))
            tools = analysis.get("systems_and_tools_used", []) or []

            tools_html = ""
            if tools:
                tool_tags = " ".join(
                    f'<span class="tool-tag">{escape(t.get("name","") if isinstance(t,dict) else str(t))}</span>'
                    for t in tools[:6]
                )
                tools_html = f'<div class="loom-tools">{tool_tags}</div>'

            title_display = escape(title)
            url_link = (
                f'<a href="{escape(url)}" style="font-size:10px;color:#5B4FCF;margin-left:8px">↗ Watch</a>'
            ) if url else ""

            loom_cards += f"""
            <div class="loom-card">
              <div class="loom-title">{title_display}{url_link}</div>
              <div class="loom-meta">{loom_date} · {duration}</div>
              {f'<div class="loom-summary">{summary}</div>' if summary else ""}
              {tools_html}
            </div>"""

        body_parts.append(
            f'<div class="section">'
            f'<div class="section-title">Loom Recordings ({len(looms)})</div>'
            f'{loom_cards}'
            f'</div>'
        )

    # ── Sheet exports ──────────────────────────────────────────────────────
    sheets_dir = materials_dir / "sheets"
    if sheets_dir.exists():
        sheet_files = [f for f in sorted(sheets_dir.rglob("*.json")) if not f.name.startswith(".")]
        if sheet_files:
            rows = ""
            for sf in sheet_files:
                rel = sf.relative_to(materials_dir)
                size_kb = round(sf.stat().st_size / 1024, 1)
                tab_name = sf.stem.replace("-", " ").replace("_", " ")
                rows += (
                    f'<tr>'
                    f'<td style="font-size:11px;font-family:monospace">{escape(str(rel))}</td>'
                    f'<td>{escape(tab_name)}</td>'
                    f'<td style="text-align:right">{size_kb} KB</td>'
                    f'</tr>'
                )
            body_parts.append(
                f'<div class="section">'
                f'<div class="section-title">Sheet Exports ({len(sheet_files)} files)</div>'
                f'<table class="data-table">'
                f'<thead><tr><th>File</th><th>Tab</th><th>Size</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
                f'</div>'
            )

    # ── Other materials ────────────────────────────────────────────────────
    if materials_dir.exists():
        skip_dirs = {"looms", "sheets"}
        skip_exts = {".json", ".py", ".pyc"}
        other_files = [
            f for f in sorted(materials_dir.rglob("*"))
            if f.is_file()
            and not f.name.startswith(".")
            and f.parent.name not in skip_dirs
            and f.suffix.lower() not in skip_exts
        ]
        if other_files:
            rows = ""
            for of in other_files:
                rel = of.relative_to(materials_dir)
                size_kb = round(of.stat().st_size / 1024, 1)
                rows += (
                    f'<tr>'
                    f'<td style="font-family:monospace;font-size:11px">{escape(str(rel))}</td>'
                    f'<td style="text-align:right">{size_kb} KB</td>'
                    f'</tr>'
                )
            body_parts.append(
                f'<div class="section">'
                f'<div class="section-title">Other Materials ({len(other_files)} files)</div>'
                f'<table class="data-table">'
                f'<thead><tr><th>File</th><th>Size</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
                f'</div>'
            )

    if not body_parts:
        print("  No materials found; skipping resource index.", file=sys.stderr)
        return

    now = datetime.now().strftime("%d %B %Y")
    body_parts.append(
        f'<p style="font-size:10px;color:{GREY};margin-top:20px;text-align:right">'
        f'Generated {now} by {COMPANY_NAME}</p>'
    )

    html = html_doc(
        title=f"Resource Index — {project_slug.replace('-',' ').title()}",
        subtitle=f"Supporting materials · {client_slug}",
        body="\n".join(body_parts),
    )
    write_artifact(out_dir / "resource-index", html, "Resource Index")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate developer handoff package artifacts.")
    parser.add_argument("--client-slug", required=True)
    parser.add_argument("--project-slug", required=True)
    parser.add_argument(
        "--output",
        required=True,
        choices=["meeting-summary", "resource-index", "all"],
    )
    args = parser.parse_args()

    project_dir = get_project_dir(config, args.client_slug, args.project_slug)
    out_dir = project_dir / "handoff"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "meeting-extractions").mkdir(exist_ok=True)

    print(f"\nHandoff generator — {args.client_slug} / {args.project_slug}")
    print(f"Output: {out_dir}\n")

    if not HAS_WEASYPRINT:
        print("Note: WeasyPrint not installed — HTML only (no PDF output).")
        print("      Install with: pip install weasyprint\n")

    run = args.output
    if run in ("meeting-summary", "all"):
        print("-> Meeting Extractions")
        generate_meeting_summary(args.client_slug, args.project_slug, out_dir)

    if run in ("resource-index", "all"):
        print("-> Resource Index")
        generate_resource_index(args.client_slug, args.project_slug, out_dir)

    print(f"\nDone. Artifacts written to: {out_dir}")


if __name__ == "__main__":
    main()
