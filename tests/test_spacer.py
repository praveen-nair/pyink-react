"""Tests for Spacer flex-grow and flex_grow boxes in the layout engine."""

from __future__ import annotations

from pyink_react import Box, Spacer, Text
from pyink_react.layout import layout
from pyink_react.style import strip_ansi


def vis_lines(surface):
    return [strip_ansi(ln) for ln in surface.lines]


def test_spacer_fills_row_to_fixed_width():
    row = Box(Text("left"), Spacer(), Text("right"), width=30, flex_direction="row")
    s = layout(row, 80)
    assert len(s.lines) == 1
    line = strip_ansi(s.lines[0])
    assert len(line) == 30
    assert line.startswith("left")
    assert line.endswith("right")


def test_spacer_fills_column_to_fixed_height():
    col = Box(Text("top"), Spacer(), Text("bottom"), height=6, flex_direction="column")
    s = layout(col, 80)
    lines = vis_lines(s)
    assert len(lines) == 6
    assert lines[0].strip() == "top"
    assert lines[-1].strip() == "bottom"
    # Middle rows are blank (spacer).
    assert all(ln.strip() == "" for ln in lines[1:-1])


def test_two_spacers_split_space_evenly():
    row = Box(
        Text("a"), Spacer(), Text("b"), Spacer(), Text("c"),
        width=21, flex_direction="row",
    )
    s = layout(row, 80)
    line = strip_ansi(s.lines[0])
    assert len(line) == 21
    # a ... b ... c  — the two gaps are equal (18 free / 2 = 9 each).
    gap1 = line.index("b") - (line.index("a") + 1)
    gap2 = line.index("c") - (line.index("b") + 1)
    assert gap1 == gap2 == 9


def test_spacer_without_fixed_size_collapses():
    # No main-axis extent to fill -> spacer takes no space (M0 fallback).
    row = Box(Text("x"), Spacer(), Text("y"), flex_direction="row")
    s = layout(row, 80)
    assert strip_ansi(s.lines[0]) == "xy"


def test_flex_grow_box_expands():
    row = Box(
        Text("x"),
        Box(flex_grow=1),  # grows to fill
        Text("y"),
        width=10,
        flex_direction="row",
    )
    s = layout(row, 80)
    assert len(strip_ansi(s.lines[0])) == 10
