"""Tests for freezing the parent (base) tree while an overlay is open.

An overlay opened with ``inert_parent=True`` must suppress BOTH the base tree's
keyboard and mouse handlers, so a background Button can be neither activated by
a key nor clicked. A plain ``modal`` overlay suppresses keyboard only (its
established behavior); with no flag the base tree stays fully live.

Driven through a real render loop (FakeTTY) so the handler-aggregation paths and
an end-to-end key/click both exercise the gate.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Box, Button, Text


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


ENTER = "\r"


def _mount():
    clicks = {"n": 0}

    def App():
        return Box(
            Button(label="bg", auto_focus=True, on_click=lambda: clicks.__setitem__("n", clicks["n"] + 1)),
            flex_direction="column",
        )

    ink.enable_mouse()
    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    return inst, loop, clicks


def _overlay_entry(**kw):
    # A minimal overlay: a plain bordered Text. Flags (modal / inert_parent)
    # come from kw.
    entry = {"render": lambda: Box(Text("dialog"), border_style="round")}
    entry.update(kw)
    return entry


def _click_button(loop):
    # Dispatch a left press+release at the center of the background button zone.
    rect = None
    for zid, r in loop._last_zones.items():
        rect = r[:4]
        break
    assert rect is not None, "no zone recorded for the button"
    x, y, w, h = rect
    cx, cy = x + w // 2 + 1, y + h // 2 + 1
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}m")


def test_no_overlay_base_is_live():
    inst, loop, clicks = _mount()
    try:
        assert not loop.has_modal_overlay()
        assert not loop.has_inert_parent_overlay()
        # Both aggregations include the base button.
        assert len(loop._active_input_handlers_tree()) >= 1
        assert len(loop._active_mouse_handlers_tree()) >= 1
        loop._dispatch_input(ENTER)   # activates focused button
        assert clicks["n"] == 1
        _click_button(loop)
        assert clicks["n"] == 2
    finally:
        inst.unmount()


def test_modal_blocks_keyboard_and_mouse():
    inst, loop, clicks = _mount()
    try:
        loop.open_overlay(_overlay_entry(modal=True))
        assert loop.has_modal_overlay()
        # The parent is fully inactive: neither a key nor a background click
        # reaches it (modal makes the parent inactive, mouse included).
        loop._dispatch_input(ENTER)
        assert clicks["n"] == 0
        assert loop._active_mouse_handlers_tree() == []
        _click_button(loop)
        assert clicks["n"] == 0
    finally:
        inst.unmount()


def test_inert_parent_blocks_keyboard_and_mouse():
    inst, loop, clicks = _mount()
    try:
        loop.open_overlay(_overlay_entry(inert_parent=True))
        assert loop.has_inert_parent_overlay()
        # Base tree is frozen: no keyboard, no mouse.
        loop._dispatch_input(ENTER)
        assert clicks["n"] == 0
        assert loop._active_mouse_handlers_tree() == []
        _click_button(loop)
        assert clicks["n"] == 0
    finally:
        inst.unmount()


def test_closing_inert_overlay_restores_base():
    inst, loop, clicks = _mount()
    try:
        oid = loop.open_overlay(_overlay_entry(inert_parent=True))
        _click_button(loop)
        assert clicks["n"] == 0
        loop.close_overlay(oid)
        assert not loop.has_inert_parent_overlay()
        # Base tree live again.
        assert len(loop._active_mouse_handlers_tree()) >= 1
        loop._dispatch_input(ENTER)
        assert clicks["n"] == 1
        _click_button(loop)
        assert clicks["n"] == 2
    finally:
        inst.unmount()


def test_inert_parent_flag_defaults_off():
    inst, loop, clicks = _mount()
    try:
        loop.open_overlay(_overlay_entry())  # no flags
        assert not loop.has_inert_parent_overlay()
        assert not loop.has_modal_overlay()
        _click_button(loop)
        assert clicks["n"] == 1
    finally:
        inst.unmount()
