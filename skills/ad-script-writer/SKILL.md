---
name: ad-script-writer
description: Write a new CWT ad script based on an extracted competitor concept plus our own proof points
---

# Ad Script Writer

Standalone skill for step 2c.

## Steps

1. Ask which concept rank to base the script on (default: #1, the
   top-ranked ad from `data/ad_concepts.json`).
2. Ask the user for 1-3 real, current CrowdWisdomTrading proof points
   (e.g. accuracy stats, subscriber counts, testimonials). **Never invent
   numbers** -- if the user has none handy, ask them to check with the data
   team rather than fabricating.
3. Ask for the target format (default: 15-second vertical video script;
   other options: static image ad copy, 30-second script, email subject +
   body).
4. Run:
   ```
   python scripts/generate_ad_script.py --proof "<p1>" --proof "<p2>" --format "<format>" --top-concept-rank <n>
   ```
5. Show the generated script in chat and save it to
   `vault/Ads/Ad-Script-rank<n>.md`.

## Guardrails

- Script must never closely paraphrase or quote the source competitor ad or
  the reference YouTube videos -- concept/structure only.
- Every stat in the script must trace back to a proof point the user gave.
