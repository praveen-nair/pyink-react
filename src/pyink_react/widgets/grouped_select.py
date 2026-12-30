"""GroupedSelect: a single-choice list with section headers (pyink-react).

Like :func:`Select`, but the options are organised into titled groups. Each
group draws a dim, non-selectable header followed by its items, indented. Arrow
navigation moves only between the selectable items and skips the headers, so the
list behaves like one flat chooser with visual sections — the pattern you see in
a command palette ("Recent" / "Files" / "Commands") or a grouped settings menu.

``groups`` is a list of ``{"title": str, "items": [...]}`` mappings, where each
item is a ``{"label": str, "value": Any}`` dict or a plain string (treated as
both label and value):

    from pyink_react import GroupedSelect

    GroupedSelect(
        groups=[
            {"title": "Recent", "items": ["app.py", "tree.py"]},
            {"title": "Commands", "items": [
                {"label": "Rebuild", "value": "cmd:build"},
                {"label": "Run tests", "value": "cmd:test"},
            ]},
        ],
        on_select=lambda item: ...,
    )

Keys (while ``focus`` is True): Up/Down move the highlight over the items
(wrapping across group boundaries), Enter fires ``on_select(item)`` with the
highlighted item dict. ``on_highlight(item)`` fires when the highlight moves.

Mouse (opt-in, ``pyink_react.enable_mouse()``): a left click on an item
highlights and selects it; headers are not clickable; hovering an item
highlights it.

Outside a live render (``render_to_string`` / static layout) there are no hooks,
so it draws every group and item with no highlight and no input.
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


def _normalize_item(it: Any) -> dict:
    if isinstance(it, dict):
        return {"label": str(it.get("label", it.get("value"))), "value": it.get("value")}
    return {"label": str(it), "value": it}


def _flatten_groups(groups: list[Any]) -> tuple[list[dict], list[dict]]:
    """Split groups into ordered render rows and the selectable-item list.

    Returns ``(rows, items)`` where ``rows`` is the full draw order — each row is
    ``{"kind": "header"|"item", "title"|..., "item", "item_index", "group"}`` —
    and ``items`` is just the selectable item dicts, in order, each carrying the
    flat ``item_index`` used as the highlight position.
    """
    rows: list[dict] = []
    items: list[dict] = []
    for g in groups:
        if not isinstance(g, dict):
            continue
        title = g.get("title")
        raw_items = g.get("items") or []
        rows.append({"kind": "header", "title": "" if title is None else str(title)})
        for it in raw_items:
            norm = _normalize_item(it)
            idx = len(items)
            norm["item_index"] = idx
            items.append(norm)
            rows.append({"kind": "item", "item": norm, "item_index": idx})
    return rows, items


def _default_header(title: str) -> Any:
    return Text(title, bold=True, dim_color=True)


def _default_item(item: dict, selected: bool, highlight_color: str) -> Any:
    return Text(
        item["label"],
        color=highlight_color if selected else None,
        bold=selected,
    )


def _item_cells(
    item: dict,
    selected: bool,
    *,
    indicator: str,
    highlight_color: str,
    indicator_component: Callable[[dict, bool], Any] | None,
    item_component: Callable[[dict, bool], Any] | None,
) -> list[Any]:
    cells: list[Any] = []
    if indicator_component is not None:
        cells.append(indicator_component(item, selected))
    else:
        cells.append(Text((indicator + " ") if selected else "  "))
    cells.append(Text("  "))  # indent items under their header
    if item_component is not None:
        cells.append(item_component(item, selected))
    else:
        cells.append(_default_item(item, selected, highlight_color))
    return cells


def _header_box(
    title: str,
    *,
    header_component: Callable[[str], Any] | None,
) -> Any:
    inner = header_component(title) if header_component is not None else _default_header(title)
    return Box(Text("  "), inner, flex_direction="row")


def _GroupedItemRow(
    *,
    zone_id: Any,
    item: dict,
    selected: bool,
    indicator: str,
    highlight_color: str,
    indicator_component: Callable[[dict, bool], Any] | None,
    item_component: Callable[[dict, bool], Any] | None,
    on_press: Callable[[], None],
) -> Any:
    """One clickable item row (own fiber -> stable use_clickable state)."""
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    hl = selected or hovered
    body = Box(
        *_item_cells(
            item, hl,
            indicator=indicator, highlight_color=highlight_color,
            indicator_component=indicator_component, item_component=item_component,
        ),
        flex_direction="row",
    )
    return body.with_props(_zone_id=zone_id)


def GroupedSelect(
    *,
    groups: list[Any],
    on_select: Callable[[dict], None] | None = None,
    on_highlight: Callable[[dict], None] | None = None,
    focus: bool = True,
    indicator: str = "❯",
    highlight_color: str = "cyan",
    indicator_component: Callable[[dict, bool], Any] | None = None,
    item_component: Callable[[dict, bool], Any] | None = None,
    header_component: Callable[[str], Any] | None = None,
) -> Any:
    """A single-choice list with section headers. Returns a column ``Box``.

    ``groups`` is a list of ``{"title", "items"}`` mappings; items are
    ``{"label", "value"}`` dicts or plain strings. Navigation (Up/Down) moves
    only over the items and skips headers; Enter fires ``on_select(item)`` with
    the highlighted item dict, ``on_highlight(item)`` fires as it moves.

    ``focus`` gates keyboard input; ``indicator`` / ``highlight_color`` style the
    active item. Customise rendering via ``indicator_component(item, selected)``,
    ``item_component(item, selected)`` and ``header_component(title)`` (each
    optional, defaulting to the built-in renderer). With mouse mode enabled, a
    click on an item highlights and selects it; headers are inert.
    """
    from ..reconciler import current_fiber

    group_list = [g for g in groups if isinstance(g, dict)]
    rows, items = _flatten_groups(group_list)

    # Static path (render_to_string / no live fiber): no hooks, no highlight.
    if current_fiber() is None:
        children: list[Any] = []
        for row in rows:
            if row["kind"] == "header":
                children.append(_header_box(row["title"], header_component=header_component))
            else:
                children.append(Box(
                    *_item_cells(
                        row["item"], False,
                        indicator=indicator, highlight_color=highlight_color,
                        indicator_component=indicator_component,
                        item_component=item_component,
                    ),
                    flex_direction="row",
                ))
        return Box(*children, flex_direction="column")

    index, set_index = use_state(0)
    zone_prefix, _ = use_state(lambda: f"groupedselect:{_next_auto()}")

    n = len(items)
    if n and index >= n:
        index = n - 1
        set_index(index)

    def _highlight(i: int) -> None:
        if i != index and 0 <= i < n:
            set_index(i)
            if on_highlight:
                on_highlight(items[i])

    def _choose(i: int) -> None:
        if 0 <= i < n and on_select:
            on_select(items[i])

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not items:
            return
        if key.up_arrow:
            _highlight((index - 1) % n)
        elif key.down_arrow:
            _highlight((index + 1) % n)
        elif key.return_:
            _choose(index)

    use_input(handle, is_active=focus)

    def _click(i: int) -> None:
        _highlight(i)
        _choose(i)

    children = []
    for row in rows:
        if row["kind"] == "header":
            children.append(_header_box(row["title"], header_component=header_component))
            continue
        i = row["item_index"]

        def make_row(i=i, item=row["item"]):
            def _row():
                return _GroupedItemRow(
                    zone_id=f"{zone_prefix}:{i}",
                    item=item,
                    selected=(i == index) and focus,
                    indicator=indicator,
                    highlight_color=highlight_color,
                    indicator_component=indicator_component,
                    item_component=item_component,
                    on_press=lambda i=i: _click(i),
                )

            return _row

        children.append(make_row())
    return Box(*children, flex_direction="column")


__all__ = ["GroupedSelect"]
