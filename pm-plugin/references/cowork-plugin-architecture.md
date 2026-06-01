# Claude Cowork Plugin Architecture

> Reference for Agent 4 (Automation Researcher). Use this to assess whether a Cowork plugin is the right approach for an automation candidate.

---

## What is a Cowork Plugin?

A Claude Cowork plugin is a markdown file (`SKILL.md`) that turns Claude into a domain-specific assistant for a particular task. When loaded into Claude Desktop or Cowork, the skill gives Claude:
- A persona and role framing
- Pre-loaded data (rules, entities, context)
- A specific task to perform
- An output format specification

The client interacts with the skill through natural language. Claude handles all the logic — applying rules, making assignments, generating outputs — with no code execution required.

---

## When to Recommend a Cowork Plugin

**Strong fit:**
- The task involves applying complex rules to produce a structured output (e.g., scheduling, matching, classification)
- The inputs vary daily but the rules are consistent
- The output is text-based (a schedule, a set of messages, a report, a recommendation)
- The client needs to be able to review and adjust before committing (human-in-the-loop)
- The process requires judgment at the edges (Claude handles edge cases gracefully)

**Weak fit:**
- The task needs to run on a schedule automatically with no human trigger
- The output must be sent without human review (use n8n for fully automated sends)
- The task requires complex multi-step database writes across multiple systems
- The client organisation won't use Claude Desktop or Cowork (adoption risk)

---

## SKILL.md Structure

```yaml
---
name: {client-slug}-{task-slug}
description: One sentence description
---
```

Body contains:

1. **Role framing** — who Claude is, what the company does, current state
2. **Scene data** — pre-loaded rules, entities, constraints (real names, real data)
3. **Task** — numbered steps describing what to do when invoked
4. **Output format** — exact columns, structure, what to flag

The skill works best when all the context Claude needs is embedded directly in the SKILL.md body — no external tool calls needed to run the core scenario.

---

## MCP Integration in Cowork Skills

Cowork skills can call MCP tools to read live data or take actions. Common patterns:

**Read-only (most reliable):**
```
google-sheets MCP → read current schedule template
google-calendar MCP → read today's appointments
```

**Write actions (require user confirmation in most setups):**
```
twilio MCP → send SMS to staff
gmail MCP → send email
google-sheets MCP → write output back to spreadsheet
```

For demo purposes: MCP calls are **not required**. Embed sample data directly in the SKILL.md — the demo runs without any MCP setup. The production version adds live data reads.

---

## Plugin File Locations

When installed in Claude Desktop:
```
~/Library/Application Support/Claude/skills/{skill-name}.md
```

For demos:
- Drop the `SKILL.md` into the skills folder before the call
- Or paste `demo-prompt.md` directly into a Claude chat (no installation needed)

---

## Output Capabilities

Cowork skills can produce:
- **Plain text** — schedules, reports, lists, messages
- **Markdown tables** — structured outputs that Claude renders neatly
- **CSV strings** — for importing into spreadsheets
- **HTML** — for visual outputs in supported environments

---

## Training Requirements

A non-technical user can learn to use a Cowork plugin in under 5 minutes:
1. Open Claude Desktop
2. The skill is available (either pre-installed or pasted)
3. Type what they need (e.g., "Build Thursday's schedule")
4. Review the output
5. Make adjustments in natural language ("swap Jess to Lonsdale")
6. Confirm to send/export

This is substantially simpler to train than any n8n workflow or custom application.

---

## Limitations

- **No autonomous scheduling** — a human must trigger the skill each time
- **Context window limits** — very large datasets (1000+ rows) may need pre-filtering
- **No persistent state** — each session starts fresh (use a spreadsheet as the state layer)
- **MCP availability** — client must have the relevant MCP servers installed for production use
