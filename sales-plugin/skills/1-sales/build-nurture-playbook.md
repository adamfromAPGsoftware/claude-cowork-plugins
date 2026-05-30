---
name: build-nurture-playbook
description: Build or refresh the nurture sequences for the active pipeline. Outputs data/sequences.yaml with all cadence, skeletons, and drafting instructions. Uses Exa MCP to ground sequences in current best practice.
menu-code: BNP
---

# [BNP] Build Nurture Playbook

## Purpose

Generate or refresh `{project-root}/apg-sales-plugin/data/sequences.yaml` — the single source of truth for all nurture cadence, email skeletons, and drafting instructions.

---

## Process

### Step 1: Confirm intent

If `sequences.yaml` already exists at `data/sequences.yaml`, confirm: "Existing sequences.yaml found — this will overwrite it. Proceed?"

### Step 2: Load offer data

Read:
1. **`${CLAUDE_PLUGIN_ROOT}/context/pricing/apg-pricing.md`** — pricing and guarantee
2. **`{social-proof-path}`** — case studies and testimonials (from config.yaml paths)
3. **`{brand-voice-path}`** — global voice rules
4. **`apg-sales-plugin/references/nurture-frameworks.md`** — theory base (read fully)
5. **`apg-sales-plugin/config.yaml → consultant`** — consultant name and social proof stats

Do not fabricate missing data — mark as "pending" in output.

### Step 3: Research best practices with Exa

Run Exa MCP searches to ground sequences in current data. Use `mcp__exa__web_search_exa`.

1. Best-practice follow-up sequences for SME operational improvement buyers:
   - Query: `"SME operations consulting follow-up email sequence best practice 2026"`

2. Reactivation email best practices:
   - Query: `"reactivation email sequence cold leads best practice 2026"`

3. Objection-handling email patterns for consulting/automation offers:
   - Query: `"consulting offer objection email response examples 2026"`

Save research findings to `{project-root}/apg-sales-plugin/data/nurture-research.md`.

### Step 4: Analyse and decide

Before writing sequences, output these decisions to conversation (not saved):

**4a. ICP Tone Register:** plain/direct (trades), warm-but-specific (care/NDIS), numbers-forward (finance), ROI-framed (corporate), peer-to-peer (SMB founders)

**4b. Primary Objections:** price | timing | internal_buy_in | competitor | team_resistance | diy

**4c. Sequence Depth:** how many steps per sequence (4-5 max) and day spacing

**4d. Reactivation Threshold:** days before switching to reactivation tone (default: 14)

### Step 5: Write sequences.yaml

Generate `{project-root}/apg-sales-plugin/data/sequences.yaml`. Structure follows the same format as the existing file with these sections:

- `defaults` block (send_time, timezone, reactivation_threshold_days, hot_demote_days)
- `pre_discovery` section (P2, P2a, P3 steps)
- `post_discovery` section (HOT, WARM, OBJECTION, COOL, DQ, RE_WARM, RE_COOL, RE_FROZEN)

**Skeleton writing rules:**
- Each skeleton: `## Subject line`, `## Body skeleton`, `## Voice anchors`
- First sentence of every email references something specific from lead data
- No "I hope this email finds you well" or "I wanted to follow up"
- No em dashes in email bodies
- RE_WARM/RE_COOL/RE_FROZEN must include: `IMPORTANT: Do NOT reference specific call content, quotes, or topics by name. Frame generally.`
- HOT skeletons must flag: `[needs_payment_link]` in a note
- Max word counts honoured

### Step 6: Confirm and save

Show a compact summary:
```
Sequences:

PRE-DISCOVERY: P2 ({days_before}d, {max_words}w) | P2a | P3
POST-DISCOVERY:
  HOT: {N} steps | WARM: {N} steps | OBJECTION: {N} steps
  COOL: {N} steps | DQ: no nurture
  RE_WARM: {N} steps | RE_COOL: {N} steps | RE_FROZEN: {N} steps

Reactivation threshold: {N} days
Tone register: {register}
```

Ask: "Any changes before I save?" If approved, write the file.

---

## Notes

- Do not fabricate case studies or waste figures — use placeholders `{X}` where data is missing.
- `sequences.yaml` is the only cadence config. No other cadence files exist.
- RE_WARM/RE_COOL/RE_FROZEN sequences are the reactivation tracks for the 3-reengage skill too.
