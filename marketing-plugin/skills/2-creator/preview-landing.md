---
name: preview-landing
description: Preview a generated landing page and run through the verification checklist
menu-code: PV
---

# Preview Landing Page

Preview a generated landing page and verify it meets quality standards before deployment.

## Process

1. **Load campaign data** — Read `marketing-plugin/data/campaign-data.json`. List campaigns where `landing_page.status` is `"generated"` or `"deployed"`.

2. **Resolve campaign context:**
   - If `{active_campaign}` is set from activation, confirm: "Previewing landing page for: **{active_campaign.name}**. Proceed?"
   - If `{active_campaign}` is null, present campaigns. Ask which one to preview.

3. **Read the generated landing page** — Load `marketing-plugin/data/campaigns/{campaign_id}/landing-page/index.html`.

4. **Provide local file path** — Tell the user:
   ```
   Landing page ready for preview:
   {project-root}/marketing-plugin/data/campaigns/{campaign_id}/landing-page/index.html

   Open this file in your browser to preview.
   ```

5. **Run Gate 3 — SwipeFile Anatomy Quality Gate**

Run automated HTML checks first, then present the full checklist.

**Automated programmatic checks (scan the HTML file):**

Technical:
- `<!-- TRACKING_SCRIPTS -->` placeholder is gone (tracking injected)
- `{{` double braces are gone (all variables substituted)
- Form has an `action` attribute that is not `"#"`
- GA4 measurement ID present (search for `gtag`)
- Meta Pixel ID present (search for `fbq`)

Structural (13 required sections):
- `class="navbar"` present
- `class="hero"` present
- `class="social-proof-early"` appears before `class="benefits"` in DOM order
- `class="features"` present
- `class="solution"` present
- `class="stats"` present — count `.stat` elements (warn if <3)
- `class="benefits"` present — count `.benefit-card` elements (warn if <3)
- `class="how-it-works"` present — count `.step` elements (warn if <3 or >5)
- `class="integrations"` present
- `class="testimonials"` present
- `class="faq"` present — count `.faq-item` elements (warn if <3)
- `class="cta-section"` present
- `class="footer"` present

Copy quality (scan content):
- `solution-placeholder` class present? (warn: screenshot not yet set)
- CTA text is not "Submit" / "Send" / "Contact Us" (warn if generic)
- Stat `.number` elements have `data-target` attribute (counter animation will work)
- Testimonial `.author-result` elements present (measurable results in testimonials)
- `class="author-avatar"` elements present (testimonial attribution)

6. **Present Gate 3 checklist** to the user (manual verification items):

```
Gate 3 — SwipeFile Anatomy Checklist — {campaign.name}
Source: Anatomy of a High-Converting AI SaaS Landing Page (179% conversion increase)

AUTOMATED CHECKS:
Technical:
- [auto] Tracking scripts injected (no <!-- TRACKING_SCRIPTS --> placeholder)
- [auto] All template variables substituted (no {{ }} remaining)
- [auto] Form action URL set (not "#")
- [auto] GA4 measurement ID present
- [auto] Meta Pixel ID present

Structural (13/13 required):
- [auto] Navbar with CTA visible
- [auto] Hero section
- [auto] Social Proof (early, before Benefits)
- [auto] Key Features
- [auto] Solution (screenshot/demo)
- [auto] Stats (≥3 numbers)
- [auto] Benefits (≥3 items)
- [auto] How It Works (3–5 steps)
- [auto] Integrations
- [auto] Testimonials
- [auto] FAQ (≥3 Q&As)
- [auto] Call to Value CTA (distinct from form)
- [auto] Footer with trust links

MANUAL CHECKS (verify in browser):
Navigation:
- [ ] CTA button visible in sticky navbar while scrolling

Hero:
- [ ] Headline follows [Desired Outcome] — [Objection] formula
- [ ] Product screenshot or mockup present (not placeholder)
- [ ] Single primary CTA — no competing actions above fold

Social Proof (early):
- [ ] Appears immediately after hero — trust before benefits
- [ ] Real endorsements or logos — not placeholder text

Key Features:
- [ ] Concise subheadings, not paragraph blocks
- [ ] Credibility signal present (logo, badge, or client count)

Solution:
- [ ] Visual proof shown — screenshot, demo, or GIF
- [ ] Not just descriptive text

Stats:
- [ ] Numbers are specific ("10x faster", not just "faster")
- [ ] Counter animation triggers on scroll

Benefits:
- [ ] Written as outcomes, not feature specs
- [ ] Each benefit answers "so what?" for the audience

How It Works:
- [ ] 3–5 steps only (not more)
- [ ] Steps describe the user journey

Integrations:
- [ ] ≥3 relevant tools displayed
- [ ] Tools match audience's existing stack

Testimonials:
- [ ] Customer name/company attribution on every testimonial
- [ ] At least one testimonial includes a measurable result

FAQs:
- [ ] ≥3 objection-handling Q&As
- [ ] Answers are direct and concise (not marketing fluff)

Call to Value CTA:
- [ ] CTA text is specific value (e.g., "Get Your Free Audit" not "Submit")
- [ ] Supporting reason-to-act copy below the button

Footer:
- [ ] Privacy policy and terms links present
- [ ] Contact info or trust signal included

Mobile (375px):
- [ ] All sections render correctly on mobile
- [ ] Navbar CTA still visible on mobile
- [ ] Stats stack vertically
- [ ] Form usable on mobile
```

