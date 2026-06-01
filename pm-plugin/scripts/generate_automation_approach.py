#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_automation_approach.py — Automation approach HTML generator.

Reads:
  data/clients/{slug}/{project-slug}/automation/automation-plan.json
  data/clients/{slug}/{project-slug}/scope/process-data.json

Generates:
  data/clients/{slug}/{project-slug}/automation/automation-approach.html

Usage:
  python3 generate_automation_approach.py \
    --client-slug {slug} \
    --project-slug {project-slug}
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

PAGE_BG = "#f1f5f9"
SURFACE = "#ffffff"
SURFACE_2 = "#f8fafc"
BORDER = "#e2e8f0"
BORDER_STRONG = "#cbd5e1"
TEXT = "#1e293b"
TEXT_MUTED = "#64748b"
TEXT_LIGHT = "#94a3b8"
ACCENT = "#2563eb"


def load_data(client_slug: str, project_slug: str) -> tuple[dict, dict]:
    project_dir = get_project_dir(config, client_slug, project_slug)
    plan_path = project_dir / "automation" / "automation-plan.json"
    process_path = project_dir / "scope" / "process-data.json"

    if not plan_path.exists():
        print(f"ERROR: automation-plan.json not found at {plan_path}", file=sys.stderr)
        sys.exit(1)
    if not process_path.exists():
        print(f"ERROR: process-data.json not found at {process_path}", file=sys.stderr)
        sys.exit(1)

    with open(plan_path) as f:
        plan = json.load(f)
    with open(process_path) as f:
        process = json.load(f)

    return plan, process


def parse_minutes(time_str: str) -> int:
    """Extract a representative minute value from strings like '30–45 min' or '3–5 hours/day'."""
    import re
    if not time_str:
        return 0
    s = time_str.lower()
    # hours
    m = re.search(r'(\d+)[–\-](\d+)\s*hour', s)
    if m:
        return (int(m.group(1)) + int(m.group(2))) // 2 * 60
    m = re.search(r'(\d+)\s*hour', s)
    if m:
        return int(m.group(1)) * 60
    # minutes
    m = re.search(r'(\d+)[–\-](\d+)\s*min', s)
    if m:
        return (int(m.group(1)) + int(m.group(2))) // 2
    m = re.search(r'(\d+)\s*min', s)
    if m:
        return int(m.group(1))
    return 0


def format_time(minutes: int) -> str:
    if minutes >= 60:
        h = minutes // 60
        m = minutes % 60
        if m:
            return f"{h}h {m}min"
        return f"{h}h"
    return f"{minutes}min"


