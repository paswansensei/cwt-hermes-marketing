---
name: ad-pain-extractor
description: Extract pain points, hooks, and structure from winning ads
---

# Ad Pain / Concept Extractor

Standalone skill for step 2b, usable on its own against any existing
`data/ads_ranked.json` (doesn't require re-running the scraper).

## Steps

1. Confirm `data/ads_ranked.json` exists; if not, tell the user to run
   `/ads-manager` (step 2a) first.
2. Run:
   ```
   python scripts/extract_ad_concepts.py
   ```
3. Summarize the top 3 concepts back to the user in chat (pain point + hook
   only, keep it short) and point to `vault/Ads/Winning-Ad-Concepts.md` for
   the full breakdown.

## Loop

Re-run whenever `ads_ranked.json` is refreshed. This skill has no Kanban
card of its own -- it's a sub-step of the `ads-manager` card's
Drafted -> Review transition.
