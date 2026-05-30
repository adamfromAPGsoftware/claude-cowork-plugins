# Classification Rubric

Shared by `[CL]` and `[RCA]`. Single source of truth for sequence assignment and closing label rules.

---

## Sequence assignment

Assign `sequence_id` purely from `stage` (first match):

| Stage | sequence_id |
|-------|-------------|
| New, Booking, Discovery | `pre-discovery` |
| Awaiting Decision, Re-engage, Negotiation | `post-discovery` |
| Any other active stage | `post-discovery` (fallback) |

---

## Closing label (post-discovery only)

Apply in order — **first match wins**. Do not assign a closing label to pre-discovery leads.

| Label | Meaning | Key signals |
|-------|---------|-------------|
| `DQ_NOT_A_FIT` | Disqualified — check FIRST | No decision-maker on call; explicitly matches `offer.icp.walk_away_signals`; fewer than 10 staff with no ROI case; pure price-shopping with no engagement on value |
| `HOT_VERBAL_YES` | Prospect self-closed | "let's do it", "send me the invoice", "when can we kick off", "how do I pay", "I'm keen to get started", forward-booking language without prompting — AND high-confidence waste extraction AND no blocking objections |
| `OBJECTION_RAISED` | Named concern articulated | Any explicit objection present (price, timing, internal buy-in, competitor, team resistance, DIY) — e.g. "that's a bit expensive", "we're tied up until X", "I need my CFO to sign off" |
| `WARM_FOLLOWUP_ASKED` | Interested but uncommitted | Positive sentiment overall, no objection raised, no verbal yes — asked for next steps, a summary, or more information |
| `COOL_NOT_READY` | Everything else | Low positive signals, vague pain, low-confidence extractions, passive tone — or "maybe later", "just curious at this stage" |

**Default fallback:** if there's no meeting transcript and no clear signal → `WARM_FOLLOWUP_ASKED`.

---

## Re-engagement labels (stage = Re-engage only)

When `stage == "Re-engage"`, assign one of the RE_* labels based on how long the lead has been silent. These are set automatically by the system during the nightly sync, but `[CL]` should validate and correct them when re-classifying.

| Label | Meaning | When to assign |
|-------|---------|----------------|
| `RE_WARM` | Recently cooled (7–21d silent) | Prior label was WARM/HOT/OBJECTION; no explicit walk-away signal; relationship feels paused not dead |
| `RE_COOL` | Cold (22–60d silent) | Prior label was COOL, OR "follow up in a month / next quarter" language with that window now elapsed, OR no reply to prior nurture sequence |
| `RE_FROZEN` | Frozen (60d+ silent) | Completed prior cadence with no reply, OR silent 60+ days regardless of prior label |

**When upgrading:** if a lead has `RE_COOL` but shows recent engagement (opened emails, visited close page), upgrade to `RE_WARM`. Use `previous_stage` to understand context.

---

## Notes

- Valid label strings (must match exactly — these map to playbook filenames):
  `DQ_NOT_A_FIT`, `HOT_VERBAL_YES`, `OBJECTION_RAISED`, `WARM_FOLLOWUP_ASKED`, `COOL_NOT_READY`,
  `RE_WARM`, `RE_COOL`, `RE_FROZEN`
- Never invent new labels.
- When classifying with live data ([RCA]), weight recent signals more heavily than older ones.
  A lead that was `COOL` 6 months ago but replied enthusiastically last week should be re-evaluated as `WARM` or `HOT`.
- When stage = Re-engage and a reply arrives, suggest restoring `previous_stage` (the stage the lead was in before the auto-transition) — not necessarily `Awaiting Decision`.
