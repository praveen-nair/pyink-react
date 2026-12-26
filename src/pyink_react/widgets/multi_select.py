"""MultiSelect: a checkbox list (like ink-multi-select).

Items is a list of ``{"label": str, "value": Any}`` dicts (or plain strings,
treated as both label and value). Up/Down move the highlight (wrapping),
Space toggles the highlighted item's checkbox, Enter fires
``on_submit(selected_items)`` with the list of currently-checked item dicts.
``on_select`` / ``on_unselect`` fire on each individual toggle.

    MultiSelect(
        items=[{"label": "Python", "value": "py"},
               {"label": "Rust", "value": "rs"}],
        on_submit=lambda chosen: ...,
    )

The widget tracks its own highlighted index and checked set, and only responds
to keys while ``focus`` is True. Render the Ink way via ``item_component`` /
``indicator_component`` / ``checkbox_component`` injection (each defaulting to
the built-in renderer).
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
            out.append(
                {"label": str(it.get("label", it.get("value"))), "value": it.get("value")}
            )
        else:
            out.append({"label": str(it), "value": it})
    return out


def MultiSelect(
    *,
    items: list[Any],
    on_submit: Callable[[list[dict]], None] | None = None,
    on_select: Callable[[dict], None] | None = None,
    on_unselect: Callable[[dict], None] | None = None,
    defaults: list[Any] | None = None,
    focus: bool = True,
    indicator: str = "❯",
    checked_glyph: str = "◉",
    unchecked_glyph: str = "◯",
    highlight_color: str = "cyan",
    checked_color: str = "green",
    indicator_component: Callable[[dict, bool], Any] | None = None,
    checkbox_component: Callable[[dict, bool], Any] | None = None,
    item_component: Callable[[dict, bool, bool], Any] | None = None,
):
    """A vertical checkbox list. Returns a Box (column) of options.

    ``defaults`` is a list of item VALUES to start checked. Keys: Up/Down move
    (wrapping), Space toggles the highlighted row, Enter submits.

    Component injection (all optional, each gets the normalized item dict):

    - ``indicator_component(item, is_highlighted)`` — the left cursor marker.
    - ``checkbox_component(item, is_checked)`` — the checkbox glyph.
    - ``item_component(item, is_highlighted, is_checked)`` — the label.
    """
    options = _normalize(items)
    index, set_index = use_state(0)

    def _initial_checked() -> set:
        if not defaults:
            return set()
        wanted = set(defaults)
        return {i for i, opt in enumerate(options) if opt["value"] in wanted}

    checked, set_checked = use_state(_initial_checked)

    if options and index >= len(options):
        index = len(options) - 1
        set_index(index)

    def _default_indicator(_item: dict, highlighted: bool) -> Any:
        return Text((indicator + " ") if highlighted else "  ")

    def _default_checkbox(_item: dict, is_checked: bool) -> Any:
        glyph = checked_glyph if is_checked else unchecked_glyph
        return Text(
            glyph + " ",
            color=checked_color if is_checked else None,
        )

    def _default_item(item: dict, highlighted: bool, _is_checked: bool) -> Any:
        return Text(
            item["label"],
            color=highlight_color if highlighted else None,
            bold=highlighted,
        )

    render_indicator = indicator_component or _default_indicator
    render_checkbox = checkbox_component or _default_checkbox
    render_item = item_component or _default_item

    def _toggle(i: int) -> None:
        new = set(checked)
        if i in new:
            new.discard(i)
            if on_unselect:
                on_unselect(options[i])
        else:
            new.add(i)
            if on_select:
                on_select(options[i])
        set_checked(new)

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not options:
            return
        if key.up_arrow:
            set_index((index - 1) % len(options))
        elif key.down_arrow:
            set_index((index + 1) % len(options))
        elif inp == " ":
            _toggle(index)
        elif key.return_:
            if on_submit:
                chosen = [options[i] for i in sorted(checked)]
                on_submit(chosen)

    use_input(handle, is_active=focus)

    # A zone-id prefix stable across renders of THIS MultiSelect instance.
    zone_prefix, _ = use_state(lambda: f"multiselect:{_next_auto()}")

    def click_row(i: int) -> None:
        """Click handler: highlight row i and toggle its checkbox."""
        if not options:
            return
        if i != index:
            set_index(i)
        _toggle(i)

    # Each row is its own clickable component (own fiber -> stable use_clickable
    # hook state), keyed by position. A click highlights the row and toggles its
    # checkbox; hover highlights it visually. Props bound into a zero-arg closure.
    rows = []
    for i, opt in enumerate(options):

        def make_row(i=i, opt=opt):
            def _row():
                return _MultiRow(
                    zone_id=f"{zone_prefix}:{i}",
                    item=opt,
                    highlighted=i == index,
                    is_checked=i in checked,
                    render_indicator=render_indicator,
                    render_checkbox=render_checkbox,
                    render_item=render_item,
                    on_press=lambda i=i: click_row(i),
                )

            return _row

        rows.append(make_row())
    return Box(*rows, flex_direction="column")


def _MultiRow(
    *,
    zone_id: Any,
    item: dict,
    highlighted: bool,
    is_checked: bool,
    render_indicator: Callable[[dict, bool], Any],
    render_checkbox: Callable[[dict, bool], Any],
    render_item: Callable[[dict, bool, bool], Any],
    on_press: Callable[[], None],
):
    """One clickable MultiSelect row. Highlighted when active OR hovered."""
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    hl = highlighted or hovered
    row = Text(
        render_indicator(item, hl),
        render_checkbox(item, is_checked),
        render_item(item, hl, is_checked),
    )
    return Box(row).with_props(_zone_id=zone_id)
