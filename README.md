# Claude Cowork Plugins

A collection of production-grade plugins for [Claude Code](https://claude.ai/code) — each one a complete vertical workflow you can install into your own Claude Code environment.

## Plugins

### Sales Plugin

A CRM-backed B2B sales pipeline. Reads active leads and their full communication history live from your CRM (an HTTP MCP server), classifies them against your ICP, drafts personalised follow-up sequences as Gmail drafts, sends approved SMS, and generates proposals from client folders. No Google Sheets, no local cache — the CRM is the single source of truth.

| Command / Agent | What happens |
|----------------|-------------|
| `sales:1-sales` | Pipeline agent — review active leads, classify, draft and send follow-ups |
| `/sales:classify` | AI classifies each lead against your ICP using CRM comms history |
| `/sales:draft` | Batch-drafts personalised follow-ups for all leads due today |
| `/sales:send` | Creates Gmail drafts / sends SMS for approved follow-ups |
| `/sales:call-lead` | Initiates a two-legged Twilio bridge call to a lead |
| `/sales:build-nurture-playbook` | Rebuilds the nurture cadence (`data/sequences.yaml`) from web research |
| `sales:2-closer` | Generates versioned proposals and follow-ups from `clients/{slug}/` folders |
| `sales:3-reengage` | Reactivates stale leads or archives frozen non-responders |

**Requirements:** Python 3.9+, a CRM exposed as an HTTP MCP server, Gmail MCP (drafts), Twilio (optional — click-to-call), Exa MCP (optional — playbook research)

---

### Audit Plugin

An AI-powered business process audit and automation-scoping pipeline. Maps a client's workflows from meeting transcripts, quantifies waste in dollars, researches improvements and ROI, and generates professional deliverables — process maps, findings reports, waste analysis, strategic approaches, and clickable prototypes.

| Agent / Command | What happens |
|----------------|-------------|
| `audit:3-audit-extractor` | Extracts structured process data from meeting transcripts into per-domain audit files |
| `audit:4-improvement-researcher` | Researches tools, builds strategic approaches, calculates ROI |
| `audit:5-deliverable-builder` | Generates HTML deliverables (process map, findings, waste, blueprint, client website) |
| `audit:6-solution-designer` | Produces requirements specs, architecture docs, and a clickable prototype |
| `audit:7-feedback-reviewer` | Human-QA layer — ingests review videos, maps corrections, maintains an audit trail |
| `/audit:run-pipeline` | Runs the full extraction pipeline in one trigger |
| `/audit:status` | Shows pipeline status — what's done and what's next for a client |

**Requirements:** Python 3.9+, a CRM exposed as an HTTP MCP server (meeting transcripts, emails, tasks). Client folders are read from any local directory you configure (e.g. a Google Drive for Desktop mount).

---

### Content Plugin

A personal brand content pipeline across 13+ social platforms. Research trending topics, generate scripts and LinkedIn posts, design thumbnails and carousels, run editorial quality gates, and publish — all from Claude Code.

| Command / Agent | What happens |
|----------------|-------------|
| `content:1-content-strategist` | Research, trends, competitive analysis, content ideation |
| `content:2-copywriter` | Scripts, LinkedIn posts, X posts, blogs, email copy |
| `content:3-creative-director` | Thumbnails, carousels, visual asset creation |
| `content:4-editor` | Quality gates — brand voice, ICP relevance, value delivery |
| `content:5-publisher` | Schedule and publish via Late.dev across 13+ platforms |
| `content:6-autopilot` | Daily LinkedIn + X drafts, 3×/week Instagram carousels |

**Requirements:** Late.dev API key (publisher), YouTube Data API (research), OpenRouter (images), Supabase (blog publishing — optional)

---

### Marketing Plugin

End-to-end paid campaign pipeline. Plan campaigns, scrape competitor ads, generate creatives, deploy landing pages, launch Meta campaigns, and analyse performance — all in one workflow.

| Command | What happens |
|---------|-------------|
| `/marketing:setup` | Configure company identity, brand, and integrations |
| `/marketing:new-campaign` | Define audience, angle, and funnel for a new campaign |
| `/marketing:generate-creatives` | AI-generate ad images and video scripts |
| `/marketing:build-landing-page` | Generate and deploy a Cloudflare Pages landing page |
| `/marketing:launch-campaign` | Create and launch Meta ad campaign |
| `/marketing:pull-meta` | Pull Meta performance data |
| `/marketing:review-performance` | Analyse results and recommend next actions |

**Requirements:** Meta Marketing API token, Cloudflare account (landing pages), OpenRouter (images), fal.ai (video — optional), Apify (competitor scraping — optional)

---

### Video Plugin

A complete video production pipeline. Ingest raw footage, transcribe, analyse pacing, generate storyboards, build motion graphics with Remotion, and render final edits — for long-form YouTube, short-form Reels/TikTok, VSLs, and Meta ads.

| Agent | Specialty |
|-------|-----------|
| `apg-video:1-video-editor` | Infrastructure — ingest, transcribe, analyse, clip |
| `apg-video:2-remotion` | 41-component Remotion motion graphics library |
| `apg-video:3-long-form` | 16:9 YouTube tutorials — intro decomposition + body passthrough |
| `apg-video:4-short-form` | 9:16 Reels/TikTok/Shorts — MG-first vertical editing |
| `apg-video:5-vsl` | Direct-response VSLs — overlay density, pacing rules |
| `apg-video:6-ad` | 20-30s Meta ads — speaker-first, split-screen |

**Requirements:** Deepgram API key (transcription), OpenRouter (visual analysis), Hera API key (motion graphics), Node.js + FFmpeg (rendering)

---

### PM Plugin

A complete client project delivery pipeline. Create clients, drop in meeting transcripts and materials, ingest them into a structured knowledge base, map the client's process, research automation opportunities, and build a working Claude Desktop demo — all without leaving Claude Code.

| Command | What happens |
|---------|-------------|
| `/pm:setup` | Configure the plugin for your business — company identity, brand, pricing, integrations |
| `/pm:new-client` | Create a client folder with structured materials and meetings directories |
| `/pm:new-project` | Collect engagement scope and generate a branded HTML/PDF proposal |
| `/pm:sync` | Scan for new meeting transcripts and materials (or pull from Fathom if enabled) |
| `/pm:ingest` | Analyze all client materials → structured materials-summary.json |
| `/pm:scope` | Build a granular process map → interactive HTML visual for client review |
| `/pm:research` | Research automation tools and build a phase-collapse plan |
| `/pm:demo` | Build a working Claude Desktop skill or HTML prototype for the demo call |

**Requirements:** Python 3.9+, PyYAML. WeasyPrint optional (PDF proposals). Fathom optional (auto transcript sync). CRM MCP optional (invoice creation and task push).

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/your-org/public-claude-cowork-plugins
cd public-claude-cowork-plugins

# 2. Configure environment
cp .env.example .env
# Fill in the credentials for the plugins you want to use

# 3. Open in Claude Code
claude

# 4. Run the setup wizard for the plugin you want
/sales:setup
/marketing:setup
```

See [SETUP.md](SETUP.md) for full per-plugin setup instructions.

## Plugin Structure

Each plugin follows the same structure:

```
{name}-plugin/
├── .claude-plugin/plugin.json   # Plugin manifest
├── agents/                      # Agent definitions
├── commands/                    # Slash command shortcuts
├── skills/                      # Capability menus and prompts
├── scripts/                     # Python automation scripts
├── references/                  # Framework and schema docs
├── data/                        # Runtime data (gitignored)
├── config.yaml                  # Business config (written by /setup)
└── CLAUDE.md                    # Plugin wiki (auto-loaded by Claude Code)
```

## License

MIT
