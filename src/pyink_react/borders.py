"""Border glyph presets, mirroring Ink's set (from cli-boxes)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BorderChars:
    top: str
    bottom: str
    left: str
    right: str
    top_left: str
    top_right: str
    bottom_left: str
    bottom_right: str


BORDERS: dict[str, BorderChars] = {
    "single": BorderChars("─", "─", "│", "│", "┌", "┐", "└", "┘"),
    "double": BorderChars("═", "═", "║", "║", "╔", "╗", "╚", "╝"),
    "round": BorderChars("─", "─", "│", "│", "╭", "╮", "╰", "╯"),
    "bold": BorderChars("━", "━", "┃", "┃", "┏", "┓", "┗", "┛"),
    "singleDouble": BorderChars("─", "─", "║", "║", "╓", "╖", "╙", "╜"),
    "doubleSingle": BorderChars("═", "═", "│", "│", "╒", "╕", "╘", "╛"),
    "classic": BorderChars("-", "-", "|", "|", "+", "+", "+", "+"),
}


def get_border(style: str) -> BorderChars:
    try:
        return BORDERS[style]
    except KeyError as exc:  # pragma: no cover - defensive
        raise ValueError(
            f"Unknown border_style {style!r}. Valid: {', '.join(BORDERS)}"
        ) from exc
