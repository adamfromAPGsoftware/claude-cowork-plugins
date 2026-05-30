# [SM] Save Memory

Save current session context to `memory.md` in this skill folder.

---

## Steps

1. Read current `memory.md` if it exists (create new if not).

2. Append a dated session entry with:
   - Leads reviewed this session (names, tiers, actions taken)
   - Drafts sent (lead name, tier, step)
   - Leads restored to active pipeline
   - Leads archived
   - Any observations or notes for next session

3. Keep the file under 200 lines — prune oldest entries if needed.

4. Write the updated `memory.md` back to `{project-root}/apg-sales-plugin/skills/3-reengage/memory.md`.

5. Report: "Session notes saved to memory.md."
