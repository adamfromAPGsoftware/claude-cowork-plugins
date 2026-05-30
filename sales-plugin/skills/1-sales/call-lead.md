# [CL2] Call Lead

Initiate an outbound Twilio bridge call to a lead. Looks up the phone number from the CRM contact.

---

## Steps

### 1. Identify the lead

If the user provided a name or company, call `search_leads(query: "{name_or_company}")` to find the lead. If multiple matches, show them and ask which one.

### 2. Get the phone number

Call `get_lead(lead_id)` to get the `contact_id`.
Call `get_contact(contact_id)` to get the phone number(s).

If no phone number is found: "No phone number on file for {contact_name}. Add one in the CRM first."

### 3. Confirm before calling

Show: "Call {contact_name} at {phone_number}? [y/n]"

Wait for explicit confirmation.

### 4. Initiate the call

Read `config.yaml` for telephony settings:
- `telephony.twiml_bridge_url`
- `telephony.lines[default_line].twilio_from`
- `telephony.lines[default_line].bridge_to`

Run:
```bash
python3 {project-root}/apg-sales-plugin/scripts/twilio-call-lead.py \
  --phone {phone_number} \
  --twilio-from {twilio_from} \
  --bridge-to {bridge_to} \
  --twiml-url {twiml_bridge_url}
```

### 5. Report

"Calling {contact_name} at {phone_number}. Your mobile ({bridge_to}) will ring first — answer to connect."

Log the call attempt as a CRM lead comment:
```
create_lead_comment(lead_id, body: "[CALL-ATTEMPT] {now_iso} | manual bridge call initiated")
```

---

## Notes

- Two-legged bridge: Twilio rings your mobile first, then bridges to the lead when you answer.
- Recording appears in the CRM call log after the call ends (handled by the Twilio webhook at the bridge URL).
- The bridge TwiML is served by a Cloudflare Worker at `your-domain.example.com/twilio/bridge.xml` — this is not in this repo.
