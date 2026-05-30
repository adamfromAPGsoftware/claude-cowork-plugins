# Sales Process Framework

This is the decision authority for all automated sales pipeline actions. Load this document before making any decision about what to do with a lead, whether to act, what to draft, or whether to flag for human review.

---

## The Sales Lifecycle

Every contact moves through these stages in sequence. The stage determines what the automation does.

| Stage | Meaning | What the AI does |
|-------|---------|------------------|
| **New** | Lead just created | Research the contact; pre-fill CRM fields |
| **Booking** | Discovery call is booked | Send pre-discovery nurture emails (P2, P2a, P3) |
| **Discovery** | Discovery call has happened | Begin post-discovery nurture sequence |
| **Awaiting Decision** | Post-discovery, awaiting commitment | Continue nurture with HOT/WARM/OBJECTION/COOL sequences |
| **Re-engage** | Gone silent — moved to reactivation queue | RE_WARM/RE_COOL/RE_FROZEN reactivation sequences |
| **Negotiation** | Pricing or terms discussion active | **Flag for human review — stop all automation** |
| **Won** | Converted to client | Skip all automation |
| **Lost / Disqualified** | No longer pursuing | Skip all automation |

---

## Required Materials Checklist (by Stage)

Use this to identify gaps. When a gap is found, log a `[PHR-CHECKLIST]` comment on the lead and add to the human review list if the gap blocks progress.

### Stage: New
- [ ] Lead created with `contact_id`, company name, default value from config
- [ ] Lead `title` follows format: `{Company Name} — Audit`

### Stage: Contacted
- [ ] `clients/{slug}/audit/prospect-profile.json` exists with a `research` block
- [ ] CRM contact fields populated: ABN (or N/A), description, estimated team size, primary service, location
- [ ] Lead stage updated from "New" to "Contacted" after research is complete

### Stage: Discovery Scheduled
- [ ] `clients/{slug}/discovery-page.html` exists
- [ ] Discovery page URL or filename logged in CRM lead comments
- [ ] Competitor research block in `prospect-profile.json` populated

### Stage: Discovery Call Completed
- [ ] Fathom transcript ingested via [AT] analyze-transcript
- [ ] `clients/{slug}/audit/audit-data-lite.json` exists with `contact`, `top_waste_item`, `waste_items[]`, `pain_points[]`
- [ ] Follow-up email drafted by [GFE] and logged in CRM
- [ ] `[NURTURE-START]` comment exists on lead (nurture initiated)

### Stage: Post-Discovery Nurture (all post-call stages)
- [ ] `[NURTURE-START]` comment on lead (includes scenario and schedule)
- [ ] Nurture sequence progressing (check last `[NURTURE]` comment date vs schedule)
- [ ] No reply detected in Gmail without `[NURTURE-REPLIED]` being set

### Stage: Need Re-Activation
- [ ] `[NURTURE-COMPLETE]` tag on lead
- [ ] N6 monthly reactivation running (check `[NURTURE-REACTIVATION]` comments)
- [ ] Max 6 × N6 sends enforced

---

## Communication Rules

### Pre-Discovery (New / Contacted / Discovery Scheduled)

- **No unsolicited outreach.** The AI researches contacts and prepares materials but does not initiate first contact.
- Contacts who booked organically: generate the discovery page and research immediately.
- Contacts from referrals or cold channels: flag for human to initiate first contact.
- Discovery page should be ready at least 24 hours before any scheduled call.

### Post-Discovery Nurture

- **All emails are Gmail drafts only.** Never auto-sent.
- **Max 1 email per lead per day.** If multiple steps are overdue, draft only the next one.
- **Reply stops the sequence immediately.** Check Gmail before every draft.
- **Sequence timing (Scenario A — default Ghosting):**
  - N1: Day 3 after initial follow-up
  - N2: Day 7
  - N3: Day 12
  - N4: Day 17
  - N5: Day 21
  - N6: Monthly thereafter (max 6 sends)
- **Scenario B (Follow-up requested in 1–2 weeks):** Start at requested date, use standard gaps
- **Scenario C (Long delay — month+):** Start at requested date, compress to 5-day gaps
- **Scenario D (Cooling off — cancellations, vague excuses):** Standard timing but skip N3, 100-word max per email

### Contact Frequency Guardrails

- Never send two emails to the same contact within 3 days during the nurture sequence
- If a contact has a Fathom meeting scheduled within 7 days, pause nurture until after the meeting
- If a contact's lead stage has been updated to Negotiation or beyond, halt all automated comms immediately

