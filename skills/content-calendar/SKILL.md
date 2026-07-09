---
name: content-calendar
description: Turn approved strategy + winning ad concepts into a 30-day organic content calendar
---

# Content Calendar (bonus agent -- the brief's "Your idea!!" slot)

Rationale: strategy, ads, and outreach agents generate intelligence and
paid-style assets, but nobody turns that into an organic posting schedule.
This agent closes that gap.

## Steps

1. Confirm `vault/Reports/Marketing-Strategy.md` and
   `vault/Ads/Winning-Ad-Concepts.md` exist (run `marketing-manager` and
   `ads-manager` first if not -- the script will still run with
   placeholders, but the calendar will be generic).
2. Run:
   ```
   python scripts/content_calendar.py
   ```
3. Writes `vault/Reports/Content-Calendar-30-Day.md` as a Markdown table
   (Day | Platform | Format | Topic/Angle | CTA) covering YouTube, X,
   Instagram, TikTok. Kanban card `30-day content calendar` runs
   Backlog -> Researching -> Done.
4. Show the first week of the table in chat as a preview.

## Loop

Re-run monthly, or whenever the strategy doc changes materially.
