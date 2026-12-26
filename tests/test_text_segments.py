"""Tests for per-segment (nested) Text styling.

A Text can contain child Text elements with their own styles; each segment
must keep its own ANSI styling instead of being flattened under the parent.
"""

from __future__ import annotations

import re

from pyink_react import Text
from pyink_react.layout import layout
from pyink_react.style import strip_ansi

_SGR = re.compile(r"\x1b\[[0-9;]*m")


def _line(el):
    return layout(el, 80).lines[0]


def test_nested_segments_each_styled():
    el = Text(Text("A", color="green"), Text("B", color="red"), "C")
    line = _line(el)
    # Visible text is the concatenation, undisturbed.
    assert strip_ansi(line) == "ABC"
    # Multiple distinct SGR sequences => per-segment styling, not flattened.
    assert len(_SGR.findall(line)) >= 2


def test_inverse_cursor_cell_only():
    el = Text("ab", Text("c", inverse=True), "de")
    line = _line(el)
    assert strip_ansi(line) == "abcde"
    # The reverse attribute (7) appears for the single highlighted cell.
    assert "7m" in line or ";7" in line


def test_style_inheritance_merges():
    # A child inherits the parent's color and adds bold.
    el = Text(Text("x", bold=True), color="green")
    line = _line(el)
    assert strip_ansi(line) == "x"
    # Both green (32) and bold (1) should be present.
    codes = "".join(_SGR.findall(line))
    assert "32" in codes
    assert "1" in codes


def test_single_style_fast_path_unchanged():
    # A plain Text still wraps as before (regression guard). Note: the wrapper
    # keeps whitespace, so the space between words becomes its own line — this
    # is pre-existing wrap_text behaviour, asserted here to catch a change.
    el = Text("hello world")
    s = layout(el, 5)
    assert [strip_ansi(l).rstrip() for l in s.lines] == ["hello", "", "world"]


def test_multiline_via_newline_child():
    from pyink_react import Newline
    el = Text("a", Newline(), "b")
    s = layout(el, 80)
    assert [strip_ansi(l).rstrip() for l in s.lines] == ["a", "b"]
