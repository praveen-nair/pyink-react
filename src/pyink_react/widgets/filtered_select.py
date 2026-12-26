"""FilteredSelect: a single-choice list with a type-to-filter box on top.

Like :func:`Select`, but the user types to narrow the visible items (case-
insensitive substring match against each item's label). Up/Down move the
highlight within the filtered set, Enter fires ``on_select(item)``, Backspace
edits the query. The widget owns its query and highlight index.

    FilteredSelect(
        items=[{"label": "New York", "value": "ny"}, ...],
        on_select=lambda item: ...,
    )

Rows are mouse-clickable when mouse mode is enabled (``enable_mouse()`` before
``render``); a click selects that row. Pass ``placeholder`` for the empty-query
hint and ``highlight_color`` to color the active row.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_input, use_state
from .use_clickable import use_clickable

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


def _normalize(items: list[Any]) -> list[dict]:
    out = []
    for it in items:
        if isinstance(it, dict):
            out.append({"label": str(it.get("label", it.get("value"))),
                        "value": it.get("value")})
        else:
            out.append({"label": str(it), "value": it})
    return out


def FilteredSelect(
    *,
    items: list[Any],
    on_select: Callable[[dict], None] | None = None,
    on_highlight: Callable[[dict], None] | None = None,
    focus: bool = True,
    placeholder: str = "Type to filter…",
    indicator: str = "❯",
    highlight_color: str = "cyan",
    max_visible: int | None = None,
):
    """A filterable single-choice list. Returns a column Box (query + rows)."""
    options = _normalize(items)
    query, set_query = use_state("")
    index, set_index = use_state(0)
    # Top of the visible window into the filtered list (for scrolling).
    start, set_start = use_state(0)
    zone_prefix, _ = use_state(lambda: f"filterselect:{_next_auto()}")

    q = query.lower()
    filtered = [o for o in options if q in o["label"].lower()] if q else options
    if filtered and index >= len(filtered):
        index = len(filtered) - 1
        set_index(index)
    elif not filtered and index != 0:
        index = 0
        set_index(0)

    # Slide the window so the highlighted row stays visible. When max_visible is
    # None we show everything (window_start stays 0). Otherwise keep index inside
    # [window_start, window_start + max_visible).
    if max_visible is None or len(filtered) <= max_visible:
        window_start = 0
    else:
        window_start = start
        if index < window_start:
            window_start = index
        elif index >= window_start + max_visible:
            window_start = index - max_visible + 1
        # clamp so the window never runs past the end of the list
        window_start = max(0, min(window_start, len(filtered) - max_visible))
    # Persist the new window position when it changed (triggers a re-render only
    # on actual scroll, not every keystroke).
    if window_start != start:
        set_start(window_start)

    end = len(filtered) if max_visible is None else window_start + max_visible
    shown = filtered[window_start:end]
    hidden_above = window_start
    hidden_below = max(0, len(filtered) - end)

    def choose(filt_i: int) -> None:
        if not filtered:
            return
        if filt_i != index:
            set_index(filt_i)
            if on_highlight:
                on_highlight(filtered[filt_i])
        if on_select:
            on_select(filtered[filt_i])

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if key.up_arrow:
            if filtered:
                new = (index - 1) % len(filtered)
                set_index(new)
                if on_highlight:
                    on_highlight(filtered[new])
            return
        if key.down_arrow:
            if filtered:
                new = (index + 1) % len(filtered)
                set_index(new)
                if on_highlight:
                    on_highlight(filtered[new])
            return
        if key.return_:
            if filtered and on_select:
                on_select(filtered[index])
            return
        if key.backspace:
            if query:
                set_query(query[:-1])
                set_index(0)
            return
        if key.ctrl or key.meta or key.escape or key.tab or not inp:
            return
        # printable -> extend the query
        set_query(query + inp)
        set_index(0)

    use_input(handle, is_active=focus)

    # Query line. Use an ASCII prompt marker, not an emoji: emoji width is
    # unreliable (many terminals render 🔍 as 2 columns while width helpers
    # count 1), which misaligns every following line; some consoles also mojibake it.
    if query:
        query_line = Text(Text("/ ", color=highlight_color), Text(query))
    else:
        query_line = Text(Text("/ ", color=highlight_color),
                          Text(placeholder, dim_color=True))

    rows: list[Any] = [query_line]
    if not shown:
        rows.append(Text("  (no matches)", dim_color=True))
    if hidden_above:
        rows.append(Text(f"  ↑ {hidden_above} more", dim_color=True))
    for disp_i, opt in enumerate(shown):
        filt_i = window_start + disp_i

        def make_row(filt_i=filt_i, opt=opt):
            def _row():
                return _Row(
                    zone_id=f"{zone_prefix}:{filt_i}",
                    item=opt,
                    selected=filt_i == index,
                    indicator=indicator,
                    highlight_color=highlight_color,
                    on_press=lambda filt_i=filt_i: choose(filt_i),
                )
            return _row

        rows.append(make_row())

    if hidden_below:
        rows.append(Text(f"  ↓ {hidden_below} more", dim_color=True))

    return Box(*rows, flex_direction="column")


def _Row(*, zone_id, item, selected, indicator, highlight_color, on_press):  # noqa: ANN001
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    highlighted = selected or hovered
    row = Text(
        Text((indicator + " ") if highlighted else "  "),
        Text(item["label"], color=highlight_color if highlighted else None,
             bold=highlighted),
    )
    return Box(row).with_props(_zone_id=zone_id)
