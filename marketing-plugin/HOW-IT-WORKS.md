# Marketing Plugin — How It Works

This document explains what the Marketing Plugin does, how each agent and command works in plain language, what third-party services are involved, and the recommended sequence for running a campaign end-to-end.

---

## What Is This Plugin?

The Marketing Plugin is a complete paid advertising system built on top of Claude Code. It manages the entire lifecycle of a Meta (Facebook/Instagram) ad campaign — from initial strategy through creative production, landing page deployment, campaign launch, and ongoing performance analysis.

It's structured as a **four-agent pipeline** that moves sequentially:

```
0-Setup → 1-Strategist → 2-Creator → 3-Analyst
```

Each agent has a focused role. They share data through local JSON files that act as the single source of truth, and they call Python scripts when external APIs need to be hit (Meta, Google Analytics, Apify, etc.).

---

## The Four Agents

### Agent 0 — Setup (`/marketing:0-setup`)

**What it does:** One-time configuration wizard. You run this once before anything else. It walks you through setting up your company profile inside `config.yaml` — your brand name, domain, primary color, logo path, founder details, testimonials, and CRM endpoint.

**Commands:**
| Code | Command | What it does |
|------|---------|-------------|
| SW | Setup Wizard | Full interactive walkthrough of all 6 config sections |
| UC | Update Section | Update just one section (e.g. add a new testimonial) without re-running the whole wizard |
| VC | Validate Config | Tests all credentials, checks the logo file exists, confirms CRM is reachable |

After setup, it auto-generates `references/brand-guidelines.md` — a structured summary of your brand identity that the other agents read when generating copy and creatives.

**External services:** None. Pure file configuration.

---

### Agent 1 — Strategist (`/marketing:1-strategist`)

**What it does:** Plans your campaign before anything is built. You define the product, target audience, and buying triggers. The Strategist researches competitors, generates market intelligence, and develops the creative angle direction and landing page copy that Creator will use. Nothing gets built until strategy is approved.

