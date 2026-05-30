# [GD] Generate Doc Proposal

Generate a Google Doc version of the proposal with an eSignature-ready signature block. The doc lands in Adam's Drive — no sharing or sending happens automatically.

**Prerequisite:** `[GP] Generate Proposal` must have been run first to produce `proposal-spec.json`. If it doesn't exist, tell the user to run [GP] first.

---

## Steps

### 1. Confirm spec exists

Check for `{clients-dir}/{slug}/02-sales/proposal-spec.json`.

If missing:
> "No proposal-spec.json found for {slug}. Run [GP] Generate Proposal first to extract the client's pain points, waste data, and pricing — then come back to [GD] to generate the Google Doc."

If it exists, confirm with the user which client and proceed.

### 2. Generate the Google Doc

Run:
```bash
python3 {project-root}/apg-sales-plugin/scripts/generate_proposal_gdoc.py --client-slug {slug}
```

**First-run note:** If the script opens a browser window for Google OAuth re-consent, that's expected. It's requesting permission to create Google Docs. Complete the consent flow and the script will continue automatically.

Parse the JSON output. On success it will contain `doc_url`, `doc_id`, and `title`.

### 3. Present the doc for review

Report the output clearly:

```
Google Doc proposal created.

Title: {title}
URL: {doc_url}

Saved reference to: clients/{slug}/02-sales/proposal-gdoc.json

Open the doc, review it, and make any edits before setting up signing.
```

### 4. Draft the send email

Draft a short send email following brand voice rules (max 150 words, contractions mandatory, no em dashes, no bullet points, no bold, no open-ended questions).

Save to `{clients-dir}/{slug}/02-sales/proposal-email.md`. Do NOT send it.

The email should:
- Reference the Google Doc link (not a PDF)
- Mention they can review and sign directly in the doc
- Reference one key finding from their pain points
- Mention the guarantee
- End with a clear next step (book the strategy call)

---

## 5. Print the manual next-steps checklist

After reporting the doc URL and saving the email draft, print this checklist:

```
YOUR NEXT STEPS:

Review
1. Open the doc: {doc_url}
2. Read through each section — edit anything that needs adjusting

Set up eSignature
3. In Google Docs, click Tools > eSignature
4. Drag a "Signature" field onto the client's signature line
5. Drag a "Date Signed" field onto the client's date line
6. Add your own Signature + Date fields on the APG lines
   (you'll sign first before sending, or countersign after)

Send to client
7. Click "Request Signature"
8. Enter: {contact_email}
9. Add a short message if you want
10. Hit Send — client receives an email link to sign in their browser

After signing
11. Google auto-generates a signed PDF with an audit trail
12. Both parties receive a copy automatically
```

---

## Rules

- Do not share the doc with the client programmatically
- Do not call any send or share APIs
- The email draft is saved only — never auto-sent
- If the script fails with an auth error, tell the user to run `! python3 apg-sales-plugin/scripts/generate_proposal_gdoc.py --client-slug {slug}` in the terminal to trigger the OAuth consent flow interactively
