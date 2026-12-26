"""ScrollView: a fixed-height viewport over long content, with scrolling.

Give it the content as a list of lines (strings or Text/elements) and a
``height``; it shows a window into them and scrolls. Keyboard: Up/Down line,
PgUp/PgDn page, Home/End jump to ends (active while ``focus`` is True). Mouse:
the wheel scrolls when the pointer is over the view, and you can click or drag
on the right-hand scrollbar track to jump/scrub the position (mouse mode must
be enabled with ``enable_mouse()`` before ``render``). A right-hand scrollbar
track shows the current position.

    lines = [f"log line {i}" for i in range(200)]
    ScrollView(lines=lines, height=10)

``follow=True`` keeps the view pinned to the bottom (tail mode) until the user
scrolls up — useful for live logs. Pass elements instead of strings for colored
rows; a scrollbar is drawn unless ``scrollbar=False``.
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text
from ..hooks import use_input, use_mouse, use_state, use_zone
from ..reconciler import current_loop

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


def ScrollView(
    *,
    lines: list[Any],
    height: int = 10,
    focus: bool = True,
    follow: bool = False,
    scrollbar: bool = True,
    scrollbar_color: str | None = "bright_black",
):
    """A scrollable fixed-height viewport. Returns a row Box (content + bar)."""
    n = len(lines)
    height = max(1, height)
    max_top = max(0, n - height)

    top, set_top = use_state(0)
    # Was the view pinned to the bottom on the previous render? (for follow mode)
    was_at_bottom, set_was_at_bottom = use_state(True)
    zone_id, _ = use_state(lambda: f"scrollview:{_next_auto()}")
    bar_zone_id, _ = use_state(lambda: f"scrollview-bar:{_next_auto()}")
    # Drag state: True while a left-drag on the scrollbar is in progress.
    dragging, set_dragging = use_state(False)

    # Follow/tail: if enabled and the user was at the bottom, stay pinned as new
    # lines arrive. clamp top into range every render (content may have shrunk).
    if follow and was_at_bottom:
        top = max_top
    top = max(0, min(top, max_top))

    def go(new_top: int) -> None:
        clamped = max(0, min(new_top, max_top))
        set_top(clamped)
        set_was_at_bottom(clamped >= max_top)

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if key.up_arrow:
            go(top - 1)
        elif key.down_arrow:
            go(top + 1)
        elif key.page_up:
            go(top - height)
        elif key.page_down:
            go(top + height)
        elif key.home:
            go(0)
        elif key.end:
            go(max_top)

    use_input(handle, is_active=focus)

    # The view's rect from the LAST paint, for scoping wheel events. Note the
    # handler below reads rects LIVE from the loop at event time (not these
    # closed-over values) so the very first click after launch — before this
    # render's closure ever sees a non-None rect — still hit-tests correctly.
    rect = use_zone(zone_id)

    def top_for_bar_row(bar_rect, cell_y: int) -> int:  # noqa: ANN001
        # Map an absolute cell row on the scrollbar track to a scroll position:
        # the top of the track => top of content, the bottom => max_top.
        if bar_rect is None or max_top == 0:
            return top
        _bx, by, _bw, bh = bar_rect
        if bh <= 1:
            return top
        frac = (cell_y - by) / (bh - 1)
        frac = max(0.0, min(1.0, frac))
        return round(frac * max_top)

    def on_mouse(ev) -> None:  # noqa: ANN001
        # Read geometry live from the current frame so a click on frame 1 works.
        loop = current_loop()
        live_rect = loop.zone_rect(zone_id) if loop else rect
        bar_rect = loop.zone_rect(bar_zone_id) if loop else None
        # Wheel: scroll when the pointer is over the view (or before first paint).
        if ev.action == "scroll":
            if live_rect is None or ev.hits(*live_rect):
                # scroll > 0 is toward the user (down); < 0 is away (up).
                go(top + (3 if ev.scroll > 0 else -3))
            return
        # Click + drag on the scrollbar track to scroll (absolute positioning).
        if ev.action == "press" and ev.button == "left":
            if bar_rect is not None and ev.hits(*bar_rect):
                set_dragging(True)
                go(top_for_bar_row(bar_rect, ev.y))
            return
        if ev.action == "move" and ev.button == "left" and dragging:
            # Drag follows the pointer row even if it leaves the track slightly.
            go(top_for_bar_row(bar_rect, ev.y))
            return
        if ev.action == "release" and dragging:
            set_dragging(False)
            return

    # The wheel/drag is scoped by pointer position (rect hit-test), NOT by
    # keyboard focus, so keep it active even when focus=False — otherwise a
    # non-focused view (e.g. one of several on screen) can never be scrolled.
    use_mouse(on_mouse)

    window = lines[top:top + height]
    # pad the window to full height so the box keeps a stable size.
    content_rows: list[Any] = []
    for item in window:
        content_rows.append(Text(item) if isinstance(item, str) else item)
    while len(content_rows) < height:
        content_rows.append(Text(""))

    content_box = Box(*content_rows, flex_direction="column").with_props(
        _zone_id=zone_id
    )

    if not scrollbar or n <= height:
        return content_box

    # Draw a simple proportional scrollbar track to the right.
    thumb_len = max(1, round(height * height / n))
    thumb_len = min(thumb_len, height)
    track_span = height - thumb_len
    thumb_pos = 0 if max_top == 0 else round(track_span * top / max_top)
    bar_rows: list[Any] = []
    for i in range(height):
        on_thumb = thumb_pos <= i < thumb_pos + thumb_len
        bar_rows.append(Text("█" if on_thumb else "│", color=scrollbar_color))
    bar_box = Box(*bar_rows, flex_direction="column").with_props(
        _zone_id=bar_zone_id
    )

    return Box(content_box, Text(" "), bar_box, flex_direction="row")
