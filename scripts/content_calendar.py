"""
Content Calendar Agent .

Rationale: the Marketing Manager sets strategy, the Ads Manager finds and
reverse-engineers what's working, and Influencer Outreach builds
relationships -- but none of them turn that intelligence into a *schedule*.
This agent reads the winning-ad concepts + strategy notes already in the
vault and produces a 30-day organic content calendar (posts, not paid ads)
so the marketing team has a concrete week-by-week plan, written straight
into the Obsidian vault and reflected on the Kanban board.
"""
from pathlib import Path

from llm_client import ask
from kanban_utils import add_card, move_card

VAULT_DIR = Path(__file__).resolve().parent.parent / "vault"
ADS_MD = VAULT_DIR / "Ads" / "Winning-Ad-Concepts.md"
STRATEGY_MD = VAULT_DIR / "Reports" / "Marketing-Strategy.md"
OUT_MD = VAULT_DIR / "Reports" / "Content-Calendar-30-Day.md"

SYSTEM_PROMPT = """You are a content strategist for CrowdWisdomTrading
(retail-trading financial media). Using the strategy notes and winning-ad
concepts provided, produce a 30-day organic content calendar as a Markdown
table with columns: Day | Platform | Format | Topic/Angle | CTA. Cover
YouTube, X, Instagram, and TikTok. Vary formats (educational, proof/results,
behind-the-scenes, meme/relatable, live market reaction). Keep each cell
short."""


def read_or_placeholder(path: Path, label: str) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return f"(no {label} found yet -- run the corresponding agent skill first)"


def main():
    add_card("Backlog", "30-day content calendar")
    move_card("30-day content calendar", "Backlog", "Researching")

    context = (
        "STRATEGY NOTES:\n" + read_or_placeholder(STRATEGY_MD, "strategy notes")
        + "\n\nWINNING AD CONCEPTS:\n" + read_or_placeholder(ADS_MD, "ad concepts")
    )

    calendar = ask(SYSTEM_PROMPT, context, temperature=0.5, max_tokens=2500)

    OUT_MD.parent.mkdir(exist_ok=True)
    OUT_MD.write_text("# 30-Day Content Calendar\n\n" + calendar + "\n", encoding="utf-8")

    move_card("30-day content calendar", "Researching", "Done")
    print(f"Content calendar written -> {OUT_MD}")


if __name__ == "__main__":
    main()
