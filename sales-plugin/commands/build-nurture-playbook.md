---
description: Build or refresh the nurture sequences — outputs data/sequences.yaml with all cadence, email skeletons, and drafting instructions. Uses Exa MCP to ground sequences in current best practice.
---

# /sales:build-nurture-playbook

Invoke the `[BNP]` Build Nurture Playbook capability from the 1-Sales skill.

This command generates `data/sequences.yaml` — the single source of truth for all nurture sequences. It produces:

- Pre-discovery skeletons (P2/P2a/P3 — anchored on discovery_call_date)
- Post-discovery sequences for all outcome paths (HOT / WARM / OBJECTION / COOL / DQ)
- Reactivation sequences (RE_WARM / RE_COOL / RE_FROZEN) with explicit "no-reference-to-previous-call" rules
- Research findings saved to `data/nurture-research.md`

**Run this when the ICP, pricing, or positioning changes. Re-run after the first 30 days to incorporate real response data.**

## Usage

```
/sales:build-nurture-playbook
```

## Output

- `data/sequences.yaml` — All sequences and skeletons (primary reference for [DR] in both 1-sales and 3-reengage)
- `data/nurture-research.md` — Exa research findings that informed the sequences

## Reactivation rule

Any contact silent for longer than `defaults.reactivation_threshold_days` (default: 14) receives an email with reactivation tone — the draft must NOT reference specific content from a previous call or conversation. This rule is baked into the RE_* sequence skeletons.
