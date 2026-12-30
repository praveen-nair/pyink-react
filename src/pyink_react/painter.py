"""Terminal painters.

InlinePainter (M1) draws below the prompt and keeps output in scrollback. It
tracks how many lines it last wrote so each repaint moves the cursor up by
that count, clears to the end of the screen, and writes the new frame. It
handles a frame taller than the terminal by only "rewinding" the lines that
are actually still on screen.

AlternatePainter draws on the alternate screen buffer (like vim/htop): on
start it switches to the alternate screen and clears it; each frame is drawn
from the home position; on freeze it switches back, so the app's UI vanishes
and the previous terminal contents return. It exposes the same
start/paint/clear/freeze surface as InlinePainter, so the render loop treats
them interchangeably.
"""

from __future__ import annotations

import os
import sys
from typing import TextIO

ESC = "\x1b["

# ANSI control sequences used by the painters.
_CURSOR_UP = ESC + "{n}A"       # move up n lines
_CURSOR_TO = ESC + "{row};{col}H"   # move cursor to absolute (row, col), 1-based
_CLEAR_TO_END = ESC + "J"        # clear from cursor to end of screen
_CLEAR_LINE_END = ESC + "K"      # clear from cursor to end of line
_CLEAR_SCREEN = ESC + "2J"       # clear entire screen
_CURSOR_HOME = ESC + "H"         # move cursor to row 1, col 1
_HIDE_CURSOR = ESC + "?25l"
_SHOW_CURSOR = ESC + "?25h"
_ENTER_ALT = ESC + "?1049h"      # switch to alternate screen buffer
_LEAVE_ALT = ESC + "?1049l"      # switch back to the normal buffer

# Mouse reporting (xterm): 1000 = button press/release, 1003 = any-motion
# tracking (so move events arrive), 1006 = SGR extended coordinates (decimal,
# no 223-column limit, unambiguous press/release). Enabled together on start,
# disabled in reverse on stop so the terminal's own selection returns.
_ENABLE_MOUSE = ESC + "?1000h" + ESC + "?1003h" + ESC + "?1006h"
_DISABLE_MOUSE = ESC + "?1006l" + ESC + "?1003l" + ESC + "?1000l"


def _win_window_size() -> "tuple[int, int] | None":
    """Visible console WINDOW size (cols, rows) on Windows, or None.

    On cmd.exe/conhost the screen BUFFER width is typically fixed (often 80) and
    does not shrink when the user drags the window smaller — only the visible
    window rectangle (``srWindow``) changes. ``os.get_terminal_size`` reports the
    buffer size, so it misses window-drag resizes. Read ``srWindow`` directly so
    a resize is actually detected.
    """
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class _COORD(ctypes.Structure):
            _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]

        class _SMALL_RECT(ctypes.Structure):
            _fields_ = [("Left", wintypes.SHORT), ("Top", wintypes.SHORT),
                        ("Right", wintypes.SHORT), ("Bottom", wintypes.SHORT)]

        class _CSBI(ctypes.Structure):
            _fields_ = [("dwSize", _COORD),
                        ("dwCursorPosition", _COORD),
                        ("wAttributes", wintypes.WORD),
                        ("srWindow", _SMALL_RECT),
                        ("dwMaximumWindowSize", _COORD)]

        k = ctypes.windll.kernel32
        k.GetStdHandle.restype = wintypes.HANDLE
        k.GetStdHandle.argtypes = [wintypes.DWORD]
        k.GetConsoleScreenBufferInfo.restype = wintypes.BOOL
        k.GetConsoleScreenBufferInfo.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(_CSBI)]
        STD_OUTPUT_HANDLE = ctypes.c_uint(-11).value
        handle = k.GetStdHandle(STD_OUTPUT_HANDLE)
        csbi = _CSBI()
        if not k.GetConsoleScreenBufferInfo(handle, ctypes.byref(csbi)):
            return None
        w = csbi.srWindow
        cols = w.Right - w.Left + 1
        rows = w.Bottom - w.Top + 1
        if cols <= 0 or rows <= 0:
            return None
        return cols, rows
    except Exception:
        return None


