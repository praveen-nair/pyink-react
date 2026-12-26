"""TextInput: a single-line editable text field (like ink-text-input).

Controlled component: the parent owns ``value`` and updates it from
``on_change``. The widget tracks only its own cursor position. It edits text
only while ``focus`` is True, so several inputs can share the screen and the
focused one receives keystrokes (wire ``focus`` to ``use_focus``).

    value, set_value = use_state("")
    TextInput(value=value, on_change=set_value, on_submit=handle_submit)

Supported keys: printable insert (replaces an active selection), Backspace,
Delete, Left/Right (Ctrl+Left/Right = word), Home/End, Enter (fires on_submit),
Ctrl+A (select all), Ctrl+Y (copy selection via on_copy). Hold Shift with any
motion key to extend a selection. Mouse: click to position the caret, drag to
select. Backspace is accepted as both 0x7f and 0x08 so it works across
bash/mintty and the Windows consoles.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Text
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


def TextInput(
    *,
    value: str = "",
    on_change: Callable[[str], None] | None = None,
    on_submit: Callable[[str], None] | None = None,
    on_copy: Callable[[str], None] | None = None,
    placeholder: str = "",
    focus: bool = True,
    mask: str | None = None,
    show_cursor: bool = True,
):
    """A single-line text field. Returns a Text element with a cursor.

    ``on_copy`` is called with the selected text when Ctrl+Y is pressed while a
    selection exists (the host decides whether to touch a clipboard). With a
    ``mask``, copy yields the real value, not the masked display.
    """
    # Cursor index into ``value`` (0..len). Clamped on every render so an
    # external value change keeps the cursor in range.
    cursor, set_cursor = use_state(len(value))
    # Selection anchor: None means no selection; the span is anchor..cursor.
    anchor, set_anchor = use_state(None)
    dragging, set_dragging = use_state(False)
    zone_id, _ = use_state(lambda: f"textinput:{_next_auto()}")

    if cursor > len(value):
        cursor = len(value)
        set_cursor(len(value))
    if anchor is not None and anchor > len(value):
        anchor = len(value)
        set_anchor(len(value))

    def move(new_cursor: int, extend: bool) -> None:
        """Move the cursor, extending or collapsing the selection."""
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
        if key.return_:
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
        if key.home:
            move(0, key.shift)
            return
        if key.end:
            move(len(value), key.shift)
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
        # Printable insertion (may be multiple chars from a paste); replaces any
        # active selection.
        nv, nc = replace_selection(value, cursor, anchor, inp)
        commit(nv, nc)

    use_input(handle, is_active=focus)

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

        def offset_at(ev_x: int) -> int:
            return max(0, min(ev_x - x, len(value)))

        if ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT and ev.hits(x, y, w, h):
            off = offset_at(ev.x)
            set_anchor(off)
            set_cursor(off)
            set_dragging(True)
        elif ev.action == MOUSE_MOVE and ev.button == MOUSE_LEFT and dragging:
            set_cursor(offset_at(ev.x))
        elif ev.action == MOUSE_RELEASE and dragging:
            set_dragging(False)
            # A click with no drag collapses the (empty) selection.
            if anchor == cursor:
                set_anchor(None)

    use_mouse(on_mouse, is_active=focus)

    el = _render(value, cursor, anchor, placeholder, focus, mask, show_cursor)
    return el.with_props(_zone_id=zone_id)


def _render(value, cursor, anchor, placeholder, focus, mask, show_cursor):  # noqa: ANN001
    # Empty + placeholder: show the placeholder dimmed (with cursor on its head
    # when focused), matching ink-text-input.
    if value == "":
        if placeholder:
            if focus and show_cursor and placeholder:
                head = _inverse(placeholder[0])
                return Text(head, _dim(placeholder[1:]))
            return Text(placeholder, dim_color=True)
        if focus and show_cursor:
            return Text(_inverse(" "))
        return Text("")

    display = mask * len(value) if mask else value
    span = selection_range(cursor, anchor)

    # With a selection, draw the selected run reverse-video. The caret is at the
    # active end of the selection, so no separate cursor cell is drawn.
    if span is not None:
        lo, hi = span
        return Text(display[:lo], _inverse(display[lo:hi]), display[hi:])

    if not (focus and show_cursor):
        return Text(display)

    # No selection: draw the cursor as an inverse cell at ``cursor`` (or a
    # trailing inverse space when the cursor is past the end).
    if cursor >= len(display):
        return Text(display, _inverse(" "))
    before = display[:cursor]
    at = display[cursor]
    after = display[cursor + 1 :]
    return Text(before, _inverse(at), after)


def _inverse(s: str):
    return Text(s, inverse=True)


def _dim(s: str):
    return Text(s, dim_color=True)
