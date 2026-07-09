"""
Influencer Outreach Agent -- step (b): for every influencer in
data/influencers.json, draft a short, personalized cold-outreach message
asking their honest opinion on crowdwisdomtrading.com. 
"""
import json
import re
from pathlib import Path

from llm_client import ask
from kanban_utils import move_card

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
VAULT_INFLUENCERS_DIR = Path(__file__).resolve().parent.parent / "vault" / "Influencers"
VAULT_INFLUENCERS_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = """You are a partnerships/outreach specialist for
CrowdWisdomTrading, a retail-trading financial media company. Write a short
(80-120 word), warm, non-salesy cold outreach message to the creator
described below. Goal: ask for their honest opinion on
crowdwisdomtrading.com and open a conversation about a possible
collaboration -- NOT a hard sales pitch. Reference something specific and
plausible about their content niche to show it's personalized. No hype, no
emojis, no "hope this finds you well." Sign off as "The CrowdWisdomTrading team"."""


def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", text or "unknown").strip("-").lower()


def main():
    path = DATA_DIR / "influencers.json"
    if not path.exists():
        raise FileNotFoundError("Run apify_influencer_finder.py first.")
    influencers = json.loads(path.read_text(encoding="utf-8"))

    for inf in influencers:
        prompt = (
            f"Platform: {inf['platform']}\n"
            f"Handle: {inf['handle']}\n"
            f"Followers: {inf['followers']:,}\n"
            f"Bio: {inf.get('bio', '')}\n"
            f"Recent topics/content hint: {inf.get('recent_topics', '')}\n"
        )
        draft = ask(SYSTEM_PROMPT, prompt, temperature=0.6, max_tokens=300)

        slug = slugify(f"{inf['platform']}-{inf['handle']}")
        out_path = VAULT_INFLUENCERS_DIR / f"{slug}.md"
        out_path.write_text(
            "---\n"
            f"platform: {inf['platform']}\n"
            f"handle: \"{inf['handle']}\"\n"
            f"url: \"{inf.get('url')}\"\n"
            f"followers: {inf['followers']}\n"
            f"matched_keyword: \"{inf.get('matched_keyword')}\"\n"
            "status: draft\n"
            "---\n\n"
            f"# {inf['handle']} ({inf['platform']})\n\n"
            f"**Followers:** {inf['followers']:,}\n\n"
            f"**Bio:** {inf.get('bio', '(none scraped)')}\n\n"
            "## Draft outreach message\n\n"
            f"{draft}\n",
            encoding="utf-8",
        )

    move_card("Retail-trading influencer discovery (>200K)", "Drafted", "Review")
    print(f"Wrote {len(influencers)} outreach drafts -> {VAULT_INFLUENCERS_DIR}")


if __name__ == "__main__":
    main()
