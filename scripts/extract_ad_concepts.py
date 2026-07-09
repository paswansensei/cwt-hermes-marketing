"""
Ads Manager Agent -- step (b): read data/ads_ranked.json (produced by
apify_meta_ads_scraper.py) and have the LLM extract the pain point, hook,
promise, and structural pattern behind each winning ad. Writes a Markdown
concept sheet into the Obsidian vault so the human (and the next skill) can
see the reasoning, not just a JSON blob.
"""
import json
from pathlib import Path

from llm_client import ask
from kanban_utils import move_card

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
VAULT_ADS_DIR = Path(__file__).resolve().parent.parent / "vault" / "Ads"
VAULT_ADS_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = """You are a senior direct-response marketing analyst for a
financial media company (CrowdWisdomTrading, retail-trading niche). Given the
raw text/creative of a competitor ad, extract, in concise bullet form:
- Core pain point being addressed
- The hook (first line / visual concept)
- The promise / transformation offered
- The structural pattern (e.g. problem-agitate-solve, testimonial, curiosity-gap)
- One reason this likely keeps running (why it "works")
Return only those five bullets, no preamble."""


def load_ads():
    path = DATA_DIR / "ads_ranked.json"
    if not path.exists():
        raise FileNotFoundError("Run apify_meta_ads_scraper.py first.")
    return json.loads(path.read_text(encoding="utf-8"))


def ad_creative_text(ad: dict) -> str:
    parts = [
        ad.get("adText") or ad.get("body") or "",
        ad.get("title") or "",
        ad.get("linkDescription") or "",
    ]
    text = "\n".join(p for p in parts if p).strip()
    return text or "(no text extracted -- image/video-only ad; infer from page name and CTA)"


def main():
    ads = load_ads()
    concepts = []

    for i, ad in enumerate(ads, start=1):
        creative = ad_creative_text(ad)
        page = ad.get("pageName") or ad.get("advertiser") or "Unknown advertiser"
        analysis = ask(
            SYSTEM_PROMPT,
            f"Advertiser: {page}\nAd creative:\n{creative}",
        )
        concepts.append({"rank": i, "advertiser": page, "analysis": analysis, "raw_query": ad.get("_query")})

    md_lines = ["# Winning Ad Concepts -- Last 30 Days\n"]
    for c in concepts:
        md_lines.append(f"## #{c['rank']} -- {c['advertiser']} _(query: {c['raw_query']})_\n")
        md_lines.append(c["analysis"] + "\n")

    out_md = VAULT_ADS_DIR / "Winning-Ad-Concepts.md"
    out_md.write_text("\n".join(md_lines), encoding="utf-8")

    out_json = DATA_DIR / "ad_concepts.json"
    out_json.write_text(json.dumps(concepts, indent=2), encoding="utf-8")

    move_card("Meta ads pull (last 30 days)", "Drafted", "Review")
    print(f"Extracted {len(concepts)} ad concepts -> {out_md}")


if __name__ == "__main__":
    main()
