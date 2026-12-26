"""Select: a single-choice list with arrow navigation (like ink-select-input).

Items is a list of ``{"label": str, "value": Any}`` dicts (or plain strings,
treated as both label and value). Up/Down move the highlight (wrapping), Enter
fires ``on_select(item)``. The widget tracks its own highlighted index and
only responds to keys while ``focus`` is True.

    Select(items=[{"label": "Yes", "value": True},
                  {"label": "No", "value": False}],
           on_select=lambda item: ...)

Mouse: a left click on a row highlights it and fires ``on_select`` for that row
(hovering highlights it visually). Mouse mode must be enabled
(``pyink_react.enable_mouse()`` before ``render``); without it the list stays
keyboard-driven.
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
            out.append({"label": str(it.get("label", it.get("value"))), "value": it.get("value")})
        else:
            out.append({"label": str(it), "value": it})
    return out


def Select(
    *,
    items: list[Any],
    on_select: Callable[[dict], None] | None = None,
    on_highlight: Callable[[dict], None] | None = None,
    focus: bool = True,
    indicator: str = "❯",
    highlight_color: str = "cyan",
    indicator_component: Callable[[dict, bool], Any] | None = None,
    item_component: Callable[[dict, bool], Any] | None = None,
):
    """A vertical single-choice list. Returns a Box (column) of options.

    Customize rendering the Ink way (component injection, like
    ink-select-input's ``indicatorComponent`` / ``itemComponent``):

    - ``indicator_component(item, is_selected)`` renders the left indicator for
      a row. Default: ``indicator`` + space when selected, two spaces otherwise.
    - ``item_component(item, is_selected)`` renders a row's label. Default: the
      label as Text, colored ``highlight_color`` and bold when selected.

    Each receives the normalized item dict (``{"label", "value"}``) and whether
    that row is currently highlighted, and returns any element (Text/Box/...).
    """
    options = _normalize(items)
    index, set_index = use_state(0)
    if options and index >= len(options):
        index = len(options) - 1
        set_index(index)

    def _default_indicator(_item: dict, selected: bool) -> Any:
        return Text((indicator + " ") if selected else "  ")

    def _default_item(item: dict, selected: bool) -> Any:
        return Text(
            item["label"],
            color=highlight_color if selected else None,
            bold=selected,
        )

    render_indicator = indicator_component or _default_indicator
    render_item = item_component or _default_item

    # A zone-id prefix stable across renders of THIS Select instance.
    zone_prefix, _ = use_state(lambda: f"select:{_next_auto()}")

    def choose(i: int) -> None:
        """Click handler: highlight row i and fire on_select for it."""
        if not options:
            return
        if i != index:
            set_index(i)
            if on_highlight:
                on_highlight(options[i])
        if on_select:
            on_select(options[i])

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not options:
            return
        if key.up_arrow:
            new = (index - 1) % len(options)
            set_index(new)
            if on_highlight:
                on_highlight(options[new])
        elif key.down_arrow:
            new = (index + 1) % len(options)
            set_index(new)
            if on_highlight:
                on_highlight(options[new])
        elif key.return_:
            if on_select:
                on_select(options[index])

    use_input(handle, is_active=focus)

    # Each row is its own clickable component (own fiber -> stable use_clickable
    # hook state), keyed by position. A click highlights + selects the row;
    # hover highlights it visually. Props are bound into a zero-arg closure.
    rows = []
    for i, opt in enumerate(options):

        def make_row(i=i, opt=opt):
            def _row():
                return _SelectRow(
                    zone_id=f"{zone_prefix}:{i}",
                    item=opt,
                    selected=i == index,
                    render_indicator=render_indicator,
                    render_item=render_item,
                    on_press=lambda i=i: choose(i),
                )

            return _row

        rows.append(make_row())
    return Box(*rows, flex_direction="column")


def _SelectRow(
    *,
    zone_id: Any,
    item: dict,
    selected: bool,
    render_indicator: Callable[[dict, bool], Any],
    render_item: Callable[[dict, bool], Any],
    on_press: Callable[[], None],
):
    """One clickable Select row. Highlighted when selected OR hovered."""
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    highlighted = selected or hovered
    row = Text(
        render_indicator(item, highlighted),
        render_item(item, highlighted),
    )
    return Box(row).with_props(_zone_id=zone_id)
