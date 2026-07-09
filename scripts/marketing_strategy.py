"""
Marketing Manager Agent -- (a) marketing strategy manager.

Reads vault/Reports/Competitor-Research.md (if present) plus a goal
statement, and produces the top-level strategy doc other agents (ads,
outreach, content calendar) take their brief from.

Usage:
    python marketing_strategy.py --goal "Grow paid newsletter subs 20% this quarter" \
                                  --audience "self-directed retail traders, 25-45"
"""
import argparse
from pathlib import Path

from llm_client import ask
from kanban_utils import add_card, move_card

VAULT_DIR = Path(__file__).resolve().parent.parent / "vault"
COMPETITOR_MD = VAULT_DIR / "Reports" / "Competitor-Research.md"
OUT_MD = VAULT_DIR / "Reports" / "Marketing-Strategy.md"

SYSTEM_PROMPT = """You are the Marketing Manager for CrowdWisdomTrading, a
retail-trading financial media/newsletter company. Given the stated goal,
target audience, and any competitor research provided, produce a concise
strategy brief with sections: Positioning, Target Audience, Key Messages
(3-5), Channels to prioritize, Success Metrics. This document is the brief
the Ads Manager, Influencer Outreach, and Content Calendar agents will work
from -- be specific and actionable, not generic marketing platitudes."""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--goal", required=True)
    parser.add_argument("--audience", default="self-directed retail traders")
    args = parser.parse_args()

    add_card("Researching", "Quarterly marketing strategy")

    competitor_context = (
        COMPETITOR_MD.read_text(encoding="utf-8")
        if COMPETITOR_MD.exists()
        else "(no competitor research on file yet -- run competitor_research.py for a sharper brief)"
    )

    user_prompt = f"Goal: {args.goal}\nTarget audience: {args.audience}\n\nCompetitor research:\n{competitor_context}"
    strategy = ask(SYSTEM_PROMPT, user_prompt, temperature=0.4, max_tokens=1200)

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("# Marketing Strategy\n\n" + strategy + "\n", encoding="utf-8")

    move_card("Quarterly marketing strategy", "Researching", "Done")
    print(f"Strategy written -> {OUT_MD}")


if __name__ == "__main__":
    main()
