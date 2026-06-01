# PM Plugin — Setup Guide

Get the project management plugin running in under 10 minutes.

---

## Prerequisites

- [Claude Code CLI](https://claude.ai/code) installed
- Python 3.9+

---

## Step 1: Install Python dependencies

The proposal generator requires `PyYAML`. PDF export requires `WeasyPrint` (optional).

```bash
pip install pyyaml
pip install weasyprint   # optional — only needed for PDF proposals
```

---

## Step 2: Configure environment variables

Add any integrations you plan to use to your `.env` file in the repo root:

```bash
# Fathom (optional — meeting transcript sync)
# Get your key at: fathom.video → Settings → API
FATHOM_API_KEY=

# CRM MCP (optional — invoice creation and task push)
# Configure your CRM MCP server in your global MCP settings — see Step 4 below
```

If you don't use Fathom, skip the `FATHOM_API_KEY`. You can always drop transcript files manually into `data/clients/{slug}/meetings/`.

---

## Step 3: Run the setup wizard

Open this repo in Claude Code, then:

```
/pm:setup
```

The wizard walks through five sections:

| Section | What you configure |
|---|---|
| Company Identity | Name, website, email, logo URL, address, tax ID |
| Consultant Profile | Your name and title |
| Brand Colors | Primary, accent, highlight, background, surface |
| Pricing & Tax | Currency, tax label (GST/VAT), tax %, deposit %, R&D offset % |
| Integrations | CRM enabled/disabled, Fathom enabled/disabled |

The wizard writes everything to `pm-plugin/config.yaml`. You can re-run `/pm:setup` or use `[UC] Update Section` at any time to change individual sections.

---

## Step 4: CRM Integration (optional)

If you want to create invoices and push tasks to a CRM, configure the CRM MCP server in your global MCP settings (at the OS or harness level). Then in the setup wizard (or by editing `config.yaml` directly), set:

```yaml
integrations:
  crm:
    enabled: true
    mcp_server_name: your-crm
```

If CRM is disabled (the default), all task tracking happens locally in `project-data.json`. No invoice creation is available.

---

## Step 5: Create your first client

After setup completes, you'll be offered the option to create your first client. Or run:

```
/pm:new-client
```

This creates `data/clients/{slug}/` with the folder structure for meetings and materials.

---

## Step 6: Drop in client files

After creating a client, drop files into the right folders:

```
data/clients/{client-slug}/
  meetings/
    {date-slug}/
      transcript.txt        ← full meeting transcript
      metadata.json         ← optional: { "title": "...", "date": "2024-01-15" }
  materials/
    looms/                  ← Loom transcript text files
    sheets/                 ← spreadsheets / CSVs
    docs/                   ← PDFs, Word docs, etc.
```

If Fathom is enabled, run `/pm:sync` to pull transcripts automatically instead of dropping them manually.

---

## Step 7: Start a project

```
/pm:new-project
```

The agent collects the engagement scope, generates a branded HTML proposal (and PDF if WeasyPrint is installed), and creates the project record.

---

## Full Pipeline

Once a client and project are created:

```
/pm:sync       → detect new meetings and materials
/pm:ingest     → analyze all materials → materials-summary.json
/pm:scope      → build process map → interactive HTML visual
/pm:research   → research automation opportunities → plan
/pm:demo       → build a working Claude Desktop skill or prototype
```

See [HOW-IT-WORKS.md](HOW-IT-WORKS.md) for a detailed breakdown of each stage.

---

## WeasyPrint Notes

WeasyPrint requires system libraries. If `pip install weasyprint` fails:

**macOS:**
```bash
brew install cairo pango gdk-pixbuf libffi
pip install weasyprint
```

**Ubuntu/Debian:**
```bash
apt-get install python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
pip install weasyprint
```

Without WeasyPrint, proposals are generated as HTML only — fully functional, just no PDF export.

---

## Verifying the Setup

```bash
# Check config.yaml was written
cat pm-plugin/config.yaml

# Check client structure was created
ls pm-plugin/data/clients/

# Verify Python scripts work
python3 pm-plugin/scripts/_config.py
```
