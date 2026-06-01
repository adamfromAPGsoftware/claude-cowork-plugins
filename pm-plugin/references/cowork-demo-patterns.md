# Cowork Demo Patterns

> Reference for Agent 5 (Demo Builder). Covers demo candidate selection, scene extraction, prompt construction, fabrication rules, and output file formats.

---

## Demo Candidate Selection

Pick the automation interaction with the highest combination of:

1. **Demo-ease** — fewest tools involved, clearest input → output narrative
2. **Client recognition** — the scenario uses real client data (real names, real constraints) so they immediately say "that's us"
3. **Felt pain** — the scenario addresses something the client expressed frustration about in the transcripts
4. **Concrete numbers** — before/after time or step counts are clear and specific

Prefer single-tool demos over multi-tool demos. A demo that requires wiring up 3 external services is harder to run live than one that works from embedded data.

---

## Scene Extraction

Build the demo scene from real client materials:

| Source | Use |
|---|---|
| Meeting transcripts | Verbatim pain point quotes — the opening line of the talk track |
| `process-data.json` → `staff_names_observed` | Real character names in the demo scenario |
| `process-data.json` → `business_rules` | Real constraints embedded in the prompt |
| `materials-summary.json` → `tools_mentioned` | Real tool names used in role framing |
| `automation-plan.json` → `phase_collapse.before/after` | Before/after numbers for the talk track |

### Character list rules

- Use real staff/participant names from `materials-summary.json` → `staff_names_observed` — up to 8 people
- If fewer than 3 names are available, fabricate plausible names in the same role categories. Fabrication is explicitly permitted for demo data.
- Use real locations (suburb, city) from the process data wherever available

---

## Demo Prompt Structure

The demo prompt (body of `SKILL.md` and duplicated to `demo-prompt.md`) follows this structure:

### Section 1 — Role framing
```
You are Claude acting as {company}'s {function} assistant.

{Company} currently {1–2 sentence description of current-state workflow — use real tools, real volumes, real pain}.
```

### Section 2 — Scene data (inline)
```
Here is the context for today's demo:

**Staff/participants:**
- {Name}, {Role} — {relevant constraint}
- ...

**Today's situation:**
{2–4 sentences describing the concrete scenario. Real locations, real volumes. Specific enough that the client says "that's us."}

**Business rules:**
- {real business rule from process-data}
- ...
```

### Section 3 — Task
```
**Your task:**
1. Build a {table/roster/list} with columns: {exact columns from client's actual process}
2. For each {person/record}, generate {output format}
3. At the end, print a summary: {format}
```

### Section 4 — Output format
```
**Output format:**
- {Table}: Markdown table
- {Messages}: Numbered list, one per {person/record}

For any send/dispatch action (SMS, email), print a confirmation line:
> [Auto] {Action type} sent to {recipient} ✓
```

---

## Fabrication Rules

1. **Fabrication is permitted and preferred** for intermediate steps that would require live API credentials on the call.
2. **For SMS send actions:** never attempt a live API call. Output a formatted fabrication line per recipient:
   ```
   [Auto] SMS sent to {Name} (+61 412 345 678) ✓
   ```
3. **For spreadsheet writes:** if the Sheets MCP is wired up, Claude can write live. If not, print the formatted table first, then:
   ```
   [Auto] Roster updated in "{Sheet Name}" ✓
   ```
4. **One disclaimer per session:** At the conclusion of the demo, print one line: "Note: send actions are simulated for this demo — live deployment connects to your real accounts."
5. **Real data beats invented.** Only invent what's genuinely missing (e.g., specific shift times — fabricate realistic ones based on the industry).

---

## Talk Track Template

```
OPENING (read aloud or adapt):
"[Client name], you mentioned during our conversation that '[VERBATIM QUOTE FROM TRANSCRIPT]'.
What I want to show you is exactly how that problem gets solved — right here, right now."

[Run the demo — activate the SKILL.md or paste demo-prompt.md into a Claude chat]

AFTER OUTPUT:
"What you just saw took [TIME]. Previously that was taking [BEFORE TIME].
That's [SAVING] back every [day/week] — and that's just one workflow."

CLOSE:
"This isn't a mockup. That output is real — the only difference between this and a live
system is the send action connects to your actual account."
```

---

## Acceptance Checks (run before the call)

Before presenting the demo, verify:
- [ ] Output contains real client names (not "John Doe")
- [ ] SMS messages are ≤160 characters each
- [ ] Totals/counts match the scenario numbers stated in Section 2
- [ ] `[Auto]` lines appear for any send action
- [ ] The talk track opening quote is verbatim from a real transcript

---

## Claude Desktop Skill Frontmatter

```markdown
---
name: {client-slug}-{task-slug}
description: Live demo of {client}'s {pain-point} — automated via Claude Cowork
---

{capability instructions body}
```

Rules:
- `name` must be unique on the Claude Desktop instance. Prefix with client slug to avoid collisions.
- `description` is shown in the skill picker — make it recognisable for the demo context.

---

## Output File Map

```
data/clients/{slug}/{project_slug}/demo/
├── SKILL.md           # Claude Desktop drag-and-drop skill
├── demo-prompt.md     # Paste-into-chat version (same body, no frontmatter)
├── demo-brief.md      # Pre-call cheat sheet
│                      #   Pain point, verbatim quote, before/after, how to run
├── demo-walkthrough.md # Full talk track (generated by GW)
└── prototype/         # HTML prototype if BT was run
    └── index.html
```

### demo-brief.md format

```markdown
# Demo Brief — {project_name}

## Pain point
{what problem this solves, in client's language}

## Quote
"{verbatim quote from transcript}" — {speaker}, {meeting date}

## Before
{steps/time currently required}

## After
{steps/time with automation}

## How to run

Option A — Claude Desktop:
  Drag SKILL.md into Claude Desktop → Settings → Extensions

Option B — Paste:
  Copy demo-prompt.md into any Claude chat

## Acceptance checks
- [ ] Real client names in output
- [ ] Numbers match the scenario
- [ ] [Auto] lines appear for send actions
```
