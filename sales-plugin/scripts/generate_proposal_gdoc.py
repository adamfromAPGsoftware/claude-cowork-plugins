#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""
generate_proposal_gdoc.py — APG Google Doc proposal generator with eSignature-ready signature block.

Reads clients/{slug}/02-sales/proposal-spec.json (produced by [GP] Generate Proposal)
and creates a formatted Google Doc in Adam's Drive.

The doc is NOT shared with the client. Adam reviews it, adds eSignature fields via
Google Docs > Tools > eSignature, then manually sends the signing request.

Usage:
  python3 generate_proposal_gdoc.py --client-slug {slug}
  python3 generate_proposal_gdoc.py --sample

Output:
  - Google Doc created in Adam's Drive
  - clients/{slug}/02-sales/proposal-gdoc.json  — doc reference saved locally
  - JSON result printed to stdout: { status, doc_id, doc_url, title }
"""

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _paths import PLUGIN_ROOT, get_clients_dir, get_client_subdir, get_social_proof_path, get_env_path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

APG_GREEN = {"red": 0.024, "green": 0.306, "blue": 0.243}  # #064E3B
APG_LIGHT_GREEN = {"red": 0.204, "green": 0.827, "blue": 0.6}  # #34d399
DARK_TEXT = {"red": 0.059, "green": 0.090, "blue": 0.161}  # #0f172a
MID_TEXT = {"red": 0.294, "green": 0.333, "blue": 0.388}  # #4b5563
LIGHT_BG = {"red": 0.949, "green": 0.988, "blue": 0.961}  # #f0fdf4


# ─── Data loading ─────────────────────────────────────────────────────────────

def load_env() -> dict[str, str]:
    env_path = get_env_path()
    env = {}
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                env[k.strip()] = v.strip()
    return env


def load_spec(client_slug: str) -> dict:
    spec_path = get_client_subdir(client_slug, "02-sales") / "proposal-spec.json"
    if not spec_path.exists():
        print(f"Error: proposal-spec.json not found at {spec_path}", file=sys.stderr)
        print("Run [GP] Generate Proposal first to extract the spec.", file=sys.stderr)
        sys.exit(1)
    with open(spec_path, encoding="utf-8") as f:
        return json.load(f)


def load_sample_spec() -> dict:
    sample_path = PLUGIN_ROOT / "templates" / "proposal-spec.sample.json"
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


def get_case_study(sp: dict, csid: str) -> dict:
    for cs in sp.get("case_studies", []):
        if cs.get("id") == csid:
            return cs
    return {}


def get_testimonials(sp: dict, count: int = 3) -> list:
    return sp.get("testimonials", [])[:count]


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


# ─── Google Docs API request builders ─────────────────────────────────────────
# All content is built bottom-up: insert the last section first at index 1.
# Each insert pushes existing content down, so earlier content ends up on top.

def req_insert(text: str, idx: int = 1) -> dict:
    return {"insertText": {"location": {"index": idx}, "text": text}}


def req_style_range(start: int, end: int, style: dict) -> dict:
    return {
        "updateTextStyle": {
            "range": {"startIndex": start, "endIndex": end},
            "textStyle": style,
            "fields": ",".join(style.keys()),
        }
    }


def req_para_style(start: int, end: int, named_style: str, extra: dict | None = None) -> dict:
    ps = {"namedStyleType": named_style}
    if extra:
        ps.update(extra)
    return {
        "updateParagraphStyle": {
            "range": {"startIndex": start, "endIndex": end},
            "paragraphStyle": ps,
            "fields": "namedStyleType" + ("," + ",".join(extra.keys()) if extra else ""),
        }
    }


def req_bullet(start: int, end: int, preset: str = "BULLET_DISC_CIRCLE_SQUARE") -> dict:
    return {
        "createParagraphBullets": {
            "range": {"startIndex": start, "endIndex": end},
            "bulletPreset": preset,
        }
    }


# ─── Document builder ─────────────────────────────────────────────────────────

def _normalize_spec_for_gdoc(spec: dict) -> dict:
    """Converts new-format proposal-spec.json to the old field names this function expects."""
    if "company_name" in spec:
        return spec  # Already old format
    doc = spec.get("doc", {})
    drain = spec.get("biggestDrain", {})
    calc = drain.get("calc", [])

    def _parse_money(s: str) -> int:
        try:
            return int(re.sub(r"[^\d]", "", str(s)))
        except (ValueError, TypeError):
            return 0

    def _parse_rate(s: str) -> int:
        m = re.search(r"\$(\d+)", str(s))
        return int(m.group(1)) if m else 50

    hrs = next((_parse_rate(r["value"]) for r in calc if "per week" in r.get("label", "").lower()), 0)
    hc = next((_parse_rate(r["value"]) for r in calc if "staff" in r.get("label", "").lower() or "affected" in r.get("label", "").lower()), 1)
    rate = next((_parse_rate(r["value"]) for r in calc if "rate" in r.get("label", "").lower()), 50)
    monthly_str = drain.get("monthly", "$0")
    monthly_val = _parse_money(monthly_str)
    annual_val = _parse_money(drain.get("annual", "$0")) or monthly_val * 12

    price_str = spec.get("price", "$10,000")
    price_ex = _parse_money(price_str)
    price_inc = round(price_ex * 1.1)
    guarantee_str = spec.get("guaranteeAmount", "$10,000")
    guarantee_val = _parse_money(guarantee_str)

    pain_points = [
        {
            "stage": f.get("tag", ""),
            "title": f.get("title", ""),
            "context": f.get("body", ""),
            "quote": f.get("quote", ""),
            "speaker": doc.get("contact", ""),
            "confidence": "HIGH",
        }
        for f in spec.get("findings", [])
    ]

    booking = spec.get("bookingUrl", "cal.com/apgsoftware/strategy")
    if not booking.startswith("http"):
        booking = "https://" + booking

    return {
        "company_name": doc.get("client", "Company"),
        "contact_name": doc.get("contact", "Contact"),
        "contact_first_name": doc.get("contact", "Contact").split()[0],
        "contact_email": spec.get("contactEmail", ""),
        "discovery_date": doc.get("date", ""),
        "price_aud_inc_gst": price_inc,
        "price_aud_ex_gst": price_ex,
        "guarantee_monthly_savings": guarantee_val,
        "guarantee_description": f"If we don't find at least {guarantee_str}/month in savings, you pay nothing.",
        "pain_points": pain_points,
        "top_waste_item": {
            "description": drain.get("title", ""),
            "hours_per_week": hrs,
            "headcount_affected": hc,
            "blended_hourly_rate_aud": rate,
            "monthly_waste_aud": monthly_val,
            "annual_waste_aud": annual_val,
            "quote": drain.get("quote", ""),
        },
        "tools_mentioned": spec.get("toolsMentioned", []),
        "industry_match": spec.get("industry_match", {}),
        "booking_url": booking,
    }


def build_document(docs_service, spec: dict, social_proof: dict) -> dict:
    spec = _normalize_spec_for_gdoc(spec)
    company = spec.get("company_name", "Company")
    contact = spec.get("contact_name", "Contact")
    contact_first = spec.get("contact_first_name", contact.split()[0])
    contact_email = spec.get("contact_email", "")
    discovery_date = format_date(spec.get("discovery_date", ""))
    price_inc = spec.get("price_aud_inc_gst", 11000)
    price_ex = spec.get("price_aud_ex_gst", 10000)
    guarantee = spec.get("guarantee_monthly_savings", 10000)
    guarantee_desc = spec.get("guarantee_description", f"If we don't find at least ${guarantee:,}/month in savings, you pay nothing.")
    pain_points = spec.get("pain_points", [])[:3]
    waste = spec.get("top_waste_item", {})
    tools = spec.get("tools_mentioned", [])
    industry_match = spec.get("industry_match", {})
    booking_url = spec.get("booking_url", "https://cal.com/apgsoftware/strategy")

    cs = get_case_study(social_proof, industry_match.get("case_study_id", ""))
    testimonials = get_testimonials(social_proof, 3)

    # Waste ROI: monthly waste * 12 vs audit cost
    monthly_waste = waste.get("monthly_waste_aud", 0)
    annual_waste = waste.get("annual_waste_aud", monthly_waste * 12)
    roi_ratio = round(annual_waste / price_ex, 1) if price_ex else 0

    title = f"{company} — Operational Audit Proposal"
    doc = docs_service.documents().create(body={"title": title}).execute()
    doc_id = doc["documentId"]

    # Build all content as a flat string first, then apply formatting in a second pass.
    # We insert the full document as one block, then apply styles by character ranges.
    # This avoids the complexity of tracking indices across many small inserts.

    sections = []  # list of (heading_text, body_text, is_table_section, table_data)

    # Section 7: Acceptance
    acceptance_body = (
        f"By signing below, {contact} of {company} engages APG Software for the "
        f"Operational Audit described in this proposal at {fmt_aud(price_inc)} AUD (inc. GST), "
        f"subject to the APG Master Service Agreement.\n\n"
        f"Client\n"
        f"Name: {contact}\n"
        f"Company: {company}\n"
        f"Signature: _________________________________\n"
        f"Date: _______________\n\n"
        f"APG Software\n"
        f"Name: Adam Goodyer\n"
        f"Title: Director, APG Software Solutions Pty Ltd\n"
        f"Signature: _________________________________\n"
        f"Date: _______________\n"
    )
    sections.append(("Acceptance", acceptance_body))

    # Section 6: Your Investment
    invest_body = (
        f"Investment: {fmt_aud(price_ex)} AUD + GST ({fmt_aud(price_inc)} inc. GST)\n"
        f"Duration: 2 to 4 weeks\n\n"
        f"Guarantee\n"
        f"{guarantee_desc}\n\n"
        f"ROI Projection\n"
    )
    if monthly_waste:
        invest_body += (
            f"Based on our discovery conversation, we identified {fmt_aud(monthly_waste)}/month in "
            f"operational waste — that's {fmt_aud(annual_waste)}/year. "
            f"At {fmt_aud(price_ex)}, the audit pays for itself {roi_ratio}x over in year one alone.\n"
        )
    else:
        invest_body += f"Audit investment recovers in savings within the first month for most clients.\n"
    invest_body += f"\nReady to start? Book a strategy call: {booking_url}\n"
    sections.append(("Your Investment", invest_body))

    # Section 5: Proof
    proof_body = ""
    if cs:
        cs_company = cs.get("company", "")
        cs_industry = cs.get("industry", "")
        before = cs.get("before", "")
        after = cs.get("after", "")
        results = cs.get("results", [])
        proof_body += f"Case Study: {cs_company}"
        if cs_industry:
            proof_body += f" ({cs_industry})"
        proof_body += "\n"
        if before:
            proof_body += f"Before: {before}\n"
        if after:
            proof_body += f"After: {after}\n"
        if results:
            for r in results[:3]:
                proof_body += f"  - {r}\n"
        proof_body += "\n"
    if testimonials:
        proof_body += "What clients say\n"
        for t in testimonials:
            quote = t.get("quote", "")
            author = t.get("author", "")
            role = t.get("role", "")
            if quote and author:
                clean_quote = quote.replace("<span class='t-hl'>", "").replace("</span>", "")
                clean_quote = clean_quote.replace("&mdash;", "-").replace("&rsquo;", "'").replace("&ldquo;", '"').replace("&rdquo;", '"').replace("&middot;", "·").replace("&amp;", "&")
                proof_body += f'"{clean_quote}"\n— {author}'
                if role:
                    proof_body += f", {role}"
                proof_body += "\n\n"
    if not proof_body.strip():
        proof_body = "Case studies and testimonials available on request.\n"
    sections.append(("Proof", proof_body))

    # Section 4: How It Works
    how_body = (
        f"The audit runs over 2 to 4 weeks, structured around your team's availability.\n\n"
        f"Week 1-2: Discovery sessions with your team. We map every process, tool, and handoff.\n"
        f"Week 2-3: Extraction and analysis. We identify waste, bottlenecks, and automation opportunities.\n"
        f"Week 3-4: Research and deliverable generation. We build your complete strategic roadmap.\n\n"
        f"All sessions are remote. We don't require heavy time commitment from your team — "
        f"typically 2 to 3 hours total across the engagement.\n"
    )
    sections.append(("How It Works", how_body))

    # Section 3: What the Audit Delivers
    deliverables_body = (
        "Process Map — A complete visual map of every workflow in your business, showing tools, handoffs, and bottlenecks\n"
        "Findings Report — Detailed breakdown of every inefficiency identified, with verbatim evidence\n"
        "Waste Analysis — Dollar-quantified time and resource waste across your operation\n"
        "Solutions Overview — Specific automation and AI recommendations, mapped to your stack\n"
        "Strategic Approaches — Three implementation strategies at different investment levels\n"
        "Comprehensive Report — 40+ page document covering every finding, recommendation, and ROI projection\n"
        "Client Portal — Dedicated web portal with all deliverables, accessible to your whole team\n"
    )
    sections.append(("What the Audit Delivers", deliverables_body))

    # Section 2: What We Heard (problem-first)
    heard_body = ""
    for i, pp in enumerate(pain_points, 1):
        stage = pp.get("stage", "")
        title_pp = pp.get("title", "")
        context = pp.get("context", "")
        quote = pp.get("quote", "")
        heard_body += f"{i}. {stage}: {title_pp}\n"
        if context:
            heard_body += f"{context}\n"
        if quote:
            heard_body += f'"{quote}"\n'
        heard_body += "\n"
    if waste and waste.get("monthly_waste_aud"):
        heard_body += (
            f"Biggest drain identified\n"
            f"{waste.get('description', '')}\n"
            f"{waste.get('hours_per_week', 0)} hrs/week across {waste.get('headcount_affected', 1)} people "
            f"= {fmt_aud(waste['monthly_waste_aud'])}/month in operational waste.\n"
        )
        if waste.get("quote"):
            heard_body += f'"{waste["quote"]}"\n'
    if tools:
        heard_body += f"\nTools currently in use: {', '.join(tools)}\n"
    sections.append(("What We Heard", heard_body))

    # Section 1: Cover (goes last in our bottom-up build, so it ends up first)
    cover_body = (
        f"Prepared for: {contact}, {company}\n"
        f"Date: {discovery_date}\n"
        f"Prepared by: Adam Goodyer, APG Software Solutions Pty Ltd\n"
        f"Contact: hello@apgsoftware.com\n\n"
    )
    if spec.get("hero_subheadline"):
        cover_body += f"{spec['hero_subheadline']}\n\n"
    cover_body += (
        "This proposal outlines how APG Software will map, analyse, and optimise your business operations. "
        "Every finding is evidence-based. Every recommendation is costed and prioritised.\n"
    )
    sections.append(("cover", cover_body))  # "cover" signals the big title treatment

    # ── Assemble the full document text ──────────────────────────────────────
    # Insert sections bottom-up (reverse order) so the cover ends up at the top.
    # We build a map of (heading_start, heading_end, body_start, body_end) for formatting.

    segment_map = []  # (start, end, type) — for post-insert formatting pass

    # Start: doc has one newline at index 0. First insert goes at index 1.
    for section in sections:
        heading, body = section

        # Read current doc end index
        current_doc = docs_service.documents().get(documentId=doc_id).execute()
        end_idx = current_doc["body"]["content"][-1]["endIndex"] - 1

        if heading == "cover":
            # Big title
            title_text = "Operational Audit Proposal\n"
            docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={"requests": [{"insertText": {"location": {"index": end_idx}, "text": title_text}}]}
            ).execute()
            title_start = end_idx
            title_end = end_idx + len(title_text)
            segment_map.append((title_start, title_end, "title"))

            # Subtitle
            docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={"requests": [{"insertText": {"location": {"index": title_end}, "text": body}}]}
            ).execute()
            segment_map.append((title_end, title_end + len(body), "cover_body"))
        else:
            heading_text = heading + "\n"
            docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={"requests": [{"insertText": {"location": {"index": end_idx}, "text": heading_text}}]}
            ).execute()
            h_start = end_idx
            h_end = end_idx + len(heading_text)
            segment_map.append((h_start, h_end, "heading"))

            current_doc = docs_service.documents().get(documentId=doc_id).execute()
            end_idx2 = current_doc["body"]["content"][-1]["endIndex"] - 1
            docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={"requests": [{"insertText": {"location": {"index": end_idx2}, "text": body}}]}
            ).execute()
            segment_map.append((end_idx2, end_idx2 + len(body), "body"))

    # ── Apply formatting ──────────────────────────────────────────────────────
    format_requests = []
    for start, end, seg_type in segment_map:
        if end <= start:
            continue
        if seg_type == "title":
            format_requests.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": start, "endIndex": end},
                    "paragraphStyle": {"namedStyleType": "TITLE"},
                    "fields": "namedStyleType",
                }
            })
            format_requests.append({
                "updateTextStyle": {
                    "range": {"startIndex": start, "endIndex": end},
                    "textStyle": {"foregroundColor": {"color": {"rgbColor": APG_GREEN}}, "bold": True},
                    "fields": "foregroundColor,bold",
                }
            })
        elif seg_type == "heading":
            format_requests.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": start, "endIndex": end},
                    "paragraphStyle": {"namedStyleType": "HEADING_1"},
                    "fields": "namedStyleType",
                }
            })
            format_requests.append({
                "updateTextStyle": {
                    "range": {"startIndex": start, "endIndex": end},
                    "textStyle": {"foregroundColor": {"color": {"rgbColor": APG_GREEN}}},
                    "fields": "foregroundColor",
                }
            })

    if format_requests:
        docs_service.documents().batchUpdate(
            documentId=doc_id,
            body={"requests": format_requests}
        ).execute()

    doc_url = f"https://docs.google.com/document/d/{doc_id}/edit"
    return {"doc_id": doc_id, "doc_url": doc_url, "title": title}


# ─── Output ───────────────────────────────────────────────────────────────────

def save_gdoc_reference(client_slug: str, doc_id: str, doc_url: str, title: str) -> None:
    out_dir = get_client_subdir(client_slug, "02-sales")
    out_dir.mkdir(parents=True, exist_ok=True)
    ref = {
        "doc_id": doc_id,
        "doc_url": doc_url,
        "title": title,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    ref_path = out_dir / "proposal-gdoc.json"
    with open(ref_path, "w", encoding="utf-8") as f:
        json.dump(ref, f, indent=2)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate a Google Doc proposal for a client.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--client-slug", help="Client slug (matches clients/<slug>/ folder)")
    group.add_argument("--sample", action="store_true", help="Use sample spec data (no Drive write)")
    args = parser.parse_args()

    if args.sample:
        spec = load_sample_spec()
        client_slug = "sample"
    else:
        client_slug = args.client_slug
        spec = load_spec(client_slug)

    social_proof = load_social_proof()
    env = load_env()

    from gmail_auth import get_docs_service

    print(f"  Authenticating with Google Docs API...")
    docs_service = get_docs_service(env)

    print(f"  Creating Google Doc for {spec.get('company_name', client_slug)}...")
    result = build_document(docs_service, spec, social_proof)

    if not args.sample:
        save_gdoc_reference(client_slug, result["doc_id"], result["doc_url"], result["title"])

    output = {
        "status": "ok",
        "client_slug": client_slug,
        "doc_id": result["doc_id"],
        "doc_url": result["doc_url"],
        "title": result["title"],
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
