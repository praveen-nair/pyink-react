"""Raw-mode keyboard reader, feeding parsed key events to the scheduler.

A background thread reads the terminal in raw mode and posts ``("input",
raw_str)`` events onto the scheduler's queue; the main render loop drains the
queue, parses each chunk with ``key_parser.parse`` and dispatches to active
``use_input`` handlers. Reading on a separate thread lets the main loop also
service timers.

Platform split:
  * POSIX: ``termios`` + ``tty.setcbreak`` for raw mode, ``select`` for a
    non-blocking read with a short timeout so the thread can be stopped.
  * Windows: ``msvcrt.getwch`` in a poll loop (no termios). Escape sequences
    on Windows terminals that send VT (Windows Terminal, modern conhost) are
    passed through to the same parser.

If stdin is not a TTY (tests, pipes), the reader is a no-op: ``start`` returns
without spawning a thread, so timer-only apps still work headless.
"""

from __future__ import annotations

import sys
import threading
from typing import Any

EVENT_INPUT = "input"


def _signed_high_word(value: int) -> int:
    """Return the signed 16-bit high word of a 32-bit value (wheel delta)."""
    hi = (value >> 16) & 0xFFFF
    return hi - 0x10000 if hi & 0x8000 else hi


class InputReader:
    def __init__(self, scheduler: Any, stream: Any | None = None,
                 painter: Any | None = None) -> None:
        self.scheduler = scheduler
        self.stream = stream or sys.stdin
        self.painter = painter   # for frame_origin_y (inline mouse coord offset)
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._raw_ctx: Any = None
        self._active = False
        self._win_console: Any = None   # (kernel32, conin_handle, saved_mode)
        self._mouse_enabled = False

    def is_tty(self) -> bool:
        try:
            return bool(self.stream.isatty())
        except Exception:
            return False

    # -- lifecycle -------------------------------------------------------
    def start(self) -> None:
        if not self.is_tty():
            return  # headless: no input source
        self._active = True
        if sys.platform == "win32":
            self._enable_windows_vt_input()
            target = self._run_windows
        else:
            if not self._enter_raw_posix():
                self._active = False
                return
            target = self._run_posix
        self._thread = threading.Thread(target=target, daemon=True, name="pyink-input")
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=0.5)
            self._thread = None
        self._exit_raw_posix()
        self._restore_windows_vt_input()
        self._active = False

    # -- Windows VT input mode -------------------------------------------
    def _enable_windows_vt_input(self) -> None:
        """Switch the console to VT input so special keys arrive as escapes.

        Legacy cmd.exe runs with LINE_INPUT/ECHO_INPUT/PROCESSED_INPUT on,
        which eats keys like Shift-Tab (it collapses to a bare Tab) and does
        not deliver arrow escapes. Enabling ENABLE_VIRTUAL_TERMINAL_INPUT (and
        clearing the cooked-mode flags) makes the console send real xterm
        sequences (ESC[Z for Shift-Tab, ESC[A.. for arrows) that the shared
        parser understands. We operate on CONIN$ so a redirected stdin does
        not stop us from configuring the actual console. Best-effort: on a
        build without VT input support this simply leaves the mode unchanged.
        """
        try:
            import ctypes
            from ctypes import wintypes
        except Exception:
            return

        ENABLE_PROCESSED_INPUT = 0x0001
        ENABLE_LINE_INPUT = 0x0002
        ENABLE_ECHO_INPUT = 0x0004
        ENABLE_MOUSE_INPUT = 0x0010
        ENABLE_QUICK_EDIT_MODE = 0x0040
        ENABLE_EXTENDED_FLAGS = 0x0080
        GENERIC_READ = 0x80000000
        GENERIC_WRITE = 0x40000000
        FILE_SHARE_READ = 0x1
        FILE_SHARE_WRITE = 0x2
        OPEN_EXISTING = 3
        INVALID = ctypes.c_void_p(-1).value

        try:
            k = ctypes.windll.kernel32
            self._setup_win_signatures(k, ctypes, wintypes)
            conin = k.CreateFileW(
                "CONIN$", GENERIC_READ | GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None
            )
            if not conin or conin == INVALID:
                return
            saved = wintypes.DWORD()
            if not k.GetConsoleMode(conin, ctypes.byref(saved)):
                k.CloseHandle(conin)
                return
            new = saved.value | ENABLE_EXTENDED_FLAGS
            # Char-at-a-time, no echo, but KEEP PROCESSED_INPUT so Ctrl+C still
            # raises SIGINT (our wait_until_exit handler relies on that). Clear
            # QUICK_EDIT so mouse selection does not swallow input records.
            new &= ~ENABLE_LINE_INPUT & ~ENABLE_ECHO_INPUT & ~ENABLE_QUICK_EDIT_MODE
            # When mouse mode is on, enable MOUSE_INPUT so the console delivers
            # MOUSE_EVENT_RECORDs (clicks/wheel/move) through ReadConsoleInputW.
            from .screen import uses_mouse

            self._mouse_enabled = uses_mouse()
            if self._mouse_enabled:
                new |= ENABLE_MOUSE_INPUT
            if not k.SetConsoleMode(conin, new):
                k.CloseHandle(conin)
                return
            # Discard any keystrokes already buffered BEFORE we took over the
            # console — most importantly the Enter the user pressed to launch
            # the program, which would otherwise be read as the first key and
            # could fire a default action (e.g. select/submit) on frame one.
            k.FlushConsoleInputBuffer(conin)
            self._win_console = (k, conin, saved.value)
        except Exception:
            self._win_console = None

    def _restore_windows_vt_input(self) -> None:
        if self._win_console is None:
            return
        k, conin, saved = self._win_console
        try:
            k.SetConsoleMode(conin, saved)
            k.CloseHandle(conin)
        except Exception:
            pass
        finally:
            self._win_console = None

    @staticmethod
    def _setup_win_signatures(k: Any, ctypes: Any, wintypes: Any) -> None:
        """Pin argtypes/restypes so 64-bit HANDLEs are not truncated by ctypes."""
        H = wintypes.HANDLE
        DW = wintypes.DWORD
        LPDW = ctypes.POINTER(DW)
        BOOL = wintypes.BOOL
        k.CreateFileW.restype = H
        k.CreateFileW.argtypes = [
            wintypes.LPCWSTR, DW, DW, ctypes.c_void_p, DW, DW, H
        ]
        k.GetConsoleMode.restype = BOOL
        k.GetConsoleMode.argtypes = [H, LPDW]
        k.SetConsoleMode.restype = BOOL
        k.SetConsoleMode.argtypes = [H, DW]
        k.CloseHandle.restype = BOOL
        k.CloseHandle.argtypes = [H]
        k.WaitForSingleObject.restype = DW
        k.WaitForSingleObject.argtypes = [H, DW]
        k.GetNumberOfConsoleInputEvents.restype = BOOL
        k.GetNumberOfConsoleInputEvents.argtypes = [H, LPDW]
        k.ReadConsoleInputW.restype = BOOL
        k.ReadConsoleInputW.argtypes = [H, ctypes.c_void_p, DW, LPDW]
        k.FlushConsoleInputBuffer.restype = BOOL
        k.FlushConsoleInputBuffer.argtypes = [H]

    # -- POSIX -----------------------------------------------------------
    def _enter_raw_posix(self) -> bool:
        try:
            import termios
            import tty
        except ImportError:
            return False
        try:
            fd = self.stream.fileno()
            self._raw_ctx = (fd, termios.tcgetattr(fd))
            tty.setcbreak(fd)
            # Discard input already buffered before raw mode (the Enter used to
            # launch the program), so it is not read as the first keystroke.
            try:
                termios.tcflush(fd, termios.TCIFLUSH)
            except Exception:
                pass
            return True
        except Exception:
            self._raw_ctx = None
            return False

    def _exit_raw_posix(self) -> None:
        if self._raw_ctx is None:
            return
        try:
            import termios

            fd, saved = self._raw_ctx
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        except Exception:
            pass
        finally:
            self._raw_ctx = None

    def _run_posix(self) -> None:
        import os
        import select

        fd = self.stream.fileno()
        while not self._stop.is_set():
            r, _w, _e = select.select([fd], [], [], 0.05)
            if not r:
                continue
            try:
                data = os.read(fd, 1024)
            except OSError:
                break
            if not data:
                break
            self.scheduler.post((EVENT_INPUT, data.decode("utf-8", errors="replace")))

    # -- Windows ---------------------------------------------------------
    def _run_windows(self) -> None:
        """Read the Windows console via ReadConsoleInputW.

        msvcrt.getwch() uses the legacy CRT path that cannot distinguish
        Shift-Tab from Tab (conhost delivers both as '\\t') and ignores VT
        input mode. Reading KEY_EVENT_RECORDs directly gives us the virtual
        key code and the shift/control state, so Shift-Tab (VK_TAB + SHIFT),
        arrows, and nav keys are all unambiguous regardless of console mode.
        Falls back to the msvcrt poll loop if the console handle is
        unavailable (e.g. an unusual redirected stdin).
        """
        if self._win_console is not None:
            self._run_windows_console_input()
        else:
            self._run_windows_msvcrt()

    def _run_windows_console_input(self) -> None:
        import ctypes
        from ctypes import wintypes

        k, conin, _saved = self._win_console

        # KEY_EVENT_RECORD / INPUT_RECORD layout for ReadConsoleInputW.
        class _CHAR(ctypes.Union):
            _fields_ = [("UnicodeChar", wintypes.WCHAR),
                        ("AsciiChar", ctypes.c_char)]

        class _KEY_EVENT_RECORD(ctypes.Structure):
            _fields_ = [
                ("bKeyDown", wintypes.BOOL),
                ("wRepeatCount", wintypes.WORD),
                ("wVirtualKeyCode", wintypes.WORD),
                ("wVirtualScanCode", wintypes.WORD),
                ("uChar", _CHAR),
                ("dwControlKeyState", wintypes.DWORD),
            ]

        class _COORD(ctypes.Structure):
            _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]

        class _MOUSE_EVENT_RECORD(ctypes.Structure):
            _fields_ = [
                ("dwMousePosition", _COORD),
                ("dwButtonState", wintypes.DWORD),
                ("dwControlKeyState", wintypes.DWORD),
                ("dwEventFlags", wintypes.DWORD),
            ]

        class _EVENT_UNION(ctypes.Union):
            _fields_ = [("KeyEvent", _KEY_EVENT_RECORD),
                        ("MouseEvent", _MOUSE_EVENT_RECORD)]
            # other record types (window/menu/focus) ignored; union sized by largest

        class _INPUT_RECORD(ctypes.Structure):
            _fields_ = [("EventType", wintypes.WORD),
                        ("Event", _EVENT_UNION)]

        KEY_EVENT = 0x0001
        MOUSE_EVENT = 0x0002
        SHIFT_PRESSED = 0x0010
        LEFT_CTRL = 0x0008
        RIGHT_CTRL = 0x0004
        WAIT_TIMEOUT = 0x00000102

        # Track button state so we can synthesize press vs release and drag.
        self._win_mouse_buttons = 0

        records = (_INPUT_RECORD * 16)()
        read = wintypes.DWORD(0)
        avail = wintypes.DWORD(0)

        while not self._stop.is_set():
            # Poll for pending records with a short wait so stop() is responsive.
            if k.WaitForSingleObject(conin, 20) == WAIT_TIMEOUT:
                continue
            if not k.GetNumberOfConsoleInputEvents(conin, ctypes.byref(avail)) or avail.value == 0:
                continue
            if not k.ReadConsoleInputW(conin, ctypes.byref(records), 16, ctypes.byref(read)):
                continue
            for i in range(read.value):
                rec = records[i]
                if rec.EventType == MOUSE_EVENT and self._mouse_enabled:
                    me = rec.Event.MouseEvent
                    seq = self._decode_mouse_event(
                        me.dwMousePosition.X, me.dwMousePosition.Y,
                        me.dwButtonState, me.dwEventFlags, me.dwControlKeyState,
                    )
                    if seq:
                        self.scheduler.post((EVENT_INPUT, seq))
                    continue
                if rec.EventType != KEY_EVENT:
                    continue
                ev = rec.Event.KeyEvent
                if not ev.bKeyDown:
                    continue
                seq = self._decode_key_event(
                    ev.wVirtualKeyCode,
                    ev.uChar.UnicodeChar,
                    ev.dwControlKeyState,
                    SHIFT_PRESSED, LEFT_CTRL | RIGHT_CTRL,
                )
                if seq:
                    self.scheduler.post((EVENT_INPUT, seq))

    def _decode_mouse_event(self, x: int, y: int, button_state: int,
                            event_flags: int, ctrl_state: int) -> str:
        """Translate a MOUSE_EVENT_RECORD into an SGR mouse report string.

        Emitting the SGR form (``ESC[<b;x;yM/m``) lets the shared key_parser
        decode Windows console mouse records through the same path as VT
        terminals. x/y are the console's zero-based cell coords; SGR wants
        1-based, so we add 1. Press vs release is derived by diffing the button
        state against the previous record (the console reports a state snapshot,
        not edge events).
        """
        FROM_LEFT_1ST = 0x0001   # left button
        RIGHTMOST = 0x0002       # right button
        FROM_LEFT_2ND = 0x0004   # middle button
        MOUSE_MOVED = 0x0001
        MOUSE_WHEELED = 0x0004
        SHIFT_PRESSED = 0x0010
        LEFT_CTRL = 0x0008
        RIGHT_CTRL = 0x0004
        LEFT_ALT = 0x0002
        RIGHT_ALT = 0x0001

        mods = 0
        if ctrl_state & SHIFT_PRESSED:
            mods |= 0x04
        if ctrl_state & (LEFT_ALT | RIGHT_ALT):
            mods |= 0x08
        if ctrl_state & (LEFT_CTRL | RIGHT_CTRL):
            mods |= 0x10

        col = x + 1
        # Console mouse rows are absolute buffer rows; the inline frame may be
        # drawn partway down the buffer, while zone geometry is frame-relative
        # (top-left = row 0). Subtract the frame's origin row so a click maps to
        # the same coordinate space as measure_zones. On the alternate screen /
        # VT path origin is 0, so this is a no-op there.
        origin_y = 0
        if self.painter is not None:
            origin_y = getattr(self.painter, "frame_origin_y", 0) or 0
        row = (y - origin_y) + 1

        if event_flags & MOUSE_WHEELED:
            # High word of button_state is a signed wheel delta; >0 = up.
            delta = _signed_high_word(button_state)
            code = 64 | mods | (0 if delta > 0 else 1)
            return f"\x1b[<{code};{col};{row}M"

        prev = self._win_mouse_buttons
        self._win_mouse_buttons = button_state

        if event_flags & MOUSE_MOVED:
            if button_state == 0:
                # Bare hover move (no button held). Emit SGR motion with the
                # "no button" code (35 = 32 motion-bit | 3 no-button) so hover
                # handlers can track the pointer. Chatty, but gated: only sent
                # while mouse mode is on and a handler is mounted.
                code = 32 | mods | 3
                return f"\x1b[<{code};{col};{row}M"
            # Drag: motion bit (0x20) + the held button.
            low = 0 if button_state & FROM_LEFT_1ST else (2 if button_state & RIGHTMOST else 1)
            code = 32 | mods | low
            return f"\x1b[<{code};{col};{row}M"

        pressed = button_state & ~prev     # newly pressed bits
        released = prev & ~button_state    # newly released bits
        if pressed:
            low = 0 if pressed & FROM_LEFT_1ST else (2 if pressed & RIGHTMOST else 1)
            code = mods | low
            return f"\x1b[<{code};{col};{row}M"
        if released:
            low = 0 if released & FROM_LEFT_1ST else (2 if released & RIGHTMOST else 1)
            code = mods | low
            return f"\x1b[<{code};{col};{row}m"
        return ""

    def _decode_key_event(self, vk: int, ch: str, ctrl_state: int,
                          shift_mask: int, ctrl_mask: int) -> str:
        """Map a KEY_EVENT_RECORD to the VT sequence the shared parser expects."""
        shift = bool(ctrl_state & shift_mask)
        ctrl = bool(ctrl_state & ctrl_mask)
        LEFT_ALT = 0x0002
        RIGHT_ALT = 0x0001
        alt = bool(ctrl_state & (LEFT_ALT | RIGHT_ALT))
        VK_TAB = 0x09
        if vk == VK_TAB:
            return "\x1b[Z" if shift else "\t"
        # Modified arrows / Home / End / Delete: emit the xterm modified-CSI form
        # (ESC[1;<mod><final>, or ESC[3;<mod>~ for Delete) so selection-aware
        # widgets see key.shift / key.ctrl. mod = 1 + bitmask(shift=1,alt=2,ctrl=4).
        if shift or ctrl or alt:
            final = _WINDOWS_VK_FINAL.get(vk)
            if final is not None:
                bits = (1 if shift else 0) | (2 if alt else 0) | (4 if ctrl else 0)
                mod = 1 + bits
                if final == "3~":  # Delete
                    return f"\x1b[3;{mod}~"
                return f"\x1b[1;{mod}{final}"
            # Ctrl+A..Z with no nav VK falls through to the ctrl-char path below
            # (the console already decoded it into ``ch`` as 0x01..0x1a).
        nav = _WINDOWS_VK.get(vk)
        if nav is not None:
            return nav
        # Printable / control char: use the unicode char the console decoded.
        if ch and ch != "\x00":
            return ch
        return ""

    def _run_windows_msvcrt(self) -> None:
        try:
            import msvcrt
        except ImportError:
            return
        while not self._stop.is_set():
            if not msvcrt.kbhit():
                self._stop.wait(0.02)
                continue
            ch = msvcrt.getwch()
            # Windows returns '\x00' or '\xe0' as a prefix for function/arrow
            # keys, followed by a scan code (classic conhost mode). Translate
            # the known ones to the VT escape sequences the shared parser uses.
            if ch in ("\x00", "\xe0"):
                code = msvcrt.getwch()
                seq = _WINDOWS_SCANCODES.get(code)
                if seq is not None:
                    self.scheduler.post((EVENT_INPUT, seq))
                continue
            # In VT-input mode the key may arrive as a real escape sequence
            # delivered one char at a time: ESC, '[', 'Z', ... Reassemble it.
            if ch == "\x1b":
                ch = self._read_windows_escape(msvcrt, ch)
            self.scheduler.post((EVENT_INPUT, ch))

    def _read_windows_escape(self, msvcrt: Any, first: str) -> str:
        """Accumulate a CSI/SS3 escape sequence char-by-char from msvcrt.

        Starts with the ESC already read. Reads the introducer ('[' or 'O')
        then parameter/intermediate bytes until the final byte (a letter or
        '~'), with a short bounded wait so a lone ESC key still flushes.
        """
        seq = first
        # Wait briefly for the introducer; a bare ESC press has nothing after.
        if not self._wait_kbhit(msvcrt, 0.02):
            return seq
        intro = msvcrt.getwch()
        seq += intro
        if intro not in ("[", "O"):
            # ESC + a printable = meta/alt+key; parser handles that pair.
            return seq
        # Read until a final byte: a letter, or '~' for the "\x1b[3~" family.
        for _ in range(8):  # bound the sequence length defensively
            if not self._wait_kbhit(msvcrt, 0.02):
                break
            c = msvcrt.getwch()
            seq += c
            if c.isalpha() or c == "~":
                break
        return seq

    @staticmethod
    def _wait_kbhit(msvcrt: Any, timeout: float) -> bool:
        """Return True if a key becomes available within ``timeout`` seconds."""
        import time

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if msvcrt.kbhit():
                return True
            time.sleep(0.001)
        return False