def terminal_size(stream: TextIO) -> tuple[int, int]:
    """Return (columns, rows) for ``stream``, with sane fallbacks.

    On Windows, prefer the visible console window rectangle so a window-drag
    resize is seen even when the fixed screen buffer width does not change.
    """
    win = _win_window_size()
    if win is not None:
        return win
    try:
        size = os.get_terminal_size(stream.fileno())
        return size.columns, size.lines
    except (OSError, ValueError, AttributeError):
        return 80, 24


class InlinePainter:
    """Erase-and-redraw painter for inline mode (the default)."""

    # Static items are promoted to permanent scrollback above the live region.
    promotes_static = True

    def __init__(self, stream: TextIO | None = None) -> None:
        self.stream = stream or sys.stdout
        self._last_line_count = 0
        self._cursor_hidden = False
        self._mouse_on = False
        # Absolute console buffer row where the current frame's top line sits.
        # Used to translate absolute Windows mouse coordinates into the
        # frame-relative space that zone geometry uses. 0 on non-Windows.
        self.frame_origin_y = 0
        # True once frame_origin_y was read from a real Windows console cursor.
        # Until then the absolute-reposition repaint path has no valid origin.
        self._have_origin = False
        # Set by on_resize(): the next paint clears the whole screen instead of
        # rewinding, because a console resize reflows prior lines and makes the
        # cursor-up rewind count wrong (frame would draw over wrapped remnants).
        self._resized = False

    # -- lifecycle -------------------------------------------------------
    def start(self) -> None:
        if self.stream.isatty():
            self.stream.write(_HIDE_CURSOR)
            from .screen import uses_mouse

            if uses_mouse():
                self.stream.write(_ENABLE_MOUSE)
                self._mouse_on = True
            self.stream.flush()
            self._cursor_hidden = True

    def stop(self) -> None:
        if self._cursor_hidden:
            if self._mouse_on:
                self.stream.write(_DISABLE_MOUSE)
                self._mouse_on = False
            self.stream.write(_SHOW_CURSOR)
            self.stream.flush()
            self._cursor_hidden = False

    # -- drawing ---------------------------------------------------------
    def _rewind(self) -> None:
        """Move the cursor to the top-left of the previously painted region."""
        if self._last_line_count > 0:
            # A frame is written without a trailing newline, so the cursor
            # sits on the last line of the previous frame. Go up to the first
            # line, return to column 0, then clear everything below.
            up = self._last_line_count - 1
            if up > 0:
                self.stream.write(_CURSOR_UP.format(n=up))
            self.stream.write("\r")
            self.stream.write(_CLEAR_TO_END)

    def on_resize(self, shrank: bool = True) -> None:
        """Signal a terminal resize; clear fully on the next paint if shrank.

        On SHRINK, conhost rewraps already-printed wide lines, so the stored
        line count no longer matches on-screen rows and cursor-up rewind would
        draw the new frame into the wrapped remnants. Clearing the screen next
        paint is the reliable recovery (it costs the scrollback above the live
        region, the right tradeoff versus a mangled frame). On GROW the prior
        lines still fit on one row each, so the normal rewind stays valid and we
        avoid an unnecessary clear (no scrollback loss, no flicker). This
        mirrors Ink's resize handler, which clears only when width or height
        decreases.
        """
        if shrank:
            self._resized = True

    def paint(self, frame: str) -> None:
        """Repaint the live region with ``frame``."""
        lines = frame.split("\n")
        _cols, rows = terminal_size(self.stream)

        # If the frame is taller than the terminal, only the bottom ``rows``
        # lines are actually visible; keep those so the rewind math matches
        # what is on screen.
        if len(lines) > rows:
            lines = lines[-rows:]

        is_windows = sys.platform == "win32"

        if self._resized and self.stream.isatty():
            # Reflow recovery: clear the whole screen and start from home
            # instead of rewinding by a now-wrong line count.
            self.stream.write(_CURSOR_HOME + _CLEAR_SCREEN)
            self._resized = False
        elif (
            is_windows
            and self.stream.isatty()
            and self._last_line_count > 0
            and self._have_origin
        ):
            # Scroll-PROOF repaint (Windows): move to the frame's absolute top row
            # (captured after the previous write, so it already reflects any
            # scroll that write caused) and clear downward. Absolute addressing
            # avoids the relative cursor-up miscount when the buffer has scrolled.
            top = self.frame_origin_y
            self.stream.write(_CURSOR_TO.format(row=top + 1, col=1))
            self.stream.write(_CLEAR_TO_END)
        elif self._last_line_count == 0 and self.stream.isatty():
            # FIRST paint: pre-scroll the buffer, then draw at an ABSOLUTE row.
            #
            # The real-console paint log proved the failure mode: when the app
            # launches with the cursor on the BOTTOM row of the console buffer
            # (the usual case — the shell prompt sits at the bottom), writing the
            # N-line frame directly makes conhost scroll the buffer once per line
            # DURING the write. That mid-write scrolling is what duplicates the
            # top border across several rows (the "stacked box tops" at launch).
            #
            # The fix is to force the scroll to happen ONCE, up front, BEFORE any
            # frame content is drawn: emit N newlines so conhost scrolls the whole
            # N rows in one go and the cursor ends on a stable bottom row. Then
            # read the real absolute cursor row, compute the frame's top row, jump
            # there with an ABSOLUTE cursor move (ESC[{row};1H — NOT a relative
            # cursor-up, which miscounts whenever conhost scrolled fewer rows than
            # requested), and draw into the space just reserved. No row is written
            # while the buffer is still scrolling, so no border is duplicated.
            if is_windows:
                self.stream.write("\n" * len(lines))
                self.stream.flush()
                row = self._read_console_cursor_row()
                if row is not None:
                    # Cursor now sits one row BELOW the reserved block (we wrote N
                    # newlines). The block's top is row - N; draw the frame there.
                    top = max(0, row - len(lines))
                    self.frame_origin_y = top
                    self._have_origin = True
                    self.stream.write(_CURSOR_TO.format(row=top + 1, col=1))
                else:
                    # No readable console cursor: fall back to a relative rewind
                    # of the just-written newlines so the frame still lands in the
                    # reserved space.
                    self.stream.write(_CURSOR_UP.format(n=len(lines)))
                    self.stream.write("\r")
        else:
            # Non-Windows (or no absolute origin yet): relative rewind. POSIX
            # terminals do not reflow prior inline lines the way conhost scrolls
            # the buffer, so the cursor-up rewind is reliable there.
            self._rewind()
        self.stream.write("\n".join(lines))
        self.stream.flush()
        self._last_line_count = len(lines)
        # Record the frame's absolute top row for mouse hit-testing AND for the
        # next paint's absolute reposition. Read the cursor AFTER writing (and
        # after any buffer scroll it triggered): the cursor now sits on the
        # frame's LAST line (frames carry no trailing newline), so the top row is
        # cursor_row - (line_count - 1). Reading before the write is unreliable
        # because writing near the buffer bottom scrolls the whole frame upward,
        # invalidating a pre-write origin.
        if is_windows and self.stream.isatty():
            row = self._read_console_cursor_row()
            if row is not None:
                self.frame_origin_y = max(0, row - (len(lines) - 1))
                self._have_origin = True
            # If the read failed (redirected stdout / FakeTTY), leave
            # _have_origin False so the next paint uses the relative rewind
            # instead of addressing a bogus absolute row.
        else:
            self.frame_origin_y = max(0, self._console_cursor_row() - (len(lines) - 1))

    @staticmethod
    def _console_cursor_row() -> int:
        """Absolute 0-based buffer row of the console cursor, or 0 if unknown."""
        row = InlinePainter._read_console_cursor_row()
        return row if row is not None else 0

    @staticmethod
    def _read_console_cursor_row() -> "int | None":
        """Absolute 0-based buffer row of the console cursor, or None if it could
        not be read (non-Windows, redirected stdout, or no real console).

        Returning None (rather than 0) lets callers distinguish a genuine row 0
        from a failed read — the absolute-reposition repaint path must NOT engage
        unless a real console cursor was actually read, or it would address row 1
        of a FakeTTY/redirected stream.

        MOUSE_EVENT_RECORD.dwMousePosition and the cursor Y are both in
        screen-buffer cell coordinates (buffer-absolute, NOT window-relative),
        so they share one coordinate space; return the cursor row as-is.
        """
        if sys.platform != "win32":
            return None
        try:
            import ctypes
            from ctypes import wintypes

            class _COORD(ctypes.Structure):
                _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]

            class _SMALL_RECT(ctypes.Structure):
                _fields_ = [("Left", wintypes.SHORT), ("Top", wintypes.SHORT),
                            ("Right", wintypes.SHORT), ("Bottom", wintypes.SHORT)]

            class _CSBI(ctypes.Structure):
                _fields_ = [("dwSize", _COORD),
                            ("dwCursorPosition", _COORD),
                            ("wAttributes", wintypes.WORD),
                            ("srWindow", _SMALL_RECT),
                            ("dwMaximumWindowSize", _COORD)]

            k = ctypes.windll.kernel32
            k.GetStdHandle.restype = wintypes.HANDLE
            k.GetStdHandle.argtypes = [wintypes.DWORD]
            k.GetConsoleScreenBufferInfo.restype = wintypes.BOOL
            k.GetConsoleScreenBufferInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(_CSBI)]
            STD_OUTPUT_HANDLE = ctypes.c_uint(-11).value
            handle = k.GetStdHandle(STD_OUTPUT_HANDLE)
            csbi = _CSBI()
            if not k.GetConsoleScreenBufferInfo(handle, ctypes.byref(csbi)):
                return None
            return int(csbi.dwCursorPosition.Y)
        except Exception:
            return None

    def write_above(self, text: str) -> None:
        """Write ``text`` permanently ABOVE the live region (the Static pattern).

        The current live region is rewound and erased, then the static text is
        written (it scrolls into normal scrollback and is never redrawn). The
        live-region line count is reset to zero, so the NEXT ``paint`` draws the
        live frame fresh directly below the static text. Callers must therefore
        follow ``write_above`` with a ``paint`` of the current frame.

        ``text`` must not end with a newline; one is added so the live region
        starts on the next row.
        """
        if not text:
            return
        self._rewind()
        self.stream.write(text + "\n")
        self.stream.flush()
        self._last_line_count = 0

    def erase(self) -> None:
        """Erase the current live region without writing a new frame."""
        self._rewind()
        self.stream.flush()
        self._last_line_count = 0

    def clear(self) -> None:
        """Erase the live region and reset. Alias used by the render Instance."""
        self.erase()

    def freeze(self) -> None:
        """Leave the last frame in place and end the live region.

        Writes a trailing newline so subsequent terminal output starts on a
        fresh line below the final frame (kept in scrollback).
        """
        if self._last_line_count > 0:
            self.stream.write("\n")
            self.stream.flush()
        self._last_line_count = 0
        self.stop()


