"""Tests for the Image widget (half-block RGB pixel renderer).

Image is presentational (no hooks); these drive it through render_to_string and
assert on the styled ANSI (for colors) and the stripped glyph layout.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Image
from pyink_react.style import strip_ansi

UPPER = "\u2580"  # ▀
R = (255, 0, 0)
G = (0, 255, 0)
B = (0, 0, 255)
W = (255, 255, 255)


def _plain(node, **kw):
    return strip_ansi(ink.render_to_string(node, **kw))


def _styled(node, **kw):
    return ink.render_to_string(node, styled=True, **kw)


def test_exports():
    assert "Image" in ink.__all__ and hasattr(ink, "Image")


def test_two_rows_pair_into_one_text_row():
    # A 2x2 grid is two image rows -> one text row of two '▀' cells.
    out = _plain(lambda: Image([[R, G], [B, W]]))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 1
    assert rows[0].count(UPPER) == 2


def test_top_pixel_is_fg_bottom_is_bg():
    raw = _styled(lambda: Image([[R], [B]]))
    assert "38;2;255;0;0" in raw   # top red -> foreground
    assert "48;2;0;0;255" in raw   # bottom blue -> background


def test_four_image_rows_make_two_text_rows():
    grid = [[R], [G], [B], [W]]
    out = _plain(lambda: Image(grid))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 2


def test_odd_trailing_row_renders_top_pixel():
    # 3 rows: last (odd) pairs against a blank -> its pixel shows as fg, no bg.
    raw = _styled(lambda: Image([[R], [G], [B]]))
    assert "38;2;0;0;255" in raw  # the lone blue bottom-most pixel is drawn


def test_resize_downscales_grid():
    solid = [[R] * 4 for _ in range(4)]
    out = _plain(lambda: Image(solid, width=2, height=2))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 1                      # 2 image rows -> 1 text row
    assert rows[0].count(UPPER) == 2           # width 2 -> 2 cells


def test_resize_width_only_keeps_height():
    grid = [[R, R, R, R], [G, G, G, G], [B, B, B, B], [W, W, W, W]]
    out = _plain(lambda: Image(grid, width=2))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 2                      # 4 image rows unchanged -> 2 text rows
    assert rows[0].count(UPPER) == 2


def test_none_pixel_is_blank_no_crash():
    out = _plain(lambda: Image([[None, R]]))
    # One text row; the None half is blank, the red half renders.
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 1
    assert "255;0;0" in _styled(lambda: Image([[None, R]]))


def test_empty_grid_renders_nothing():
    assert _plain(lambda: Image([])).strip() == ""
    assert _plain(lambda: Image([[], []])).strip() == ""


def test_ragged_rows_do_not_crash():
    out = _plain(lambda: Image([[R, G, B], [W]]))
    rows = [ln for ln in out.splitlines() if ln.strip()]
    assert len(rows) == 1
    assert rows[0].count(UPPER) >= 1


def test_color_values_clamped():
    # Out-of-range channels clamp to 0..255 rather than crashing.
    raw = _styled(lambda: Image([[(300, -5, 128)], [(0, 0, 0)]]))
    assert "38;2;255;0;128" in raw


def test_styled_emits_ansi():
    raw = _styled(lambda: Image([[R], [B]]))
    assert "\x1b[" in raw
