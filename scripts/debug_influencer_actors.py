
import argparse
import json
import os

from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

ACTOR_ENV_MAP = {
    "youtube": "APIFY_YT_CHANNEL_ACTOR",
    "twitter": "APIFY_TWITTER_ACTOR",
    "instagram": "APIFY_INSTAGRAM_ACTOR",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", required=True, choices=["youtube", "twitter", "instagram"])
    parser.add_argument("--keyword", default="day trading")
    args = parser.parse_args()

    token = os.getenv("APIFY_TOKEN")
    client = ApifyClient(token)
    actor_id = os.getenv(ACTOR_ENV_MAP[args.platform])
    print(f"Using actor: {actor_id}")

    if args.platform == "youtube":
        run_input = {"searchQueries": [args.keyword], "maxResults": 5}
    elif args.platform == "twitter":
        run_input = {"searchTerms": [args.keyword], "maxItems": 5, "sort": "Top"}
    else:
        run_input = {"usernames": [], "search": args.keyword, "resultsLimit": 5}

    run = client.actor(actor_id).call(run_input=run_input)
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

    print(f"\nGot {len(items)} raw items back.\n")
    if items:
        print("--- First item's FULL structure (this shows us the real field names) ---")
        print(json.dumps(items[0], indent=2, default=str)[:3000])
    else:
        print("No items returned at all -- the actor itself found nothing for this keyword/run_input.")


if __name__ == "__main__":
    main()