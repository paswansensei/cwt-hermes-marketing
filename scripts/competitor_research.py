"""
Marketing Manager Agent -- (b) competitor research.

Uses Apify's generic website-content-crawler to pull each competitor's
homepage/pricing/about copy, then has the LLM produce a structured
competitive comparison. Writes to vault/Reports/Competitor-Research.md.

Usage:
    python competitor_research.py --competitor benzinga.com --competitor finviz.com \
        --competitor tradingview.com --competitor stocktwits.com
"""
import argparse
import json
import os
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

from llm_client import ask
from kanban_utils import add_card, move_card

load_dotenv()

VAULT_REPORTS_DIR = Path(__file__).resolve().parent.parent / "vault" / "Reports"
VAULT_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

SYSTEM_PROMPT = """You are a competitive-intelligence analyst for
CrowdWisdomTrading (retail-trading financial media/newsletter company).
Given raw scraped homepage/about copy for a competitor, summarize in
bullets: (1) their core value proposition, (2) target audience, (3) pricing
model if visible, (4) content/product format, (5) one clear gap or weakness
CrowdWisdomTrading could exploit. Be concise and factual, do not invent
numbers not present in the text."""


def scrape_site(client: ApifyClient, url: str) -> str:
    run = client.actor("apify/website-content-crawler").call(
        run_input={"startUrls": [{"url": f"https://{url}"}], "maxCrawlPages": 5, "crawlerType": "cheerio"}
    )
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    text = "\n\n".join(it.get("text", "")[:2000] for it in items)
    return text or "(no content scraped)"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--competitor", action="append", dest="competitors", required=True)
    args = parser.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise RuntimeError("Set APIFY_TOKEN in .env first.")
    client = ApifyClient(token)

    add_card("Researching", "Weekly competitor scan")

    sections = []
    for comp in args.competitors:
        raw_text = scrape_site(client, comp)
        analysis = ask(SYSTEM_PROMPT, f"Competitor: {comp}\n\nScraped copy:\n{raw_text[:6000]}")
        sections.append(f"## {comp}\n\n{analysis}\n")

    out_path = VAULT_REPORTS_DIR / "Competitor-Research.md"
    out_path.write_text("# Competitor Research\n\n" + "\n".join(sections), encoding="utf-8")

    move_card("Weekly competitor scan", "Researching", "Done")
    print(f"Competitor research written -> {out_path}")


if __name__ == "__main__":
    main()
