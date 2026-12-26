"""BigText: figlet-style banner text from a built-in 5-row block font.

No external figlet dependency (rich-only project) — a compact 5-line glyph
table covers A-Z, 0-9, space, and a few punctuation marks. Unknown characters
render as blanks. Lowercase is upper-cased.

    BigText("HELLO")
    BigText("404", color="red")
    BigText("OK", color="green", bold=True)

Each glyph is 5 rows tall; ``gap`` sets the blank columns between glyphs.
"""

from __future__ import annotations

from typing import Any

from ..components import Text

# 5-row block font. Each entry is 5 strings of equal width for that glyph.
_FONT: dict[str, list[str]] = {
    " ": ["  ", "  ", "  ", "  ", "  "],
    "A": [" ██ ", "█  █", "████", "█  █", "█  █"],
    "B": ["███ ", "█  █", "███ ", "█  █", "███ "],
    "C": [" ███", "█   ", "█   ", "█   ", " ███"],
    "D": ["███ ", "█  █", "█  █", "█  █", "███ "],
    "E": ["████", "█   ", "███ ", "█   ", "████"],
    "F": ["████", "█   ", "███ ", "█   ", "█   "],
    "G": [" ███", "█   ", "█ ██", "█  █", " ███"],
    "H": ["█  █", "█  █", "████", "█  █", "█  █"],
    "I": ["███", " █ ", " █ ", " █ ", "███"],
    "J": ["  ██", "   █", "   █", "█  █", " ██ "],
    "K": ["█  █", "█ █ ", "██  ", "█ █ ", "█  █"],
    "L": ["█   ", "█   ", "█   ", "█   ", "████"],
    "M": ["█   █", "██ ██", "█ █ █", "█   █", "█   █"],
    "N": ["█  █", "██ █", "█ ██", "█  █", "█  █"],
    "O": [" ██ ", "█  █", "█  █", "█  █", " ██ "],
    "P": ["███ ", "█  █", "███ ", "█   ", "█   "],
    "Q": [" ██ ", "█  █", "█  █", "█ ██", " ███"],
    "R": ["███ ", "█  █", "███ ", "█ █ ", "█  █"],
    "S": [" ███", "█   ", " ██ ", "   █", "███ "],
    "T": ["█████", "  █  ", "  █  ", "  █  ", "  █  "],
    "U": ["█  █", "█  █", "█  █", "█  █", " ██ "],
    "V": ["█   █", "█   █", "█   █", " █ █ ", "  █  "],
    "W": ["█   █", "█   █", "█ █ █", "██ ██", "█   █"],
    "X": ["█  █", " ██ ", " ██ ", " ██ ", "█  █"],
    "Y": ["█   █", " █ █ ", "  █  ", "  █  ", "  █  "],
    "Z": ["████", "  █ ", " █  ", "█   ", "████"],
    "0": [" ██ ", "█  █", "█  █", "█  █", " ██ "],
    "1": [" █ ", "██ ", " █ ", " █ ", "███"],
    "2": ["██ ", "  █", " █ ", "█  ", "███"],
    "3": ["███", "  █", " ██", "  █", "███"],
    "4": ["█  █", "█  █", "████", "   █", "   █"],
    "5": ["███", "█  ", "██ ", "  █", "██ "],
    "6": [" ██", "█  ", "███", "█ █", "███"],
    "7": ["███", "  █", " █ ", " █ ", " █ "],
    "8": ["███", "█ █", "███", "█ █", "███"],
    "9": ["███", "█ █", "███", "  █", "██ "],
    "!": ["█", "█", "█", " ", "█"],
    "?": ["███", "  █", " ██", "   ", " █ "],
    ".": ["  ", "  ", "  ", "  ", "██"],
    ",": ["  ", "  ", "  ", " █", "█ "],
    ":": ["  ", "██", "  ", "██", "  "],
    "-": ["   ", "   ", "███", "   ", "   "],
    "+": ["   ", " █ ", "███", " █ ", "   "],
    "/": ["   █", "  █ ", " █  ", "█   ", "█   "],
}

_BLANK = ["    "] * 5


def BigText(
    text: Any,
    *,
    color: str | None = None,
    bold: bool = False,
    gap: int = 1,
) -> Any:
    """Return multi-line banner Text rendering ``text`` in the block font."""
    chars = str(text).upper()
    sep = " " * max(0, gap)
    rows = ["", "", "", "", ""]
    for i, ch in enumerate(chars):
        glyph = _FONT.get(ch, _BLANK)
        for r in range(5):
            rows[r] += glyph[r]
            if i != len(chars) - 1:
                rows[r] += sep
    return Text("\n".join(rows), color=color, bold=bold)
