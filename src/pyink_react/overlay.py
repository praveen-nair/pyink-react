"""Overlay compositing: draw a floating Surface on top of a base Surface.

Overlays (toasts, dialogs, command palettes) float ABOVE the normal inline
content instead of taking a slot in the layout flow. There is no z-buffer of
cells in this renderer -- a ``Surface`` is a list of already-styled strings --
so compositing means replacing a horizontal span of visible cells on a base
line with the overlay line's cells, keeping both sides' ANSI styling intact.

The one subtlety is width: a styled string carries zero-width ANSI escape
bytes, so slicing it by ``str`` index would cut mid-escape and corrupt color
state. We therefore walk each line cell-by-cell (a cell = one visible column,
including any escape codes that precede its printable char), and reassemble.

Public entry point: :func:`composite`, used by the reconciler each paint.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .style import visible_width

if TYPE_CHECKING:  # pragma: no cover
    from .layout import Surface


# A control sequence introducer run we must keep attached to the following
# printable cell: ESC [ ... final-letter  (CSI) or ESC ] ... (BEL|ESC \) (OSC).
_RESET = "\x1b[0m"


def _split_cells(line: str) -> list[str]:
    """Split a styled line into visible cells.

    Each returned chunk renders as exactly ONE visible column and carries any
    ANSI escape sequences that immediately precede its printable character, so
    concatenating a slice of chunks yields a valid styled substring. Trailing
    escapes (e.g. a final reset) are appended to the last cell.
    """
    cells: list[str] = []
    pending = ""  # escape bytes awaiting their printable char
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "\x1b" and i + 1 < n:
            nxt = line[i + 1]
            if nxt == "[":  # CSI: ESC [ ... <final 0x40-0x7E>
                j = i + 2
                while j < n and not ("\x40" <= line[j] <= "\x7e"):
                    j += 1
                pending += line[i : j + 1]
                i = j + 1
                continue
            if nxt == "]":  # OSC: ESC ] ... (BEL | ESC \)
                j = i + 2
                while j < n:
                    if line[j] == "\x07":
                        j += 1
                        break
                    if line[j] == "\x1b" and j + 1 < n and line[j + 1] == "\\":
                        j += 2
                        break
                    j += 1
                pending += line[i:j]
                i = j
                continue
        # printable column
        cells.append(pending + ch)
        pending = ""
        i += 1
    if pending:
        if cells:
            cells[-1] = cells[-1] + pending
        else:
            cells.append(pending)
    return cells


def _overlay_line_onto(base: str, overlay: str, x: int, base_width: int) -> str:
    """Return ``base`` with ``overlay`` drawn starting at visible column ``x``.

    Both strings may carry ANSI styling. The overlay fully REPLACES the base
    cells it covers (opaque). A leading reset is injected before the overlay
    span and after it, so the overlay's colors never bleed into the base and
    the base's colors never bleed into the overlay.
    """
    base_cells = _split_cells(base)
    ow = visible_width(overlay)
    # Pad the base out to at least x so an overlay past the line end still lands.
    if len(base_cells) < x + ow:
        base_cells = base_cells + [" "] * (x + ow - len(base_cells))
    left = "".join(base_cells[:x])
    right = "".join(base_cells[x + ow :])
    # Reset before overlay so inherited base style does not apply; reset after
    # so overlay style does not leak into the right-hand base cells.
    sep_left = _RESET if left else ""
    sep_right = _RESET if right else ""
    return f"{left}{sep_left}{overlay}{sep_right}{right}"


def _position_xy(
    position: str,
    offset: tuple[int, int],
    anchor: tuple[int, int] | None,
    base_w: int,
    base_h: int,
    ov_w: int,
    ov_h: int,
) -> tuple[int, int]:
    """Compute the top-left (x, y) where an overlay of (ov_w, ov_h) is drawn."""
    dx, dy = offset
    if position == "anchor" and anchor is not None:
        return anchor[0] + dx, anchor[1] + dy

    cx = max(0, (base_w - ov_w) // 2)
    cy = max(0, (base_h - ov_h) // 2)
    right = max(0, base_w - ov_w)
    bottom = max(0, base_h - ov_h)

    table = {
        "center": (cx, cy),
        "top": (cx, 0),
        "bottom": (cx, bottom),
        "left": (0, cy),
        "right": (right, cy),
        "top-left": (0, 0),
        "top-right": (right, 0),
        "bottom-left": (0, bottom),
        "bottom-right": (right, bottom),
    }
    x, y = table.get(position, (cx, cy))
    return x + dx, y + dy


def composite(
    base: "Surface",
    overlay: "Surface",
    *,
    position: str = "center",
    offset: tuple[int, int] = (0, 0),
    anchor: tuple[int, int] | None = None,
) -> "Surface":
    """Composite ``overlay`` on top of ``base`` and return a new Surface.

    The base surface is grown (down and/or right with blank cells) if the
    positioned overlay would extend past it, so an overlay is never clipped.
    The returned surface's ``width``/``height`` reflect the union extent.
    """
    from .layout import Surface

    base_lines = list(base.lines)
    base_w = base.width or (max((visible_width(l) for l in base_lines), default=0))
    base_h = len(base_lines)
    ov_lines = list(overlay.lines)
    ov_w = overlay.width or max((visible_width(l) for l in ov_lines), default=0)
    ov_h = len(ov_lines)
    if ov_h == 0:
        return base

    x, y = _position_xy(position, offset, anchor, base_w, base_h, ov_w, ov_h)
    x = max(0, x)
    y = max(0, y)

    # Grow the base DOWN with blank lines if the overlay reaches past the bottom.
    needed_h = y + ov_h
    while len(base_lines) < needed_h:
        base_lines.append("")

    # Ensure every base line we touch is at least base_w wide so compositing
    # has cells to replace (overlay may sit at the right edge).
    out: list[str] = []
    for row, line in enumerate(base_lines):
        oi = row - y
        if 0 <= oi < ov_h:
            out.append(_overlay_line_onto(line, ov_lines[oi], x, base_w))
        else:
            out.append(line)

    new_w = max(base_w, x + ov_w)
    return Surface(out, new_w, len(out))