# Windows extended-key scan codes -> VT escape sequences (parsed like xterm).
_WINDOWS_SCANCODES: dict[str, str] = {
    "H": "\x1b[A",   # up
    "P": "\x1b[B",   # down
    "M": "\x1b[C",   # right
    "K": "\x1b[D",   # left
    "G": "\x1b[H",   # home
    "O": "\x1b[F",   # end
    "S": "\x1b[3~",  # delete
    "I": "\x1b[5~",  # page up
    "Q": "\x1b[6~",  # page down
    "\x0f": "\x1b[Z",  # shift+tab (BackTab)
}


# Windows virtual-key codes -> VT escape sequences, for the ReadConsoleInputW
# path (Tab/Shift-Tab handled separately in _decode_key_event).
_WINDOWS_VK: dict[int, str] = {
    0x08: "\x7f",     # VK_BACK (Backspace) -> DEL, matches POSIX
    0x0D: "\r",       # VK_RETURN
    0x1B: "\x1b",     # VK_ESCAPE
    0x25: "\x1b[D",   # VK_LEFT
    0x26: "\x1b[A",   # VK_UP
    0x27: "\x1b[C",   # VK_RIGHT
    0x28: "\x1b[B",   # VK_DOWN
    0x24: "\x1b[H",   # VK_HOME
    0x23: "\x1b[F",   # VK_END
    0x2E: "\x1b[3~",  # VK_DELETE
    0x21: "\x1b[5~",  # VK_PRIOR (Page Up)
    0x22: "\x1b[6~",  # VK_NEXT (Page Down)
}


# VK -> the CSI final byte used when a modifier (shift/ctrl/alt) is held, so the
# reader can emit ESC[1;<mod><final> (or ESC[3;<mod>~ for Delete). Only keys that
# are meaningful to modify for text editing/selection are listed.
_WINDOWS_VK_FINAL: dict[int, str] = {
    0x25: "D",   # VK_LEFT
    0x26: "A",   # VK_UP
    0x27: "C",   # VK_RIGHT
    0x28: "B",   # VK_DOWN
    0x24: "H",   # VK_HOME
    0x23: "F",   # VK_END
    0x2E: "3~",  # VK_DELETE
}