---

## AI Automation Scope

### Auto-Proceed (No Human Approval Needed)

The AI can take these actions without asking:

- Create a lead from an existing contact (using default config values)
- Attach an unlinked lead to a contact by matching company name
- Run web research on a contact (WebFetch website, WebSearch ABN/LinkedIn)
- Pre-fill CRM contact fields from public data (ABN, description, team size, services)
- Write/update `prospect-profile.json` with research findings
- Generate Gmail drafts for nurture emails (N1–N5, N6) — not sent
- Log `[PHR]`, `[NURTURE]`, `[NURTURE-START]`, `[NURTURE-COMPLETE]`, `[PHR-REVIEW]` comments to CRM
- Classify a lead into Scenario A/B/C/D based on comment history
- Update lead stage from "New" → "Contacted" after research is done
- Pause a nurture sequence when a reply is detected
- Add `[NURTURE-REPLIED]`, `[NURTURE-OPTOUT]`, `[NURTURE-EXPIRED]` tags

### Flag for Human Review (Do NOT Auto-Proceed)

These situations must be flagged with a `[PHR-REVIEW]` CRM comment:

**Service/Scope questions:**
- Contact asks about a service not listed in `config.yaml → products[]`
- Contact asks for custom pricing, discounts, or payment terms
- Contact asks about timelines, guarantees, or commitments not in the standard offer
- Contact references a contract, SOW, legal term, or compliance requirement

**Relationship signals:**
- Contact appears to be a competitor, journalist, or is doing research
- Contact expresses frustration, a complaint, or an escalation
- Contact mentions referring the conversation to another decision-maker or a procurement process
- Gmail reply detected on any nurture thread — human must take over the conversation

**Data confidence:**
- Research confidence is LOW (no website, no LinkedIn, no ABN found)
- Fathom transcript found but not yet ingested — flag for human to run [AT]
- `audit-data-lite.json` is missing for a post-discovery lead
- Multiple leads exist for the same contact — flag to determine which is canonical

**Stage transitions:**
- Lead stage = Negotiation (stop all automation)
- Lead stage = Won (stop all automation, note for handoff to audit pipeline)

---

## Confidence Scoring

Every automated action in the pipeline health run is tagged with a confidence level:

- **HIGH:** Source is authoritative (official website, ABN register, LinkedIn company page)
- **MEDIUM:** Source is inferred or partially matched (news article, directory listing, Google My Business)
- **LOW:** Cannot find reliable source, data is estimated with low certainty, or conflicting signals found

LOW confidence actions must:
1. Log the confidence in the `[PHR]` CRM comment
2. Be added to the human review flag list with the specific gap noted
3. Not be acted upon without a human verifying the data

---

## Hormozi Framework — Decision Principles

Source: `references/hormozi-closer-framework.md`

Apply these principles to all email drafting and nurture decisions:

**Pain before pitch.** Every email must open from the prospect's pain — their specific waste figure, their own words from the discovery call, or their industry problem. Never lead with what we do.

**Sell the outcome, not the process.** "You'll stop losing $8,400/month" not "we'll build you an automation workflow". Dollar figures and time savings are the hook.

**Label before labelling.** In the discovery call framework, we clarify → label → then sell. In nurture emails: reference their pain label (SaaS Waste, Efficiency Drain, or AI Blindness) before any solution mention.

**Risk reversal is always available.** The guarantee ($5K/month minimum savings or full refund) can be mentioned from N4 onwards. It is the strongest objection handler and should be the primary angle for N4.

**The AAA objection handler** (from CLOSER framework):
- Acknowledge: "I get it — $3K is real money"
- Associate: "Most of the businesses we work with said the same thing before seeing the audit"
- Ask: "What would change if you knew the payback was month one?"

Use the AAA structure for any objection signals found in CRM comments before drafting N4 or N5.

---

## Voice and Tone Rules

Source: `${CLAUDE_PLUGIN_ROOT}/context/brand/brand-voice.md`

All generated text must conform to Adam's voice before any Gmail draft is created.

### Email Format

**Plain text only.** All nurture emails and follow-ups are plain text — no HTML templates, no markdown formatting, no bold, no bullet points. They should look like Adam typed them in Gmail between meetings. The skeletons in `data/sequences.yaml` are scaffolds — fill them from lead context, don't paste them verbatim.

