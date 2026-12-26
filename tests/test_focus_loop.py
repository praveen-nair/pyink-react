"""Integration tests: focus through the live render loop.

Headless (StringIO output, input injected via the scheduler queue). Tab and
Shift-Tab move focus; use_focus reflects it; use_focus_manager drives it.
"""

from __future__ import annotations

import io
import threading

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_focus, use_focus_manager, use_input
from pyink_react.input_reader import EVENT_INPUT


def _loop_of(instance):
    return instance.unmount.__self__


def _run_with_keys(app, keys, settle=0.06):
    buf = io.StringIO()
    inst = ink.render(app, output=buf)
    loop = _loop_of(inst)
    for k in keys:
        loop.scheduler.post((EVENT_INPUT, k))
    threading.Timer(settle, inst.unmount).start()
    inst.wait_until_exit()
    return loop


def test_tab_moves_focus_forward():
    focused_log: list[str | None] = []

    def App():
        a = use_focus(id="a")
        b = use_focus(id="b")
        c = use_focus(id="c")
        use_input(lambda i, k: None)  # keep loop alive with a handler
        # Record which is focused this render.
        focused_log.append(
            "a" if a["is_focused"] else "b" if b["is_focused"] else "c" if c["is_focused"] else None
        )
        return Box(Text("x"))

    loop = _run_with_keys(App, ["\t", "\t"])  # Tab twice
    assert loop.focus_manager.focused_id == "c"
    # First render focused a; after two tabs, c.
    assert focused_log[0] == "a"
    assert focused_log[-1] == "c"


def test_shift_tab_moves_focus_backward():
    def App():
        use_focus(id="a")
        use_focus(id="b")
        use_focus(id="c")
        use_input(lambda i, k: None)
        return Box(Text("x"))

    loop = _run_with_keys(App, ["\x1b[Z"])  # Shift-Tab -> wrap to c
    assert loop.focus_manager.focused_id == "c"


def test_tab_wraps_around():
    def App():
        use_focus(id="a")
        use_focus(id="b")
        use_input(lambda i, k: None)
        return Box(Text("x"))

    loop = _run_with_keys(App, ["\t", "\t"])  # a -> b -> a
    assert loop.focus_manager.focused_id == "a"


def test_focus_manager_focus_jumps():
    def App():
        use_focus(id="a")
        use_focus(id="b")
        use_focus(id="c")
        fm = use_focus_manager()
        use_input(lambda i, k: fm.focus("c") if i == "3" else None)
        return Box(Text("x"))

    loop = _run_with_keys(App, ["3"])
    assert loop.focus_manager.focused_id == "c"


def test_tab_is_consumed_not_passed_to_handler():
    seen: list[str] = []

    def App():
        use_focus(id="a")
        use_focus(id="b")
        use_input(lambda i, k: seen.append("tab" if k.tab else i))
        return Box(Text("x"))

    _run_with_keys(App, ["\t", "z"])
    # Tab was consumed by focus traversal; only 'z' reaches the handler.
    assert "tab" not in seen
    assert "z" in seen


def test_single_focusable_tab_not_consumed():
    # With only one focusable, Tab is not a focus move, so a handler sees it.
    seen: list[str] = []

    def App():
        use_focus(id="only")
        use_input(lambda i, k: seen.append("tab" if k.tab else i))
        return Box(Text("x"))

    _run_with_keys(App, ["\t"])
    assert "tab" in seen


def test_is_focused_reflected_in_output():
    # The focused field renders differently; assert the frame shows it.
    def App():
        a = use_focus(id="a")
        b = use_focus(id="b")
        use_input(lambda i, k: None)
        return Box(
            Text("A*" if a["is_focused"] else "A"),
            Text("B*" if b["is_focused"] else "B"),
            flex_direction="column",
        )

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop.scheduler.post((EVENT_INPUT, "\t"))  # focus b
    threading.Timer(0.06, inst.unmount).start()
    inst.wait_until_exit()
    out = buf.getvalue()
    # Final frame should have B focused (B*), not A.
    assert "B*" in out
