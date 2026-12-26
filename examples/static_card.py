"""A static layout example (M0). Run: python examples/static_card.py

This uses render_to_string, which works today without the live loop.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Text


def Card():
    return Box(
        Box(
            Text("pyink-react", bold=True, color="cyan"),
            Text("React for CLIs, in Python", color="white"),
            flex_direction="column",
        ),
        border_style="round",
        border_color="cyan",
        padding=1,
    )


if __name__ == "__main__":
    # styled=True emits ANSI color; drop it for a plain snapshot.
    print(ink.render_to_string(Card, styled=True))
