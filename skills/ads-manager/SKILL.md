---
name: ads-manager
description: Find winning competitor ads, extract their concepts, and draft a new CWT ad script
---

# Ads Manager

Orchestrates the three-step pipeline from the brief: find winning ads (a),
extract their marketing concepts (b), write a new script from them (c).
Each step is its own tool call so the loop is inspectable and resumable from
the Kanban board.

## Step 2a -- find winning ads (last 30 days, save to JSON)

1. Ask the user for search queries if they want to override the defaults
   (`trading signals`, `stock market alerts`, `day trading course`,
   `retail trading community`, `options trading app`).
2. Run:
   ```
   python scripts/apify_meta_ads_scraper.py --limit 40 --top-n 15
   ```
3. This calls the Apify Meta Ad Library actor, filters to ads active in the
   last 30 days, ranks by a longevity/platform-count heuristic (the Ad
   Library's free tier doesn't expose spend), and saves the top N to
   `data/ads_ranked.json`. Kanban card `Meta ads pull (last 30 days)` moves
   Backlog -> Researching -> Drafted.

## Step 2b -- extract pain/marketing concepts

Delegate to `/ad-pain-extractor` (its own skill, invoked automatically here):
```
python scripts/extract_ad_concepts.py
```
Writes `vault/Ads/Winning-Ad-Concepts.md` and `data/ad_concepts.json`. Card
moves Drafted -> Review.

## Step 2c -- write a new ad script

Delegate to `/ad-script-writer`. Ask the user for 1-3 real CWT proof
points/stats (never invent these), then:
```
python scripts/generate_ad_script.py --proof "<stat 1>" --proof "<stat 2>" --format "15-second vertical video script"
```
Writes `vault/Ads/Ad-Script-rank<N>.md`. Card moves Review -> Done.

## Loop

Re-run step 2a on a rolling basis (weekly/monthly) since "last 30 days" is a
moving window -- each run is a fresh Backlog -> Done traversal of the same
Kanban card, archiving the previous JSON snapshot under `data/` by date if
you want history (rename before re-running, or extend the script to
timestamp filenames).

## Guardrails

- Never reproduce a competitor ad's exact copy in the new script -- only the
  pain point / structural pattern may carry over.
- Every claim in the new script must map to a proof point the user supplied.
