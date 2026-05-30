#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_proposal_sales.py -- APG post-discovery sales proposal generator.

Reads clients/{slug}/02-sales/proposal-spec.json and generates a versioned HTML
proposal and PDF:
  v1-proposal.html, v2-proposal.html, etc.  (proposal.html = latest)
  v1-proposal.pdf,  v2-proposal.pdf,  etc.  (proposal.pdf  = latest)

Template: apg-sales-plugin/templates/proposal-template.html

Usage:
  python3 generate_proposal_sales.py --client-slug {slug}
  python3 generate_proposal_sales.py --sample          # preview with sample data
  python3 generate_proposal_sales.py --client-slug {slug} --version 2  # force version
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _paths import PLUGIN_ROOT, get_clients_dir, get_client_subdir, get_social_proof_path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


# ─── Brand constants ─────────────────────────────────────────────────────────

R2 = "https://pub-66c549f8c8d44c16ab441b6668d7a12a.r2.dev"

STATIC_TEAM = [
    {
        "initials": "AG",
        "name": "Adam Goodyer",
        "role": "Founder & Lead Consultant",
        "photoUrl": f"{R2}/adam.png",
        "chips": [
            {"label": "n8n", "green": True},
            {"label": "70+ projects (Top 1% on Upwork) as an operator"},
        ],
        "body": "Presented to combined audiences of 5M+ at the Africa AI Summit and Sydney's AAA AI Event. Featured on n8n's official channel.",
        "list": [
            "Africa AI Summit — Cape Town, n8n sponsored",
            "AAA AI Event — Sydney, Australia",
            "n8n official channel · podcast features",
        ],
    },
    {
        "initials": "PG",
        "name": "Patrick Goodyer",
        "role": "Co-Founder & Delivery Lead",
        "photoUrl": f"{R2}/Pat%20Headshot.avif",
        "chips": [
            {"label": "Former CTO", "green": True},
            {"label": "200+ projects"},
            {"label": "Make.com"},
            {"label": "Monday.com"},
            {"label": "HubSpot"},
        ],
        "body": "200+ projects in process automation and CRM optimisation across Salesforce, HubSpot, PipeDrive, and every major platform. Registered Make.com, Monday.com, and HubSpot integration partner.",
        "list": [
            "Former CTO at Pittsburgh's fastest-growing solar company",
            "Built operational systems for an Australian primetime TV show",
            "Previously at Lendlease — enterprise construction tech stacks",
        ],
    },
]

# Replace these placeholders with your own client testimonials.
# photoUrl / videoUrl are optional — leave blank if you have none.
STATIC_TESTIMONIALS = [
    {
        "quote": "[Headline client testimonial — two or three sentences on the outcome you delivered.]",
        "name": "[Client name]",
        "role": "[Their role, Their company]",
        "big": True,
        "photoUrl": "",
        "videoUrl": "",
        "videoThumbUrl": "",
    },
    {
        "quote": "[Short client testimonial — one or two sentences.]",
        "name": "[Client name]",
        "role": "[Their role, Their company]",
        "photoUrl": "",
    },
    {
        "quote": "[Short client testimonial — one or two sentences.]",
        "name": "[Client name]",
        "role": "[Their role, Their company]",
        "photoUrl": "",
    },
    {
        "quote": "[Short client testimonial — one or two sentences.]",
        "name": "[Client name]",
        "role": "[Their role, Their company]",
        "photoUrl": "",
    },
]

STATIC_DELIVERABLES = [
    {
        "title": "Operational Process Map",
        "body": "A visual, stage-by-stage map of your entire operation built from stakeholder interviews. Every step documented with the tool used, who owns it, and how long it takes.",
        "tag": "Interactive portal deliverable",
    },
    {
        "title": "Findings Report",
        "body": "Every pain point tied to a specific process stage and backed by a verbatim quote from your team. Not assumptions. Evidence.",
        "tag": "Evidence-based, verbatim citations",
    },
    {
        "title": "Waste Quantification",
        "body": "Every waste item calculated in dollars: hours per week, headcount, blended rate, monthly cost, annual cost. Minimum 8-12 items.",
        "tag": "Minimum 8-12 items quantified",
    },
    {
        "title": "Priority Matrix",
        "body": "Every opportunity ranked by implementation effort vs business impact. A clear sequence: what to fix in 30 days, what to plan for, what to defer.",
        "tag": "Effort vs impact scoring",
    },
    {
        "title": "Tech Stack Audit",
        "body": "A tool-by-tool review of every platform you're using: licence costs, redundancy, integration gaps. Honest recommendations on what to keep, consolidate, or replace.",
        "tag": "Licence cost + redundancy analysis",
    },
    {
        "title": "Transformation Blueprint",
        "body": "A recommended next-step build sequence drawn from our service catalog: Cowork plugins, Automations, Data migrations, Notes, and Custom builds. Each option costed, sequenced, and tied to the waste it removes.",
        "tag": "Cowork plugins · Automations · Data · Notes · Custom",
    },
]