def render_phase_collapse_tab(plan: dict, process: dict) -> str:
    strategy = plan.get("strategy", {})
    interactions = strategy.get("interactions", [])
    phases = process.get("phases", [])
    phase_map = {p["phase_id"]: p for p in phases}

    br_map = {r["rule_id"]: r for r in process.get("business_rules", [])}
    pp_map = {p["pain_id"]: p for p in process.get("pain_points", [])}

    interaction_covers = []
    all_covered = set()
    for ix in interactions:
        covered = ix.get("covers_phases", [])
        all_covered.update(covered)
        interaction_covers.append((ix, covered))

    current_mins = parse_minutes(strategy.get("current_time_daily", ""))
    target_mins = parse_minutes(strategy.get("target_time_daily", ""))
    saved_mins = max(0, current_mins - target_mins)

    stats_html = f"""
    <div class="stats-bar">
      <div class="stat">
        <div class="stat-value">{len(phases)}</div>
        <div class="stat-label">phases today</div>
      </div>
      <div class="stat-divider"></div>
      <div class="stat">
        <div class="stat-value">{len(interactions)}</div>
        <div class="stat-label">interactions after</div>
      </div>
      <div class="stat-divider"></div>
      <div class="stat highlight">
        <div class="stat-value">{format_time(saved_mins)}</div>
        <div class="stat-label">saved per day</div>
      </div>
      <div class="stat-divider"></div>
      <div class="stat">
        <div class="stat-value">{escape(strategy.get("current_time_daily", "—"))}</div>
        <div class="stat-label">today</div>
      </div>
      <div class="stat arrow-stat">→</div>
      <div class="stat">
        <div class="stat-value lime">{escape(strategy.get("target_time_daily", "—"))}</div>
        <div class="stat-label">after plugin</div>
      </div>
    </div>"""

    today_html = ""
    for phase in phases:
        pid = phase["phase_id"]
        covered = pid in all_covered
        freq = phase.get("frequency_override", "")
        freq_badge = f'<span class="freq-badge">{escape(freq)}</span>' if freq else ""
        fade_class = "phase-band-covered" if covered else "phase-band-manual"

        steps_html = ""
        for step in phase.get("steps", []):
            dec_icon = ' <span class="decision-icon" title="Decision node">⟁</span>' if step.get("is_decision_node") else ""
            tool = step.get("tool_used", "")
            tool_span = f' <span class="step-tool">{escape(tool)}</span>' if tool else ""
            steps_html += f'<div class="phase-step"><span class="step-id">{escape(step.get("step_id",""))}</span><span class="step-action">{escape(step.get("action",""))}</span>{tool_span}{dec_icon}</div>'

        rules_html = ""
        for br_id in phase.get("business_rules", []):
            br = br_map.get(br_id, {})
            rule_text = br.get("rule", br_id)
            is_auto = br.get("automatable", True)
            badge_class = "rule-badge-auto" if is_auto else "rule-badge-manual"
            rules_html += f'<span class="rule-badge {badge_class}" title="{escape(rule_text)}">{escape(br_id)}</span> '

        pains_html = ""
        for pp_id in phase.get("pain_points", []):
            pp = pp_map.get(pp_id, {})
            desc = pp.get("description", pp_id)
            quote = pp.get("verbatim_quote", "")
            pains_html += f'<div class="pain-callout"><span class="pain-icon">⚠</span> {escape(desc)}'
            if quote:
                pains_html += f'<div class="pain-quote">"{escape(quote)}"</div>'
            pains_html += '</div>'

        has_detail = steps_html or rules_html or pains_html
        if has_detail:
            detail_body = '<div class="phase-body">'
            if steps_html:
                detail_body += f'<div class="phase-detail-section"><div class="detail-label">{len(phase.get("steps",[]))} steps</div><div class="phase-steps">{steps_html}</div></div>'
            if rules_html:
                detail_body += f'<div class="phase-detail-section"><div class="detail-label">Business rules</div><div class="phase-rules">{rules_html}</div></div>'
            if pains_html:
                detail_body += f'<div class="phase-detail-section">{pains_html}</div>'
            detail_body += '</div>'

            today_html += f"""
        <details class="phase-detail-wrap {fade_class}">
          <summary class="phase-band">
            <div class="phase-header">
              <span class="phase-num">{'●' if covered else '○'}</span>
              <span class="phase-name">{escape(phase["name"])}</span>
              {freq_badge}
              <span class="phase-time">{escape(phase.get("time_estimate", ""))}</span>
            </div>
          </summary>
          {detail_body}
        </details>"""
        else:
            today_html += f"""
        <div class="phase-band {fade_class}">
          <div class="phase-header">
            <span class="phase-num">{'●' if covered else '○'}</span>
            <span class="phase-name">{escape(phase["name"])}</span>
            {freq_badge}
            <span class="phase-time">{escape(phase.get("time_estimate", ""))}</span>
          </div>
        </div>"""

    after_html = ""
    colors = [COLOR_HIGHLIGHT, "#86efac", "#93c5fd", "#fcd34d"]
    for i, (ix, covered) in enumerate(interaction_covers):
        color = colors[i % len(colors)]
        covered_names = [phase_map[p]["name"] for p in covered if p in phase_map]
        covers_list = ", ".join(covered_names) if covered_names else ""
        current_t = ix.get("current_time_replaced", "")
        new_t = ix.get("estimated_interaction_time", "")
        trigger = ix.get("trigger", "")

        desc = ix.get("description", "")
        example = ix.get("example_prompt", "")
        rules_enc = ix.get("rules_encoded", [])
        sys_resp = ix.get("system_response_summary", "")
        edges = ix.get("edge_cases", [])

        rules_badges = ""
        for r in rules_enc:
            br = br_map.get(r, {})
            tip = escape(br.get("rule", r))
            rules_badges += f'<span class="rule-badge rule-badge-auto" title="{tip}">{escape(r)}</span> '

        edges_html = "".join(f"<li>{escape(e)}</li>" for e in edges)

        detail_parts = []
        if desc:
            detail_parts.append(f'<p class="int-desc">{escape(desc)}</p>')
        if example:
            detail_parts.append(f'<div class="detail-label" style="margin-top:10px">Example prompt</div><div class="example-prompt">{escape(example)}</div>')
        if rules_badges:
            detail_parts.append(f'<div class="detail-label" style="margin-top:10px">Rules encoded</div><div class="int-rules">{rules_badges}</div>')
        if sys_resp:
            detail_parts.append(f'<div class="detail-label" style="margin-top:10px">System returns</div><p class="int-response">{escape(sys_resp)}</p>')
        if edges_html:
            detail_parts.append(f'<div class="detail-label" style="margin-top:10px">Edge cases</div><ul class="int-edges">{edges_html}</ul>')

        detail_section = ""
        if detail_parts:
            detail_section = f"""
          <details class="int-detail-expand">
            <summary class="int-detail-toggle">Show detail</summary>
            <div class="int-detail-body">{''.join(detail_parts)}</div>
          </details>"""

        after_html += f"""
        <div class="interaction-card" style="border-left: 4px solid {color}">
          <div class="int-name">{escape(ix.get("name", ""))}</div>
          {f'<div class="int-trigger">Trigger: {escape(trigger)}</div>' if trigger else ""}
          <div class="int-covers">Replaces: {escape(covers_list)}</div>
          <div class="int-times">
            <span class="time-before">{escape(current_t)}</span>
            <span class="time-arrow">→</span>
            <span class="time-after">{escape(new_t)}</span>
          </div>
          {detail_section}
        </div>"""

    not_automating = plan.get("not_automating", [])
    manual_html = ""
    if not_automating:
        manual_html = '<div class="manual-section"><div class="manual-title">Stays manual</div>'
        for item in not_automating:
            desc = item.get("description", item.get("phase_id", ""))
            reason = item.get("reason", "")
            manual_html += f"""
          <div class="manual-item">
            <span class="manual-label">{escape(desc)}</span>
            <span class="manual-reason">{escape(reason)}</span>
          </div>"""
        manual_html += "</div>"

    return f"""
    <div class="tab-content" id="tab-collapse">
      {stats_html}
      <div class="collapse-layout">
        <div class="collapse-col">
          <div class="col-header today-header">Today — {len(phases)} phases</div>
          {today_html}
        </div>
        <div class="collapse-arrows">
          <div class="big-arrow">→</div>
        </div>
        <div class="collapse-col">
          <div class="col-header after-header">After — {len(interactions)} interactions</div>
          {after_html}
          {manual_html}
        </div>
      </div>
    </div>"""


