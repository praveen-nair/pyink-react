"""Divider: a horizontal rule, optionally with a centered label.

    Divider()                       # a plain line
    Divider(title="Settings")       # ──── Settings ────
    Divider(width=40, char="═", color="bright_black")

``width`` is the total visible width of the rule (default 40). With a ``title``
the line is split around the centered label with one space of padding on each
side of the text.
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text
from ..style import visible_width


def Divider(
    *,
    title: Any | None = None,
    width: int = 40,
    char: str = "─",
    color: str | None = "bright_black",
    title_color: str | None = None,
    padding: int = 1,
) -> Any:
    """Return a horizontal rule Box, with ``title`` centered if given."""
    if not title:
        return Text(char * max(0, width), color=color)

    label = str(title)
    pad = " " * max(0, padding)
    text_cells = visible_width(label) + 2 * len(pad)
    remaining = max(0, width - text_cells)
    left = remaining // 2
    right = remaining - left
    return Box(
        Text(char * left, color=color),
        Text(f"{pad}{label}{pad}", color=title_color if title_color else color,
             bold=title_color is not None),
        Text(char * right, color=color),
        flex_direction="row",
    )