7. **Score and gate:**

Count total manual + automated checks. Report:
```
Gate 3 Score: {pass_count}/{total_checks} ({percentage}%)
Automated: {auto_pass}/{auto_total}
Manual: {manual_pass}/{manual_total} (self-reported)

{if >= 90%}: PASS — ready for deployment via [DL]
{if 75–89%}: ADVISORY — review flagged items, then proceed if acceptable
{if < 75%}: BLOCK — fix flagged issues before deployment
```

Block deployment (refuse to update status to "approved") if automated structural checks score <10/13 (more than 3 sections missing) OR if tracking checks fail.

8. **Ask for approval:**
   ```
   Does the landing page pass Gate 3?
   - Approve: Ready for deployment via [DL]
   - Reject: Tell me what to change
   ```

9. **On approval:**
   - Add to `approval_log`: `{ "gate": "landing_page", "status": "approved", "timestamp": "...", "notes": "Gate 3 passed — {pass_count}/{total_checks} checks" }`
   - Update status to indicate ready for deployment

10. **On rejection:**
    - Ask what needs to change
    - Offer options: re-run [GL] to regenerate, [ST] to fix tracking, or manual edits
    - Add to `approval_log`: `{ "gate": "landing_page", "status": "rejected", "timestamp": "...", "notes": "{user feedback}" }`

---

## React Template (go-enhance)

When the campaign's `landing_page.template` is `go-enhance`, the preview workflow changes:

1. **Start dev server** — Run:
   ```bash
   cd marketing-plugin/{landing_page.deploy_path} && npm run dev
   ```
   Preview at `http://localhost:8080`.

2. **Automated checks** — For React templates, verify:
   - GA4 measurement ID is set in `index.html` (not placeholder)
   - Meta Pixel ID is set in `src/components/MetaPixel.tsx` (not placeholder)
   - `npm run build` completes without errors

3. **Verification checklist** — Replace the standard anatomy checklist with:
   ```
   Verification Checklist — {campaign.name} (React)

   Functionality:
   - [ ] Qualification quiz opens and flows correctly through all steps
   - [ ] Form submission works (check network tab for POST)
   - [ ] Tracking fires in browser console (GA4 + Meta Pixel events)
   - [ ] UTM parameters captured from URL and passed with form

   Anatomy (verify manually in browser):
   - [ ] Navbar CTA visible and sticky
   - [ ] Hero headline follows [Desired Outcome] — [Objection] formula
   - [ ] Stats section present with real numbers
   - [ ] Benefits vs features distinction clear
   - [ ] How it works / process section present
   - [ ] Testimonials include measurable results
   - [ ] FAQ section present
   - [ ] Call to Value CTA distinct from form

   Design:
   - [ ] Responsive at 375px width (mobile)
   - [ ] Brand colours and fonts correct
   - [ ] No console errors or broken assets
   - [ ] Animations and transitions smooth
   ```

4. **Approval gate and next steps** — Same as steps 8–10 above.

---

## Error Handling

- If landing page file doesn't exist, inform user to run [GL] first
- If automated checks find issues, present them prominently before the approval question
- If score is below block threshold, present the specific failing checks and refuse to mark approved until user re-runs [GL] or manually patches
