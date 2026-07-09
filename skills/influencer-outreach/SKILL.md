---
name: influencer-outreach
description: Find >200K-subscriber retail-trading influencers and draft personalized cold outreach
---

# Influencer Outreach

Two-step pipeline: discover creators (3a), then draft personalized outreach
(3b). Outreach is always drafted for human review -- this skill never sends
anything itself.

## Step 3a -- find influencers

1. Confirm platforms (default: YouTube, X, Instagram; TikTok requires a
   separate Apify actor -- add `APIFY_TIKTOK_ACTOR` to `.env` and extend
   `scripts/apify_influencer_finder.py` if needed) and keywords (default:
   "day trading", "retail trading", "options trading", "stock market").
2. Run:
   ```
   python scripts/apify_influencer_finder.py --min-followers 200000
   ```
3. This calls Apify actors for each platform (Apify's actors run their own
   headless browser server-side, satisfying the "any headless browser tool"
   requirement without you needing to manage Playwright/Selenium yourself),
   de-duplicates, sorts by follower count, and saves
   `data/influencers.json`. Kanban card `Retail-trading influencer discovery
   (>200K)` moves Backlog -> Researching -> Drafted.
4. Report the top 5 by follower count back to the user.

## Step 3b -- draft cold outreach

1. Run:
   ```
   python scripts/cold_outreach_drafter.py
   ```
2. This writes one Markdown profile+draft file per influencer to
   `vault/Influencers/<platform>-<handle>.md`, each with `status: draft` in
   its frontmatter. Card moves Drafted -> Review.
3. Tell the user: "Drafts are ready for review in vault/Influencers/ --
   nothing is sent automatically. Update each file's `status:` field to
   `approved` once you've reviewed it, then move the card to Done yourself."

## Loop

This is a discovery + drafting loop, not send automation:
- Re-run 3a periodically to catch new creators crossing 200K.
- Each new influencer gets its own file; re-running 3b only regenerates
  drafts, so back up any hand-edited approved drafts first if you don't
  want them overwritten.

## Data captured per influencer

Platform, handle, profile URL, follower count, bio, a recent-topics hint,
and which search keyword matched them -- "everything you can think about"
from the brief, expanded as more Apify actors are wired in (e.g. add
average engagement rate if the chosen actor exposes it).