def render_time_savings_tab(plan: dict, process: dict) -> str:
    strategy = plan.get("strategy", {})
    interactions = strategy.get("interactions", [])
    phases = process.get("phases", [])

    current_mins = parse_minutes(strategy.get("current_time_daily", ""))
    target_mins = parse_minutes(strategy.get("target_time_daily", ""))
    saved_mins = max(0, current_mins - target_mins)
    pct_saved = int(saved_mins / current_mins * 100) if current_mins > 0 else 0

    all_covered = set()
    for ix in interactions:
        all_covered.update(ix.get("covers_phases", []))

    max_phase_mins = max((parse_minutes(p.get("time_estimate", "")) for p in phases), default=1) or 1
    bars_html = ""
    for phase in phases:
        pmins = parse_minutes(phase.get("time_estimate", ""))
        pct = int(pmins / max_phase_mins * 100)
        covered = phase["phase_id"] in all_covered
        bar_color = COLOR_HIGHLIGHT if covered else BORDER_STRONG
        label = "→ automated" if covered else "manual"
        bars_html += f"""
        <div class="phase-bar-row">
          <div class="phase-bar-label">{escape(phase["name"])}</div>
          <div class="phase-bar-track">
            <div class="phase-bar-fill" style="width:{pct}%; background:{bar_color}"></div>
          </div>
          <div class="phase-bar-time">{escape(phase.get("time_estimate",""))}</div>
          <div class="phase-bar-status {'automated' if covered else 'manual'}">{label}</div>
        </div>"""

    weekly_saved = saved_mins * 5
    monthly_saved = saved_mins * 22

    costs = plan.get("monthly_running_costs", {})
    total_cost = costs.get("total", "")
    cost_rows = ""
    for k, v in costs.items():
        if k == "total" or k == "notes":
            continue
        cost_rows += f'<tr><td>{escape(k.replace("_", " ").title())}</td><td>{escape(str(v))}</td></tr>'

    return f"""
    <div class="tab-content" id="tab-savings" style="display:none">
      <div class="savings-grid">
        <div class="savings-card">
          <div class="savings-num">{format_time(saved_mins)}</div>
          <div class="savings-label">saved per day</div>
          <div class="savings-sub">{pct_saved}% reduction</div>
        </div>
        <div class="savings-card">
          <div class="savings-num">{format_time(weekly_saved)}</div>
          <div class="savings-label">saved per week</div>
          <div class="savings-sub">5-day working week</div>
        </div>
        <div class="savings-card highlight-card">
          <div class="savings-num">{format_time(monthly_saved)}</div>
          <div class="savings-label">saved per month</div>
          <div class="savings-sub">22 working days</div>
        </div>
      </div>

      <div class="section-title">Time per phase</div>
      <div class="phase-bars">
        {bars_html}
      </div>

      <div class="section-title">Monthly running costs</div>
      <table class="costs-table">
        <tbody>
          {cost_rows}
        </tbody>
        <tfoot>
          <tr class="total-row"><td>Total</td><td>{escape(total_cost)}</td></tr>
        </tfoot>
      </table>
      {f'<div class="cost-note">{escape(costs.get("notes", ""))}</div>' if costs.get("notes") else ""}
    </div>"""


