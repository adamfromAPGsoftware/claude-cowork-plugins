#!/usr/bin/env python3
"""
create-leads-sheet.py — Create a Google Sheet for lead capture (service account).

Creates a new Google Sheet, sets column headers (bold, frozen), shares it with a
specified email as Editor, and updates config.yaml with the sheet details.

Usage:
    # Dry run (default)
    python3 marketing-plugin/scripts/create-leads-sheet.py \
        --campaign-id marketing-plugin

    # Execute
    python3 marketing-plugin/scripts/create-leads-sheet.py \
        --campaign-id marketing-plugin \
        --execute \
        --share-with client@example.com

Requires:
    pip install google-auth google-auth-httplib2 google-api-python-client pyyaml python-dotenv

Prerequisites:
    - GOOGLE_APPLICATION_CREDENTIALS in .env pointing to a service account JSON file
    - Google Sheets API enabled on the GCP project
    - Google Drive API enabled on the GCP project
    Enable both at: console.cloud.google.com/apis/library?project=YOUR_PROJECT_ID
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: 'pyyaml' not installed. Run: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
except ImportError:
    print("Error: 'python-dotenv' not installed. Run: pip install python-dotenv", file=sys.stderr)
    sys.exit(1)

try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print(
        "Error: Google client libraries not installed.\n"
        "Run: pip install google-auth google-auth-httplib2 google-api-python-client",
        file=sys.stderr,
    )
    sys.exit(1)

sys.path.insert(0, str(Path(__file__).parent))
from _config import load_config

# ─── Constants ────────────────────────────────────────────────────────────────

PLUGIN_ROOT = Path(__file__).parent.parent
REPO_ROOT = PLUGIN_ROOT.parent
CONFIG_PATH = PLUGIN_ROOT / "config.yaml"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

LEAD_HEADERS = [
    "Timestamp",
    "Name",
    "Email",
    "Phone",
    "Company",
    "Message",
    "Campaign ID",
    "Source",
    "UTM Source",
    "UTM Medium",
    "UTM Campaign",
    "IP Address",
    "User Agent",
]


# ─── Environment ──────────────────────────────────────────────────────────────

def load_env():
    plugin_env = PLUGIN_ROOT / ".env"
    repo_env = REPO_ROOT / ".env"
    if plugin_env.exists():
        load_dotenv(plugin_env)
    elif repo_env.exists():
        load_dotenv(repo_env)

    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not creds_path:
        print(
            "Error: GOOGLE_APPLICATION_CREDENTIALS not set in .env\n"
            "Point it to your service account JSON file (e.g. ga4-service-account.json).\n"
            "See: console.cloud.google.com/iam-admin/serviceaccounts",
            file=sys.stderr,
        )
        sys.exit(1)

    full_path = Path(creds_path) if Path(creds_path).is_absolute() else REPO_ROOT / creds_path
    if not full_path.exists():
        print(f"Error: Service account file not found: {full_path}", file=sys.stderr)
        sys.exit(1)

    return str(full_path)


def load_campaign(campaign_id):
    campaign_path = PLUGIN_ROOT / "data" / "campaigns" / campaign_id / "campaign.json"
    if not campaign_path.exists():
        print(f"Error: Campaign not found at {campaign_path}", file=sys.stderr)
        sys.exit(1)
    with open(campaign_path) as f:
        return json.load(f), campaign_path


def save_campaign(campaign, campaign_path):
    with open(campaign_path, "w") as f:
        json.dump(campaign, f, indent=2)


# ─── Google API ───────────────────────────────────────────────────────────────

def build_services(creds_path):
    creds = service_account.Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    sheets = build("sheets", "v4", credentials=creds)
    drive = build("drive", "v3", credentials=creds)
    return sheets, drive


def create_spreadsheet(sheets_service, title, sheet_name):
    body = {
        "properties": {"title": title},
        "sheets": [{"properties": {"title": sheet_name}}],
    }
    result = (
        sheets_service.spreadsheets()
        .create(body=body, fields="spreadsheetId,spreadsheetUrl")
        .execute()
    )
    return result["spreadsheetId"], result["spreadsheetUrl"]


def get_sheet_id(sheets_service, spreadsheet_id, sheet_name):
    meta = sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    for s in meta["sheets"]:
        if s["properties"]["title"] == sheet_name:
            return s["properties"]["sheetId"]
    raise ValueError(f"Sheet tab '{sheet_name}' not found in spreadsheet")


def set_headers(sheets_service, spreadsheet_id, sheet_name, headers):
    """Write headers to row 1, bold them, freeze the row, auto-resize columns."""
    # Write values
    sheets_service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=f"'{sheet_name}'!A1",
        valueInputOption="RAW",
        body={"values": [headers]},
    ).execute()

    sheet_id = get_sheet_id(sheets_service, spreadsheet_id, sheet_name)

    sheets_service.spreadsheets().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={
            "requests": [
                # Bold + background on header row
                {
                    "repeatCell": {
                        "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 1},
                        "cell": {
                            "userEnteredFormat": {
                                "textFormat": {"bold": True},
                                "backgroundColor": {"red": 0.91, "green": 0.91, "blue": 0.91},
                            }
                        },
                        "fields": "userEnteredFormat(textFormat,backgroundColor)",
                    }
                },
                # Freeze first row
                {
                    "updateSheetProperties": {
                        "properties": {
                            "sheetId": sheet_id,
                            "gridProperties": {"frozenRowCount": 1},
                        },
                        "fields": "gridProperties.frozenRowCount",
                    }
                },
                # Auto-resize all columns
                {
                    "autoResizeDimensions": {
                        "dimensions": {
                            "sheetId": sheet_id,
                            "dimension": "COLUMNS",
                            "startIndex": 0,
                            "endIndex": len(headers),
                        }
                    }
                },
            ]
        },
    ).execute()


def share_spreadsheet(drive_service, spreadsheet_id, email):
    """Give a user Editor access to the spreadsheet."""
    drive_service.permissions().create(
        fileId=spreadsheet_id,
        body={"type": "user", "role": "writer", "emailAddress": email},
        sendNotificationEmail=True,
    ).execute()


# ─── Config update ────────────────────────────────────────────────────────────

def update_plugin_config(spreadsheet_id, spreadsheet_url, sheet_name, share_email):
    """Write sheet details to config.yaml integrations.google_sheets block."""
    with open(CONFIG_PATH) as f:
        config = yaml.safe_load(f)

    if "integrations" not in config:
        config["integrations"] = {}
    gs = config["integrations"].setdefault("google_sheets", {})
    gs["enabled"] = True
    gs["spreadsheet_id"] = spreadsheet_id
    gs["spreadsheet_url"] = spreadsheet_url
    gs["sheet_name"] = sheet_name
    gs["created_at"] = datetime.now(timezone.utc).isoformat()
    if share_email:
        gs["share_with_email"] = share_email

    with open(CONFIG_PATH, "w") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def update_campaign_config(campaign, campaign_path, spreadsheet_id, spreadsheet_url):
    """Write sheet details to campaign.json lead_capture block."""
    lc = campaign.setdefault("lead_capture", {})
    lc["google_sheets_enabled"] = True
    lc["google_sheets_id"] = spreadsheet_id
    lc["google_sheets_url"] = spreadsheet_url
    save_campaign(campaign, campaign_path)


# ─── Dry run ──────────────────────────────────────────────────────────────────

def dry_run(config, campaign, args):
    company_name = config.get("company", {}).get("name", "Your Company")
    sheet_name = args.sheet_name
    spreadsheet_title = f"{company_name} — Lead Capture"
    share_email = args.share_with or config.get("company", {}).get("email", "")

    print(f"\n═══ Google Sheets Lead Capture — DRY RUN ═══\n")
    print(f"  Campaign:   {campaign.get('name', args.campaign_id)}")
    print(f"  Title:      {spreadsheet_title}")
    print(f"  Tab name:   {sheet_name}")
    print(f"  Headers:    {', '.join(LEAD_HEADERS[:6])}... ({len(LEAD_HEADERS)} columns total)")
    if share_email:
        print(f"  Share with: {share_email} (Editor access)")
    print(f"\n  Will update:")
    print(f"    config.yaml → integrations.google_sheets.enabled = true")
    print(f"    config.yaml → integrations.google_sheets.spreadsheet_id = <Google-assigned>")
    print(f"    config.yaml → integrations.google_sheets.spreadsheet_url = <Google-assigned>")
    print(f"    campaign.json → lead_capture.google_sheets_enabled = true")
    print(f"    campaign.json → lead_capture.google_sheets_id = <Google-assigned>")
    print(f"    campaign.json → lead_capture.google_sheets_url = <Google-assigned>")
    print(f"\n  Prerequisites:")
    print(f"    ✓ GOOGLE_APPLICATION_CREDENTIALS must be set in .env")
    print(f"    ✓ Google Sheets API enabled on your GCP project")
    print(f"    ✓ Google Drive API enabled on your GCP project")
    print(f"    Enable at: console.cloud.google.com/apis/library")
    print(f"\n  Run with --execute to create the sheet.\n")


# ─── Execute ──────────────────────────────────────────────────────────────────

def execute(config, campaign, campaign_path, args, creds_path):
    company_name = config.get("company", {}).get("name", "Lead Capture")
    sheet_name = args.sheet_name
    spreadsheet_title = f"{company_name} — Lead Capture"
    share_email = args.share_with or config.get("company", {}).get("email", "")

    print(f"\n1. Building Google API services...")
    try:
        sheets_service, drive_service = build_services(creds_path)
        print(f"   Services ready.")
    except Exception as e:
        print(f"   FAILED: {e}", file=sys.stderr)
        print(f"\n   Ensure Google Sheets API and Google Drive API are enabled:", file=sys.stderr)
        print(f"   console.cloud.google.com/apis/library", file=sys.stderr)
        sys.exit(1)

    print(f"2. Creating spreadsheet: '{spreadsheet_title}'...")
    try:
        spreadsheet_id, spreadsheet_url = create_spreadsheet(sheets_service, spreadsheet_title, sheet_name)
        print(f"   Created: {spreadsheet_url}")
    except HttpError as e:
        print(f"   FAILED: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"3. Setting {len(LEAD_HEADERS)} column headers (bold, frozen)...")
    set_headers(sheets_service, spreadsheet_id, sheet_name, LEAD_HEADERS)
    print(f"   Headers set.")

    if share_email:
        print(f"4. Sharing with {share_email} as Editor...")
        try:
            share_spreadsheet(drive_service, spreadsheet_id, share_email)
            print(f"   Shared. Google will send a notification email.")
        except HttpError as e:
            print(f"   Warning: Could not share: {e}", file=sys.stderr)

    print(f"5. Updating config.yaml...")
    update_plugin_config(spreadsheet_id, spreadsheet_url, sheet_name, share_email)
    print(f"   config.yaml updated.")

    print(f"6. Updating campaign.json...")
    update_campaign_config(campaign, campaign_path, spreadsheet_id, spreadsheet_url)
    print(f"   campaign.json updated.")

    print(f"\n═══ Google Sheet Created ═══")
    print(f"  URL:       {spreadsheet_url}")
    print(f"  Sheet ID:  {spreadsheet_id}")
    if share_email:
        print(f"  Shared with: {share_email}")
    print(f"\n  Next: redeploy lead capture workers to enable real-time Sheet appending.")
    print(f"  Run: python3 marketing-plugin/scripts/setup-lead-webhook.py \\")
    print(f"           --campaign-id {args.campaign_id} --execute\n")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Create Google Sheet for lead capture")
    parser.add_argument("--campaign-id", required=True, help="Campaign ID (matches data/campaigns/{id}/)")
    parser.add_argument("--execute", action="store_true", help="Create the sheet (default: dry run)")
    parser.add_argument("--share-with", help="Email to share the sheet with as Editor")
    parser.add_argument("--sheet-name", default="Leads", help="Sheet tab name (default: Leads)")
    args = parser.parse_args()

    creds_path = load_env()
    config = load_config()
    campaign, campaign_path = load_campaign(args.campaign_id)

    if not args.execute:
        dry_run(config, campaign, args)
        return

    execute(config, campaign, campaign_path, args, creds_path)


if __name__ == "__main__":
    main()
