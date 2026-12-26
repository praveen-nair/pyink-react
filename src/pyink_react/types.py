"""Shared type aliases and literals mirroring Ink's prop vocabulary."""

from __future__ import annotations

from typing import Literal

FlexDirection = Literal["row", "row-reverse", "column", "column-reverse"]

JustifyContent = Literal[
    "flex-start",
    "flex-end",
    "center",
    "space-between",
    "space-around",
    "space-evenly",
]

AlignItems = Literal["flex-start", "flex-end", "center", "stretch"]

AlignSelf = Literal["auto", "flex-start", "flex-end", "center"]

FlexWrap = Literal["nowrap", "wrap", "wrap-reverse"]

Display = Literal["flex", "none"]

# Ink's border presets. Values are the eight box-drawing glyphs:
# (top, bottom, left, right, top_left, top_right, bottom_left, bottom_right).
BorderStyle = Literal[
    "single",
    "double",
    "round",
    "bold",
    "singleDouble",
    "doubleSingle",
    "classic",
]

TextWrap = Literal[
    "wrap",
    "truncate",
    "truncate-start",
    "truncate-middle",
    "truncate-end",
]

# Colors are passed through to rich, so any rich-recognised color name,
# hex string ("#ff8800") or "rgb(r,g,b)" works.
Color = str
