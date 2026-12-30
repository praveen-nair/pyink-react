"""Regression tests for the skip-repaint guard.

An idle re-render (resize poll, a no-op dirty tick) that produces a
byte-identical frame must NOT repaint: on real consoles the inline cursor
rewind can strand the top border on each redundant repaint, stacking box tops.
The loop therefore skips painter.paint() when the frame equals the last one,
but must still paint when Static promoted new scrollback above the live region.
"""

from __future__ import annotations

import io
import sys

import pyink_react as ink
import pyink_react.painter as painter_mod
from pyink_react import Box, Static, Text, use_input, use_state


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation()


def test_identical_rerender_does_not_repaint(monkeypatch):
    paints: list[str] = []
    orig = painter_mod.InlinePainter.paint

    def spy(self, frame):
        paints.append(frame)
        return orig(self, frame)

    monkeypatch.setattr(painter_mod.InlinePainter, "paint", spy)

    def App():
        # Static state: every re-render yields the same frame.
        return Box(Text("stable"), flex_direction="column")

    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    import time

    time.sleep(0.05)
    after_initial = len(paints)
    # Force several re-renders that all produce the identical frame.
    for _ in range(5):
        loop._dirty = True
        loop._render_and_paint()
    extra = len(paints) - after_initial
    inst.unmount()

    assert after_initial == 1, f"expected exactly one initial paint, got {after_initial}"
    assert extra == 0, f"identical re-renders must not repaint, got {extra} extra"


def test_changed_frame_still_repaints(monkeypatch):
    paints: list[str] = []
    orig = painter_mod.InlinePainter.paint

    def spy(self, frame):
        paints.append(frame)
        return orig(self, frame)

    monkeypatch.setattr(painter_mod.InlinePainter, "paint", spy)

    def App():
        n, set_n = use_state(0)
        use_input(lambda i, k: set_n(lambda x: x + 1) if i == "x" else None)
        return Box(Text(f"count {n}"), flex_direction="column")

    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    import time

    time.sleep(0.05)
    before = len(paints)
    loop._dispatch_input("x")
    time.sleep(0.05)
    inst.unmount()

    assert len(paints) > before, "a frame that changed content must repaint"


def test_static_promotion_forces_repaint(monkeypatch):
    # Static writes new scrollback above the live region; even if the live
    # frame text is unchanged, the live line must be repainted so it follows
    # the newly promoted static line.
    paints: list[str] = []
    orig = painter_mod.InlinePainter.paint

    def spy(self, frame):
        paints.append(frame)
        return orig(self, frame)

    monkeypatch.setattr(painter_mod.InlinePainter, "paint", spy)

    def App():
        logs, set_logs = use_state([])
        use_input(lambda i, k: set_logs(lambda L: L + [len(L)]) if i == "a" else None)
        return Box(
            Static(logs, render_item=lambda item, idx: Text(f"[log] {item}")),
            Text("live line"),
            flex_direction="column",
        )

    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    import time

    time.sleep(0.05)
    before = len(paints)
    loop._dispatch_input("a")
    time.sleep(0.05)
    inst.unmount()

    # The live frame ("live line") is the same text, but a static item was
    # promoted, so the loop must have repainted the live region.
    assert len(paints) > before, "static promotion must force a live repaint"


def test_first_paint_reserves_then_draws_at_absolute_row(monkeypatch):
    """First paint pre-scrolls (N newlines) then draws at an ABSOLUTE row.

    Writing an N-line frame directly while the cursor is pinned to the bottom of
    the console buffer makes conhost scroll once per line DURING the write, which
    duplicates the top border across rows (the stacked-box-tops bug at launch).
    The fix forces the scroll to happen once, up front: emit N newlines, read the
    real cursor row, then jump to the frame's absolute top (ESC[row;1H) and draw.
    No frame row is written while the buffer is still scrolling.
    """
    import sys as _sys
    if _sys.platform != "win32":
        import pytest
        pytest.skip("first-paint reserve path is Windows-only")

    from pyink_react.painter import InlinePainter

    # Reserve read sees row 20 (cursor one below the N reserved rows after the
    # newlines flush). top = 20 - 3 = 17 -> jump to ESC[18;1H. After drawing 3
    # lines at rows 17,18,19 (no further scroll, the rows already exist), the
    # post-write read sees the last row, 19.
    reads = iter([20, 19])
    monkeypatch.setattr(InlinePainter, "_read_console_cursor_row",
                        staticmethod(lambda: next(reads)))

    buf = FakeTTY()
    p = InlinePainter(buf)
    p.paint("line0\nline1\nline2")  # 3 lines
    out = buf.getvalue()

    # Reserve: exactly N newlines up front, BEFORE any frame content.
    assert out.startswith("\n\n\n"), "first paint must emit N newlines to pre-scroll"
    # Absolute jump to the frame top: reserve read 20, N=3 -> top = 17,
    # addressed 1-based as ESC[18;1H.
    assert "\x1b[18;1H" in out, "first paint must jump to the absolute top row"
    assert out.rstrip().endswith("line2"), "frame body is drawn after the jump"
    assert p._have_origin is True
    # Post-write read (19) with N=3 -> origin = 19 - (3 - 1) = 17, matching top.
    assert p.frame_origin_y == 17
    assert p._last_line_count == 3


