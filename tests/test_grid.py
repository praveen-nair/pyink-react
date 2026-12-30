"""Tests for the Grid widget (fixed-column flow layout).

Grid is presentational; these drive it through render_to_string and assert on
the stripped text layout (row count, left-to-right flow, gaps, alignment).
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Grid, Text
from pyink_react.style import strip_ansi


def _render(node, **kw):
    return strip_ansi(ink.render_to_string(node, **kw))


def _rows(out):
    return [ln for ln in out.splitlines() if ln.strip()]


def test_exports():
    assert "Grid" in ink.__all__ and hasattr(ink, "Grid")


def test_flows_into_columns_and_wraps():
    # 5 items, 3 columns -> 2 rows (3 + 2).
    out = _render(lambda: Grid(
        Text("one"), Text("two"), Text("three"),
        Text("four"), Text("five"),
        columns=3))
    rows = _rows(out)
    assert len(rows) == 2
    assert all(w in rows[0] for w in ("one", "two", "three"))
    assert all(w in rows[1] for w in ("four", "five"))


def test_exact_fill_no_extra_row():
    out = _render(lambda: Grid(Text("w"), Text("x"), Text("y"), Text("z"),
                               columns=2))
    assert len(_rows(out)) == 2


def test_single_column_is_a_stack():
    out = _render(lambda: Grid(Text("p"), Text("q"), Text("r"), columns=1))
    assert len(_rows(out)) == 3


def test_more_columns_than_items_one_row():
    out = _render(lambda: Grid(Text("solo"), columns=4))
    assert len(_rows(out)) == 1
    assert "solo" in out


def test_column_gap_spaces_cells():
    out = _render(lambda: Grid(Text("a"), Text("b"), columns=2, column_gap=2))
    assert "a  b" in out


def test_row_gap_adds_blank_rows():
    # With a row gap the two content rows are separated by a blank line.
    out = _render(lambda: Grid(Text("a"), Text("b"), Text("c"), Text("d"),
                               columns=2, row_gap=1))
    assert len(out.splitlines()) >= 3  # row, blank, row


def test_gap_applies_to_both_axes():
    out = _render(lambda: Grid(Text("m"), Text("n"), Text("o"), Text("p"),
                               columns=2, gap=1))
    assert "m n" in out                 # column gap
    assert len(out.splitlines()) >= 3   # row gap


def test_column_gap_overrides_gap():
    out = _render(lambda: Grid(Text("a"), Text("b"), columns=2, gap=5,
                               column_gap=1))
    assert "a b" in out  # one space, not five


def test_cell_width_aligns_columns_across_rows():
    # Fixed-width cells make the second column start at the same place in every
    # row (a true grid), regardless of the first column's content length.
    out = _render(lambda: Grid(Text("x"), Text("yy"),
                               Text("zzz"), Text("w"),
                               columns=2, cell_width=6))
    rows = _rows(out)
    assert len(rows) == 2
    assert rows[0].index("yy") == rows[1].index("w")


def test_cell_width_pads_short_content():
    out = _render(lambda: Grid(Text("a"), Text("b"), columns=2, cell_width=5))
    # "a" padded to 5 columns before "b" begins.
    assert out.splitlines()[0].index("b") >= 5


def test_empty_renders_nothing():
    assert _render(lambda: Grid(columns=3)).strip() == ""


def test_columns_floor_of_one():
    # columns<=0 is clamped to 1 (a stack), not a crash.
    out = _render(lambda: Grid(Text("a"), Text("b"), columns=0))
    assert len(_rows(out)) == 2