**Commands:**
| Code | Command | What it does |
|------|---------|-------------|
| NC | New Campaign | Creates a new campaign entry. You define the product, audience segment, subdomain, template type, and budget tier. Saves to `campaign-data.json` with status `draft`. |
| CF | Configure Funnel | Adds a qualification funnel to the campaign landing page — inline questions (radio buttons and sliders), qualification rules, and a Cal.com booking calendar that appears inline when someone qualifies. An alternative offer is shown to those who don't qualify. Run after NC, before generating the landing page. |
| SC | Campaign Status | Shows all campaigns with their current pipeline stage and what the recommended next action is. |
| MR | Market Report | Generates a market intelligence report. Looks at competitor patterns, identifies winning ad angles in your category, surfaces audience insights. Saves to `data/campaigns/{id}/reports/market-intelligence.md`. |
| CS | Campaign Strategy | Builds the full creative strategy — 3–5 angle themes, messaging direction for each, and full landing page copy (headline, sub-headline, benefits, CTA). This is **Approval Gate 1** — you review and approve before moving to Creator. |
| BT | Battle Test | Stress-tests your angles against likely ICP objections. Returns an objection/response table so you can validate the strategy holds up before spending money on creatives. |
| CI | Competitor Scan | Full competitor intelligence pipeline: scrapes ads from Meta Ad Library → downloads creative assets → analyses them with Gemini Vision. Updates `competitor-data.json`. |
| TW | Track Winners | Shows a longevity leaderboard — competitor ads that have been running 30+ days. These are statistically likely to be profitable (advertisers don't keep running losers). |
| WL | Manage Watchlist | Add or remove competitor Facebook Page IDs from the monitoring list. These get scraped on every Competitor Scan. |
| SM | Save Memory | Saves session context to a sidecar file so the agent can pick up where it left off next conversation. |

**External services used:**
- **Apify Facebook Ads Scraper** — scrapes public Meta Ad Library for competitor ads (images, copy, status, duration)
- **OpenRouter Gemini Vision** — analyses downloaded creative images for layout, colors, typography, hooks, CTA placement, and emotional tone

---

### Agent 2 — Creator (`/marketing:2-creator`)

**What it does:** Takes the approved strategy and turns it into real campaign assets — ad images, videos, scripts, a landing page — then deploys the landing page and launches the campaign on Meta. This agent does the most "production" work and has the most approval gates.

**Commands:**
| Code | Command | What it does |
|------|---------|-------------|
| BA | Build Angles | Takes the approved strategy and generates concrete ad angle variations with full copy: primary text, headline, CTA, and the unique mechanism for each angle. Saves to `creative-data.json`. |
| GI | Generate Images | Generates ad images for each angle using AI (9:16 vertical by default for Stories/Reels). Uses reference photos and inspiration images if available. Saves PNG files locally. |
| GV | Generate Videos | Generates short-form video ads (max 20 seconds, 9:16 vertical). Can use Veo 3 (text-to-video) or Kling (image-to-video). |
| GS | Generate Scripts | Writes on-camera scripts for angles you want to shoot yourself. Formatted for teleprompter or natural delivery. |
| VS | Generate VSL | Full video sales letter pipeline: angle selection → full script → editor handoff document with b-roll instructions, motion graphic notes, and timing cues. |
| AE | Ad Edit Instructions | Creates a detailed video editor handoff document — shot-by-shot breakdown with b-roll instructions, MG specs, timing, captions placement, and music direction. |
| PC | Package Creatives | Compiles all approved creatives into a `UPLOAD-GUIDE.md` with asset links, naming conventions, and the Meta upload order. |
| LP | Link Performance | After campaign goes live, links generated creative assets to their actual Meta ad IDs so performance data can be traced back to individual creatives. |
| GL | Generate Landing Page | Generates the landing page HTML from the strategy's copy. Substitutes your brand colors, company name, headline stat, testimonials, and form fields into the selected template. |
| PV | Preview Landing Page | Opens a preview of the landing page with a verification checklist — checks form fields, CTA visibility, mobile layout, and tracking code. |
| DP | Deploy Page | Deploys the landing page to Cloudflare Pages with a custom subdomain (e.g. `audit.yourdomain.com`), injects Meta Pixel and GA4 tracking, and activates the lead capture webhook. |
| UC | Upload Creatives | Uploads all images and videos to Meta's ad library. Stores returned creative IDs back in `campaign-data.json`. |
| GO | Launch Campaign | Creates the full Meta campaign structure (campaign → ad sets → ads) in PAUSED state, runs a pre-flight checklist (budget, audience, creative count, landing page, tracking), then waits for explicit go-live confirmation before activating. |
| RA | Retire Ads | Pauses specific underperforming ads in Meta based on analyst recommendations. |
| SM | Save Memory | Saves session state to sidecar. |

**Approval gates in Creator:**
1. **Creative Review** — After building angles and images, you review before uploading to Meta
2. **Landing Page Review** — After generating and previewing the page, before deployment
3. **Go-Live Confirmation** — Budget confirmation with pre-flight checklist before activating the campaign

**External services used:**
- **Meta Marketing API (write)** — Creates campaigns, ad sets, ads; uploads creative assets; manages ad status
- **OpenRouter / Gemini Flash Image** — Generates ad images (via `generate-ad-image.py`)
- **fal.ai** — Generates video ads using Veo 3.1 or Kling 3.0 (via `generate-ad-video.py`)
- **Cloudflare Pages API** — Deploys landing pages to CDN, configures custom domains
- **Cloudflare Workers** — Serverless lead capture webhook that writes form submissions to the CRM
- **Google Analytics 4 API** — Configures GA4 events and injects tracking code into the landing page
- **Meta Conversions API** — Fires server-side conversion events when a lead submits the form

---

### Agent 3 — Analyst (`/marketing:3-analyst`)

**What it does:** After the campaign is live, the Analyst monitors performance. It pulls data from Meta and GA4, surfaces what's working and what isn't, identifies underperforming ads, and feeds recommendations back to Creator for the next iteration cycle.

**Commands:**
| Code | Command | What it does |
|------|---------|-------------|
| PD | Pull Data | Fetches campaign, ad set, ad, and insights data from Meta plus sessions and conversion data from GA4. Writes everything to `marketing-data.json`. Run this after 24–48 hours of campaign data has accumulated. |
| AD | Discover Accounts | Lists all Meta ad accounts accessible with the current token. Shows account IDs, names, currency, and status. Useful for initial setup or if you manage multiple businesses. |
| CS | Campaign Summary | Shows spend, impressions, CPM, CTR, CPC, and conversions at the campaign level. Quick health check. |
| AS | Ad Breakdown | Performance data at the individual ad and ad set level. This is where you identify which specific creatives are winning and which are bleeding money. |
| QR | Query | Ask freeform questions about the campaign data (e.g. "Which angle had the lowest CPC?" or "How does Wednesday compare to Friday for conversions?"). The agent reads `marketing-data.json` and answers. |
| FO | Funnel Overview | Shows the full funnel: spend → impressions → link clicks → landing page visits → leads. Surfaces drop-off rates at each stage so you can diagnose whether the problem is the ad (CTR) or the landing page (conversion rate). |
| PR | Performance Review | Full campaign review. Categorizes ads into winners (scale), middle (watch), and losers (retire). Provides specific recommendations: which ads to retire [RA], what angle patterns to replicate in the next batch [BA]. |
| CI | Competitor Scan | Same as Strategist's CI — runs the full competitor intelligence pipeline. Useful for periodic re-scans to see what competitors have launched since you did the initial research. |
| TW | Track Winners | Same as Strategist's TW — longevity leaderboard for ongoing competitive monitoring. |
| WL | Manage Watchlist | Add or remove competitor pages from the monitoring list. |
| SM | Save Memory | Saves session state to sidecar. |

**External services used:**
- **Meta Marketing API (read-only)** — Fetches campaigns, ad sets, ads, and daily insights (impressions, clicks, spend, CPM, CTR, CPC, conversions)
- **Google Analytics 4 Data API** — Fetches sessions, events, conversions, and source/medium attribution for the landing page
- **Apify Facebook Ads Scraper** (via CI) — Same as Strategist
- **OpenRouter Gemini Vision** (via CI) — Same as Strategist

---

## The Marketing Pipeline — Visual

```mermaid
flowchart TD
    subgraph A0["Agent 0 — Setup /marketing:0-setup"]
        SW["SW · Setup Wizard\nConfigure brand, domain, integrations"]
        VC["VC · Validate Config\nTest all credentials + CRM connection"]
        SW --> VC
    end

    subgraph A1["Agent 1 — Strategist /marketing:1-strategist"]
        NC["NC · New Campaign\nDefine product, audience, budget tier"]
        CF["CF · Configure Funnel\nQualification quiz + Cal.com booking embed\nAlternative offer on fail"]
        CI1["CI · Competitor Scan\nScrape Meta Ad Library via Apify\nAnalyse creatives with Gemini Vision"]
        TW["TW · Track Winners\nLongevity leaderboard — ads running 30+ days"]
        MR["MR · Market Report\nIntelligence report saved to campaign folder"]
        CS["CS · Campaign Strategy\n3–5 angle themes + full landing page copy"]
        BT["BT · Battle Test\nStress-test angles against ICP objections"]
        NC --> CF --> CI1 --> TW --> MR --> CS --> BT
    end

    subgraph A2["Agent 2 — Creator /marketing:2-creator"]
        BA["BA · Build Angles\nExpand strategy into copy variations"]
        GI["GI · Generate Images\nAI 9:16 ad images via Gemini"]
        GV["GV · Generate Videos\nShort-form video via Veo / Kling"]
        GL["GL · Generate Landing Page\nHTML from approved copy + template"]
        PV["PV · Preview Page\nVerification checklist before deploy"]
        DP["DP · Deploy Page\nCloudflare Pages + Meta Pixel + GA4"]
        PC["PC · Package Creatives\nCompile Meta upload guide"]
        UC["UC · Upload Creatives\nPush images + videos to Meta"]
        GO["GO · Launch Campaign\nCreate Meta structure in PAUSED state"]
        RA["RA · Retire Ads\nPause underperformers in Meta"]
        BA --> GI --> GV --> GL --> PV --> DP
        DP --> PC --> UC --> GO
    end

    subgraph A3["Agent 3 — Analyst /marketing:3-analyst"]
        PD["PD · Pull Data\nFetch Meta insights + GA4 sessions"]
        CS3["CS · Campaign Summary\nSpend, CPM, CTR, CPC at campaign level"]
        AS["AS · Ad Breakdown\nWinners vs losers at individual ad level"]
        FO["FO · Funnel Overview\nSpend → impressions → clicks → leads"]
        PR["PR · Performance Review\nScale winners · Watch mid · Retire losers"]
        PD --> CS3 --> AS --> FO --> PR
    end

    GATE1{Gate 1\nApprove Strategy}
    GATE2{Gate 2\nApprove Landing Page}
    GATE3{Gate 3\nApprove Creatives}
    GATE4{Gate 4\nConfirm Go-Live}
    GATE5{Gate 5\nApprove Retires}

    CFG[(config.yaml)]
    CD[(campaign-data.json)]
    CRD[(creative-data.json)]
    MD[(marketing-data.json)]

    A0 -->|writes| CFG
    CFG --> A1
    A1 -->|writes strategy + copy| CD
    CD --> GATE1 -->|approved| A2
    A2 --> GL
    PV --> GATE2 -->|approved| DP
    GI & GV --> GATE3 -->|approved| UC
    GO --> GATE4 -->|confirmed| GO
    A2 -->|writes creative IDs| CRD
    A3 --> PR --> GATE5 -->|approved| RA
    RA --> BA
    PD -->|writes| MD
```

**How to read this:** Each box is a named capability (slash code + plain-language label) grouped inside its agent. Approval gates sit between agents — the campaign cannot advance without human sign-off at each one. JSON files (rounded rectangles) are the only handoff mechanism between agents; no agent calls an API directly.

**External services by agent:**
- **Strategist** — Apify (competitor scraping), OpenRouter Gemini Vision (creative analysis)
- **Creator** — OpenRouter Gemini (image gen), fal.ai Veo/Kling (video gen), Cloudflare Pages + Workers (deploy), Meta Marketing API write (upload + launch)
- **Analyst** — Meta Marketing API read (insights), Google Analytics 4 (sessions + conversions)

---

## How the Data Flows

The agents don't talk to each other directly — they share data through local files:

```
config.yaml               ← Set by Setup, read by all agents
campaign-data.json        ← Core campaign registry. Written by Strategist + Creator, read by all
creative-data.json        ← Generated assets, copy, Meta creative IDs. Written by Creator, read by Analyst
marketing-data.json       ← Live performance data. Written by scripts, read by Analyst
competitor-data.json      ← Scraped competitor ads + analysis. Written by scripts, read by Strategist + Analyst
```

When you run a script (like `fetch-meta-campaigns.py`), it updates the JSON file. The agent then reads that file and works with the data — the agent never calls APIs directly, only the scripts do.

---

## Third-Party Services Summary

| Service | What it's used for | When it's needed |
|---------|-------------------|-----------------|
| **Meta Marketing API** | Read campaign data, create campaigns, upload creatives, manage ad status | Every campaign |
| **Cloudflare Pages** | Host landing pages on a custom subdomain | Every campaign |
| **Cloudflare Workers** | Lead capture serverless function (form → CRM) | Every campaign |
| **Google Analytics 4** | Landing page conversion tracking | Every campaign |
| **OpenRouter (Gemini)** | Generate ad images, analyse competitor creatives | When generating images or running competitor scans |
| **fal.ai** | Generate video ads (Veo 3, Kling) | When generating video creatives |
| **Apify** | Scrape Meta Ad Library for competitor ads | When running competitor intelligence |
| **CRM (custom)** | Store leads captured from landing pages | Every campaign |
| **Cal.com** | Inline booking calendar embed on qualified leads | When funnel is configured with `pass.action: booking` |

---

## All Scripts — Plain Language Reference

Scripts live in `marketing-plugin/scripts/`. They're called by agents via the Bash tool. API keys are loaded from the repo-root `.env`.

### Data Fetching

**`fetch-meta-campaigns.py`**
Connects to Meta's API and downloads all your campaign, ad set, ad, and daily performance data for a date range (default: last 30 days). Writes everything to `marketing-data.json`. Read-only — it can't change anything in Meta.

**`fetch-ga4-analytics.py`**
Connects to Google Analytics 4 and downloads session data, conversion events, and source/medium breakdown for your landing pages. Appends to `marketing-data.json`. Read-only.

### Creative Generation

**`generate-ad-image.py`**
Sends a detailed prompt to Gemini 3 Pro Image Preview via OpenRouter and downloads the resulting image as a PNG. You can pass reference photos of a person (to ground the style) and inspiration images from competitor ads. Supports 1:1, 9:16, 16:9, and 1.91:1 aspect ratios.

**`generate-ad-video.py`**
Generates a short video ad (up to 20 seconds, 9:16) using either Veo 3.1 (text-to-video) or Kling 3.0 (image-to-video). For videos longer than 8 seconds with Veo, it chains multiple generation requests together automatically. Returns an MP4 file.

### Campaign Management

**`create-meta-campaign.py`**
Creates the full campaign structure in Meta — campaign, ad sets (one per targeting segment), and ads (one per angle × format combination). Everything is created in **PAUSED** state. You must pass `--execute` to actually create it; the default is `--dry-run` which shows you what would be created without doing it.

**`upload-meta-creatives.py`**
Uploads your generated images and videos to Meta's ad library. Converts PNGs to JPEG for images. Stores the returned Meta creative IDs back in `creative-data.json` so they can be referenced when creating ad objects.

**`pause-meta-ads.py`**
Pauses or unpauses specific ads in Meta. Used by Creator [RA] to retire underperformers and to activate the campaign when you give go-live approval.

### Landing Page & Deployment

**`generate-landing-page.py`**
Takes the landing page copy and funnel config from `campaign.json` and the selected template. Substitutes all `{{variables}}` — headline, CTA, brand colors, company name, etc. When a `funnel` block is present with `enabled: true`, injects the inline qualification funnel section (questions, slider, pass/fail panels) and the Cal.com booking embed script. Outputs a self-contained HTML file.

**`deploy-landing-page.py`**
Deploys the generated HTML to Cloudflare Pages. Configures the custom subdomain DNS. Injects the Meta Pixel tracking code and the GA4 event firing script. Also sets up the form submission endpoint URL to point at the lead capture worker.

**`setup-cloudflare-domain.py`**
One-time setup that creates the Cloudflare Pages project and configures the root domain. You run this once when first deploying for a company.

**`setup-lead-webhook.py`**
Deploys a Cloudflare Worker — a tiny serverless function that receives form submissions from the landing page, validates them, fires a Meta conversion event, fires a GA4 event, and creates a lead record in the CRM via API.

**`setup-ga4-property.py`**
Creates the GA4 property (if it doesn't exist) and configures custom conversion events: `lead_capture`, `add_to_cart`, `purchase`. Sets goals tied to those events.

**`setup-ga4-events.py`**
Generates the JavaScript snippet that fires GA4 events on specific user actions (form view, form submit, button click). This gets injected into the landing page `<head>`.

### Competitor Intelligence

**`scrape-competitor-ads.py`**
Calls the Apify Facebook Ads Scraper to pull ads from the Meta Ad Library for specific competitor pages (by Page ID) or via keyword search. Polls Apify until the run completes, then merges all the ad data into `competitor-data.json`. Deduplicates by ad URL so you don't get repeats across multiple scrapes.

**`download-competitor-assets.py`**
Goes through `competitor-data.json` and downloads the actual creative images and videos to local disk for any ads that haven't been downloaded yet. Only downloads from verified facebook.com URLs. Stores local file paths back in `competitor-data.json`.

**`analyse-competitor-creatives.py`**
Sends each downloaded competitor creative image to Gemini Vision (via OpenRouter) with a structured analysis prompt. Extracts 65+ data fields per ad: visual layout, background/foreground elements, typography (fonts, weights, sizes), color palette (hex codes), headline and CTA text, hook type (curiosity, social proof, pain point, etc.), emotional tone, and a creative brief summary. All analysis is stored in `competitor-data.json`.

---

## Recommended Sequence — New Campaign

Here's the recommended end-to-end sequence with approximate time at each stage:

### Week 0 — Setup (once, ~1 hour)
1. `/marketing:0-setup` → **SW** (Setup Wizard) — configure company identity, brand, integrations

### Week 1 — Strategy (1–2 days)
2. `/marketing:1-strategist` → **NC** (New Campaign) — define product, audience, subdomain, budget tier
2b. **CF** (Configure Funnel) — optional but recommended for high-ticket offers. Sets up inline qualification questions, Cal.com booking on qualify, alternative offer on fail. Run before generating the landing page.
3. **CI** (Competitor Scan) — scrape and analyse what competitors are running
4. **TW** (Track Winners) — identify the patterns in ads that have been profitable for 30+ days
5. **MR** (Market Report) — generate full market intelligence report
6. **CS** (Campaign Strategy) — build 3–5 angle themes + full landing page copy
7. Review and approve the strategy — **this is Approval Gate 1**

### Week 2 — Create (2–5 days)
8. `/marketing:2-creator` → **BA** (Build Angles) — expand strategy into concrete copy variations
9. **GI** (Generate Images) — AI-generated 9:16 vertical images for each angle
10. **GV** (Generate Videos) — optional but recommended, short-form video ads
11. **GL** (Generate Landing Page) — auto-generate from approved copy and template
12. **PV** (Preview Landing Page) — review and sign off — **Approval Gate 2**
13. **DP** (Deploy Page) — deploy to custom subdomain with tracking live
14. **PC** (Package Creatives) — compile Meta upload guide
15. Review all creatives — **Approval Gate 3**
16. **UC** (Upload Creatives) — upload images and videos to Meta
17. **GO** (Launch Campaign) — create structure in Meta (PAUSED), pre-flight check, confirm budget — **Approval Gate 4 (go-live)**

### Week 4+ — Analyse and Iterate (ongoing)
18. `/marketing:3-analyst` → **PD** (Pull Data) — fetch Meta + GA4 data (run after 24–48h of data)
19. **CS** (Campaign Summary) — top-level spend and CTR overview
20. **AS** (Ad Breakdown) — identify winners and losers at the individual ad level
21. **FO** (Funnel Overview) — check where people are dropping off
22. **PR** (Performance Review) — get structured recommendations
23. Back to Creator → **RA** (Retire losers) + **BA** (New angle batch)
24. Repeat steps 18–23 weekly

---

## Approval Gates

The plugin enforces five approval gates where the human must explicitly confirm before work continues:

| Gate | When | What you're approving |
|------|------|-----------------------|
| 1 | After strategy | Angle direction, landing page copy, overall campaign approach |
| 2 | After landing page preview | The live page looks right, form works, tracking fires correctly |
| 3 | After creatives are generated | Images and videos are good enough to upload to Meta |
| 4 | Before campaign activation | Budget is correct, all assets are uploaded, landing page is live |
| 5 | Before retiring ads | Performance review supports pausing specific ad IDs |

The campaign is **always created in PAUSED state** — it cannot go live without human confirmation.

---

## File Structure

```
marketing-plugin/
├── config.yaml                     # Company config — brand, domain, CRM, GA4 IDs
├── .claude-plugin/plugin.json      # Plugin manifest — declares agents and skills
├── agents/                         # Agent definition files (YAML frontmatter + instructions)
│   ├── 0-setup.md
│   ├── 1-strategist.md
│   ├── 2-creator.md
│   └── 3-analyst.md
├── skills/                         # Skill directories (one per agent)
│   ├── 0-setup/                    # SKILL.md + capability .md files
│   ├── 1-strategist/
│   ├── 2-creator/
│   └── 3-analyst/
├── scripts/                        # Python scripts (all API calls go through here)
│   ├── fetch-meta-campaigns.py
│   ├── fetch-ga4-analytics.py
│   ├── generate-ad-image.py
│   ├── generate-ad-video.py
│   ├── create-meta-campaign.py
│   ├── upload-meta-creatives.py
│   ├── pause-meta-ads.py
│   ├── generate-landing-page.py
│   ├── deploy-landing-page.py
│   ├── setup-cloudflare-domain.py
│   ├── setup-lead-webhook.py
│   ├── setup-ga4-property.py
│   ├── setup-ga4-events.py
│   ├── scrape-competitor-ads.py
│   ├── download-competitor-assets.py
│   └── analyse-competitor-creatives.py
├── data/
│   ├── campaign-data.json          # Campaign registry — product, audience, Meta IDs, status
│   ├── marketing-data.json         # Live performance data from Meta + GA4
│   ├── competitor-data.json        # Scraped competitor ads, watchlist, creative analysis
│   ├── creative-data.json          # Generated assets, angles, copy, Meta creative IDs
│   ├── vsl-data.json               # VSL scripts and editor handoff documents
│   ├── campaigns/{id}/             # Per-campaign scoped data and assets
│   │   ├── campaign.json           #   Campaign config, Meta IDs, audience, status
│   │   ├── creative.json           #   Creative asset registry and batch tracking
│   │   ├── marketing.json          #   Live performance data from Meta + GA4
│   │   ├── vsl.json                #   VSL project data — angles, scripts, status
│   │   ├── video/                  #   All video production for this campaign
│   │   │   ├── README.md           #     Explains inputs/outputs for each subfolder
│   │   │   ├── raw/                #     ← DROP RAW VIDEO FILES HERE (MP4/MOV)
│   │   │   │   └── README.md       #       Teleprompter takes, B-roll, interviews
│   │   │   ├── vsl/                #     VSL production pipeline
│   │   │   │   ├── analysis/       #       Deepgram transcription + timing analysis
│   │   │   │   ├── clips/          #       Edited/segmented clips for assembly
│   │   │   │   ├── motion-graphics/#       MG assets used in the VSL
│   │   │   │   ├── remotion/       #       Remotion project for MG rendering
│   │   │   │   └── renders/        #       Final rendered VSL outputs
│   │   │   └── ad-edit/            #     Short-form ad editing (Reels/Stories)
│   │   │       ├── analysis/       #       Per-clip analysis + timing notes
│   │   │       ├── clips/          #       Edited short-form clips
│   │   │       ├── motion-graphics/#       MG assets for ad edits
│   │   │       ├── remotion/       #       Remotion project for short-form renders
│   │   │       └── renders/        #       Final rendered ad videos
│   │   ├── creatives/              #   Static image ads — batches auto-created by [GI]
│   │   ├── competitor-assets/      #   Scraped competitor creatives — auto-populated by [CI]
│   │   ├── reports/                #   market-intelligence.md, creative-strategy.md
│   │   ├── scripts/                #   On-camera scripts (non-VSL) — created by [GS]
│   │   └── landing-page/           #   Landing page project — created by [GL]
│   └── reference-images/           # Logos, headshots, testimonial photos, inspiration
└── references/
    ├── brand-guidelines.md         # Auto-generated by Setup from config.yaml
    ├── marketing-pipeline.md       # Pipeline overview and capability matrix
    ├── meta-marketing-api.md       # Meta API reference notes
    ├── campaign-data-schema.md     # campaign-data.json schema documentation
    ├── competitor-data-schema.md   # competitor-data.json schema documentation
    ├── creative-data-schema.md     # creative-data.json schema documentation
    ├── image-prompt-templates.md   # 8 structured prompt templates for ad images
    ├── video-prompt-templates.md   # Video prompt templates
    └── performance-optimization-playbook.md  # Rules for winner/loser identification
```

---

## Cost Reference

These are approximate running costs excluding Meta ad spend:

| Item | Cost | Notes |
|------|------|-------|
| Ad image generation | $0.10–0.50 each | Via OpenRouter / Gemini — typically 3–5 per campaign batch |
| Video generation | $0.03–0.60 each | Via fal.ai — Veo 3 or Kling; 1–2 per batch is common |
| Competitor scraping | Free to $50/month | Apify free tier: ~5–10 scrapes/month |
| Landing page hosting | Free | Cloudflare Pages free tier (100 deploys/month) |
| GA4 analytics | Free | Up to 10M events/month free |

Total per-campaign overhead (excluding ad spend): approximately **$1–10 for creatives**, **$0–50 for competitor intelligence**, **$0/month for hosting**.

---

## Environment Variables Required

These must be set in the project `.env` file before the scripts will work:

```
META_ACCESS_TOKEN          # Meta API token — expires every 1–2 hours (user token) or 60 days (system user)
OPENROUTER_API_KEY         # For image generation and competitor creative analysis
FAL_API_KEY                # For video ad generation
APIFY_API_TOKEN            # For competitor scraping from Meta Ad Library
CLOUDFLARE_API_TOKEN       # For deploying landing pages and workers
CLOUDFLARE_ACCOUNT_ID      # Your Cloudflare account ID
CAL_COM_API_KEY            # For creating automated reminder workflows via Cal.com API (optional — booking embed works without it)
```

GA4 uses a service account key file (path configured in `config.yaml`, defaults to `ga4-service-account.json`).

The `.env` file is never committed to git.