If social proof links are needed (e.g. N2 case study, close page URL), add them as plain URLs on their own line below the sign-off. No anchor text, no formatting.

### CRM AI Context

Before drafting any email, call `get_contact(contact_id)` and pull the `ai_context` field. This field contains the CRM's accumulated intelligence on the contact — use it to surface signals that aren't in the audit data (e.g. recent activity, known objections, communication preferences, personal notes). Weave these in naturally. Do not quote the ai_context verbatim.

### Non-Negotiable Rules
- Max 150 words per email (100 words for Scenario D)
- Greet with "Hey {first_name}," (or "Hi {first_name}," for corporate sectors only)
- Contractions are mandatory: don't, that's, we've, they're, it's
- At least one natural qualifier per email: "just", "roughly", "probably", "I think", "essentially"
- No exclamation marks (max 1 per email if absolutely needed)
- Sign-off sequence: one of ["Thanks,", "Talk soon,", "Cheers,"] → line break → "Adam" → line break → "APG Software"
- No em dashes — use commas or "and"/"but"/"so" instead

**Forbidden words/phrases (hard block):**
leverage, utilize, facilitate, furthermore, additionally, seamless, innovative, game-changing, synergy, comprehensive, delve into, I hope this helps, feel free to reach out, please don't hesitate, going forward, as an AI, in conclusion, it's important to note, in today's digital landscape

**Industry tone calibration:**
- Trades / construction / home services: plain and direct, no jargon
- NDIS / support work: warm but specific
- Real estate / property: professional, numbers-forward
- Corporate / professional services: crisp, ROI-framed

**Voice check gate** (run before finalising any draft):
> "Would Adam send this from his iPhone right now without editing a single word?"

If the answer is no, rewrite it. The standard is a text from a mate who happens to know your business problem — not a polished follow-up from a sales team.

---

## Pain Point Extraction Methodology

When reviewing discovery call transcripts or CRM comment history for pain points to use in nurture emails, extract in this priority order:

1. **Verbatim quotes** — direct words the prospect used in the call (highest value, use these first)
2. **Confirmed waste figures** — hours per week, number of staff affected, process described
3. **Emotional signals** — frustration, exasperation, moments of relief when a fix was described
4. **Secondary waste items** — processes mentioned but not fully explored in the call

Categorise each pain point into one of the three APG labels:
- **SaaS Waste** — too many disconnected tools, paying for things they don't use, data doesn't flow
- **Efficiency Drain** — manual processes, re-keying data, waiting on reports, admin overhead
- **AI Blindness** — no AI in the business, watching competitors adopt it, fear of being left behind

Always use Pillar 2 (Efficiency Drain) as the primary hook unless the discovery call specifically led with tool costs or AI fear. Efficiency figures are the most concrete and universally relatable.

---

## Data Sources for Follow-Up Emails

In order of reliability:

| Source | Use for | Trust level |
|--------|---------|------------|
| `audit-data-lite.json → top_waste_item.quote` | Verbatim quotes for N1, N5 | Highest |
| `audit-data-lite.json → top_waste_item.monthly_waste_aud` | Dollar figures for N1, N4 | Highest |
| `audit-data-lite.json → waste_items[]` | Secondary waste for N3 | High |
| `audit-data-lite.json → pain_points[]` | Supporting pain for N2, N5 | High |
| `config.yaml → consultant.testimonials[]` | Case studies for N2 | Medium |
| `prospect-profile.json → research` | Industry/company context | Medium |
| Industry patterns (from research-client.md patterns) | Generic framing only | Low — avoid in personalised emails |

Never use industry patterns as a substitute for client-specific data in nurture emails. If `audit-data-lite.json` doesn't exist for a post-discovery lead, the sequence cannot proceed — flag for human review.

---

## What to Do When Unsure

If a situation is not covered by this framework, default to the following:

1. **Do not act.** Log a `[PHR-REVIEW]` comment with the specific ambiguity.
2. **Do not guess at intent.** Especially for pricing, contracts, service scope, or commitment.
3. **Flag, don't delete.** Never remove CRM data or archive a lead without human confirmation.
4. **Err on the side of less contact.** If unsure whether to send an email, don't draft it — flag instead.
5. **Be transparent in CRM comments.** Every `[PHR-REVIEW]` comment must explain exactly what was found, what decision was needed, and what the recommended next step is.

The human is always the final decision-maker. The AI's job is to do the legwork, keep the pipeline moving, and surface the situations that need a human the moment they appear.
