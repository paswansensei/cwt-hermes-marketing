"""
Ads Manager Agent -- step (a): search Meta Ad Library for ads running in the
retail-trading / fintech niche

Usage:
    python apify_meta_ads_scraper.py --query "trading signals" --query "stock alerts" --limit 60
"""
import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

from kanban_utils import add_card, move_card

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

DEFAULT_QUERIES = [
    "trading signals",
    "stock market alerts",
    "day trading course",
    "retail trading community",
    "options trading app",
]


def run_actor(client: ApifyClient, query: str, country="US", limit=30):
    actor_id = os.getenv("APIFY_META_ADS_ACTOR", "curious_coder/facebook-ads-library-scraper")
    run_input = {
        "urls": [
            {
                "url": (
                    "https://www.facebook.com/ads/library/?active_status=active"
                    f"&ad_type=all&country={country}&q={query.replace(' ', '%20')}"
                    "&search_type=keyword_unordered"
                )
            }
        ],
        "count": limit,
        "scrapeAdDetails": True,
        "scrapePageAds.activeStatus": "active",
    }
    run = client.actor(actor_id).call(run_input=run_input)
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    for it in items:
        it["_query"] = query
    return items


def is_within_30_days(ad: dict) -> bool:
    start = ad.get("startDate") or ad.get("ad_delivery_start_time")
    if not start:
        return True  # keep if the actor didn't return a date field, rank will demote it
    try:
        started = datetime.fromisoformat(str(start).replace("Z", "+00:00"))
    except ValueError:
        return True
    return started >= datetime.now(timezone.utc) - timedelta(days=30)


def score_ad(ad: dict) -> float:
    platforms = ad.get("publisherPlatform") or ad.get("platforms") or []
    days_active = ad.get("daysActive") or ad.get("days_active") or 0
    impressions_hint = 1 if ad.get("impressions") else 0
    return (len(platforms) * 2) + float(days_active) + (impressions_hint * 5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", action="append", dest="queries", default=None)
    parser.add_argument("--country", default="US")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--top-n", type=int, default=15)
    args = parser.parse_args()

    queries = args.queries or DEFAULT_QUERIES

    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise RuntimeError("Set APIFY_TOKEN in .env first.")
    client = ApifyClient(token)

    add_card("Researching", "Meta ads pull (last 30 days)")

    all_ads = []
    for q in queries:
        try:
            all_ads.extend(run_actor(client, q, country=args.country, limit=args.limit))
        except Exception as e:
            print(f"[warn] actor run failed for query '{q}': {e}")

    fresh = [a for a in all_ads if is_within_30_days(a)]
    fresh.sort(key=score_ad, reverse=True)
    top = fresh[: args.top_n]

    out_path = DATA_DIR / "ads_ranked.json"
    out_path.write_text(json.dumps(top, indent=2, default=str), encoding="utf-8")

    move_card("Meta ads pull (last 30 days)", "Researching", "Drafted")
    print(f"Saved {len(top)} ranked ads (of {len(fresh)} in-window / {len(all_ads)} total) -> {out_path}")


if __name__ == "__main__":
    main()
