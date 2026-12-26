"""Parse raw terminal input into Ink-style ``(input, Key)`` pairs.

Kept pure and platform-independent so it can be unit-tested without a TTY.
The reader (input_reader.py) collects raw text chunks and feeds them here.

Ink's model: ``input`` is the literal character(s) typed; ``key`` is a Key
with booleans set for special/modifier keys. For an escape sequence like an
arrow, ``input`` is empty and the matching Key flag is True. For a normal
character, ``input`` is that character and most Key flags are False (Ctrl and
meta are detected where the control byte makes it unambiguous).
"""

from __future__ import annotations

from .key import Key
from .mouse import (
    MOUSE_LEFT,
    MOUSE_MIDDLE,
    MOUSE_MOVE,
    MOUSE_NONE,
    MOUSE_PRESS,
    MOUSE_RELEASE,
    MOUSE_RIGHT,
    MOUSE_SCROLL,
    MouseEvent,
)

# CSI / SS3 sequences -> Key kwargs. Covers the common xterm variants.
_ESCAPE_SEQUENCES: dict[str, dict[str, bool]] = {
    "[A": {"up_arrow": True},
    "[B": {"down_arrow": True},
    "[C": {"right_arrow": True},
    "[D": {"left_arrow": True},
    "OA": {"up_arrow": True},
    "OB": {"down_arrow": True},
    "OC": {"right_arrow": True},
    "OD": {"left_arrow": True},
    "[H": {"home": True},
    "[F": {"end": True},
    "[1~": {"home": True},
    "[4~": {"end": True},
    "[3~": {"delete": True},
    "[5~": {"page_up": True},
    "[6~": {"page_down": True},
    "[Z": {"shift": True, "tab": True},
}


# Base final-byte -> Key kwargs for CSI sequences that can carry a modifier
# parameter, e.g. ESC[1;2C (shift+right) or ESC[1;5D (ctrl+left). xterm encodes
# the modifier as (1 + bitmask) where bitmask: 1=shift, 2=alt, 4=ctrl.
_CSI_FINAL_KEYS: dict[str, dict[str, bool]] = {
    "A": {"up_arrow": True},
    "B": {"down_arrow": True},
    "C": {"right_arrow": True},
    "D": {"left_arrow": True},
    "H": {"home": True},
    "F": {"end": True},
}


def _mods_from_param(param: int) -> dict[str, bool]:
    """Decode an xterm modifier parameter (1 + bitmask) into Key flags."""
    bits = max(0, param - 1)
    return {
        "shift": bool(bits & 1),
        "meta": bool(bits & 2),
        "ctrl": bool(bits & 4),
    }


def parse(data: str) -> list[tuple[str, Key] | MouseEvent]:
    """Turn a raw input chunk into ``(input, Key)`` pairs and ``MouseEvent``s.

    Keyboard events are ``(input, Key)`` tuples; mouse reports (SGR, the
    ``ESC[<b;x;yM/m`` form) become :class:`~pyink_react.mouse.MouseEvent`
    objects. The dispatcher branches on the element type.
    """
    events: list[tuple[str, Key] | MouseEvent] = []
    i = 0
    n = len(data)
    while i < n:
        ch = data[i]

        # Escape sequences.
        if ch == "\x1b":
            # SGR mouse report: ESC [ < b ; x ; y (M|m)
            mouse, consumed = _match_sgr_mouse(data, i)
            if mouse is not None:
                events.append(mouse)
                i += consumed
                continue
            seq, consumed = _match_escape(data, i)
            if seq is not None:
                events.append(("", Key(**_ESCAPE_SEQUENCES[seq])))
                i += consumed
                continue
            # Modified CSI (shift/ctrl/alt + arrow / home / end):
            #   ESC [ 1 ; <mod> <final>  e.g. ESC[1;2C = shift+right.
            #   ESC [ 3 ; <mod> ~        e.g. ESC[3;5~ = ctrl+delete.
            mkey, consumed = _match_modified_csi(data, i)
            if mkey is not None:
                events.append(("", mkey))
                i += consumed
                continue
            # Lone ESC, or meta+char (ESC then a printable).
            if i + 1 < n and data[i + 1] not in ("[", "O"):
                nxt = data[i + 1]
                events.append((nxt, Key(meta=True)))
                i += 2
                continue
            events.append(("", Key(escape=True)))
            i += 1
            continue

        # Control characters.
        if ch == "\r" or ch == "\n":
            events.append(("", Key(return_=True)))
            i += 1
            continue
        if ch == "\t":
            events.append(("", Key(tab=True)))
            i += 1
            continue
        if ch == "\x7f" or ch == "\x08":
            events.append(("", Key(backspace=True)))
            i += 1
            continue
        code = ord(ch)
        if 1 <= code <= 26 and ch not in ("\r", "\n", "\t"):
            # Ctrl+letter: 0x01..0x1a -> 'a'..'z'
            letter = chr(code + ord("a") - 1)
            events.append((letter, Key(ctrl=True)))
            i += 1
            continue

        # Printable character.
        events.append((ch, Key()))
        i += 1
    return events


