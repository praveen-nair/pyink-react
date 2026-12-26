"""M1 tests: the live loop, use_state, use_effect and the InlinePainter.

These render into an in-memory stream (not a real TTY), so the painter writes
plain frames without cursor-hide codes. We assert on what lands in the buffer
and on the public Instance contract.
"""

from __future__ import annotations

import io

import pytest

import pyink_react as ink
from pyink_react import Box, Text, use_effect, use_state


def _strip_ansi(s: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)


def test_render_returns_instance_with_contract():
    buf = io.StringIO()
    inst = ink.render(Text("hi"), output=buf)
    for attr in ("rerender", "unmount", "wait_until_exit", "clear"):
        assert callable(getattr(inst, attr)), attr
    inst.unmount()


def test_render_element_paints_once():
    buf = io.StringIO()
    inst = ink.render(Text("hello"), output=buf)
    assert "hello" in _strip_ansi(buf.getvalue())
    inst.unmount()


def test_use_state_initial_value_renders():
    def App():
        count, _set = use_state(7)
        return Text(f"count={count}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    assert "count=7" in _strip_ansi(buf.getvalue())
    inst.unmount()


def test_use_state_update_repaints():
    captured: dict[str, object] = {}

    def App():
        count, set_count = use_state(0)
        captured["set"] = set_count
        return Text(f"count={count}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    captured["set"](5)  # type: ignore[operator]
    out = _strip_ansi(buf.getvalue())
    assert "count=0" in out  # first frame
    assert "count=5" in out  # repaint after update
    inst.unmount()


def test_use_state_functional_update():
    captured: dict[str, object] = {}

    def App():
        count, set_count = use_state(10)
        captured["set"] = set_count
        return Text(f"n={count}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    captured["set"](lambda c: c + 1)  # type: ignore[operator]
    assert "n=11" in _strip_ansi(buf.getvalue())
    inst.unmount()


def test_use_state_noop_update_does_not_repaint():
    calls = {"n": 0}
    captured: dict[str, object] = {}

    def App():
        calls["n"] += 1
        value, set_value = use_state(3)
        captured["set"] = set_value
        return Text(str(value))

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    renders_after_mount = calls["n"]
    captured["set"](3)  # same value -> bail out  # type: ignore[operator]
    assert calls["n"] == renders_after_mount  # no extra render
    inst.unmount()


def test_use_effect_runs_once_with_empty_deps():
    runs = {"n": 0}

    def App():
        count, set_count = use_state(0)

        def eff():
            runs["n"] += 1
            return None

        use_effect(eff, [])
        return Text(f"c={count}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    assert runs["n"] == 1
    inst.unmount()


def test_use_effect_cleanup_runs_on_unmount():
    events: list[str] = []

    def App():
        def eff():
            events.append("setup")
            return lambda: events.append("cleanup")

        use_effect(eff, [])
        return Text("x")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    assert events == ["setup"]
    inst.unmount()
    assert events == ["setup", "cleanup"]


def test_too_many_rerenders_is_caught():
    def App():
        count, set_count = use_state(0)
        # No deps + unconditional setState = infinite loop; loop must bail.
        use_effect(lambda: set_count(lambda c: c + 1), None)
        return Text(str(count))

    buf = io.StringIO()
    with pytest.raises(RuntimeError, match="Too many"):
        inst = ink.render(App, output=buf)
        inst.wait_until_exit()


def test_rerender_with_new_props():
    def Greeting(name="world"):
        return Text(f"hi {name}")

    buf = io.StringIO()
    inst = ink.render(Greeting, output=buf, name="a")
    inst.rerender(name="b")
    out = _strip_ansi(buf.getvalue())
    assert "hi a" in out and "hi b" in out
    inst.unmount()


def test_box_with_state_lays_out():
    captured: dict[str, object] = {}

    def App():
        n, set_n = use_state(1)
        captured["set"] = set_n
        return Box(Text(f"[{n}]"), border_style="round")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    captured["set"](2)  # type: ignore[operator]
    out = _strip_ansi(buf.getvalue())
    assert "[1]" in out and "[2]" in out
    assert "╭" in out  # border rendered
    inst.unmount()


class _TTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):  # painter checks isatty; size falls back to 80x24
        raise io.UnsupportedOperation


def test_inline_painter_resize_clears_instead_of_rewinding():
    # On SHRINK, prior wide lines reflow, so cursor-up rewind math is wrong.
    # on_resize(shrank=True) must make the next paint clear the screen fully
    # (ESC[H ESC[2J) and NOT emit a cursor-up rewind.
    from pyink_react.painter import InlinePainter

    p = InlinePainter(_TTY())
    p.start()
    p.paint("AAAA\nBBBB")
    mark = p.stream.tell()
    p.on_resize(shrank=True)
    p.paint("CC\nDD")
    after = p.stream.getvalue()[mark:]
    assert "\x1b[H" in after and "\x1b[2J" in after  # full clear
    assert "\x1b[1A" not in after  # no cursor-up rewind
    assert "CC\nDD" in after


def test_inline_painter_grow_rewinds_without_clearing():
    # On GROW the prior lines still fit one-per-row, so the normal cursor-up
    # rewind stays valid. on_resize(shrank=False) must NOT force a full clear
    # (clearing would needlessly wipe scrollback / flicker — Ink clears only on
    # shrink).
    from pyink_react.painter import InlinePainter

    p = InlinePainter(_TTY())
    p.start()
    p.paint("AAAA\nBBBB")
    mark = p.stream.tell()
    p.on_resize(shrank=False)
    p.paint("CCCCCC\nDDDDDD")
    after = p.stream.getvalue()[mark:]
    assert "\x1b[2J" not in after  # no full clear on grow
    assert "\x1b[1A" in after  # normal rewind used
    assert "CCCCCC\nDDDDDD" in after


def test_alternate_painter_resize_repaints_identical_frame():
    # The alt painter normally skips a repaint when the frame is unchanged.
    # A resize must override that skip and repaint; a SHRINK also clears fully
    # so rows orphaned below a now-shorter viewport are wiped.
    from pyink_react.painter import AlternatePainter

    a = AlternatePainter(_TTY())
    a.start()
    a.paint("AAAA\nBBBB")
    mark = a.stream.tell()
    a.on_resize(shrank=True)
    a.paint("AAAA\nBBBB")  # identical text, but resized
    after = a.stream.getvalue()[mark:]
    assert len(after) > 0  # did not skip
    assert "\x1b[2J" in after  # cleared orphaned rows on shrink


def test_alternate_painter_grow_repaints_without_full_clear():
    # On GROW the alt painter still repaints (geometry changed) but does not do
    # a full-screen clear (no orphaned rows to wipe; avoids extra flicker).
    from pyink_react.painter import AlternatePainter

    a = AlternatePainter(_TTY())
    a.start()
    a.paint("AAAA\nBBBB")
    mark = a.stream.tell()
    a.on_resize(shrank=False)
    a.paint("AAAA\nBBBB")  # identical text, grow
    after = a.stream.getvalue()[mark:]
    assert len(after) > 0  # did not skip
    assert "\x1b[2J" not in after  # no full clear on grow