STATIC_DEMO_PORTAL = {
    "url": "portal.apgsoftware.com/demo-brightside",
    "clientName": "Brightside\nHome Services",
    "navItems": [
        "Process map",
        "Findings report",
        "Waste quantification",
        "Priority matrix",
        "Tech stack audit",
    ],
    "stage": "Operational process map",
    "stageSub": "7 stages · 14 tools · 23 stakeholders interviewed",
    "flowLabels": ["Acquisition", "Quoting", "Onboarding", "Delivery", "Finance"],
    "findings": [
        {"amount": "$8,400/mo", "label": "Duplicate scheduling tools across 3 teams"},
        {"amount": "$6,200/mo", "label": "Manual care-plan generation, 12 hrs/week"},
        {"amount": "$4,800/mo", "label": "Invoicing batch lag — fortnightly to weekly"},
        {"amount": "$3,100/mo", "label": "Compliance documentation duplication"},
    ],
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def fmt_aud(amount) -> str:
    try:
        return f"${int(amount):,}"
    except (TypeError, ValueError):
        return str(amount)


def format_date(d: str) -> str:
    try:
        return datetime.strptime(str(d)[:10], "%Y-%m-%d").strftime("%-d %B %Y")
    except (ValueError, TypeError):
        return str(d) if d else date.today().strftime("%-d %B %Y")


def load_spec(client_slug: str) -> dict:
    sales_dir = get_client_subdir(client_slug, "02-sales")
    spec_path = sales_dir / "proposal-spec.json"
    if not spec_path.exists():
        print(f"Error: proposal-spec.json not found at {spec_path}", file=sys.stderr)
        sys.exit(1)
    with open(spec_path, encoding="utf-8") as f:
        return json.load(f)


def load_sample_spec() -> dict:
    sample_path = PLUGIN_ROOT / "templates" / "proposal" / "proposal-spec.sample.json"
    if not sample_path.exists():
        print(f"Error: sample spec not found at {sample_path}", file=sys.stderr)
        sys.exit(1)
    with open(sample_path, encoding="utf-8") as f:
        return json.load(f)


def load_social_proof() -> dict:
    if not HAS_YAML:
        return {}
    sp_path = get_social_proof_path()
    if not sp_path:
        return {}
    with open(sp_path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _sp_stat(sp: dict, label: str) -> str:
    """Look up a stat value from social-proof.yaml by label."""
    for s in sp.get("stats", []):
        if s.get("label", "").lower() == label.lower():
            return s.get("value", "")
    return ""


def load_template() -> str:
    tpl_path = PLUGIN_ROOT / "templates" / "proposal" / "proposal-template.html"
    if not tpl_path.exists():
        print(f"Error: template not found at {tpl_path}", file=sys.stderr)
        sys.exit(1)
    return tpl_path.read_text(encoding="utf-8")


def ensure_output_dir(client_slug: str) -> Path:
    out = get_client_subdir(client_slug, "02-sales")
    out.mkdir(parents=True, exist_ok=True)
    return out


def next_version(out_dir: Path) -> int:
    existing = list(out_dir.glob("v*-proposal.html"))
    if not existing:
        return 1
    nums = []
    for p in existing:
        m = re.match(r"v(\d+)-proposal\.html$", p.name)
        if m:
            nums.append(int(m.group(1)))
    return max(nums) + 1 if nums else 1


# ─── Static data ─────────────────────────────────────────────────────────────

def build_static_data() -> dict:
    """Returns the non-client-specific portions of the template JSON.

    Social card stats are hydrated from social-proof.yaml when available,
    with hardcoded fallbacks for offline/standalone use.
    """
    sp = load_social_proof()
    yt_subs = _sp_stat(sp, "YouTube subscribers") or "6K+"
    yt_views = _sp_stat(sp, "YouTube total views") or "200K+"
    skool_count = _sp_stat(sp, "Skool members") or "400+"

    return {
        "teamIntro": "One founder has presented to audiences of 5M+. The other was CTO scaling systems for fast-growing companies in Australia and the US. Combined: 300+ projects.",
        "team": STATIC_TEAM,
        "testimonials": STATIC_TESTIMONIALS,
        "proofTitle": "Seven years. 300+ projects. Verified everywhere.",
        "proofStats": [
            {"value": "10+", "label": "Audits delivered in 2025"},
            {"value": "100%", "label": "Found $5K+/mo in savings"},
            {"value": "60+", "label": "Upwork projects · 100% job success"},
            {"value": "60+", "label": "Third-party verified reviews"},
        ],
        "social": {
            "youtube": {
                "screenshotUrl": f"{R2}/Adam%20Goodyer%20Youtube%20Channel%20Screenshot.png",
                "name": "@AdamGoodyer on YouTube",
                "stats": f"{yt_subs} subscribers · {yt_views} views",
                "url": "https://www.youtube.com/@AdamGoodyer",
                "cta": "Watch",
                "playable": True,
            },
            "skool": {
                "screenshotUrl": f"{R2}/Skool%20Screenshot.png",
                "name": "AI Builders Hub on Skool",
                "stats": f"{skool_count} members · active daily",
                "url": "https://www.skool.com/ai-builders-hub",
                "cta": "Visit",
            },
            "upwork": {
                "screenshotUrl": f"{R2}/Adam%20Upwork%20Screenshot.png",
                "name": "Adam on Upwork",
                "stats": "Top 1% Expert-Vetted · 60+ projects",
                "url": "https://www.upwork.com/freelancers/adamgoodyer",
                "cta": "View profile",
            },
        },
        "speakingPhotos": [
            {"url": f"{R2}/Adam%20Africa%20AI.JPEG", "caption": "Africa AI Summit · Cape Town"},
            {"url": f"{R2}/Adam%20Sydney%20AAA%20Event.png", "caption": "AAA AI Event · Sydney"},
            {"url": f"{R2}/Adam%20Portugal%20Pod.png", "caption": "Podcast appearances"},
        ],
        "deliverablesIntro": "Six deliverables. All hosted in a private client portal. Built from your data, referenced against your exact tools.",
        "deliverables": STATIC_DELIVERABLES,
        "demoPortal": STATIC_DEMO_PORTAL,
        "contactEmail": "info@apgsoftware.com",
        "legalEntity": "APG Software Solutions Pty Ltd",
        "abn": "31 674 897 262",
        "address": "1 Sussex Street, Barangaroo NSW 2000",
    }


# ─── Schema normalisation (old → new) ────────────────────────────────────────

def normalize_spec(spec: dict) -> dict:
    """
    Accepts both the old proposal-spec.json format (company_name, pain_points,
    top_waste_item, price_aud_ex_gst, ...) and the new format (doc, findings,
    biggestDrain, price, ...). Always returns new format.
    """
    if "doc" in spec:
        return spec

    # Old format detected — transform to new
    company = spec.get("company_name", "")
    contact = spec.get("contact_name", "")
    discovery_date = format_date(spec.get("discovery_date", ""))
    opener = spec.get("hero_subheadline", "")

    findings = []
    for pp in spec.get("pain_points", [])[:6]:
        findings.append({
            "tag": pp.get("stage", ""),
            "title": pp.get("title", ""),
            "body": pp.get("context", ""),
            "quote": pp.get("quote", ""),
        })

    waste = spec.get("top_waste_item", {})
    w_hrs = waste.get("hours_per_week", 0)
    w_hc = waste.get("headcount_affected", 0)
    w_rate = waste.get("blended_hourly_rate_aud", 50)
    w_monthly = waste.get("monthly_waste_aud") or round(w_hrs * w_hc * w_rate * 52 / 12)
    w_annual = waste.get("annual_waste_aud") or round(w_hrs * w_hc * w_rate * 52)

    calc = [
        {"label": "Hours per week", "value": f"{w_hrs} hrs"},
        {"label": "Staff affected", "value": f"{w_hc} people"},
        {"label": "Blended rate", "value": f"${w_rate}/hr"},
        {"label": "Frequency", "value": "52 weeks"},
    ]

    price_ex = spec.get("price_aud_ex_gst") or spec.get("price_ex_gst", 10000)
    guarantee = spec.get("guarantee_monthly_savings", 10000)

    booking = spec.get("booking_url", "cal.com/apgsoftware/strategy")
    # Strip https:// prefix — the template prepends it for the link href
    booking = re.sub(r"^https?://", "", booking)

    return {
        "doc": {
            "title": "Operational Audit Proposal",
            "client": company,
            "contact": contact,
            "date": discovery_date,
            "opener": opener,
        },
        "findings": findings,
        "toolsMentioned": spec.get("tools_mentioned", []),
        "biggestDrain": {
            "title": waste.get("description", ""),
            "calc": calc,
            "monthly": fmt_aud(w_monthly),
            "annual": fmt_aud(w_annual),
            "quote": waste.get("quote", ""),
            "note": "This is one of a minimum 8-12 waste items typically identified in a full audit.",
        },
        "guaranteeAmount": fmt_aud(guarantee),
        "price": fmt_aud(price_ex),
        "currency": spec.get("currency", "AUD ex. GST"),
        "bookingUrl": booking,
        "showPages": {
            "findings": True,
            "drain": True,
            "deliverables": True,
            "team": True,
            "proof": True,
            "demoPortal": True,
            "nextStep": True,
        },
    }


# ─── Renderer ─────────────────────────────────────────────────────────────────

def render_proposal(spec: dict) -> str:
    """Merges client spec + static data into the template HTML."""
    client_data = normalize_spec(spec)
    static_data = build_static_data()

    # Static data provides defaults; client data overrides where keys overlap
    merged = {**static_data, **client_data}

    # Preserve nested dicts: showPages from client, doc from client, etc.
    for key in ("doc", "showPages", "biggestDrain"):
        if key in client_data:
            merged[key] = client_data[key]

    template = load_template()

    # Replace the JSON data block
    merged_json = json.dumps(merged, indent=2, ensure_ascii=False)
    result = re.sub(
        r'(<script id="proposal-data"[^>]*>)\s*\{[^}]*\}\s*(</script>)',
        lambda m: m.group(1) + "\n" + merged_json + "\n" + m.group(2),
        template,
        count=1,
        flags=re.DOTALL,
    )

    # Update <title> to reflect client name
    client_name = merged.get("doc", {}).get("client", "")
    if client_name:
        result = re.sub(
            r"<title>[^<]*</title>",
            f"<title>Operational Audit Proposal — {client_name}</title>",
            result,
            count=1,
        )

    return result


# ─── PDF via Chrome headless ──────────────────────────────────────────────────

def render_pdf_chrome(html_path: Path, pdf_path: Path) -> bool:
    chrome_paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
    ]
    chrome = next((p for p in chrome_paths if Path(p).exists()), None)
    if not chrome:
        return False
    result = subprocess.run(
        [
            chrome,
            "--headless=new",
            "--no-sandbox",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path}",
            f"file://{html_path}",
        ],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0 and pdf_path.exists()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="APG sales proposal generator")
    parser.add_argument("--client-slug", required=False, default=None)
    parser.add_argument("--sample", action="store_true", help="Generate preview with sample data")
    parser.add_argument("--version", type=int, default=None, help="Force a specific version number")
    args = parser.parse_args()

    if args.sample:
        spec = load_sample_spec()
        out_dir = PLUGIN_ROOT / "templates"
        out_dir.mkdir(parents=True, exist_ok=True)
        client_slug = "sample"
    elif args.client_slug:
        spec = load_spec(args.client_slug)
        client_slug = args.client_slug
        out_dir = ensure_output_dir(client_slug)
    else:
        print("Error: provide --client-slug or --sample", file=sys.stderr)
        sys.exit(1)

    version = args.version if args.version else next_version(out_dir)
    version_prefix = f"v{version}"

    html_content = render_proposal(spec)

    html_path = out_dir / f"{version_prefix}-proposal.html"
    html_path.write_text(html_content, encoding="utf-8")
    print(f"Generated HTML: {html_path}")

    pdf_path = out_dir / f"{version_prefix}-proposal.pdf"
    pdf_success = render_pdf_chrome(html_path.resolve(), pdf_path)

    if pdf_success:
        print(f"Generated PDF: {pdf_path}")
    else:
        print(
            f"Note: Chrome headless not available. Open {version_prefix}-proposal.html "
            "in Chrome and press Cmd+P to save as PDF.",
            file=sys.stderr,
        )

    # Keep proposal.html and proposal.pdf pointing to the latest version
    latest_html = out_dir / "proposal.html"
    shutil.copy2(str(html_path), str(latest_html))
    if pdf_success and pdf_path.exists():
        latest_pdf = out_dir / "proposal.pdf"
        shutil.copy2(str(pdf_path), str(latest_pdf))

    all_versions = sorted(
        [p.stem.replace("-proposal", "") for p in out_dir.glob("v*-proposal.html")],
        key=lambda s: int(s[1:]) if s[1:].isdigit() else 0,
    )

    print(
        json.dumps(
            {
                "status": "ok",
                "client_slug": client_slug,
                "version": version,
                "html": str(html_path),
                "pdf": str(pdf_path) if pdf_success else None,
                "latest_html": str(latest_html),
                "all_versions": all_versions,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
