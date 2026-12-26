"""Regression tests for keyboard edge cases: Shift-Tab and Ctrl+C.

- Shift-Tab must traverse focus BACKWARD (opposite of Tab). On Windows the
  reader must map the BackTab scan code to the VT sequence the parser knows.
- Ctrl+C (which on Windows arrives as a SIGINT -> KeyboardInterrupt on the main
  thread, not as a keystroke) must exit the loop cleanly, not dump a traceback.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Box, Text
from pyink_react.focus import FocusManager
from pyink_react.input_reader import _WINDOWS_SCANCODES
from pyink_react.key_parser import parse


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _App():
    return Box(Text("running"))


# --------------------------------------------------------------------------
# Shift-Tab
# --------------------------------------------------------------------------

def test_windows_backtab_scancode_maps_to_shift_tab():
    # The BackTab scan code (\x0f after a \x00 prefix) must become ESC[Z.
    assert "\x0f" in _WINDOWS_SCANCODES
    seq = _WINDOWS_SCANCODES["\x0f"]
    (_, key), = parse(seq)
    assert key.tab and key.shift


def test_plain_tab_is_not_shifted():
    (_, key), = parse("\t")
    assert key.tab and not key.shift


def test_shift_tab_traverses_backward():
    fm = FocusManager()
    fm.begin_render()
    for fid in ("a", "b", "c"):
        fm.register(auto_focus=False, id=fid)
    fm.commit_render()
    assert fm.focused_id == "a"
    fm.focus_next()
    assert fm.focused_id == "b"
    fm.focus_previous()  # shift-tab
    assert fm.focused_id == "a"
    fm.focus_previous()  # wraps backward
    assert fm.focused_id == "c"


def test_dispatch_tab_vs_shift_tab_opposite_directions():
    # Drive the live loop: Tab forward, Shift-Tab (ESC[Z) backward.
    seen = []

    def Field(fid):
        focused = ink.use_focus(id=fid)["is_focused"]
        if focused:
            seen.append(fid)
        return Text(fid)

    def App():
        return Box(Field("a"), Field("b"), Field("c"), flex_direction="column")

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = inst.unmount.__self__
    loop._dispatch_input("\t")       # -> b
    loop._dispatch_input("\t")       # -> c
    loop._dispatch_input("\x1b[Z")   # shift-tab -> b
    inst.unmount()
    # The last focused id recorded before shift-tab's render should be b.
    assert seen[-1] == "b"


# --------------------------------------------------------------------------
# Ctrl+C / KeyboardInterrupt
# --------------------------------------------------------------------------

def test_keyboard_interrupt_exits_cleanly():
    buf = FakeTTY()
    inst = ink.render(_App, output=buf)
    loop = inst.unmount.__self__
    orig = loop.scheduler.wait_event
    calls = {"n": 0}

    def fake_wait(timeout):
        calls["n"] += 1
        if calls["n"] == 1:
            raise KeyboardInterrupt
        return orig(timeout)

    loop.scheduler.wait_event = fake_wait
    loop.wait_until_exit()  # must NOT raise
    assert loop._exited.is_set()


def test_keyboard_interrupt_reraises_when_disabled():
    buf = FakeTTY()
    inst = ink.render(_App, output=buf, exit_on_ctrl_c=False)
    loop = inst.unmount.__self__
    orig = loop.scheduler.wait_event

    def fake_wait(timeout):
        raise KeyboardInterrupt

    loop.scheduler.wait_event = fake_wait
    try:
        loop.wait_until_exit()
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("expected KeyboardInterrupt to propagate")
    assert loop._exited.is_set()
