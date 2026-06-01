#!/usr/bin/env python3
"""
setup-cal-reminders.py

Create email reminder workflows on Cal.com and attach them to an event type.
Creates 3 workflows: 1 day before, 1 hour before, 10 minutes before.

Usage:
    python3 setup-cal-reminders.py --username {YOUR_HANDLE} --event-slug 30-minute-chat
    python3 setup-cal-reminders.py --username {YOUR_HANDLE} --event-slug 30-minute-chat --dry-run

Reads:  CAL_COM_API_KEY from environment
Writes: JSON output with workflow_ids to stdout
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error


CAL_API_BASE = "https://api.cal.com/v2"


def cal_request(method: str, path: str, body: dict | None = None, api_key: str = "") -> dict:
    url = f"{CAL_API_BASE}{path}"
    data = json.dumps(body).encode() if body else None
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "cal-api-version": "2024-09-04",
    }
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body_text = e.read().decode()
        raise RuntimeError(f"Cal.com API {method} {path} → {e.code}: {body_text}") from e


def find_event_type_id(username: str, event_slug: str, api_key: str) -> int:
    """Return the event type ID for the given username + slug."""
    resp = cal_request("GET", f"/event-types?username={username}", api_key=api_key)
    event_types = resp.get("data", {}).get("eventTypeGroups", [])

    # Flatten all event types across all groups
    for group in event_types:
        for et in group.get("eventTypes", []):
            if et.get("slug") == event_slug:
                return et["id"]

    # Fallback: try the flat list format some API versions return
    flat = resp.get("data", [])
    if isinstance(flat, list):
        for et in flat:
            if et.get("slug") == event_slug:
                return et["id"]

    available = []
    for group in event_types:
        for et in group.get("eventTypes", []):
            available.append(et.get("slug", "?"))
    if isinstance(flat, list):
        available += [et.get("slug", "?") for et in flat]

    raise RuntimeError(
        f"Event type '{event_slug}' not found for user '{username}'.\n"
        f"Available slugs: {available or '(none found — check username)'}"
    )


REMINDERS = [
    {
        "label": "1 day before",
        "time": 1440,
        "timeUnit": "MINUTE",
        "subject": "Your meeting is tomorrow",
        "body": (
            "Hi {ATTENDEE_NAME},\n\n"
            "This is a reminder that your meeting with {ORGANIZER_NAME} is scheduled "
            "for tomorrow at {EVENT_TIME}.\n\n"
            "Meeting link: {MEETING_URL}\n\n"
            "Looking forward to speaking with you.\n\n"
            "— {ORGANIZER_NAME}"
        ),
    },
    {
        "label": "1 hour before",
        "time": 60,
        "timeUnit": "MINUTE",
        "subject": "Your meeting starts in 1 hour",
        "body": (
            "Hi {ATTENDEE_NAME},\n\n"
            "Your meeting with {ORGANIZER_NAME} starts in 1 hour at {EVENT_TIME}.\n\n"
            "Meeting link: {MEETING_URL}\n\n"
            "See you soon.\n\n"
            "— {ORGANIZER_NAME}"
        ),
    },
    {
        "label": "10 minutes before",
        "time": 10,
        "timeUnit": "MINUTE",
        "subject": "Your meeting starts in 10 minutes",
        "body": (
            "Hi {ATTENDEE_NAME},\n\n"
            "Your meeting with {ORGANIZER_NAME} starts in 10 minutes.\n\n"
            "Meeting link: {MEETING_URL}\n\n"
            "— {ORGANIZER_NAME}"
        ),
    },
]


def create_workflow(reminder: dict, event_type_id: int, api_key: str, dry_run: bool) -> str | None:
    payload = {
        "name": f"Reminder — {reminder['label']}",
        "trigger": "BEFORE_EVENT",
        "time": reminder["time"],
        "timeUnit": reminder["timeUnit"],
        "activeOn": [event_type_id],
        "steps": [
            {
                "action": "EMAIL_ATTENDEE",
                "emailSubject": reminder["subject"],
                "reminderBody": reminder["body"],
                "template": "CUSTOM",
            }
        ],
    }

    if dry_run:
        print(f"  [DRY RUN] Would create workflow: {json.dumps(payload, indent=2)}")
        return None

    resp = cal_request("POST", "/workflows", body=payload, api_key=api_key)
    workflow_id = str(resp.get("data", {}).get("id", ""))
    return workflow_id


def main():
    parser = argparse.ArgumentParser(description="Create Cal.com email reminder workflows")
    parser.add_argument("--username", required=True, help="Cal.com username")
    parser.add_argument("--event-slug", required=True, help="Event type slug")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be created without calling the API")
    args = parser.parse_args()

    api_key = os.environ.get("CAL_COM_API_KEY", "")
    if not api_key and not args.dry_run:
        print(json.dumps({"error": "CAL_COM_API_KEY not set in environment"}))
        sys.exit(1)

    print(f"Cal.com reminder setup — {args.username}/{args.event_slug}")
    if args.dry_run:
        print("DRY RUN — no API calls will be made\n")

    # Find event type ID
    if not args.dry_run:
        print(f"Looking up event type '{args.event_slug}' for user '{args.username}'...")
        try:
            event_type_id = find_event_type_id(args.username, args.event_slug, api_key)
            print(f"Found event type ID: {event_type_id}\n")
        except RuntimeError as e:
            print(json.dumps({"error": str(e)}))
            sys.exit(1)
    else:
        event_type_id = 0  # placeholder in dry-run

    # Create workflows
    workflow_ids = []
    print("Creating reminder workflows:")
    for reminder in REMINDERS:
        print(f"  → {reminder['label']}...")
        try:
            wf_id = create_workflow(reminder, event_type_id, api_key, args.dry_run)
            if wf_id:
                workflow_ids.append(wf_id)
                print(f"    ✓ Workflow ID: {wf_id}")
            else:
                print(f"    ✓ (dry run)")
        except RuntimeError as e:
            print(f"    ✗ Failed: {e}")
            print(json.dumps({"error": str(e), "workflow_ids": workflow_ids}))
            sys.exit(1)

    result = {
        "success": True,
        "event_type_id": event_type_id,
        "workflow_ids": workflow_ids,
        "reminders_created": len(workflow_ids),
        "booking_url": f"https://cal.com/{args.username}/{args.event_slug}",
    }

    print(f"\n✓ {len(workflow_ids)} reminder workflow(s) created and attached to '{args.event_slug}'")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
