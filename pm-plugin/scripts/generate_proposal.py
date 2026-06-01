#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_proposal.py — Proposal HTML/PDF generator.

Reads data/clients/{slug}/{project-slug}/proposal-spec.json and generates:
  - proposal.html    — browser-readable preview
  - proposal.pdf     — client deliverable (requires WeasyPrint)

Usage:
  python3 generate_proposal.py --client-slug {slug} --project-slug {project-slug}

Output written to: data/clients/{slug}/{project-slug}/
"""

import argparse
import json
import sys
from datetime import datetime, date
from pathlib import Path
from html import escape

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config, get_brand_tokens, get_pricing_config, get_project_dir

try:
    import weasyprint
    HAS_WEASYPRINT = True
except (ImportError, OSError):
    HAS_WEASYPRINT = False


# ─── Load config at module level so it fails loudly if config.yaml isn't set up ──

config = load_config()
tokens = get_brand_tokens(config)
pricing = get_pricing_config(config)

COMPANY_NAME = tokens["COMPANY_NAME"]
LOGO_URL = tokens["COMPANY_LOGO_URL"]
COMPANY_ADDRESS = tokens["COMPANY_ADDRESS"]
COMPANY_EMAIL = tokens["COMPANY_EMAIL"]
COMPANY_WEBSITE = tokens["COMPANY_WEBSITE"]
COLOR_PRIMARY = tokens["COLOR_PRIMARY"]
COLOR_ACCENT = tokens["COLOR_ACCENT"]
COLOR_HIGHLIGHT = tokens["COLOR_HIGHLIGHT"]
COLOR_BG = tokens["COLOR_BG"]
COLOR_SURFACE = tokens["COLOR_SURFACE"]


# ─── Helpers ──────────────────────────────────────────────────────────────────

def fmt_currency(amount):
    """Format an integer with comma thousands separator and currency symbol."""
    symbol = pricing["currency_symbol"]
    return f"{symbol}{amount:,.0f}"


def load_spec(client_slug: str, project_slug: str) -> dict:
    project_dir = get_project_dir(config, client_slug, project_slug)
    spec_path = project_dir / "proposal-spec.json"
    if not spec_path.exists():
        print(f"Error: proposal-spec.json not found at {spec_path}", file=sys.stderr)
        sys.exit(1)
    with open(spec_path, encoding="utf-8") as f:
        return json.load(f)


def ensure_output_dir(client_slug: str, project_slug: str) -> Path:
    project_dir = get_project_dir(config, client_slug, project_slug)
    project_dir.mkdir(parents=True, exist_ok=True)
    return project_dir


# ─── HTML generation ──────────────────────────────────────────────────────────

def build_html(spec: dict) -> str:
    company = escape(spec.get("client_company", "Client"))
    contact = escape(spec.get("client_contact", ""))
    project_name = escape(spec.get("engagement_name", "Project"))
    today = spec.get("date", date.today().isoformat())
    if isinstance(today, str) and len(today) >= 10:
        try:
            today_fmt = datetime.strptime(today[:10], "%Y-%m-%d").strftime("%-d %B %Y")
        except ValueError:
            today_fmt = today[:10]
    else:
        today_fmt = str(today)

    total_ex = spec.get("total_ex_gst", 0)
    tax_pct = pricing["tax_percentage"]
    tax_multiplier = 1 + tax_pct / 100
    total_inc = spec.get("total_inc_gst", int(total_ex * tax_multiplier))
    deposit_pct = spec.get("deposit_percentage", pricing["default_deposit_percentage"])
    deposit_ex = spec.get("deposit_ex_gst", int(total_ex * deposit_pct / 100))
    deposit_inc = spec.get("deposit_inc_gst", int(deposit_ex * tax_multiplier))
    annual_value = spec.get("annual_value_aud", 0)
    rd_effective = spec.get("rd_effective_cost_inc_gst", 0)
    rd_pct = pricing["rd_offset_percentage"]

    # Only show R&D row if both spec data and config percentage are set
    show_rd = rd_effective > 0 and rd_pct > 0

    overview = escape(spec.get("overview", ""))
    target_outcome = escape(spec.get("target_outcome", ""))

    in_scope = spec.get("in_scope", [])
    out_of_scope = spec.get("out_of_scope", [])
    milestones = spec.get("milestones", [])
    responsibilities = spec.get("client_responsibilities", [])
    passthroughs = spec.get("passthrough_costs", [])
    acceptance = spec.get("acceptance_criteria", [])

    payment = spec.get("payment", {})
    payment_link = escape(payment.get("payment_link", ""))
    payment_note = escape(payment.get("note", "Bank transfer via the payment link is preferred — fee-free. Card also accepted."))

    tax_label = pricing["tax_label"]
    completion_pct = 100 - deposit_pct

    def bullets(items):
        return "".join(f"<li>{escape(str(i))}</li>" for i in items)

    def milestone_rows(items):
        rows = ""
        for m in items:
            w = escape(str(m.get("week", "")))
            d = escape(str(m.get("description", "")))
            rows += f"<tr><td class='week-col'>{w}</td><td>{d}</td></tr>"
        return rows

    def passthrough_rows(items):
        rows = ""
        for p in items:
            n = escape(str(p.get("name", "")))
            a = escape(str(p.get("amount", "")))
            rows += f"<tr><td>{n}</td><td>{a}</td></tr>"
        return rows

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{project_name} — Proposal</title>
<link rel="icon" type="image/png" href="{LOGO_URL}">
<style>
  /* ── Reset & Base ── */
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html {{ font-size: 14px; }}
  body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: {COLOR_BG};
    background: #ffffff;
    line-height: 1.6;
  }}

  /* ── Page layout ── */
  .page {{
    max-width: 800px;
    margin: 0 auto;
    padding: 28px 36px;
  }}

  /* ── Cover page ── */
  .cover {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 32px 0 28px;
    page-break-after: always;
    min-height: 520px;
  }}
  .cover-header {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .cover-header img {{
    width: 40px;
    height: 40px;
    border-radius: 8px;
  }}
  .cover-company {{
    font-size: 1rem;
    font-weight: 600;
    color: {COLOR_BG};
  }}
  .cover-body {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 32px 0 24px;
  }}
  .cover-tag {{
    display: inline-block;
    background: {COLOR_HIGHLIGHT};
    color: {COLOR_ACCENT};
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 3px 8px;
    border-radius: 4px;
    margin-bottom: 14px;
  }}
  .cover-title {{
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.15;
    color: {COLOR_BG};
    margin-bottom: 8px;
  }}
  .cover-client {{
    font-size: 1rem;
    color: #64748b;
    margin-bottom: 28px;
  }}
  .cover-price-block {{
    display: flex;
    gap: 28px;
    align-items: baseline;
  }}
  .cover-price {{
    font-size: 1.7rem;
    font-weight: 700;
    color: {COLOR_BG};
  }}
  .cover-price-label {{
    font-size: 0.8rem;
    color: #64748b;
  }}
  .cover-footer {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-top: 16px;
    border-top: 2px solid {COLOR_HIGHLIGHT};
    font-size: 0.78rem;
    color: #64748b;
  }}

  /* ── Sections ── */
  .section {{
    margin-bottom: 28px;
    page-break-inside: avoid;
  }}
  .section-title {{
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {COLOR_ACCENT};
    margin-bottom: 6px;
    padding-bottom: 5px;
    border-bottom: 2px solid {COLOR_HIGHLIGHT};
  }}
  .section h2 {{
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 8px;
    color: {COLOR_BG};
  }}
  p {{
    color: #334155;
    margin-bottom: 8px;
  }}

  /* ── Outcome badge ── */
  .outcome-box {{
    background: #f7f9fc;
    border-left: 4px solid {COLOR_HIGHLIGHT};
    padding: 10px 14px;
    border-radius: 0 6px 6px 0;
    margin-top: 10px;
    font-size: 0.9rem;
    font-weight: 600;
    color: {COLOR_BG};
  }}

  /* ── Scope columns ── */
  .scope-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    margin-top: 8px;
  }}
  .scope-col h3 {{
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 7px;
    color: {COLOR_BG};
  }}
  .scope-col ul {{
    list-style: none;
    padding: 0;
  }}
  .scope-col li {{
    padding: 4px 0;
    padding-left: 16px;
    position: relative;
    font-size: 0.84rem;
    color: #334155;
    border-bottom: 1px solid #e2e8f0;
  }}
  .in-scope li::before {{
    content: "✓";
    position: absolute;
    left: 0;
    color: {COLOR_ACCENT};
    font-weight: 700;
  }}
  .out-scope li::before {{
    content: "✗";
    position: absolute;
    left: 0;
    color: #ef4444;
    font-weight: 700;
  }}

  /* ── Tables ── */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.84rem;
    margin-top: 8px;
  }}
  th {{
    background: {COLOR_BG};
    color: #ffffff;
    font-weight: 600;
    padding: 6px 10px;
    text-align: left;
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }}
  td {{
    padding: 6px 10px;
    border-bottom: 1px solid #e2e8f0;
    color: #334155;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f7f9fc;
  }}
  .week-col {{
    font-weight: 600;
    white-space: nowrap;
    color: {COLOR_BG};
    width: 110px;
  }}

  /* ── Pricing table ── */
  .pricing-table .price-row td {{
    font-size: 0.92rem;
    font-weight: 700;
    padding: 8px 10px;
  }}
  .pricing-table .total-row td {{
    background: {COLOR_BG};
    color: #ffffff;
    font-weight: 700;
    font-size: 1rem;
    padding: 9px 10px;
  }}
  .pricing-table .deposit-row td {{
    background: #f0fdf4;
    font-weight: 600;
    color: {COLOR_ACCENT};
  }}
  .pricing-table .rd-row td {{
    background: #fffbeb;
    font-size: 0.8rem;
    color: #92400e;
  }}

  /* ── Bullet lists ── */
  ul.plain {{
    list-style: none;
    padding: 0;
  }}
  ul.plain li {{
    padding: 4px 0;
    padding-left: 16px;
    position: relative;
    font-size: 0.84rem;
    color: #334155;
    border-bottom: 1px solid #e2e8f0;
  }}
  ul.plain li::before {{
    content: "→";
    position: absolute;
    left: 0;
    color: #64748b;
  }}

  /* ── Payment block ── */
  .payment-box {{
    background: #f7f9fc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 16px;
    margin-top: 8px;
  }}
  .payment-box h3 {{
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748b;
    margin-bottom: 7px;
  }}
  .payment-detail {{
    font-size: 0.84rem;
    color: {COLOR_BG};
    margin-bottom: 4px;
  }}
  .payment-detail span {{
    font-weight: 600;
  }}
  .payment-note {{
    font-size: 0.75rem;
    color: #64748b;
    margin-top: 8px;
    font-style: italic;
  }}

  /* ── Sign-off ── */
  .signoff-box {{
    background: {COLOR_BG};
    color: #ffffff;
    border-radius: 8px;
    padding: 20px;
    margin-top: 8px;
  }}
  .signoff-box p {{
    color: rgba(255,255,255,0.8);
    font-size: 0.84rem;
    margin-bottom: 0;
  }}

  /* ── Print / WeasyPrint ── */
  @media print {{
    .no-print {{ display: none !important; }}
    .page {{ padding: 20px; max-width: none; }}
    body {{ font-size: 11px; }}
  }}

  @page {{
    size: A4 portrait;
    margin: 18mm 18mm 22mm 18mm;
    @bottom-left {{
      content: "Confidential — Prepared for {company} by {COMPANY_NAME}";
      font-size: 8px;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Page " counter(page);
      font-size: 8px;
      color: #64748b;
    }}
  }}
</style>
</head>
<body>
<div class="page">

<!-- ── COVER PAGE ── -->
<div class="cover">
  <div class="cover-header">
    <img src="{LOGO_URL}" alt="{COMPANY_NAME} logo">
    <span class="cover-company">{COMPANY_NAME}</span>
  </div>

  <div class="cover-body">
    <span class="cover-tag">Proposal</span>
    <div class="cover-title">{project_name}</div>
    <div class="cover-client">Prepared for {company}{f" — {contact}" if contact else ""}</div>
    <div class="cover-price-block">
      <div>
        <div class="cover-price">{fmt_currency(total_inc)}</div>
        <div class="cover-price-label">Total inc. {tax_label}</div>
      </div>
      <div>
        <div class="cover-price" style="font-size:1.4rem;color:#64748b">{fmt_currency(deposit_inc)}</div>
        <div class="cover-price-label">Deposit due on receipt</div>
      </div>
    </div>
  </div>

  <div class="cover-footer">
    <span>{today_fmt}</span>
    <span>{COMPANY_WEBSITE} · {COMPANY_EMAIL}</span>
  </div>
</div>

<!-- ── PROJECT OVERVIEW ── -->
<div class="section">
  <div class="section-title">Project Overview</div>
  <p>{overview}</p>
  <div class="outcome-box">Target outcome: {target_outcome}</div>
</div>

<!-- ── SCOPE ── -->
<div class="section">
  <div class="section-title">Scope</div>
  <div class="scope-grid">
    <div class="scope-col in-scope">
      <h3>In scope</h3>
      <ul>{bullets(in_scope)}</ul>
    </div>
    <div class="scope-col out-scope">
      <h3>Out of scope</h3>
      <ul>{bullets(out_of_scope)}</ul>
    </div>
  </div>
</div>

<!-- ── TIMELINE ── -->
<div class="section">
  <div class="section-title">Timeline &amp; Milestones</div>
  <table>
    <thead><tr><th>Phase</th><th>Deliverables</th></tr></thead>
    <tbody>{milestone_rows(milestones)}</tbody>
  </table>
</div>

<!-- ── PRICING ── -->
<div class="section">
  <div class="section-title">Pricing</div>
  <table class="pricing-table">
    <thead><tr><th>Item</th><th style="text-align:right">Amount</th></tr></thead>
    <tbody>
      <tr class="price-row">
        <td>{project_name}</td>
        <td style="text-align:right">{fmt_currency(total_ex)} ex {tax_label}</td>
      </tr>
      <tr>
        <td>{tax_label} ({tax_pct}%)</td>
        <td style="text-align:right">{fmt_currency(total_inc - total_ex)}</td>
      </tr>
      <tr class="total-row">
        <td>Total</td>
        <td style="text-align:right">{fmt_currency(total_inc)} inc {tax_label}</td>
      </tr>
      <tr class="deposit-row">
        <td>{deposit_pct}% deposit — due on receipt (kickoff gated on payment)</td>
        <td style="text-align:right">{fmt_currency(deposit_inc)} inc {tax_label}</td>
      </tr>
      <tr class="deposit-row">
        <td>{completion_pct}% on completion</td>
        <td style="text-align:right">{fmt_currency(total_inc - deposit_inc)} inc {tax_label}</td>
      </tr>
      {f'<tr class="rd-row"><td>R&amp;D Tax Incentive offset (~{rd_pct}% refundable — if eligible*)</td><td style="text-align:right">~{fmt_currency(rd_effective)} effective cost</td></tr>' if show_rd else ''}
    </tbody>
  </table>
  {f'<p style="font-size:0.78rem;color:#64748b;margin-top:8px">* Businesses with eligible R&amp;D activities may be eligible for a {rd_pct}% refundable R&amp;D tax offset. Please verify eligibility with your accountant. Annual saving from this project: {fmt_currency(annual_value) if annual_value else "TBD"}/yr.</p>' if show_rd else ''}
</div>

<!-- ── PASS-THROUGH COSTS ── -->
{"" if not passthroughs else f'''<div class="section">
  <div class="section-title">Pass-Through Costs (not included in above)</div>
  <table>
    <thead><tr><th>Service</th><th>Cost (approx.)</th></tr></thead>
    <tbody>{passthrough_rows(passthroughs)}</tbody>
  </table>
  <p style="font-size:0.78rem;color:#64748b;margin-top:8px">Pass-through costs are billed directly by the relevant service providers and are not included in the above fee.</p>
</div>'''}

<!-- ── CLIENT RESPONSIBILITIES ── -->
{"" if not responsibilities else f'''<div class="section">
  <div class="section-title">Client Responsibilities</div>
  <ul class="plain">{bullets(responsibilities)}</ul>
</div>'''}

<!-- ── ACCEPTANCE CRITERIA ── -->
{"" if not acceptance else f'''<div class="section">
  <div class="section-title">Acceptance Criteria</div>
  <ul class="plain">{bullets(acceptance)}</ul>
  <p style="font-size:0.82rem;color:#64748b;margin-top:10px">The project is considered complete when all acceptance criteria above are met and the final payment is received.</p>
</div>'''}

<!-- ── PAYMENT TERMS ── -->
<div class="section">
  <div class="section-title">Payment Terms</div>
  <p>A {deposit_pct}% deposit of <strong>{fmt_currency(deposit_inc)} inc {tax_label}</strong> is due on receipt. Work commences on payment confirmation. The remaining {completion_pct}% is due on project completion.</p>

  <div class="payment-box">
    <h3>Bank Transfer (preferred — fee-free)</h3>
    <p style="font-size:0.88rem;color:#334155;margin-bottom:8px">{payment_note}</p>
    {f'<div class="payment-detail" style="margin-top:10px">Payment link: <span><a href="{payment_link}" style="color:{COLOR_ACCENT}">{payment_link}</a></span></div>' if payment_link else ''}
  </div>
</div>

<!-- ── SIGN-OFF ── -->
<div class="section">
  <div class="section-title">Sign-Off</div>
  <div class="signoff-box">
    <p>Payment of the deposit invoice constitutes acceptance of this scope of work and the terms set out in this proposal. If you have any questions before proceeding, please reach out to <strong>{COMPANY_EMAIL}</strong>.</p>
    <br>
    <p style="font-size:0.78rem;opacity:0.5">This proposal was prepared by {COMPANY_NAME} · {COMPANY_ADDRESS} · {COMPANY_WEBSITE}</p>
  </div>
</div>

</div><!-- .page -->
</body>
</html>"""

    return html


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Proposal generator")
    parser.add_argument("--client-slug", required=True)
    parser.add_argument("--project-slug", required=True)
    args = parser.parse_args()

    spec = load_spec(args.client_slug, args.project_slug)
    out_dir = ensure_output_dir(args.client_slug, args.project_slug)

    html = build_html(spec)

    html_path = out_dir / "proposal.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"Generated: {html_path}")

    if HAS_WEASYPRINT:
        try:
            pdf_path = out_dir / "proposal.pdf"
            weasyprint.HTML(string=html, base_url=str(out_dir)).write_pdf(str(pdf_path))
            print(f"Generated PDF: {pdf_path}")
        except Exception as e:
            print(f"Warning: PDF conversion failed ({e}). HTML still available.", file=sys.stderr)
    else:
        print("Note: WeasyPrint not available — HTML only. Install with: pip install weasyprint", file=sys.stderr)

    print(json.dumps({
        "status": "ok",
        "client_slug": args.client_slug,
        "project_slug": args.project_slug,
        "project_name": spec.get("engagement_name", ""),
        "html": str(html_path),
        "pdf": str(out_dir / "proposal.pdf") if HAS_WEASYPRINT else None
    }, indent=2))


if __name__ == "__main__":
    main()
