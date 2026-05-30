---
name: call-lead
description: Initiate an outbound call to a lead via Twilio (two-legged bridge)
---

Initiate an outbound Twilio call to a lead. Your mobile rings first; answer to connect to the lead.

Usage: `/sales:call-lead <lead_id>`

Use the Bash tool to run:

```bash
# Use the default line
python3 apg-sales-plugin/scripts/twilio-call-lead.py <lead_id>

# Choose a specific line
python3 apg-sales-plugin/scripts/twilio-call-lead.py <lead_id> --line <line_id>

# List all configured lines
python3 apg-sales-plugin/scripts/twilio-call-lead.py --list-lines
```

Replace `<lead_id>` with the lead's ID (partial match works, e.g. `smith-john`).

**What happens:**
1. Twilio rings your configured mobile (the `bridge_to` number for the selected line)
2. You answer — Twilio bridges to the lead's phone (via TwiML on Cloudflare)
3. The call is recorded (dual-channel)
4. Run `/sales:sync` after the call to pull the recording into the Calls tab and kanban

**Phone lines** are configured in `config.yaml → telephony.lines`. Each line has a label, a Twilio caller-ID number, and the mobile that rings first. Add or change lines via `/sales:setup`.

**Prerequisites:** `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` in `.env`, plus at least one line in `config.yaml → telephony.lines`.
