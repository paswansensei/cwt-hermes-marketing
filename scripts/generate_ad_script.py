"""
Ads Manager Agent -- step (c): synthesize a brand-new ad script for
CrowdWisdomTrading using (1) the pain points/hooks extracted from winning
competitor ads, and (2) CrowdWisdomTrading's own unique data/proof points.

Usage:
    python generate_ad_script.py --proof "94% win-rate alert accuracy last quarter" \
                                  --proof "50,000+ retail traders using our signals" \
                                  --format "15s vertical video script"
"""
import argparse
import json
from pathlib import Path

from llm_client import ask
from kanban_utils import move_card

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
VAULT_ADS_DIR = Path(__file__).resolve().parent.parent / "vault" / "Ads"

SEED_VIDEO_IDS = ["JFMxDgmW8cw", "8nFTkjPk80k", "bpM9D1kQaAs", "g-qW8fQimyg", "vqFUuLO06qc"]

SYSTEM_PROMPT = """You are a senior copywriter for CrowdWisdomTrading, a
retail-trading financial media brand. Write ONE new, original ad script.
Rules:
- Base the pain point + hook + structural pattern on the competitor concepts provided.
- Back every claim with the company's own proof points provided -- do not invent stats.
- Never copy or closely paraphrase any specific line from a third-party source;
  only take format/pacing/theme inspiration from any reference notes given.
- Output format: Hook (1 line) / Problem (1-2 lines) / Agitate (1-2 lines) /
  Solution + proof (2-3 lines) / CTA (1 line).
- Keep it inside the requested format/length constraint."""


def load_concepts():
    path = DATA_DIR / "ad_concepts.json"
    if not path.exists():
        raise FileNotFoundError("Run extract_ad_concepts.py first.")
    return json.loads(path.read_text(encoding="utf-8"))


def theme_notes_from_seed_videos() -> str:
    """Pull light theme/topic hints from the seed videos -- NOT verbatim text."""
    if YouTubeTranscriptApi is None:
        return "(youtube_transcript_api not installed -- skipping seed-video theme mining)"
    notes = []
    for vid in SEED_VIDEO_IDS:
        try:
            transcript = YouTubeTranscriptApi.get_transcript(vid)
            word_count = sum(len(seg["text"].split()) for seg in transcript)
            notes.append(f"- Video {vid}: ~{word_count} spoken words, retail-trading topic (theme-only reference)")
        except Exception as e:
            notes.append(f"- Video {vid}: transcript unavailable ({e.__class__.__name__})")
    return "\n".join(notes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof", action="append", dest="proofs", required=True,
                         help="A real CrowdWisdomTrading proof point / stat. Repeatable.")
    parser.add_argument("--format", default="15-second vertical video script")
    parser.add_argument("--top-concept-rank", type=int, default=1)
    args = parser.parse_args()

    concepts = load_concepts()
    chosen = next((c for c in concepts if c["rank"] == args.top_concept_rank), concepts[0])
    theme_notes = theme_notes_from_seed_videos()

    user_prompt = f"""Competitor concept to riff on (rank #{chosen['rank']}, {chosen['advertiser']}):
{chosen['analysis']}

CrowdWisdomTrading proof points to use (only these, verbatim facts):
{chr(10).join('- ' + p for p in args.proofs)}

Reference tone notes (theme-level only, do not quote):
{theme_notes}

Requested format: {args.format}
"""

    script = ask(SYSTEM_PROMPT, user_prompt, temperature=0.7)

    out_path = VAULT_ADS_DIR / f"Ad-Script-rank{chosen['rank']}.md"
    out_path.write_text(
        f"# New Ad Script -- based on competitor concept #{chosen['rank']} ({chosen['advertiser']})\n\n"
        f"**Format:** {args.format}\n\n{script}\n",
        encoding="utf-8",
    )

    move_card("Meta ads pull (last 30 days)", "Review", "Done")
    print(f"Ad script written -> {out_path}")


if __name__ == "__main__":
    main()
