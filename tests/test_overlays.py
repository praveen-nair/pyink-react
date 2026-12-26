"""Tests for the overlay primitive and the Toast / Dialog / CommandPalette widgets.

Headless: render through a FakeTTY and drive the loop via _dispatch_input, the
same path the real reader uses. Frame assertions strip ANSI first.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Box, Text, enable_mouse, use_input, use_overlay
from pyink_react.overlay import composite, _overlay_line_onto, _split_cells
from pyink_react.style import strip_ansi, visible_width
from pyink_react.layout import Surface
from pyink_react.widgets import use_command_palette, use_dialog, use_toast


class FakeTTY(io.StringIO):
    def isatty(self) -> bool:
        return True

    def fileno(self):  # noqa: ANN201
        raise io.UnsupportedOperation


def _loop_of(inst):  # noqa: ANN001
    return inst.unmount.__self__


def _frame(loop) -> str:  # noqa: ANN001
    return strip_ansi(loop._last_frame)


def _click_zone(loop, zid):  # noqa: ANN001
    x, y, w, h = loop._last_zones[zid][:4]
    cx, cy = x + w // 2, y + h // 2
    loop._dispatch_input(f"\x1b[<0;{cx + 1};{cy + 1}M")
    loop._dispatch_input(f"\x1b[<0;{cx + 1};{cy + 1}m")


# --------------------------------------------------------------------------
# Compositor
# --------------------------------------------------------------------------

def test_split_cells_preserves_styling_and_width():
    line = "\x1b[32mhi\x1b[0m there"
    cells = _split_cells(line)
    assert strip_ansi("".join(cells)) == "hi there"
    assert len(cells) == visible_width(line) == 8


def test_overlay_line_replaces_visible_span():
    merged = _overlay_line_onto("abcdefghij", "\x1b[41mXYZ\x1b[0m", 3, 10)
    assert strip_ansi(merged) == "abcXYZghij"
    assert visible_width(merged) == 10


def test_composite_centers_and_keeps_uniform_width():
    base = Surface(["." * 20 for _ in range(6)], 20, 6)
    ov = Surface(["+----+", "|hi  |", "+----+"], 6, 3)
    out = composite(base, ov, position="center")
    assert {visible_width(l) for l in out.lines} == {20}
    assert "+----+" in strip_ansi(out.lines[1])


def test_composite_grows_base_when_overlay_exceeds_bottom():
    base = Surface(["." * 10 for _ in range(2)], 10, 2)
    ov = Surface(["box", "box", "box", "box"], 3, 4)
    out = composite(base, ov, position="bottom-right")
    assert out.height >= 4  # base grew to fit the taller overlay


# --------------------------------------------------------------------------
# Overlay primitive
# --------------------------------------------------------------------------

def test_use_overlay_opens_composites_and_closes():
    state = {"ov": None, "oid": None}

    def App():
        ov = use_overlay()
        state["ov"] = ov
        return Box(Text("base"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    oid = state["ov"].open(
        lambda: Box(Text("FLOAT"), border_style="round"), position="center"
    )
    state["oid"] = oid
    assert "FLOAT" in _frame(loop)
    state["ov"].close(oid)
    assert "FLOAT" not in _frame(loop)
    assert not loop._overlays
    inst.unmount()


def test_modal_overlay_blocks_base_input():
    seen = {"base": [], "modal": []}

    def App():
        ov = use_overlay()
        use_input(lambda ch, key: seen["base"].append(ch))
        if "oid" not in seen:
            def modal():
                use_input(lambda ch, key: seen["modal"].append(ch))
                return Box(Text("MODAL"), border_style="round")

            seen["oid"] = ov.open(modal, modal=True)
        return Box(Text("base"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("x")
    assert seen["modal"] == ["x"]
    assert seen["base"] == []  # modal blocked the base
    inst.unmount()


# --------------------------------------------------------------------------
# Toast
# --------------------------------------------------------------------------

def test_toast_show_stacks_and_dismiss_removes_one():
    st = {"t": None, "ids": []}

    def App():
        toast = use_toast(position="bottom-right")
        if st["t"] is None:
            st["t"] = toast
            st["ids"].append(toast.show("Saved", variant="success", duration=None))
            st["ids"].append(toast.show("Warn", variant="warning", duration=None))
        return Box(Text("x"), width=40, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    f = _frame(loop)
    assert "Saved" in f and "Warn" in f
    assert st["ids"][0] != st["ids"][1]  # distinct ids (regression: id reuse)
    st["t"].dismiss(st["ids"][0])
    f2 = _frame(loop)
    assert "Saved" not in f2 and "Warn" in f2
    inst.unmount()


def test_toast_auto_dismiss_timer(monkeypatch=None):
    # duration triggers a set_timeout; dismiss it manually to prove the path.
    st = {"t": None, "id": None}

    def App():
        toast = use_toast()
        if st["t"] is None:
            st["t"] = toast
            st["id"] = toast.show("Bye", duration=0.01)
        return Box(Text("x"), width=20, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "Bye" in _frame(loop)
    # fire the scheduled timeout directly
    import time

    time.sleep(0.02)
    loop.scheduler.run_due()
    assert "Bye" not in _frame(loop)
    inst.unmount()


# --------------------------------------------------------------------------
# Dialog
# --------------------------------------------------------------------------

def test_dialog_confirm_enter_returns_default_true():
    results = []
    st = {"opened": False}

    def App():
        d = use_dialog()
        if not st["opened"]:
            st["opened"] = True
            d.confirm("Proceed?", on_result=lambda ok: results.append(ok))
        return Box(Text("x"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "Proceed?" in _frame(loop)
    loop._dispatch_input("\r")  # Enter on default (OK)
    assert results == [True]
    assert not loop._overlays  # dialog closed on result
    inst.unmount()


def test_dialog_left_arrow_then_enter_selects_cancel():
    results = []
    st = {"opened": False}

    def App():
        d = use_dialog()
        if not st["opened"]:
            st["opened"] = True
            d.confirm("Delete?", on_result=lambda ok: results.append(ok))
        return Box(Text("x"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[D")  # Left -> Cancel
    loop._dispatch_input("\r")
    assert results == [False]
    inst.unmount()


def test_dialog_escape_cancels():
    results = []
    st = {"opened": False}

    def App():
        d = use_dialog()
        if not st["opened"]:
            st["opened"] = True
            d.confirm("Q?", on_result=lambda ok: results.append(ok))
        return Box(Text("x"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b")  # Esc -> cancel button (False)
    assert results == [False]
    inst.unmount()


def test_dialog_button_mouse_click():
    enable_mouse()
    results = []
    st = {"opened": False}

    def App():
        d = use_dialog()
        if not st["opened"]:
            st["opened"] = True
            d.confirm("Go?", on_result=lambda ok: results.append(ok))
        return Box(Text("x"), width=30, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    zones = [k for k in loop._last_zones if str(k).startswith("clickable")]
    # rightmost zone is OK
    ok = max(zones, key=lambda k: loop._last_zones[k][0])
    _click_zone(loop, ok)
    assert results == [True]
    inst.unmount()


# --------------------------------------------------------------------------
# CommandPalette
# --------------------------------------------------------------------------

def test_command_palette_open_filter_and_run():
    ran = []

    def App():
        pal = use_command_palette([
            {"title": "New file", "action": lambda: ran.append("new")},
            {"title": "Open file", "action": lambda: ran.append("open")},
            {"title": "Save all", "action": lambda: ran.append("saveall")},
        ])
        use_input(lambda ch, key: ch == "/" and pal.open())
        return Box(Text("x"), width=52, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("/")
    assert "New file" in _frame(loop) and "Save all" in _frame(loop)
    loop._dispatch_input("s")
    loop._dispatch_input("a")
    f = _frame(loop)
    assert "Save all" in f and "New file" not in f  # filtered
    loop._dispatch_input("\r")  # run highlighted
    assert ran == ["saveall"]
    assert not loop._overlays  # palette closed after choosing
    inst.unmount()


def test_command_palette_escape_closes_without_running():
    ran = []

    def App():
        pal = use_command_palette([
            {"title": "Quit", "action": lambda: ran.append("quit")},
        ])
        use_input(lambda ch, key: ch == "/" and pal.open())
        return Box(Text("x"), width=40, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("/")
    assert "Quit" in _frame(loop)
    loop._dispatch_input("\x1b")  # Esc
    assert not loop._overlays
    assert ran == []
    inst.unmount()


def test_command_palette_arrow_navigates_then_runs_second():
    ran = []

    def App():
        pal = use_command_palette([
            {"title": "First", "action": lambda: ran.append("first")},
            {"title": "Second", "action": lambda: ran.append("second")},
        ])
        use_input(lambda ch, key: ch == "/" and pal.open())
        return Box(Text("x"), width=40, border_style="round")

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("/")
    loop._dispatch_input("\x1b[B")  # Down -> Second
    loop._dispatch_input("\r")
    assert ran == ["second"]
    inst.unmount()
