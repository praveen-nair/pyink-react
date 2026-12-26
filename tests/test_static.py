"""Tests for Static: items printed once, permanently, above the live region."""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Box, Static, Text, use_input, use_state
from pyink_react.input_reader import EVENT_INPUT
from pyink_react.painter import AlternatePainter, InlinePainter
from pyink_react.style import strip_ansi


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def test_static_items_printed_once_each():
    def App():
        logs, set_logs = use_state(["started"])
        use_input(lambda i, k: set_logs(lambda L: L + [f"event {len(L)}"]) if i == "a" else None)
        return Box(
            Static(logs, lambda item, idx: Text(f"[log] {item}")),
            Text(f"live: {len(logs)}"),
            flex_direction="column",
        )

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("a")
    loop._dispatch_input("a")
    inst.unmount()

    clean = strip_ansi(buf.getvalue())
    assert clean.count("[log] started") == 1
    assert clean.count("[log] event 1") == 1
    assert clean.count("[log] event 2") == 1
    # Items appear in order.
    assert clean.index("started") < clean.index("event 1") < clean.index("event 2")


def test_static_items_appear_before_live_line_each_time():
    # The live line is redrawn; a newly promoted static line precedes the live
    # line that follows it.
    def App():
        logs, set_logs = use_state([])
        use_input(lambda i, k: set_logs(lambda L: L + [len(L)]) if i == "a" else None)
        return Box(
            Static(logs, lambda item, idx: Text(f"item-{item}")),
            Text("STATUS"),
            flex_direction="column",
        )

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("a")  # promotes item-0
    inst.unmount()
    clean = strip_ansi(buf.getvalue())
    assert "item-0" in clean
    assert "STATUS" in clean
    # item-0 is written above, so it comes before the final STATUS redraw.
    assert clean.index("item-0") < clean.rindex("STATUS")


def test_static_not_duplicated_on_unrelated_rerender():
    # A re-render that does NOT add items must not reprint existing ones.
    def App():
        logs, _ = use_state(["only"])
        tick, set_tick = use_state(0)
        use_input(lambda i, k: set_tick(lambda t: t + 1) if i == "t" else None)
        return Box(
            Static(logs, lambda item, idx: Text(f"L:{item}")),
            Text(f"tick {tick}"),
            flex_direction="column",
        )

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("t")
    loop._dispatch_input("t")
    inst.unmount()
    clean = strip_ansi(buf.getvalue())
    assert clean.count("L:only") == 1  # printed once despite 3 renders


def test_painter_promotes_static_flags():
    assert InlinePainter.promotes_static is True
    assert AlternatePainter.promotes_static is False


def test_write_above_noop_on_empty():
    buf = FakeTTY()
    p = InlinePainter(buf)
    p.start()
    p.paint("live")
    before = buf.getvalue()
    p.write_above("")  # empty -> no write
    assert buf.getvalue() == before
