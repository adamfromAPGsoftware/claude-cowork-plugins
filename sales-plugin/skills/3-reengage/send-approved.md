# [SD] Send Approved Reactivation Draft

Create a Gmail draft (email) or send SMS via CRM after inline approval. Identical to skill 1's [SD] — loads the shared implementation.

---

Load and execute: `{project-root}/apg-sales-plugin/skills/1-sales/send-approved.md`

The only difference: use `[NURTURE-SEND] {now_iso} | step:{tier}_day{day} | channel:email` as the CRM comment format to distinguish reactivation sends from active-pipeline sends.
