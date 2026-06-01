# AI Tooling Landscape

> Reference for Agent 4 (Automation Researcher). An opinionated view of the current AI tool stack for SMB automation. Use WebSearch to verify current pricing — this file captures approach, not live rates.

---

## Tool Hierarchy

Always prefer in this order:

1. **Claude Cowork Plugin** — for any task involving judgment, language, or complex rules
2. **Existing MCP Server** — for data reads/writes without judgment
3. **n8n** — for multi-step automated workflows that run without human triggers
4. **Custom Build** — only when nothing above fits, or scale/UX demands it

The most common mistake: recommending custom code for something a Cowork plugin handles in 20 minutes.

---

## Claude Cowork / Claude Desktop

**What it is:** Claude with skills (SKILL.md files) and MCP tool access. The client installs Claude Desktop and loads skills into it.

**Best for:**
- Daily operational tasks with consistent rules but variable inputs
- Tasks where the client needs to review before committing
- Replacing manual copy-paste workflows
- Multi-rule matching and assignment problems

**Cost:** Claude Pro plan (~$20/month) or API credits. Skills are free to build and install.

**Training:** ~5 minutes for a non-technical user.

**Key limitation:** Not fully autonomous — needs a human trigger each time.

---

## n8n

**What it is:** Visual workflow automation. Connects services via pre-built nodes. Can trigger on schedules, webhooks, or events.

**Best for:**
- Scheduled background tasks (e.g., send Sunday SMS reminders to all staff)
- Multi-step workflows with 3+ services and no human judgment needed
- Webhooks from forms or third-party apps

**Cost:** n8n Cloud starts at ~$20/month for 5 active workflows. Self-hosted is free.

**Training:** Moderate — a tech-savvy team member can manage it, but non-technical users struggle.

**Recommendation:** Use n8n for automated sends and scheduled triggers. Use Cowork for anything the client interacts with.

---

## Twilio

**What it is:** SMS and voice API. A primary tool for bulk staff messaging.

**Best for:**
- Sending bulk SMS to 50+ staff
- Two-way SMS confirmations (staff reply to confirm shift)
- Automated reminder sequences

**Cost:** ~$0.08 per SMS (AU). A number costs ~$2/month. Check current rates via WebSearch.

**Setup:** Requires a Twilio account, number provisioning, and API credentials.

---

## Google APIs (Sheets, Calendar, Drive)

**What it is:** Google's REST APIs, accessible via MCP servers in Claude.

**Best for:**
- Reading/writing the spreadsheet the client already uses
- Cross-referencing Google Calendar for appointments
- Avoiding data migration to a new system

**Cost:** Free for reasonable usage. Google Workspace subscription may be required.

**Setup:** OAuth credentials. 30–60 minutes to configure.

**Recommendation:** If the client already lives in Google Sheets, keep the data there. Don't migrate to a new database just because you're automating.

---

## Zapier / Make

**What they are:** No-code automation platforms similar to n8n.

**Position:** Do not recommend unless the client has existing subscriptions. n8n is lower cost and more capable. Claude Cowork is simpler for judgment-based tasks.

---

## Custom Build (React/Next.js + Supabase)

**What it is:** A purpose-built web application: custom UI, database, authentication.

**Best for:**
- Solutions that need a public-facing or multi-user interface
- Complex data models that spreadsheets can't handle
- Enterprise scale (hundreds of concurrent users)

**Cost:** 4–8 weeks development. Significant investment.

**Recommendation:** Only recommend when Cowork + MCPs genuinely can't deliver the required experience. Always offer a Cowork plugin as the "try it first" option.

---

## Purpose-Built SaaS (scheduling, CRM, etc.)

Vertical SaaS tools purpose-built for the client's industry — e.g., workforce scheduling platforms, job management software, NDIS billing systems.

**Position:** Relevant if the client wants to leave spreadsheets entirely. Often expensive per user, require data migration, and lack flexibility for custom rules. Reference the client's research if these were already assessed.

**Consider recommending when:**
- The client explicitly asked about vertical SaaS, OR
- The process complexity exceeds what Claude Cowork can handle

---

## Current Pricing Verification

Always run `WebSearch` to verify current pricing before including in a recommendation. This file captures approach, not live rates. Search: `"{tool name} pricing 2025"` or `"{tool name} plans"`.
