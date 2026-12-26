"""Regression tests: styled lines must not desync box alignment.

Bug: a column of differently-sized colored Texts inside a fixed-width bordered
Box produced a ragged right border, because padding was computed from the raw
string length (which counts invisible ANSI escapes) instead of the visible
width. Every output line of such a box must have the SAME visible width.
"""

from __future__ import annotations

from pyink_react import Box, Text
from pyink_react.layout import layout
from pyink_react.style import visible_width


def _widths(app):
    surf = layout(app)
    return [visible_width(ln) for ln in surf.lines]


def test_colored_column_in_bordered_box_has_uniform_width():
    app = Box(
        Box(
            Text("#", color="green"),
            Text("##", color="green"),
            Text("###", color="green"),
            flex_direction="column",
        ),
        border_style="round",
        padding=1,
        width=40,
    )
    widths = _widths(app)
    assert len(set(widths)) == 1, widths
    # content 40 + padding 2 + border 2
    assert widths[0] == 44


def test_bold_and_dim_lines_align_with_plain():
    app = Box(
        Text("bold title", bold=True, color="cyan"),
        Text("dim subtitle here", dim_color=True),
        Text("plain"),
        flex_direction="column",
        border_style="double",
    )
    widths = _widths(app)
    assert len(set(widths)) == 1, widths


def test_fixed_width_pads_styled_line_to_visible_width():
    # A single short colored line in a wide fixed box pads to the full width.
    app = Box(Text("hi", color="red"), width=20)
    surf = layout(app)
    assert all(visible_width(ln) == 20 for ln in surf.lines)


def test_mixed_styled_unstyled_rows_match():
    app = Box(
        Text("x" * 5, color="magenta"),
        Text("y" * 12),
        Text("z" * 3, bold=True),
        flex_direction="column",
    )
    widths = _widths(app)
    assert len(set(widths)) == 1
    assert widths[0] == 12  # widest row
