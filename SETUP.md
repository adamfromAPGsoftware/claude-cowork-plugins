# Setup Guide

Step-by-step setup for all Claude Cowork Plugins.

## Prerequisites (all plugins)

- [Claude Code CLI](https://claude.ai/code) installed
- Python 3.9+

## Step 1: Configure environment variables

```bash
cp .env.example .env
```

Fill in the values for the plugins you plan to use. Each section of `.env.example` is labelled by plugin.

---

## Sales Plugin

### Requirements
- A CRM exposed as an HTTP MCP server (single source of truth for leads + comms history)
- Gmail MCP (for creating follow-up email drafts)
- Twilio account (optional — SMS and click-to-call)
- Exa MCP (optional — nurture-playbook research)

### Setup

**1. Configure `sales-plugin/config.yaml`**

Set your `company` and `consultant` details, and the `data_source` driver (`crm`). The CRM
MCP server is declared in `audit-plugin/.mcp.json` (`apg-crm`) — point its `url` at your own
CRM's MCP endpoint. Leave all `paths` blank for monorepo auto-detection.

**2. Telephony (optional, for `/sales:call-lead`)**

In `config.yaml` → `telephony`, set `twiml_bridge_url` (a TwiML endpoint you host),
`twilio_from` (your Twilio number), and `bridge_to` (your mobile). Twilio credentials go in
`.env` (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`).

**3. Social proof + brand**

Replace the placeholder testimonials and case studies in
`sales-plugin/context/brand/social-proof.yaml` with your own.

**4. Use it**

Open this repo in Claude Code, then run the pipeline agent or any command:

```
/sales:classify     # classify active leads
/sales:draft        # draft follow-ups due today
/sales:send         # create Gmail drafts / send approved SMS
```

Gmail OAuth triggers a browser consent window automatically on first run.

---

## Audit Plugin

### Requirements
- A CRM exposed as an HTTP MCP server (meeting transcripts, emails, calls, project/task tracking)
- A local directory for client folders (e.g. a Google Drive for Desktop mount, or any path)
- Python 3.9+

### Setup

**1. Point the CRM MCP at your server**

Edit `audit-plugin/.mcp.json` → `apg-crm.url` to your CRM's HTTP MCP endpoint. This server is
shared with the sales plugin — declare it here only.

**2. Configure client-folder location**

```
/audit:0-setup
```

Sets `paths.clients_dir` (where per-client folders live) interactively, and verifies CRM
connectivity.

**3. Run the pipeline**

```
/audit:run-pipeline   # extract → review process / findings / waste
/audit:status         # see what's done and what's next
```

Deliverables are generated as self-contained HTML under `clients/{slug}/03-audit/deliverables/`.

---

## Content Plugin

### Requirements
- [Late.dev](https://getlate.dev) account with connected social accounts (publisher)
- YouTube Data API key (competitive research — optional)
- OpenRouter API key (image generation)
- Supabase project (blog publishing — optional)

### Setup

**1. Install Python dependencies**

```bash
pip install requests python-dotenv
```

**2. Connect Late.dev**

1. Sign up at [getlate.dev](https://getlate.dev)
2. Connect your social accounts (LinkedIn, X, Instagram, TikTok, etc.)
3. Go to Settings → API → create an API key
4. Add `LATE_API_KEY=your-key` to `.env`

**3. Configure your style profiles**

Open Claude Code and run:

```
/content:6-autopilot
```

Then select `[TS] Test Styles` to configure your content voice and style profiles.

**4. Start creating**

```
content:1-content-strategist   # research and ideation
content:2-copywriter            # write posts, scripts, emails
content:5-publisher             # schedule and publish
content:6-autopilot             # daily automated drafts
```

---

## Marketing Plugin

### Requirements
- Meta Business account with a verified ad account
- Cloudflare account (for landing page deployment)
- OpenRouter API key (image generation)
- fal.ai account (video generation — optional)
- Apify account (competitor scraping — optional)

### Setup

**1. Meta API token**

1. Go to [business.facebook.com](https://business.facebook.com) → Settings → Users → System Users
2. Create a system user (Admin role)
3. Click "Generate New Token" → select your app
4. Check permissions: `ads_management`, `ads_read`, `business_management`
5. Add `META_ACCESS_TOKEN=your-token` to `.env`

**2. Cloudflare**

1. Create a free [Cloudflare](https://cloudflare.com) account
2. Go to Profile → API Tokens → Create Token (Custom) with Cloudflare Pages Edit permission
3. Your Account ID is in the right sidebar on any Cloudflare dashboard page
4. Add `CLOUDFLARE_API_TOKEN=` and `CLOUDFLARE_ACCOUNT_ID=` to `.env`

**3. Run setup wizard**

```
/marketing:setup
```

The wizard walks through: company identity, brand colors, social proof, Cloudflare config, and integrations.

**4. Create your first campaign**

```
/marketing:new-campaign
```

---

## Video Plugin

### Requirements
- [Deepgram](https://deepgram.com) API key (transcription)
- OpenRouter API key (visual analysis via Gemini)
- Hera API key (motion graphics)
- Supabase project (reference image hosting for Hera)
- FFmpeg installed (`brew install ffmpeg` on Mac)
- Node.js 18+ (for Remotion rendering)

### Setup

**1. Install system dependencies**

```bash
brew install ffmpeg
# Verify: ffmpeg -version
```

**2. Configure API keys**

Add to `.env`:
```
DEEPGRAM_API_KEY=your-deepgram-key
OPENROUTER_API_KEY=your-openrouter-key
HERA_API_KEY=your-hera-key
SUPABASE_URL=your-supabase-url
SUPABASE_SERVICE_KEY=your-supabase-service-key
```

**3. Install Remotion dependencies** (optional — only needed for motion graphics rendering)

```bash
cd video-plugin/skills/2-remotion/references/template-showcase
npm install
```

**4. Start editing**

Open Claude Code and invoke any video agent:

```
apg-video:1-video-editor   # ingest and transcribe raw footage
apg-video:3-long-form      # edit a YouTube tutorial
apg-video:4-short-form     # edit a Reel or TikTok
apg-video:5-vsl            # edit a VSL
apg-video:6-ad             # edit a Meta ad
```

---

## PM Plugin

### Requirements
- Python 3.9+ with PyYAML (`pip install pyyaml`)
- WeasyPrint (optional — PDF proposals): `pip install weasyprint`
- Fathom account (optional — meeting transcript sync)
- CRM with MCP server (optional — invoicing and task push)

### Setup

**1. Install Python dependencies**

```bash
pip install pyyaml
pip install weasyprint   # optional
```

**2. Run setup wizard**

Open this repo in Claude Code, then:

```
/pm:setup
```

The wizard walks through: company identity, consultant profile, brand colors, pricing & tax defaults, and integrations (CRM and Fathom — both optional).

**3. Create your first client**

```
/pm:new-client
```

Drop meeting transcripts into `pm-plugin/data/clients/{slug}/meetings/{date-slug}/transcript.txt` and materials into `pm-plugin/data/clients/{slug}/materials/`.

**4. Run the pipeline**

```
/pm:sync       → index meetings and materials
/pm:ingest     → analyze all materials
/pm:scope      → build process map
/pm:research   → research automation
/pm:demo       → build a working demo
```

Full setup guide: [pm-plugin/SETUP.md](pm-plugin/SETUP.md)

---

## Adding a new plugin

Install additional plugins from the [marketplace](.claude-plugin/marketplace.json) by running Claude Code in this directory — it will auto-discover all plugins defined in `marketplace.json`.