def render_build_plan_tab(plan: dict, process: dict) -> str:
    skills = plan.get("skills_to_build", [])
    prereqs = plan.get("prerequisites", [])
    not_automating = plan.get("not_automating", [])

    br_map = {r["rule_id"]: r for r in process.get("business_rules", [])}

    type_labels = {
        "cowork_skill": "Cowork Plugin",
        "n8n_workflow": "n8n Workflow",
        "mcp_integration": "MCP Integration",
        "configuration": "Configuration",
        "custom": "Custom Build",
    }

    skills_rows = ""
    for i, skill in enumerate(sorted(skills, key=lambda s: s.get("priority", 99))):
        p = skill.get("priority", "—")
        priority_label = "Prereq" if p == 0 else f"#{p}"
        type_str = type_labels.get(skill.get("type", ""), skill.get("type", ""))
        mcps = ", ".join(skill.get("mcp_servers", [])) or "—"
        effort = skill.get("effort_days", "")
        effort_str = f"{effort}d" if effort else "—"
        desc_full = skill.get("description", "")
        skill_id = f"skill-detail-{i}"

        rules_impl = skill.get("rules_implemented", [])
        decision_log = skill.get("decision_logic", [])
        user_flow = skill.get("user_interaction_flow", "")
        data_sources = skill.get("data_sources", [])
        data_writes = skill.get("data_writes", [])

        rules_badges = ""
        for r in rules_impl:
            br = br_map.get(r, {})
            tip = escape(br.get("rule", r))
            rules_badges += f'<span class="rule-badge rule-badge-auto" title="{tip}">{escape(r)}</span> '

        decision_html = "".join(f"<li>{escape(d)}</li>" for d in decision_log)
        sources_html = "".join(f"<li>{escape(s)}</li>" for s in data_sources)
        writes_html = "".join(f"<li>{escape(w)}</li>" for w in data_writes)

        detail_parts = []
        if rules_badges:
            detail_parts.append(f'<div class="skill-detail-section"><div class="detail-label">Rules implemented</div><div>{rules_badges}</div></div>')
        if decision_html:
            detail_parts.append(f'<div class="skill-detail-section"><div class="detail-label">Decision logic</div><ol class="skill-decision-list">{decision_html}</ol></div>')
        if user_flow:
            detail_parts.append(f'<div class="skill-detail-section"><div class="detail-label">User interaction flow</div><p class="skill-flow">{escape(user_flow)}</p></div>')
        if sources_html:
            detail_parts.append(f'<div class="skill-detail-section"><div class="detail-label">Reads from</div><ul class="skill-io-list">{sources_html}</ul></div>')
        if writes_html:
            detail_parts.append(f'<div class="skill-detail-section"><div class="detail-label">Writes to</div><ul class="skill-io-list">{writes_html}</ul></div>')

        detail_row = ""
        if detail_parts:
            detail_row = f"""
        <tr id="{skill_id}" class="skill-detail-row hidden">
          <td colspan="5">
            <div class="skill-detail-grid">{''.join(detail_parts)}</div>
          </td>
        </tr>"""

        clickable = f' onclick="document.getElementById(\'{skill_id}\').classList.toggle(\'hidden\')" style="cursor:pointer"' if detail_parts else ""

        skills_rows += f"""
        <tr class="skill-summary-row"{clickable}>
          <td><strong>{escape(skill.get("skill_name",""))}</strong><br><span class="table-sub">{escape(desc_full)}</span></td>
          <td><span class="type-badge">{escape(type_str)}</span></td>
          <td class="mcp-cell">{escape(mcps)}</td>
          <td>{escape(effort_str)}</td>
          <td><span class="priority-badge p{p}">{escape(priority_label)}</span></td>
        </tr>
        {detail_row}"""

    prereqs_html = ""
    for i, prereq in enumerate(prereqs):
        prereqs_html += f'<li class="prereq-item"><span class="prereq-num">{i+1}</span>{escape(prereq)}</li>'

    manual_html = ""
    for item in not_automating:
        desc = item.get("description", item.get("phase_id", ""))
        reason = item.get("reason", "")
        manual_html += f"""
        <div class="manual-row">
          <div class="manual-what">{escape(desc)}</div>
          <div class="manual-why">{escape(reason)}</div>
        </div>"""

    return f"""
    <div class="tab-content" id="tab-plan" style="display:none">
      <div class="section-title">Skills to build</div>
      <p class="table-hint">Click a row to expand build detail.</p>
      <table class="skills-table">
        <thead>
          <tr><th>Skill</th><th>Type</th><th>MCP servers</th><th>Effort</th><th>Priority</th></tr>
        </thead>
        <tbody>
          {skills_rows}
        </tbody>
      </table>

      <div class="section-title">Prerequisites</div>
      <ol class="prereq-list">
        {prereqs_html}
      </ol>

      <div class="section-title">What stays manual</div>
      <div class="manual-list">
        {manual_html}
      </div>
    </div>"""


