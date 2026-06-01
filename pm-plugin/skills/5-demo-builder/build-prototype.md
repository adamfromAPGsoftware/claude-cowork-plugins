---
name: build-prototype
description: Build a clickable self-contained HTML prototype using Untitled UI components
menu-code: BT
---

# BT — Build Prototype

For solutions that need a visual interface — a portal, a form, a dashboard — generate a clickable, self-contained HTML prototype using Untitled UI design system components.

## When to Use This

Use BT when:
- The solution involves a form the client's staff fill in
- There's a dashboard or status view that doesn't exist yet
- The Cowork plugin alone isn't enough to convey the full user experience
- The client needs to see what the end product will look like

## Output

A self-contained `demo/prototype/index.html` that:
- Works entirely offline (no external CSS/JS dependencies that require internet)
- Has multiple "pages" or states connected by button clicks
- Uses real client data (real names, real workflow steps)
- Matches the visual quality of a professional UI tool

## Untitled UI Component Patterns

Build using these patterns:
- Navigation sidebar with the client's actual menu items
- Data tables with their actual column names
- Form inputs with their actual field labels
- Status badges using their own status terminology
- Cards/panels for summary views

All in a neutral, professional style (white/grey base, color accents from `config.yaml`).

## Interactivity

Wire up at minimum:
- One form submission that shows a success state
- One table that the user can click into for a detail view
- Navigation between 2–3 "screens"

## Completion

```
PROTOTYPE BUILT
──────────────────────────────────────────────
  demo/prototype/index.html
  (fully self-contained, share as a single file)

To demo:
  Open in any browser — no server needed.
  Walk through the screens in the order in demo-brief.md.
```
