"""
Influencer Outreach Agent -- step (a): find retail-trading creators with
>200K followers/subscribers across YouTube, X, Instagram, TikTok using Apify
actors.

Usage:
    python apify_influencer_finder.py --keyword "day trading" --keyword "options trading" --min-followers 200000
"""
import argparse
import json
import os
from pathlib import Path

from apify_client import ApifyClient
from dotenv import load_dotenv

from kanban_utils import add_card, move_card

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


# streamers/youtube-channel-scraper requires direct channel URLs (startUrls),
# it does NOT support keyword search -- so we seed it with known retail-trading
# / finance YouTube channels instead of searching blind. Add more URLs here as
# you discover them (e.g. from watching related-channel suggestions).
DEFAULT_YT_CHANNEL_URLS = [
    "https://www.youtube.com/@MeetKevin",
    "https://www.youtube.com/@GrahamStephan",
    "https://www.youtube.com/@AndreiJikh",
    "https://www.youtube.com/@ClearValueTax",
    "https://www.youtube.com/@InTheMoneyAdam",
    "https://www.youtube.com/@FinancialEducation",
    "https://www.youtube.com/@humphreytalks",
]


def search_youtube(client, keyword, min_subs, channel_urls=None):
    actor_id = os.getenv("APIFY_YT_CHANNEL_ACTOR", "streamers/youtube-channel-scraper")
    urls = channel_urls or DEFAULT_YT_CHANNEL_URLS
    run = client.actor(actor_id).call(
        run_input={"startUrls": [{"url": u} for u in urls], "maxResults": 0}
    )
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    results = []
    for it in items:
        subs = it.get("subscriberCount") or it.get("numberOfSubscribers") or 0
        if subs and subs >= min_subs:
            results.append(
                {
                    "platform": "YouTube",
                    "handle": it.get("channelName") or it.get("title"),
                    "url": it.get("channelUrl") or it.get("url"),
                    "followers": subs,
                    "bio": it.get("description", "")[:400],
                    "recent_topics": it.get("channelDescription", "")[:400],
                    "matched_keyword": keyword,
                }
            )
    return results


def search_twitter(client, keyword, min_subs):
    actor_id = os.getenv("APIFY_TWITTER_ACTOR", "apidojo/tweet-scraper")
    run = client.actor(actor_id).call(
        run_input={"searchTerms": [keyword], "maxItems": 30, "sort": "Top"}
    )
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    results = []
    for it in items:
        author = it.get("author") or {}
        subs = author.get("followers") or 0
        if subs and subs >= min_subs:
            results.append(
                {
                    "platform": "X",
                    "handle": author.get("userName"),
                    "url": f"https://x.com/{author.get('userName')}" if author.get("userName") else None,
                    "followers": subs,
                    "bio": author.get("description", "")[:400],
                    "recent_topics": it.get("text", "")[:200],
                    "matched_keyword": keyword,
                }
            )
    return results


def search_instagram(client, keyword, min_subs):
    actor_id = os.getenv("APIFY_INSTAGRAM_ACTOR", "apify/instagram-profile-scraper")
    run = client.actor(actor_id).call(run_input={"usernames": [], "search": keyword, "resultsLimit": 20})
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    results = []
    for it in items:
        subs = it.get("followersCount") or 0
        if subs and subs >= min_subs:
            results.append(
                {
                    "platform": "Instagram",
                    "handle": it.get("username"),
                    "url": it.get("url"),
                    "followers": subs,
                    "bio": (it.get("biography") or "")[:400],
                    "recent_topics": "",
                    "matched_keyword": keyword,
                }
            )
    return results


PLATFORM_FUNCS = {
    "youtube": search_youtube,
    "twitter": search_twitter,
    "instagram": search_instagram,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyword", action="append", dest="keywords",
                         default=["day trading", "retail trading", "options trading", "stock market"])
    parser.add_argument("--min-followers", type=int, default=200_000)
    parser.add_argument("--platforms", nargs="+", default=["youtube", "twitter", "instagram"])
    args = parser.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise RuntimeError("Set APIFY_TOKEN in .env first.")
    client = ApifyClient(token)

    add_card("Researching", "Retail-trading influencer discovery (>200K)")

    all_results = []
    for platform in args.platforms:
        func = PLATFORM_FUNCS[platform]
        if platform == "youtube":
            # youtube uses a fixed seed channel list, not keyword search -- call once
            try:
                all_results.extend(func(client, "seed-channel-list", args.min_followers))
            except Exception as e:
                print(f"[warn] youtube channel lookup failed: {e}")
            continue
        for kw in args.keywords:
            try:
                all_results.extend(func(client, kw, args.min_followers))
            except Exception as e:
                print(f"[warn] {platform} search failed for '{kw}': {e}")

    # de-dupe by (platform, handle)
    seen = set()
    deduped = []
    for r in all_results:
        key = (r["platform"], r["handle"])
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    deduped.sort(key=lambda r: r["followers"], reverse=True)

    out_path = DATA_DIR / "influencers.json"
    out_path.write_text(json.dumps(deduped, indent=2), encoding="utf-8")

    move_card("Retail-trading influencer discovery (>200K)", "Researching", "Drafted")
    print(f"Found {len(deduped)} influencers >{args.min_followers} followers -> {out_path}")


if __name__ == "__main__":
    main()