def stats_bar_css_inline() -> str:
    return ""  # CSS is in the main style block


def build_html(plan: dict, process: dict) -> str:
    company = escape(plan.get("company_name", process.get("company_name", "")))
    process_name = escape(process.get("process_name", ""))
    generated = date.today().strftime("%d %B %Y")
    strategy = plan.get("strategy", {})
    summary = escape(strategy.get("summary", ""))

    tab_collapse = render_phase_collapse_tab(plan, process)
    tab_savings = render_time_savings_tab(plan, process)
    tab_plan = render_build_plan_tab(plan, process)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{company} — Automation Approach</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Inter', sans-serif; background: {PAGE_BG}; color: {TEXT}; font-size: 14px; line-height: 1.5; }}

  .hidden {{ display: none; }}

  /* ── Header ── */
  .header {{ background: #0f1825; color: #fff; padding: 16px 24px; display: flex; align-items: center; gap: 16px; }}
  .header-logo {{ height: 36px; width: 36px; object-fit: contain; }}
  .header-title {{ flex: 1; }}
  .header-company {{ font-size: 18px; font-weight: 700; color: #fff; }}
  .header-sub {{ font-size: 12px; color: #94a3b8; margin-top: 2px; }}
  .header-date {{ font-size: 12px; color: #64748b; }}

  /* ── Summary ── */
  .summary-bar {{ background: {SURFACE}; border-bottom: 1px solid {BORDER}; padding: 12px 24px; font-size: 13px; color: {TEXT_MUTED}; }}

  /* ── Tabs ── */
  .tabs {{ display: flex; gap: 0; border-bottom: 2px solid {BORDER}; background: {SURFACE}; padding: 0 24px; }}
  .tab-btn {{ padding: 12px 20px; font-size: 13px; font-weight: 500; color: {TEXT_MUTED}; background: none; border: none; border-bottom: 2px solid transparent; cursor: pointer; margin-bottom: -2px; transition: all 0.15s; }}
  .tab-btn:hover {{ color: {TEXT}; }}
  .tab-btn.active {{ color: {TEXT}; border-bottom-color: {COLOR_HIGHLIGHT}; }}

  /* ── Tab content ── */
  .tab-content {{ padding: 24px; max-width: 1200px; margin: 0 auto; }}

  /* ── Stats bar ── */
  .stats-bar {{ display: flex; align-items: center; gap: 0; background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; padding: 14px 20px; margin-bottom: 24px; flex-wrap: wrap; gap: 8px; }}
  .stat {{ text-align: center; padding: 0 16px; }}
  .stat-value {{ font-size: 20px; font-weight: 700; color: {TEXT}; }}
  .stat-value.lime {{ color: {COLOR_HIGHLIGHT}; }}
  .stat-label {{ font-size: 11px; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 2px; }}
  .stat.highlight .stat-value {{ color: #16a34a; }}
  .stat-divider {{ width: 1px; height: 36px; background: {BORDER}; }}
  .stat.arrow-stat {{ font-size: 20px; color: {TEXT_LIGHT}; padding: 0 8px; }}

  /* ── Phase collapse layout ── */
  .collapse-layout {{ display: grid; grid-template-columns: 1fr 60px 1fr; gap: 0; align-items: start; }}
  .collapse-col {{ display: flex; flex-direction: column; gap: 6px; }}
  .col-header {{ font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: {TEXT_MUTED}; padding: 0 0 8px 0; }}
  .today-header {{ color: {TEXT_MUTED}; }}
  .after-header {{ color: {TEXT}; }}
  .collapse-arrows {{ display: flex; align-items: center; justify-content: center; padding-top: 30px; }}
  .big-arrow {{ font-size: 28px; color: {TEXT_LIGHT}; }}

  /* ── Phase bands (today column) ── */
  .phase-band {{ border-radius: 6px; padding: 8px 10px; border: 1px solid {BORDER}; }}
  .phase-band-covered {{ background: #f8fafc; opacity: 0.7; }}
  .phase-band-manual {{ background: {SURFACE}; border-color: {BORDER_STRONG}; }}
  .phase-header {{ display: flex; align-items: center; gap: 8px; }}
  .phase-num {{ font-size: 11px; color: {TEXT_LIGHT}; width: 14px; flex-shrink: 0; }}
  .phase-name {{ font-size: 12px; font-weight: 500; flex: 1; }}
  .phase-time {{ font-size: 11px; color: {TEXT_MUTED}; white-space: nowrap; }}
  .freq-badge {{ font-size: 10px; background: #fef3c7; color: #92400e; border-radius: 4px; padding: 1px 5px; white-space: nowrap; }}

  /* ── Expandable phase detail ── */
  details.phase-detail-wrap {{ border-radius: 6px; border: 1px solid {BORDER}; overflow: hidden; }}
  details.phase-detail-wrap > summary {{ list-style: none; cursor: pointer; }}
  details.phase-detail-wrap > summary::-webkit-details-marker {{ display: none; }}
  details.phase-detail-wrap > summary .phase-header::before {{ content: '▶'; font-size: 9px; color: {TEXT_LIGHT}; margin-right: 2px; transition: transform 0.15s; flex-shrink: 0; }}
  details.phase-detail-wrap[open] > summary .phase-header::before {{ transform: rotate(90deg); }}
  details.phase-detail-wrap.phase-band-covered {{ background: #f8fafc; opacity: 0.85; }}
  details.phase-detail-wrap.phase-band-manual {{ background: {SURFACE}; border-color: {BORDER_STRONG}; }}
  .phase-body {{ border-top: 1px solid {BORDER}; padding: 10px 12px; background: {SURFACE_2}; display: flex; flex-direction: column; gap: 10px; }}
  .phase-detail-section {{ display: flex; flex-direction: column; gap: 4px; }}
  .detail-label {{ font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {TEXT_LIGHT}; }}
  .phase-steps {{ display: flex; flex-direction: column; gap: 3px; }}
  .phase-step {{ display: flex; align-items: baseline; gap: 6px; font-size: 11px; padding: 2px 0; }}
  .step-id {{ font-family: monospace; font-size: 10px; color: {TEXT_LIGHT}; min-width: 34px; flex-shrink: 0; }}
  .step-action {{ flex: 1; color: {TEXT}; }}
  .step-tool {{ font-size: 10px; color: {ACCENT}; background: #eff6ff; border-radius: 3px; padding: 0 4px; white-space: nowrap; }}
  .decision-icon {{ font-size: 10px; color: #7c3aed; }}
  .phase-rules {{ display: flex; flex-wrap: wrap; gap: 4px; }}

  /* ── Rule badges ── */
  .rule-badge {{ display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 6px; border-radius: 4px; cursor: default; white-space: nowrap; }}
  .rule-badge-auto {{ background: #dcfce7; color: #14532d; }}
  .rule-badge-manual {{ background: #fef3c7; color: #92400e; }}

  /* ── Pain points ── */
  .pain-callout {{ font-size: 11px; color: #92400e; background: #fff7ed; border: 1px solid #fed7aa; border-radius: 5px; padding: 6px 8px; }}
  .pain-icon {{ margin-right: 4px; }}
  .pain-quote {{ font-style: italic; color: #b45309; margin-top: 3px; }}

  /* ── Interaction cards (after column) ── */
  .interaction-card {{ background: {SURFACE}; border-radius: 8px; padding: 12px 14px; border: 1px solid {BORDER}; margin-bottom: 0; }}
  .int-name {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .int-trigger {{ font-size: 11px; color: {TEXT_MUTED}; margin-bottom: 3px; }}
  .int-covers {{ font-size: 11px; color: {TEXT_MUTED}; margin-bottom: 6px; }}
  .int-times {{ display: flex; align-items: center; gap: 8px; }}
  .time-before {{ font-size: 12px; color: #dc2626; text-decoration: line-through; }}
  .time-arrow {{ font-size: 12px; color: {TEXT_LIGHT}; }}
  .time-after {{ font-size: 13px; font-weight: 600; color: #16a34a; }}

  /* ── Interaction detail expand ── */
  details.int-detail-expand {{ margin-top: 8px; }}
  details.int-detail-expand > summary.int-detail-toggle {{ list-style: none; cursor: pointer; font-size: 11px; color: {ACCENT}; font-weight: 500; }}
  details.int-detail-expand > summary.int-detail-toggle::-webkit-details-marker {{ display: none; }}
  .int-detail-body {{ margin-top: 8px; padding-top: 8px; border-top: 1px solid {BORDER}; display: flex; flex-direction: column; gap: 4px; }}
  .int-desc {{ font-size: 12px; color: {TEXT}; line-height: 1.6; }}
  .example-prompt {{ font-family: monospace; font-size: 11px; background: #0f1825; color: #e2e8f0; border-left: 3px solid {COLOR_HIGHLIGHT}; padding: 8px 10px; border-radius: 4px; margin-top: 4px; white-space: pre-wrap; word-break: break-word; }}
  .int-rules {{ display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }}
  .int-response {{ font-size: 12px; color: {TEXT}; margin-top: 4px; }}
  .int-edges {{ padding-left: 16px; margin-top: 4px; font-size: 11px; color: {TEXT_MUTED}; display: flex; flex-direction: column; gap: 3px; }}

  /* ── Manual section ── */
  .manual-section {{ margin-top: 12px; padding: 12px; background: #fff7ed; border: 1px solid #fed7aa; border-radius: 8px; }}
  .manual-title {{ font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: #92400e; margin-bottom: 8px; }}
  .manual-item {{ margin-bottom: 6px; }}
  .manual-label {{ font-size: 12px; font-weight: 500; color: {TEXT}; display: block; }}
  .manual-reason {{ font-size: 11px; color: {TEXT_MUTED}; }}

  /* ── Time savings tab ── */
  .savings-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 28px; }}
  .savings-card {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; padding: 20px; text-align: center; }}
  .savings-card.highlight-card {{ border-color: {COLOR_HIGHLIGHT}; background: #f0fff4; }}
  .savings-num {{ font-size: 28px; font-weight: 700; color: {TEXT}; }}
  .savings-label {{ font-size: 12px; font-weight: 600; color: {TEXT_MUTED}; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.05em; }}
  .savings-sub {{ font-size: 11px; color: {TEXT_LIGHT}; margin-top: 2px; }}
  .section-title {{ font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {TEXT_MUTED}; margin: 24px 0 12px; }}
  .phase-bars {{ display: flex; flex-direction: column; gap: 8px; }}
  .phase-bar-row {{ display: grid; grid-template-columns: 200px 1fr 80px 90px; align-items: center; gap: 12px; }}
  .phase-bar-label {{ font-size: 12px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .phase-bar-track {{ height: 12px; background: {BORDER}; border-radius: 6px; overflow: hidden; }}
  .phase-bar-fill {{ height: 100%; border-radius: 6px; transition: width 0.3s; }}
  .phase-bar-time {{ font-size: 11px; color: {TEXT_MUTED}; text-align: right; }}
  .phase-bar-status {{ font-size: 10px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }}
  .phase-bar-status.automated {{ color: #16a34a; }}
  .phase-bar-status.manual {{ color: {TEXT_LIGHT}; }}
  .costs-table {{ width: 100%; max-width: 480px; border-collapse: collapse; font-size: 13px; }}
  .costs-table td {{ padding: 8px 12px; border-bottom: 1px solid {BORDER}; }}
  .costs-table td:last-child {{ text-align: right; font-weight: 500; }}
  .costs-table tfoot .total-row td {{ font-weight: 700; border-top: 2px solid {BORDER_STRONG}; border-bottom: none; }}
  .cost-note {{ font-size: 11px; color: {TEXT_MUTED}; margin-top: 8px; max-width: 480px; }}

  /* ── Build plan tab ── */
  .table-hint {{ font-size: 11px; color: {TEXT_LIGHT}; margin-bottom: 10px; }}
  .skills-table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-bottom: 8px; }}
  .skills-table th {{ text-align: left; padding: 8px 10px; background: {SURFACE_2}; border-bottom: 2px solid {BORDER_STRONG}; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: {TEXT_MUTED}; }}
  .skills-table td {{ padding: 10px; border-bottom: 1px solid {BORDER}; vertical-align: top; }}
  .skills-table tr:last-child td {{ border-bottom: none; }}
  .skill-summary-row:hover td {{ background: {SURFACE_2}; }}
  .table-sub {{ color: {TEXT_MUTED}; font-size: 11px; margin-top: 2px; display: block; line-height: 1.5; }}
  .mcp-cell {{ font-size: 11px; color: {TEXT_MUTED}; }}
  .type-badge {{ display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 6px; border-radius: 4px; background: #e0f2fe; color: #0369a1; white-space: nowrap; }}
  .priority-badge {{ display: inline-block; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 10px; }}
  .priority-badge.p0 {{ background: #fef9c3; color: #854d0e; }}
  .priority-badge.p1 {{ background: #dcfce7; color: #14532d; }}
  .priority-badge.p2 {{ background: #dbeafe; color: #1e40af; }}
  .priority-badge.p3 {{ background: #f3e8ff; color: #6b21a8; }}
  .priority-badge.p4, .priority-badge.p5 {{ background: {SURFACE_2}; color: {TEXT_MUTED}; }}
  .skill-detail-row td {{ background: #f0fdf4; border-bottom: 2px solid {COLOR_HIGHLIGHT}; padding: 14px; }}
  .skill-detail-grid {{ display: flex; flex-wrap: wrap; gap: 16px; }}
  .skill-detail-section {{ min-width: 200px; flex: 1; display: flex; flex-direction: column; gap: 6px; }}
  .skill-decision-list {{ padding-left: 16px; font-size: 12px; color: {TEXT}; display: flex; flex-direction: column; gap: 3px; }}
  .skill-flow {{ font-size: 12px; color: {TEXT}; line-height: 1.6; }}
  .skill-io-list {{ padding-left: 14px; font-size: 11px; color: {TEXT_MUTED}; display: flex; flex-direction: column; gap: 2px; }}
  .prereq-list {{ padding-left: 0; list-style: none; display: flex; flex-direction: column; gap: 8px; max-width: 720px; }}
  .prereq-item {{ display: flex; align-items: flex-start; gap: 10px; font-size: 13px; padding: 10px 12px; background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 6px; }}
  .prereq-num {{ font-size: 11px; font-weight: 700; background: {TEXT}; color: #fff; border-radius: 50%; width: 20px; height: 20px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 1px; }}
  .manual-list {{ display: flex; flex-direction: column; gap: 10px; max-width: 720px; }}
  .manual-row {{ padding: 12px 14px; background: #fff7ed; border: 1px solid #fed7aa; border-radius: 8px; }}
  .manual-what {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .manual-why {{ font-size: 12px; color: {TEXT_MUTED}; }}
</style>
</head>
<body>

<div class="header">
  <img class="header-logo" src="{LOGO_URL}" alt="Logo">
  <div class="header-title">
    <div class="header-company">{company} — Automation Approach</div>
    <div class="header-sub">{process_name}</div>
  </div>
  <div class="header-date">Generated {generated}</div>
</div>

<div class="summary-bar">{summary}</div>

<div class="tabs">
  <button class="tab-btn active" onclick="switchTab('collapse', this)">Phase Collapse</button>
  <button class="tab-btn" onclick="switchTab('savings', this)">Time Savings</button>
  <button class="tab-btn" onclick="switchTab('plan', this)">Build Plan</button>
</div>

{tab_collapse}
{tab_savings}
{tab_plan}

<script>
function switchTab(name, btn) {{
  document.querySelectorAll('.tab-content').forEach(el => el.style.display = 'none');
  document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('tab-' + name).style.display = 'block';
  btn.classList.add('active');
}}
</script>

</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Generate automation approach HTML from automation-plan.json")
    parser.add_argument("--client-slug", required=True)
    parser.add_argument("--project-slug", required=True)
    args = parser.parse_args()

    plan, process = load_data(args.client_slug, args.project_slug)
    html = build_html(plan, process)

    project_dir = get_project_dir(config, args.client_slug, args.project_slug)
    output_dir = project_dir / "automation"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "automation-approach.html"
    output_path.write_text(html, encoding="utf-8")
    print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()