def test_grow_uses_relative_rewind_without_console_origin():
    """On a stream with no readable console cursor (redirected / FakeTTY), the
    painter falls back to a plain relative rewind for every repaint — grow and
    shrink alike — because the scroll-proof absolute path needs a real console
    origin. This locks the fallback in and documents that the reserve dance is
    NOT used once there is no absolute origin to drift against.
    """
    from pyink_react.painter import InlinePainter

    buf = FakeTTY()
    p = InlinePainter(buf)
    p.paint("a\nb\nc")  # 3 lines
    assert p._have_origin is False, "FakeTTY cannot yield a console origin"
    mark = len(buf.getvalue())

    # GROW 3 -> 5: plain rewind by old-1=2, no reserve newlines.
    p.paint("a\nb\nc\nd\ne")
    tail = buf.getvalue()[mark:]
    assert not tail.startswith("\n"), "no reserve without a console origin"
    assert "\x1b[2A" in tail, "grow rewinds by (old lines - 1) relatively"
    assert p._last_line_count == 5

    # SHRINK 5 -> 2: plain rewind by old-1=4.
    mark = len(buf.getvalue())
    p.paint("a\nb")
    tail = buf.getvalue()[mark:]
    assert "\x1b[4A" in tail, "shrink rewinds by (old lines - 1) relatively"
    assert p._last_line_count == 2


def test_absolute_reposition_is_scroll_proof_on_windows(monkeypatch):
    """With a real console origin, every repaint after the first moves the cursor
    to the frame's ABSOLUTE top row and clears downward — independent of how much
    the buffer scrolled between paints and independent of grow vs shrink. This is
    the actual fix for the stacked-box-tops bug: absolute addressing cannot drift.

    We simulate a console whose cursor keeps moving DOWN (the buffer scrolling at
    the bottom) and assert each repaint addresses the correct absolute top row
    computed from the post-write cursor, never a relative cursor-up count.
    """
    import pyink_react.painter as pmod  # noqa: F401
    from pyink_react.painter import InlinePainter

    if sys.platform != "win32":
        import pytest
        pytest.skip("absolute-reposition path is Windows-only")

    # Simulated console cursor row AFTER each read. The first paint reads TWICE
    # (reserve read, then post-write read); each later repaint reads once (the
    # post-write read; the repaint branch itself uses the stored origin, no read).
    #   first paint:  reserve=18, post-write=20 -> origin = 20 - (3-1) = 18
    #   grow paint:   post-write=20             -> origin = 20 - (5-1) = 16
    #   shrink paint: post-write=20             -> origin = 20 - (2-1) = 19
    cursor_rows = iter([18, 20, 20, 20])

    monkeypatch.setattr(InlinePainter, "_read_console_cursor_row",
                        staticmethod(lambda: next(cursor_rows)))

    buf = FakeTTY()
    p = InlinePainter(buf)

    # First paint (3 lines): reserve + absolute draw; origin ends at 18.
    p.paint("a\nb\nc")
    assert p._have_origin is True
    assert p.frame_origin_y == 18

    # GROW to 5 lines: must reposition to absolute row origin+1 = 19 (ESC[19;1H)
    # and clear, NOT a relative cursor-up. Then post-write read 20 -> origin 16.
    mark = len(buf.getvalue())
    p.paint("a\nb\nc\nd\ne")
    tail = buf.getvalue()[mark:]
    assert "\x1b[19;1H" in tail, "grow must address the absolute top row"
    assert "\x1b[J" in tail, "grow must clear from the absolute top downward"
    assert "A" not in tail.replace("\x1b[19;1H", ""), "no relative cursor-up on grow"
    assert p.frame_origin_y == 16

    # SHRINK to 2 lines: absolute reposition to origin+1 = 17 (ESC[17;1H).
    mark = len(buf.getvalue())
    p.paint("a\nb")
    tail = buf.getvalue()[mark:]
    assert "\x1b[17;1H" in tail, "shrink must address the absolute top row"
    assert "\x1b[J" in tail, "shrink must clear from the absolute top downward"