def _match_modified_csi(data: str, start: int) -> tuple["Key | None", int]:
    """Match a modifier-carrying CSI sequence at ``data[start]`` (ESC).

    Handles two xterm forms:
      * ``ESC[1;<mod><final>`` where final is one of A/B/C/D/H/F -> a modified
        arrow / Home / End (e.g. ``ESC[1;2C`` = shift+right).
      * ``ESC[3;<mod>~`` -> a modified Delete (e.g. ``ESC[3;5~`` = ctrl+delete).

    Returns ``(Key, bytes_consumed_including_ESC)`` or ``(None, 0)``.
    """
    if not data.startswith("\x1b[", start):
        return None, 0
    j = start + 2
    n = len(data)
    # First parameter (1 for arrows/home/end, 3 for delete, etc.).
    p1 = ""
    while j < n and data[j].isdigit():
        p1 += data[j]
        j += 1
    if j >= n or data[j] != ";" or p1 == "":
        return None, 0
    j += 1
    p2 = ""
    while j < n and data[j].isdigit():
        p2 += data[j]
        j += 1
    if j >= n or p2 == "":
        return None, 0
    final = data[j]
    j += 1
    mods = _mods_from_param(int(p2))
    if final in _CSI_FINAL_KEYS and p1 == "1":
        return Key(**{**_CSI_FINAL_KEYS[final], **mods}), (j - start)
    if final == "~" and p1 == "3":
        return Key(delete=True, **mods), (j - start)
    if final == "~" and p1 in ("5", "6"):
        flag = "page_up" if p1 == "5" else "page_down"
        return Key(**{flag: True, **mods}), (j - start)
    if final == "~" and p1 in ("1", "7"):
        return Key(home=True, **mods), (j - start)
    if final == "~" and p1 in ("4", "8"):
        return Key(end=True, **mods), (j - start)
    return None, 0


def _match_escape(data: str, start: int) -> tuple[str | None, int]:
    """Try to match a known escape sequence starting at ``data[start]`` (ESC).

    Returns ``(sequence_key, bytes_consumed_including_ESC)`` or ``(None, 0)``.
    """
    rest = data[start + 1 :]
    # Longest-first so "[1~" wins over a hypothetical "[1".
    for seq in sorted(_ESCAPE_SEQUENCES, key=len, reverse=True):
        if rest.startswith(seq):
            return seq, 1 + len(seq)
    return None, 0


def _match_sgr_mouse(data: str, start: int) -> tuple[MouseEvent | None, int]:
    """Match an SGR mouse report ``ESC[<b;x;y(M|m)`` at ``data[start]``.

    Returns ``(MouseEvent, bytes_consumed)`` or ``(None, 0)``. SGR mode (1006)
    is the modern, unambiguous encoding: a decimal button code and 1-based
    column/row, ended by ``M`` for press/motion or ``m`` for release. We
    translate to a zero-based :class:`MouseEvent`.
    """
    if not data.startswith("\x1b[<", start):
        return None, 0
    j = start + 3
    n = len(data)
    # Read "b;x;y" then a final M/m. Coordinates may be NEGATIVE: some consoles
    # (notably Windows conhost) report a row/col of -1/-2 when the pointer moves
    # above or left of the window's top-left origin. Accept a leading '-' so the
    # report still parses as a mouse event and is swallowed — otherwise the
    # bytes fall through to the keyboard path and get inserted as literal text
    # (e.g. "[<35;69;-1M" appearing inside a TextInput).
    num = ""
    parts: list[int] = []
    final = ""

    def _to_int(s: str) -> int:
        # Tolerate an empty or lone-'-' field (treat as 0) rather than crashing.
        try:
            return int(s)
        except ValueError:
            return 0

    while j < n:
        c = data[j]
        if c.isdigit() or (c == "-" and num == ""):
            num += c
            j += 1
        elif c == ";":
            parts.append(_to_int(num))
            num = ""
            j += 1
        elif c in ("M", "m"):
            parts.append(_to_int(num))
            final = c
            j += 1
            break
        else:
            return None, 0  # malformed; let normal parsing try
    if final == "" or len(parts) != 3:
        return None, 0

    b, col, row = parts
    x = max(0, col - 1)
    y = max(0, row - 1)

    shift = bool(b & 0x04)
    meta = bool(b & 0x08)
    ctrl = bool(b & 0x10)
    is_motion = bool(b & 0x20)
    is_wheel = bool(b & 0x40)

    low = b & 0x03
    if is_wheel:
        event = MouseEvent(
            x, y, action=MOUSE_SCROLL, button=MOUSE_NONE,
            scroll=(-1 if low == 0 else 1),
            shift=shift, ctrl=ctrl, meta=meta,
        )
        return event, (j - start)

    button = {0: MOUSE_LEFT, 1: MOUSE_MIDDLE, 2: MOUSE_RIGHT, 3: MOUSE_NONE}.get(low, MOUSE_LEFT)
    if is_motion:
        action = MOUSE_MOVE
        # A motion with no button held reports button bits = 3 -> MOUSE_NONE.
    elif final == "m":
        action = MOUSE_RELEASE
    else:
        action = MOUSE_PRESS
    event = MouseEvent(
        x, y, action=action, button=button,
        shift=shift, ctrl=ctrl, meta=meta,
    )
    return event, (j - start)
