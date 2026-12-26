"""Line: a horizontal rule with text placed left, center, or right.

A styled single-row rule that fills a width with a repeated character and lays
a label on top of it. Unlike :func:`Divider` (which only centers its title),
``Line`` places the text left / center / right, lets you style the fill and the
text independently, and adds padding around the label.

    Line()                                   # a plain full-width rule
    Line("Section", align="left")            # Section ───────────────
    Line("Status", align="center")           # ───────── Status ───────
    Line("v1.0", align="right", char="═")    # ═════════════════ v1.0
    Line("Build", color="cyan", text_color="yellow", bold=True, padding=2)

``width`` is the total visible width of the rule. ``padding`` is the number of
spaces between the label and the fill on the side(s) that touch it. The label
is truncated if it does not fit.
"""

from __future__ import annotations

from typing import Any, Literal

from ..components import Box, Text
from ..style import visible_width

Align = Literal["left", "center", "right"]


def Line(
    text: Any | None = None,
    *,
    align: Align = "center",
    width: int = 40,
    char: str = "─",
    color: str | None = "bright_black",
    text_color: str | None = None,
    bold: bool = False,
    italic: bool = False,
    dim_color: bool = False,
    padding: int = 1,
    padding_left: int = 0,
    padding_right: int = 0,
) -> Any:
    """Return a one-row rule Box with ``text`` placed per ``align``.

    ``padding_left`` / ``padding_right`` add blank cells outside the whole rule
    (indent); ``padding`` is the gap between the label and the fill.
    """
    width = max(0, width)

    def _fill(n: int) -> Any:
        return Text(char * max(0, n), color=color)

    def _label() -> Any:
        return Text(
            str(text),
            color=text_color if text_color is not None else color,
            bold=bold,
            italic=italic,
            dim_color=dim_color,
        )

    def _wrap(*parts: Any) -> Any:
        row = list(parts)
        if padding_left > 0:
            row.insert(0, Text(" " * padding_left))
        if padding_right > 0:
            row.append(Text(" " * padding_right))
        return Box(*row, flex_direction="row")

    # No text: a plain rule.
    if text is None or str(text) == "":
        return _wrap(_fill(width))

    label = str(text)
    gap = " " * max(0, padding)
    # Visible cells the label occupies, including its padding gap(s).
    label_cells = visible_width(label)

    if align == "left":
        # text<gap>fill   — gap on the right of the label only.
        lead = visible_width(gap)
        remaining = max(0, width - label_cells - lead)
        # Truncate the label if it alone overflows the width.
        if label_cells >= width:
            return _wrap(Text(_truncate(label, width), color=text_color or color,
                              bold=bold, italic=italic, dim_color=dim_color))
        return _wrap(_label(), Text(gap, color=color), _fill(remaining))

    if align == "right":
        # fill<gap>text   — gap on the left of the label only.
        tail = visible_width(gap)
        remaining = max(0, width - label_cells - tail)
        if label_cells >= width:
            return _wrap(Text(_truncate(label, width), color=text_color or color,
                              bold=bold, italic=italic, dim_color=dim_color))
        return _wrap(_fill(remaining), Text(gap, color=color), _label())

    # center: fill<gap>text<gap>fill
    text_total = label_cells + 2 * visible_width(gap)
    if label_cells >= width:
        return _wrap(Text(_truncate(label, width), color=text_color or color,
                          bold=bold, italic=italic, dim_color=dim_color))
    remaining = max(0, width - text_total)
    left = remaining // 2
    right = remaining - left
    return _wrap(_fill(left), Text(f"{gap}{label}{gap}",
                 color=text_color if text_color is not None else color,
                 bold=bold, italic=italic, dim_color=dim_color), _fill(right))


def _truncate(label: str, width: int) -> str:
    """Trim ``label`` to fit ``width`` visible cells, ellipsizing when possible."""
    if visible_width(label) <= width:
        return label
    if width <= 1:
        return label[:width]
    # Cheap char-based trim with a trailing ellipsis (good enough for ASCII;
    # wide glyphs are rare in rule labels).
    out = label[: max(0, width - 1)]
    return out + "…"
