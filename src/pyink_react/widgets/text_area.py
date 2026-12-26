"""TextArea: a multiline editable text field.

Controlled like :func:`TextInput` — the parent owns ``value`` (a string that may
contain ``\\n``) and updates it from ``on_change``; the widget tracks only the
cursor. Enter inserts a newline; submit is an explicit key (Ctrl+D by default,
reported by the input layer as ``key.ctrl`` with ``inp == "d"``) so Enter can
be used for new lines.

    value, set_value = use_state("")
    TextArea(value=value, on_change=set_value, on_submit=save, rows=6)

Supported keys: printable insert, Enter (newline), Backspace, Delete,
Left/Right/Up/Down, Home/End (line start/end). ``rows`` fixes the visible height
(the view scrolls to keep the cursor line visible); omit for auto height.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_input, use_mouse, use_state, use_zone
from ..mouse import MOUSE_LEFT, MOUSE_MOVE, MOUSE_PRESS, MOUSE_RELEASE
from ._text_edit import (
    delete_selection,
    replace_selection,
    selected_text,
    selection_range,
    word_left,
    word_right,
)

_counter = [0]


def _next_auto() -> int:
    _counter[0] += 1
    return _counter[0]


def _line_col(value: str, cursor: int) -> tuple[int, int]:
    """Return (line_index, column) for a flat cursor offset into ``value``."""
    before = value[:cursor]
    line = before.count("\n")
    col = len(before) - (before.rfind("\n") + 1)
    return line, col


def _offset(value: str, line: int, col: int) -> int:
    """Inverse of _line_col: clamp (line, col) back to a flat offset."""
    lines = value.split("\n")
    line = max(0, min(line, len(lines) - 1))
    col = max(0, min(col, len(lines[line])))
    return sum(len(l) + 1 for l in lines[:line]) + col


def _scroll_top(cur_line: int, n_lines: int, rows: int | None) -> int:
    """Top visible line so the cursor line stays within a fixed-height view."""
    if rows is None or n_lines <= rows:
        return 0
    return max(0, min(cur_line - rows + 1, n_lines - rows))


def TextArea(
    *,
    value: str = "",
    on_change: Callable[[str], None] | None = None,
    on_submit: Callable[[str], None] | None = None,
    on_copy: Callable[[str], None] | None = None,
    placeholder: str = "",
    focus: bool = True,
    rows: int | None = None,
    show_cursor: bool = True,
):
    """A multiline text field. Returns a column Box of line Texts.

    Selection works like TextInput (shift+arrows/word/home/end, Ctrl+A,
    replace-on-type, Ctrl+C -> ``on_copy``), plus click / click-drag to position
    and select across lines. Up/Down extend the selection when Shift is held.
    """
    cursor, set_cursor = use_state(len(value))
    anchor, set_anchor = use_state(None)
    dragging, set_dragging = use_state(False)
    zone_id, _ = use_state(lambda: f"textarea:{_next_auto()}")

    if cursor > len(value):
        cursor = len(value)
        set_cursor(len(value))
    if anchor is not None and anchor > len(value):
        anchor = len(value)
        set_anchor(len(value))

    def move(new_cursor: int, extend: bool) -> None:
        new_cursor = max(0, min(new_cursor, len(value)))
        if extend:
            if anchor is None:
                set_anchor(cursor)
        else:
            set_anchor(None)
        set_cursor(new_cursor)

    def commit(new_value: str, new_cursor: int) -> None:
        if on_change is not None:
            on_change(new_value)
        set_anchor(None)
        set_cursor(max(0, min(new_cursor, len(new_value))))

    def handle(inp: str, key) -> None:  # noqa: ANN001
        # Submit: Ctrl+D (the input layer reports this as key.ctrl + "d").
        if key.ctrl and inp == "d":
            if on_submit is not None:
                on_submit(value)
            return
        # Copy the selection. Ctrl+C is reserved by the terminal for interrupt
        # (the render loop exits on it), so copy is bound to Ctrl+Y instead.
        if key.ctrl and inp == "y":
            sel = selected_text(value, cursor, anchor)
            if sel and on_copy is not None:
                on_copy(sel)
            return
        if key.ctrl and inp == "a":
            set_anchor(0)
            set_cursor(len(value))
            return
        if key.return_:
            nv, nc = replace_selection(value, cursor, anchor, "\n")
            commit(nv, nc)
            return
        if key.left_arrow:
            if not key.shift and not key.ctrl:
                span = selection_range(cursor, anchor)
                if span is not None:
                    set_anchor(None)
                    set_cursor(span[0])
                    return
            target = word_left(value, cursor) if key.ctrl else cursor - 1
            move(target, key.shift)
            return
        if key.right_arrow:
            if not key.shift and not key.ctrl:
                span = selection_range(cursor, anchor)
                if span is not None:
                    set_anchor(None)
                    set_cursor(span[1])
                    return
            target = word_right(value, cursor) if key.ctrl else cursor + 1
            move(target, key.shift)
            return
        if key.up_arrow:
            ln, col = _line_col(value, cursor)
            move(_offset(value, ln - 1, col), key.shift)
            return
        if key.down_arrow:
            ln, col = _line_col(value, cursor)
            move(_offset(value, ln + 1, col), key.shift)
            return
        if key.home:
            ln, _ = _line_col(value, cursor)
            move(_offset(value, ln, 0), key.shift)
            return
        if key.end:
            ln, _ = _line_col(value, cursor)
            move(_offset(value, ln, len(value.split("\n")[ln])), key.shift)
            return
        if key.backspace:
            if selection_range(cursor, anchor) is not None:
                nv, nc = delete_selection(value, cursor, anchor)
                commit(nv, nc)
            elif cursor > 0:
                commit(value[: cursor - 1] + value[cursor:], cursor - 1)
            return
        if key.delete:
            if selection_range(cursor, anchor) is not None:
                nv, nc = delete_selection(value, cursor, anchor)
                commit(nv, nc)
            elif cursor < len(value):
                commit(value[:cursor] + value[cursor + 1 :], cursor)
            return
        if key.ctrl or key.meta or key.escape or key.tab or not inp:
            return
        nv, nc = replace_selection(value, cursor, anchor, inp)
        commit(nv, nc)

    use_input(handle, is_active=focus)

    # Scroll offset depends on the cursor line; computed here so the mouse
    # handler and the renderer agree on which value line a screen row maps to.
    n_lines = value.count("\n") + 1
    cur_line, _ = _line_col(value, cursor)
    top = _scroll_top(cur_line, n_lines, rows)

    rect = use_zone(zone_id)

    def on_mouse(ev: Any) -> None:
        if not focus:
            return
        from ..reconciler import current_loop

        loop = current_loop()
        live = loop.zone_rect(zone_id) if loop is not None else None
        box = live if live is not None else rect
        if box is None:
            return
        x, y, w, h = box

        def offset_at(ev_x: int, ev_y: int) -> int:
            line = top + max(0, ev_y - y)
            col = max(0, ev_x - x)
            return _offset(value, line, col)

        if ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT and ev.hits(x, y, w, h):
            off = offset_at(ev.x, ev.y)
            set_anchor(off)
            set_cursor(off)
            set_dragging(True)
        elif ev.action == MOUSE_MOVE and ev.button == MOUSE_LEFT and dragging:
            set_cursor(offset_at(ev.x, ev.y))
        elif ev.action == MOUSE_RELEASE and dragging:
            set_dragging(False)
            if anchor == cursor:
                set_anchor(None)

    use_mouse(on_mouse, is_active=focus)

    el = _render(value, cursor, anchor, placeholder, focus, rows, show_cursor, top)
    return el.with_props(_zone_id=zone_id)


def _render(value, cursor, anchor, placeholder, focus, rows, show_cursor, top):  # noqa: ANN001
    if value == "":
        if placeholder:
            body = [Text(placeholder, dim_color=True)]
        elif focus and show_cursor:
            body = [Text(_inverse(" "))]
        else:
            body = [Text("")]
        return Box(*body, flex_direction="column")

    lines = value.split("\n")
    cur_line, cur_col = _line_col(value, cursor)
    span = selection_range(cursor, anchor)
    # Precompute each line's flat start offset so we can intersect the selection
    # span with each line.
    starts: list[int] = []
    acc = 0
    for ln in lines:
        starts.append(acc)
        acc += len(ln) + 1

    def render_line(i: int, line: str):  # noqa: ANN001
        line_start = starts[i]
        line_end = line_start + len(line)
        # Selection intersection for this line (columns).
        sel_lo = sel_hi = None
        if span is not None:
            lo, hi = span
            a = max(lo, line_start)
            b = min(hi, line_end)
            if a < b:
                sel_lo = a - line_start
                sel_hi = b - line_start
        drawing_cursor = focus and show_cursor and i == cur_line and span is None

        if sel_lo is not None:
            return Text(
                line[:sel_lo],
                _inverse(line[sel_lo:sel_hi] or " "),
                line[sel_hi:],
            )
        if drawing_cursor:
            if cur_col >= len(line):
                return Text(line, _inverse(" "))
            return Text(line[:cur_col], _inverse(line[cur_col]), line[cur_col + 1 :])
        return Text(line if line else " ")

    rendered = [render_line(i, ln) for i, ln in enumerate(lines)]

    # Fixed-height viewport: slice to the scrolled window computed by the caller.
    if rows is not None and len(rendered) > rows:
        rendered = rendered[top:top + rows]

    return Box(*rendered, flex_direction="column")


def _inverse(s: str):
    return Text(s, inverse=True)
