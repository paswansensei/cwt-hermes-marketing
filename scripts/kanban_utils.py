"""
Moves/creates cards on the Obsidian Kanban board (community "Kanban" plugin
format: a Markdown file with '## Lane Name' headers and '- [ ] card' items).


"""
import re
from pathlib import Path

BOARD_PATH = Path(__file__).resolve().parent.parent / "vault" / "Kanban" / "Marketing-Board.md"

LANES = ["Backlog", "Researching", "Drafted", "Review", "Done"]


def _read_board() -> str:
    if not BOARD_PATH.exists():
        raise FileNotFoundError(f"Kanban board not found at {BOARD_PATH}")
    return BOARD_PATH.read_text(encoding="utf-8")


def _write_board(text: str):
    BOARD_PATH.write_text(text, encoding="utf-8")


def add_card(lane: str, card_text: str):
    text = _read_board()
    pattern = rf"(## {re.escape(lane)}\n)"
    replacement = rf"\1- [ ] {card_text}\n"
    new_text, n = re.subn(pattern, replacement, text, count=1)
    if n == 0:
        raise ValueError(f"Lane '{lane}' not found on board. Known lanes: {LANES}")
    _write_board(new_text)


def move_card(card_text: str, from_lane: str, to_lane: str):
    """Removes the card line from from_lane and re-adds it under to_lane."""
    text = _read_board()
    card_line_pattern = rf"- \[[ x]\] {re.escape(card_text)}\n?"
    text, removed = re.subn(card_line_pattern, "", text)
    if removed == 0:
        # card didn't exist yet under from_lane -- just add it fresh to to_lane
        pass
    add_pattern = rf"(## {re.escape(to_lane)}\n)"
    checked = "x" if to_lane == "Done" else " "
    replacement = rf"\1- [{checked}] {card_text}\n"
    text, n = re.subn(add_pattern, replacement, text, count=1)
    if n == 0:
        raise ValueError(f"Lane '{to_lane}' not found on board. Known lanes: {LANES}")
    _write_board(text)


if __name__ == "__main__":
    # smoke test
    add_card("Researching", "Example: competitor scan for Q3")
    move_card("Example: competitor scan for Q3", "Researching", "Done")
    print("Kanban board updated:", BOARD_PATH)
