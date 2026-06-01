---
name: research-solutions
description: Research the best automation tool for each candidate — Cowork, MCP, n8n, custom
menu-code: RS
---

# RS — Research Solutions

For each automation candidate in `automation-candidates.json`, research the best tool. Use `WebSearch` and `WebFetch` for current pricing and capability info.

## Tool Selection Ladder

Apply in order — stop at the first tool that works:

1. **Claude Cowork Plugin** — A SKILL.md + capability prompts. Best for AI-driven workflows, meeting extraction, document generation, decision support. Zero infrastructure. Runs in Claude Desktop.

2. **MCP Integration** — Connect an existing system via MCP protocol. Best when a well-maintained MCP server exists for the target system (e.g. Google Workspace, Notion, Linear, Slack).

3. **n8n** — Visual workflow automation. Best for multi-step integrations between SaaS tools, webhooks, scheduled tasks. Self-hosted or cloud.

4. **Custom Build** — API integration, Python scripts, or a simple web app. Only recommend this if none of the above work.

## Research Format Per Candidate

For each top candidate from AP:

```
CANDIDATE: {step_id} — {label}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

RECOMMENDED TOOL: {Cowork Plugin | MCP: {server_name} | n8n | Custom}

Rationale: {why this tool fits}

Implementation outline:
  - {what gets built}
  - {estimated build time}
  - {skills required}

Pricing:
  - {tool cost if any: free | ${X}/mo | one-time build}

Trainability:
  - {how easy is it for the client's team to use day-to-day}

Limitations or risks:
  - {what could go wrong or not fit}

Alternative considered: {next-best tool and why it was ruled out}
```

Save research notes into `automation/automation-analysis.md` as a running document.

## Output

After researching all top candidates:
```
RESEARCH COMPLETE — {N} candidates researched
  Cowork plugin recommended: {N}
  MCP integration recommended: {N}
  n8n recommended: {N}
  Custom build recommended: {N}

Run BA to synthesise into a phase collapse plan.
```
