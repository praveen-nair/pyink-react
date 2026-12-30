"""Tests for the Collapsible (accordion) widget.

Static-degrade tests go through render_to_string; interactive tests drive a live
render via a FakeTTY and the loop's input dispatcher (the same harness the other
interactive widgets use).
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Collapsible, Text
from pyink_react.style import strip_ansi

UP = "\x1b[A"
DOWN = "\x1b[B"
ENTER = "\r"
SPACE = " "


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation()


def _sections():
    return [
        {"title": "Overview", "body": Text("summary-body"), "expanded": True},
        {"title": "Details", "body": Text("detail-body")},
        {"title": "Lazy", "body": lambda: Text("lazy-body")},
    ]


def _live(App):
    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    return inst, loop


def _frame(loop):
    return strip_ansi(loop._last_frame)


# --- static --------------------------------------------------------------

def test_exports():
    assert "Collapsible" in ink.__all__ and hasattr(ink, "Collapsible")


def test_static_honours_initial_expanded():
    out = strip_ansi(ink.render_to_string(lambda: Collapsible(sections=_sections())))
    assert "summary-body" in out      # expanded section shows its body
    assert "detail-body" not in out   # collapsed section hides its body
    assert "lazy-body" not in out


def test_static_shows_carets():
    out = strip_ansi(ink.render_to_string(lambda: Collapsible(sections=_sections())))
    assert "\u25be" in out  # ▾ open
    assert "\u25b8" in out  # ▸ closed
    assert "Overview" in out and "Details" in out


def test_static_all_titles_present():
    out = strip_ansi(ink.render_to_string(lambda: Collapsible(sections=_sections())))
    for t in ("Overview", "Details", "Lazy"):
        assert t in out


def test_empty_renders_nothing():
    assert strip_ansi(ink.render_to_string(lambda: Collapsible(sections=[]))).strip() == ""


def test_tuple_sections_accepted():
    out = strip_ansi(ink.render_to_string(
        lambda: Collapsible(sections=[("Title", Text("tup-body"))])))
    assert "Title" in out
    assert "tup-body" not in out  # default collapsed


# --- live / interactive --------------------------------------------------

def test_live_initial_expanded_shows_body():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        assert "summary-body" in _frame(loop)
    finally:
        inst.unmount()


def test_enter_toggles_highlighted_section():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        loop._dispatch_input(DOWN)   # move to Details
        loop._dispatch_input(ENTER)  # open it
        assert "detail-body" in _frame(loop)
        loop._dispatch_input(ENTER)  # close it again
        assert "detail-body" not in _frame(loop)
    finally:
        inst.unmount()


def test_space_also_toggles():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        loop._dispatch_input(DOWN)
        loop._dispatch_input(SPACE)
        assert "detail-body" in _frame(loop)
    finally:
        inst.unmount()


def test_lazy_body_built_only_when_open():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        assert "lazy-body" not in _frame(loop)   # not built while closed
        loop._dispatch_input(DOWN)
        loop._dispatch_input(DOWN)               # move to Lazy
        loop._dispatch_input(ENTER)
        assert "lazy-body" in _frame(loop)
    finally:
        inst.unmount()


def test_highlight_wraps_up_from_first():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        loop._dispatch_input(UP)     # wrap from Overview to Lazy
        loop._dispatch_input(ENTER)  # open Lazy
        assert "lazy-body" in _frame(loop)
    finally:
        inst.unmount()


def test_accordion_closes_others_on_open():
    inst, loop = _live(lambda: Collapsible(sections=_sections(), accordion=True))
    try:
        assert "summary-body" in _frame(loop)  # Overview open at start
        loop._dispatch_input(DOWN)             # to Details
        loop._dispatch_input(ENTER)            # open Details
        out = _frame(loop)
        assert "detail-body" in out            # Details now open
        assert "summary-body" not in out       # Overview auto-closed
    finally:
        inst.unmount()


def test_non_accordion_allows_multiple_open():
    inst, loop = _live(lambda: Collapsible(sections=_sections()))
    try:
        loop._dispatch_input(DOWN)
        loop._dispatch_input(ENTER)  # open Details (Overview stays open)
        out = _frame(loop)
        assert "summary-body" in out
        assert "detail-body" in out
    finally:
        inst.unmount()


def test_on_toggle_fires_with_title_and_state():
    events = []
    inst, loop = _live(lambda: Collapsible(
        sections=_sections(), on_toggle=lambda t, o: events.append((t, o))))
    try:
        loop._dispatch_input(DOWN)
        loop._dispatch_input(ENTER)
        assert events[-1] == ("Details", True)
        loop._dispatch_input(ENTER)
        assert events[-1] == ("Details", False)
    finally:
        inst.unmount()


def test_focus_false_ignores_input():
    inst, loop = _live(lambda: Collapsible(sections=_sections(), focus=False))
    try:
        loop._dispatch_input(DOWN)
        loop._dispatch_input(ENTER)
        # Details stays closed because input is gated off.
        assert "detail-body" not in _frame(loop)
    finally:
        inst.unmount()
