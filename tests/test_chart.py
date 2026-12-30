"""Tests for the Chart widgets: Sparkline and BarChart.

Both are presentational (no hooks), so these drive them through
render_to_string and assert on stripped glyph output and layout.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import BarChart, Sparkline
from pyink_react.style import strip_ansi

FULL = "\u2588"
LOW = "\u2581"


def _render(node, **kw):
    return strip_ansi(ink.render_to_string(node, **kw))


# --- Sparkline -------------------------------------------------------------

def test_exports():
    assert "Sparkline" in ink.__all__ and hasattr(ink, "Sparkline")
    assert "BarChart" in ink.__all__ and hasattr(ink, "BarChart")


def test_sparkline_rising_series_spans_low_to_full():
    out = _render(lambda: Sparkline([1, 2, 3, 4, 5, 6, 7, 8])).strip()
    assert len(out) == 8
    assert out[0] == LOW   # min -> lowest tick
    assert out[-1] == FULL  # max -> full block


def test_sparkline_one_char_per_value():
    out = _render(lambda: Sparkline([3, 1, 4, 1, 5])).strip()
    assert len(out) == 5


def test_sparkline_flat_series_is_uniform():
    out = _render(lambda: Sparkline([5, 5, 5, 5])).strip()
    assert len(set(out)) == 1


def test_sparkline_empty_renders_nothing():
    assert _render(lambda: Sparkline([])).strip() == ""


def test_sparkline_pinned_scale():
    # Two equal mid-range values on a 0..10 scale -> a consistent mid tick, and
    # not the flat-series fallback (which would still be uniform, but here we
    # check a pinned max lifts a value below it off the top).
    out = _render(lambda: Sparkline([5, 10], min_value=0, max_value=10)).strip()
    assert out[-1] == FULL  # 10 hits the pinned max
    assert out[0] != FULL   # 5 is below it


def test_sparkline_non_numeric_coerced_to_zero():
    out = _render(lambda: Sparkline([0, None, 10])).strip()
    assert len(out) == 3
    assert out[-1] == FULL


# --- BarChart --------------------------------------------------------------

def test_barchart_one_row_per_item():
    out = _render(lambda: BarChart([
        {"label": "a", "value": 1},
        {"label": "b", "value": 2},
        {"label": "c", "value": 3},
    ], width=10))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 3


def test_barchart_max_value_fills_width():
    out = _render(lambda: BarChart([
        {"label": "lo", "value": 50},
        {"label": "hi", "value": 100},
    ], width=10, show_values=False))
    hi_row = [ln for ln in out.splitlines() if "hi" in ln][0]
    assert FULL * 10 in hi_row  # the max fills every cell


def test_barchart_shows_values_by_default():
    out = _render(lambda: BarChart([{"label": "x", "value": 42}], width=10))
    assert "42" in out


def test_barchart_hide_values():
    out = _render(lambda: BarChart([{"label": "x", "value": 42}], width=10,
                                   show_values=False))
    assert "42" not in out


def test_barchart_labels_aligned():
    out = _render(lambda: BarChart([
        {"label": "short", "value": 1},
        {"label": "muchlonger", "value": 2},
    ], width=6, show_values=False))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    block_glyphs = "\u2588\u258f\u258e\u258d\u258c\u258b\u258a\u2589"
    # Each bar's first block glyph should sit at the same column in every row
    # (labels padded to a common width line the bars up).
    cols = [next(i for i, ch in enumerate(ln) if ch in block_glyphs) for ln in rows]
    assert len(set(cols)) == 1


def test_barchart_tuple_and_bare_number_forms():
    out = _render(lambda: BarChart([("a", 3), 6], width=10))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 2
    assert "a" in out


def test_barchart_value_format_callback():
    out = _render(lambda: BarChart([{"label": "cpu", "value": 0.42}], width=10,
                                   value_format=lambda v: f"{v:.0%}"))
    assert "42%" in out


def test_barchart_integer_values_drop_trailing_zero():
    out = _render(lambda: BarChart([{"label": "n", "value": 5.0}], width=10))
    assert " 5" in out and "5.0" not in out


def test_barchart_empty_renders_nothing():
    assert _render(lambda: BarChart([])).strip() == ""


def test_barchart_all_zero_values_no_crash():
    out = _render(lambda: BarChart([
        {"label": "a", "value": 0},
        {"label": "b", "value": 0},
    ], width=10))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 2


def test_barchart_styled_emits_ansi():
    raw = ink.render_to_string(lambda: BarChart([{"label": "a", "value": 1}]),
                               styled=True)
    assert "\x1b[" in raw
