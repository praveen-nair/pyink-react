"""Tests for the use_clickable hook (the pyink-react mouse-behaviour hook).

These exercise the hook directly through a minimal component so its contract is
covered independently of Button: press-inside fires, press-outside does not,
release fires, hover enter/leave fires once each, and disabled is inert.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Box, Text, enable_mouse, use_state
from pyink_react.widgets import use_clickable


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def _clickable_app(log, *, disabled=False):
    def App():
        zone_id, _ = use_state(lambda: "clk:1")

        def bump(key):
            log[key] = log.get(key, 0) + 1

        rect, hovered = use_clickable(
            zone_id,
            on_press=lambda: bump("press"),
            on_release=lambda: bump("release"),
            on_hover=lambda entering: log.setdefault("hover", []).append(entering),
            disabled=disabled,
        )
        box = Box(Text(("on" if hovered else "off") + " button"))
        return box.with_props(_zone_id=zone_id)

    return App


def _zone(loop):
    zids = [z for z in loop._last_zones if str(z).startswith("clk:")]
    assert zids, loop._last_zones
    return loop.zone_rect(zids[0])


def test_clickable_press_inside_fires_outside_does_not():
    enable_mouse()
    log = {}
    inst = ink.render(_clickable_app(log), output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = _zone(loop)
    cx, cy = x + w // 2 + 1, y + h // 2 + 1  # 1-based center
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")
    assert log.get("press") == 1
    # far outside the zone
    loop._dispatch_input("\x1b[<0;200;200M")
    assert log.get("press") == 1
    inst.unmount()


def test_clickable_release_fires():
    enable_mouse()
    log = {}
    inst = ink.render(_clickable_app(log), output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = _zone(loop)
    cx, cy = x + w // 2 + 1, y + h // 2 + 1
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}m")
    assert log.get("release") == 1
    inst.unmount()


def test_clickable_hover_enter_and_leave_fire_once_each():
    enable_mouse()
    log = {}
    inst = ink.render(_clickable_app(log), output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = _zone(loop)
    cx, cy = x + w // 2 + 1, y + h // 2 + 1
    # move in (bare-move SGR, code 35)
    loop._dispatch_input(f"\x1b[<35;{cx};{cy}M")
    # a second move while still inside must NOT re-fire enter
    loop._dispatch_input(f"\x1b[<35;{cx};{cy}M")
    # move away
    loop._dispatch_input("\x1b[<35;200;200M")
    assert log.get("hover") == [True, False]
    inst.unmount()


def test_clickable_disabled_is_inert():
    enable_mouse()
    log = {}
    inst = ink.render(_clickable_app(log, disabled=True), output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = _zone(loop)
    cx, cy = x + w // 2 + 1, y + h // 2 + 1
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}m")
    loop._dispatch_input(f"\x1b[<35;{cx};{cy}M")
    assert log == {}
    inst.unmount()
