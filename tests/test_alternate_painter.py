"""Tests for the AlternatePainter escape-sequence behavior.

Uses a fake stream that reports as a TTY so start/stop emit the alternate-
buffer sequences (a plain StringIO reports isatty()==False and the painter
correctly no-ops its lifecycle).
"""

from __future__ import annotations

import io

from pyink_react.painter import AlternatePainter

ENTER_ALT = "\x1b[?1049h"
LEAVE_ALT = "\x1b[?1049l"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
HOME = "\x1b[H"


class FakeTTY(io.StringIO):
    def isatty(self) -> bool:  # type: ignore[override]
        return True


def test_start_enters_alternate_buffer_and_hides_cursor():
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    out = s.getvalue()
    assert ENTER_ALT in out
    assert HIDE_CURSOR in out
    assert HOME in out


def test_paint_draws_from_home():
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    s.truncate(0)
    s.seek(0)
    p.paint("hello\nworld")
    out = s.getvalue()
    assert out.startswith(HOME)
    assert "hello" in out and "world" in out


def test_freeze_leaves_alternate_buffer_and_restores_cursor():
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    p.paint("x")
    p.freeze()
    out = s.getvalue()
    assert LEAVE_ALT in out
    assert SHOW_CURSOR in out
    # The alternate buffer is left after the cursor is shown.
    assert out.index(SHOW_CURSOR) < out.index(LEAVE_ALT)


def test_non_tty_is_a_noop():
    # A plain (non-TTY) stream must not emit alternate-buffer control codes.
    s = io.StringIO()
    p = AlternatePainter(s)
    p.start()
    p.paint("x")
    p.freeze()
    out = s.getvalue()
    assert ENTER_ALT not in out
    assert LEAVE_ALT not in out


CLEAR_BELOW = "\x1b[J"


def test_same_height_frame_does_not_clear_below():
    # The flicker bug: every tick cleared to end-of-screen, blanking the
    # bottom border. A same-height repaint must NOT emit ESC[J.
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    p.paint("line1\nline2\nline3")
    s.truncate(0)
    s.seek(0)
    p.paint("line1\nCHANGED\nline3")  # same height, different content
    out = s.getvalue()
    assert "CHANGED" in out
    assert CLEAR_BELOW not in out


def test_identical_frame_is_skipped():
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    p.paint("a\nb")
    s.truncate(0)
    s.seek(0)
    p.paint("a\nb")  # identical -> no output at all
    assert s.getvalue() == ""


def test_shorter_frame_clears_orphaned_rows():
    s = FakeTTY()
    p = AlternatePainter(s)
    p.start()
    p.paint("one\ntwo\nthree")
    s.truncate(0)
    s.seek(0)
    p.paint("one")  # fewer lines -> must wipe the rows below
    assert CLEAR_BELOW in s.getvalue()