class AlternatePainter:
    """Full-screen painter using the alternate screen buffer (vim/htop style).

    Exposes the same start/paint/clear/freeze surface as InlinePainter so the
    render loop can use either without branching. Each frame is drawn from the
    home position; the screen is cleared below the frame so a shorter frame
    does not leave stale rows. On freeze the alternate buffer is left, which
    restores the previous terminal contents (the UI vanishes).
    """

    # No scrollback on the alternate buffer; Static stays inline in the frame.
    promotes_static = False

    def __init__(self, stream: TextIO | None = None) -> None:
        self.stream = stream or sys.stdout
        self._active = False
        self._last_line_count = 0
        self._last_frame: str | None = None
        self._mouse_on = False
        self._resized = False
        self._force_repaint = False

    def on_resize(self, shrank: bool = True) -> None:
        """Force a repaint on the next paint after a resize.

        The alternate buffer does not reflow prior lines, but a resize changes
        the screen geometry, so the "skip repaint when frame unchanged" guard
        must be overridden. On SHRINK we also clear fully to kill rows orphaned
        below a now-shorter viewport; on GROW an in-place repaint suffices.
        """
        self._force_repaint = True
        if shrank:
            self._resized = True

    def _is_tty(self) -> bool:
        try:
            return bool(self.stream.isatty())
        except Exception:
            return False

    # -- lifecycle -------------------------------------------------------
    def start(self) -> None:
        if not self._is_tty():
            return
        self.stream.write(_ENTER_ALT)
        self.stream.write(_HIDE_CURSOR)
        from .screen import uses_mouse

        if uses_mouse():
            self.stream.write(_ENABLE_MOUSE)
            self._mouse_on = True
        self.stream.write(_CLEAR_SCREEN)
        self.stream.write(_CURSOR_HOME)
        self.stream.flush()
        self._active = True

    def stop(self) -> None:
        if self._active:
            if self._mouse_on:
                self.stream.write(_DISABLE_MOUSE)
                self._mouse_on = False
            self.stream.write(_SHOW_CURSOR)
            self.stream.write(_LEAVE_ALT)
            self.stream.flush()
            self._active = False

    # -- drawing ---------------------------------------------------------
    def paint(self, frame: str) -> None:
        # Nothing changed since the last paint: skip the repaint entirely.
        # This is the main flicker guard — a timer tick that does not change
        # the frame writes nothing. A resize forces a repaint even if the
        # frame text is identical, because the screen itself changed.
        if frame == self._last_frame and not self._force_repaint:
            return
        self._force_repaint = False

        lines = frame.split("\n")
        _cols, rows = terminal_size(self.stream)
        if len(lines) > rows:
            lines = lines[:rows]  # top-anchored on a fixed grid

        out = [_CURSOR_HOME]
        if self._resized:
            # A shrink can orphan rows the new frame does not cover; wipe first.
            out = [_CURSOR_HOME + _CLEAR_SCREEN]
            self._resized = False
        # Overwrite each line in place and clear only its tail (ESC[K). We do
        # NOT clear to end of screen on every frame — doing so blanks the rows
        # below (including the bottom border) each tick and reads as flicker.
        out.append("\n".join(line + _CLEAR_LINE_END for line in lines))

        # Only when the new frame is SHORTER than the previous one do we erase
        # the now-orphaned rows below it.
        if len(lines) < self._last_line_count:
            out.append("\n" + _CLEAR_TO_END)

        self.stream.write("".join(out))
        self.stream.flush()
        self._last_line_count = len(lines)
        self._last_frame = frame

    def clear(self) -> None:
        if self._active:
            self.stream.write(_CLEAR_SCREEN)
            self.stream.write(_CURSOR_HOME)
            self.stream.flush()
        self._last_line_count = 0
        self._last_frame = None

    def write_above(self, text: str) -> None:
        """No-op on the alternate buffer.

        The alternate screen has no scrollback to scroll content into, so the
        Static "print permanently above" pattern does not apply here. Static
        items still appear in the live frame (laid out inline); they simply are
        not promoted to history. Full-screen apps rarely use Static.
        """
        return

    def freeze(self) -> None:
        """End the session: leave the alternate screen (UI vanishes)."""
        self.stop()
        self._last_line_count = 0
        self._last_frame = None
