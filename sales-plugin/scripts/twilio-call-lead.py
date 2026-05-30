#!/usr/bin/env python3
"""
Initiate an outbound click-to-call via Twilio bridge.

Two-legged bridge pattern:
  1. Twilio rings the consultant's mobile (bridge_to in config.yaml telephony.lines)
  2. On answer, Twilio bridges to the lead's number via TwiML on Cloudflare
  3. Call is recorded dual-channel

Phone lines are configured in config.yaml → telephony.lines. The default line is used
unless --line <id> is passed.

Required env vars:
    TWILIO_ACCOUNT_SID
    TWILIO_AUTH_TOKEN

Usage:
    python3 sales-plugin/scripts/twilio-call-lead.py --phone +61412345678
    python3 sales-plugin/scripts/twilio-call-lead.py --phone +61412345678 --line primary
    python3 sales-plugin/scripts/twilio-call-lead.py --list-lines
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
import urllib.request
import urllib.error
import base64
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _paths import CONFIG_PATH

CONFIG_YAML = CONFIG_PATH


def load_env() -> dict:
    """Load .env from config-adjacent or parent directories."""
    for candidate in [CONFIG_PATH.parent / ".env", CONFIG_PATH.parent.parent / ".env"]:
        if candidate.exists():
            env = {}
            for line in candidate.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    env[k.strip()] = v.strip().strip('"').strip("'")
            return env
    return {}


def load_telephony_config() -> dict:
    if not CONFIG_YAML.exists():
        return {}
    try:
        import yaml
        with open(CONFIG_YAML) as f:
            data = yaml.safe_load(f)
        return data.get("telephony", {})
    except ImportError:
        pass

    text = CONFIG_YAML.read_text()
    match = re.search(r'^telephony:\s*\n((?:[ \t]+.*\n?)*)', text, re.MULTILINE)
    if not match:
        return {}

    block = match.group(0)
    default_line = ""
    dm = re.search(r'default_line:\s*["\']?([^"\'\n]+)["\']?', block)
    if dm:
        default_line = dm.group(1).strip()

    twiml_bridge_url = ""
    bm = re.search(r'twiml_bridge_url:\s*["\']?([^"\'\n]+)["\']?', block)
    if bm:
        twiml_bridge_url = bm.group(1).strip()

    lines = []
    for line_block in re.finditer(
        r'-\s+id:\s*["\']?([^"\'\n]+)["\']?.*?'
        r'label:\s*["\']?([^"\'\n]+)["\']?.*?'
        r'twilio_from:\s*["\']?([^"\'\n]+)["\']?.*?'
        r'bridge_to:\s*["\']?([^"\'\n]+)["\']?',
        block, re.DOTALL
    ):
        lines.append({
            "id": line_block.group(1).strip(),
            "label": line_block.group(2).strip(),
            "twilio_from": line_block.group(3).strip(),
            "bridge_to": line_block.group(4).strip(),
        })

    return {"default_line": default_line, "twiml_bridge_url": twiml_bridge_url, "lines": lines}


def twilio_post(url: str, account_sid: str, auth_token: str, body: dict) -> dict:
    data = urllib.parse.urlencode(body).encode()
    creds = base64.b64encode(f"{account_sid}:{auth_token}".encode()).decode()
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"Authorization": f"Basic {creds}", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body_text = e.read().decode(errors="replace")
        raise RuntimeError(f"Twilio POST → {e.code}: {body_text}") from e


def main() -> int:
    args = sys.argv[1:]

    if "--list-lines" in args:
        telephony = load_telephony_config()
        lines = telephony.get("lines", [])
        default = telephony.get("default_line", "")
        if not lines:
            print("No phone lines configured. Add them to config.yaml → telephony.lines")
            return 0
        print("Configured phone lines:")
        for ln in lines:
            marker = " (default)" if ln["id"] == default else ""
            print(f"  [{ln['id']}]{marker} {ln['label']}")
            print(f"    Caller ID : {ln['twilio_from']}")
            print(f"    Bridge to : {ln['bridge_to']}")
        return 0

    # Parse --phone and optional --line
    lead_phone = None
    line_id = None
    i = 0
    while i < len(args):
        if args[i] == "--phone" and i + 1 < len(args):
            lead_phone = args[i + 1]; i += 2
        elif args[i] == "--line" and i + 1 < len(args):
            line_id = args[i + 1]; i += 2
        else:
            i += 1

    if not lead_phone:
        sys.stderr.write(
            "Usage: python3 twilio-call-lead.py --phone <E.164>\n"
            "       python3 twilio-call-lead.py --phone +61412345678 --line primary\n"
            "       python3 twilio-call-lead.py --list-lines\n"
        )
        return 1

    # Normalise to E.164
    if not lead_phone.startswith("+"):
        lead_phone = "+" + lead_phone.lstrip("+")

    env = load_env()
    account_sid = env.get("TWILIO_ACCOUNT_SID", "")
    auth_token = env.get("TWILIO_AUTH_TOKEN", "")
    for key, val in [("TWILIO_ACCOUNT_SID", account_sid), ("TWILIO_AUTH_TOKEN", auth_token)]:
        if not val:
            sys.stderr.write(f"Missing {key} in .env\n")
            return 2

    telephony = load_telephony_config()
    lines = telephony.get("lines", [])

    if not lines:
        from_number = env.get("TWILIO_FROM_NUMBER", "")
        bridge_to = env.get("MY_PERSONAL_MOBILE", "")
        line_label = "default (env vars)"
        if not from_number or not bridge_to:
            sys.stderr.write(
                "No telephony lines in config.yaml and TWILIO_FROM_NUMBER / "
                "MY_PERSONAL_MOBILE not set in .env\n"
            )
            return 2
    else:
        target_id = line_id or telephony.get("default_line") or lines[0]["id"]
        line = next((l for l in lines if l["id"] == target_id), None)
        if not line:
            available = ", ".join(l["id"] for l in lines)
            sys.stderr.write(f"Line '{target_id}' not found. Available: {available}\n")
            return 1
        from_number = line["twilio_from"]
        bridge_to = line["bridge_to"]
        line_label = line["label"]

    bridge_base = telephony.get("twiml_bridge_url", "").strip()
    if not bridge_base:
        sys.stderr.write(
            "Missing telephony.twiml_bridge_url in config.yaml. "
            "Set it to the URL of your TwiML bridge (e.g. https://yourdomain.com/twilio/bridge.xml).\n"
        )
        return 3

    twiml_url = (
        f"{bridge_base}"
        f"?to={urllib.parse.quote(lead_phone)}"
    )

    print(f"Calling {lead_phone}")
    print(f"  Line     : {line_label}")
    print(f"  Caller ID: {from_number}")
    print(f"  Your mobile ({bridge_to}) will ring first — answer to connect.")

    api_url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Calls.json"
    resp = twilio_post(api_url, account_sid, auth_token, {
        "To": bridge_to,
        "From": from_number,
        "Url": twiml_url,
        "Method": "GET",
        "Record": "true",
        "RecordingChannels": "dual",
        "StatusCallback": bridge_base.replace("bridge.xml", "status"),
        "StatusCallbackMethod": "POST",
    })

    call_sid = resp.get("sid", "")
    status = resp.get("status", "")
    print(f"\n  SID: {call_sid} | {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
