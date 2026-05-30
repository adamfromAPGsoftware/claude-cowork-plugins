# Extraction Redesign — Overview

**Origin:** Brainstorming session 2026-05-28. Full session document: `_bmad-output/brainstorming/brainstorming-session-2026-05-28-1100.md`

**Core problem:** The audit extractor does step-cataloguing (finds steps, wires them together after the fact) when it should do subject-following (picks up the customer/lead/data and walks it through the organisation). That single mental model shift, combined with SOAP-forced structured fields and typed gap classification, fixes the root cause of most accuracy and readability problems.

---

## Sprints

Run sprints in this dependency order:

```
Sprint 1 (IATO + subject-following — no deps)
    ├── Sprint 2 (gap detection — depends on 1)
    │       ├── Sprint 3 (question generation — depends on 2)
    │       └── Sprint 5 (Agent 4 EI — depends on 1+2)
    │               └── Sprint 6 (Agent 4 RI — depends on 5)
    │                       └── Sprint 7 (Agent 4 BR/SA/VR — depends on 6)
    └── Sprint 4 (triage + KIQs — depends on 1, parallel with 2)
                                          └── Sprint 8 (schema + final validation)
```

| Sprint | Brief | What it delivers |
|--------|-------|-----------------|
| 1 | `01-subject-following-iato.md` | IATO fields, subject-following extraction, handoff/volume schema |
| 2 | `02-gap-detection-classification.md` | A/B/C gap taxonomy, gaps register, gateway anatomy, BJ11-BJ16 |
| 3 | `03-question-generation.md` | Surgical question anatomy, clustering, hard cap |
| 4 | `04-triage-kiq-reliability.md` | KIQ library, industry archetypes, triage layer, source reliability |
| 5 | `05-agent4-ei-enrichment.md` | Agent 4 EI: transfer scan, control gaps, gap blockers, volume_weight |
| 6 | `06-agent4-ri-restructure.md` | Agent 4 RI: revised decision tree, integration_pair research |
| 7 | `07-agent4-br-sa-vr.md` | Agent 4 BR/SA/VR: volume-weighted value, new VR checks |
| 8 | `08-schema-and-validation.md` | Schema docs, audit_reader.py defaults, agent definitions |

---

## Backward Compatibility Rule

Every sprint must preserve full backward compatibility. New fields are optional and additive. Any prompt that reads new fields uses the guard pattern:

```
If {field} is present on the extraction data:
  [new behavior]
Otherwise:
  [existing behavior, unchanged]
```

Existing clients on v2/v3/v4 without the new fields must continue to work without changes.

---

## Repository Location

All files being modified live under:
`{PROJECT_ROOT}/apg-audit-plugin/`

Skills: `skills/3-audit-extractor/` and `skills/4-improvement-researcher/`
References: `references/`
Scripts: `scripts/` and `skills/3-audit-extractor/scripts/`
