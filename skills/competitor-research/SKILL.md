---
name: competitor-research
description: Scrape and summarize CWT's fintech media competitors
---

# Competitor Research

Standalone entry point for marketing-manager's competitor scan (kept as its
own skill so it can be scheduled independently, e.g. weekly via cron/gateway).

## Steps

1. Confirm the competitor domain list with the user, default to:
   benzinga.com, finviz.com, tradingview.com, stocktwits.com.
2. Run:
   ```
   python scripts/competitor_research.py --competitor benzinga.com --competitor finviz.com --competitor tradingview.com --competitor stocktwits.com
   ```
3. Report the gap/weakness bullet for each competitor back to the user --
   this is the actionable part, not the full summary.
4. Tell the user the full write-up is at `vault/Reports/Competitor-Research.md`
   and that `marketing-manager` should be re-run to refresh strategy.

## Loop

Kanban card `Weekly competitor scan` starts in Backlog. Each run moves it
Backlog -> Researching -> Done. At the start of a new week, move it back to
Backlog (or re-add via `add_card`) to signal it's due again.
