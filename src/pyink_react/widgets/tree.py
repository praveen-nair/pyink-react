"""Tree: a navigable, collapsible hierarchy view (pyink-react extension).

Ink has no hierarchy widget — rendering a file tree, a JSON outline or a nested
menu is left to the caller. ``Tree`` fills that gap: it draws an indented tree
of nodes with expand/collapse markers, tracks a highlighted row, and navigates
with the arrow keys, all built from ``Box``, ``Text`` and the existing hooks
(no new dependencies, no engine changes).

A node is a mapping::

    {"label": "src", "value": "/src", "children": [ ... ], "expanded": True}

``label`` is what is drawn. ``value`` (optional, defaults to the label) is what
``on_select`` / ``on_highlight`` receive. ``children`` (optional) is a list of
child nodes — a node with a non-empty ``children`` list is a *branch*, anything
else is a *leaf*. ``expanded`` (optional, default ``True``) sets the branch's
INITIAL open state; after that the widget owns it. Plain strings are accepted
and treated as leaves whose label and value are the string.

    from pyink_react import Tree

    Tree(nodes=[
        {"label": "src", "children": [
            {"label": "app.py"},
            {"label": "widgets", "children": ["tree.py", "form.py"]},
        ]},
        {"label": "README.md"},
    ], on_select=lambda node: ...)

Keys (while ``focus`` is True): Up/Down move the highlight (wrapping over the
currently-visible rows), Right expands a collapsed branch (or steps onto its
first child if already open), Left collapses an open branch (or steps to the
parent), Enter toggles a branch open/closed and fires ``on_select(value)``.

Mouse (opt-in): when mouse mode is enabled (``pyink_react.enable_mouse()``
before ``render``), a left click on a row highlights it and runs that row's
Enter action — a click on a branch toggles it open/closed, a click on a leaf
selects it. Hovering a row highlights it. Without mouse mode the tree stays
keyboard-driven.

Outside a live render (``render_to_string`` / static layout) there are no hooks,
so the tree draws with no highlight and no input, honouring each branch's initial
``expanded`` state (default open) — the same degrade-to-static approach TaskList
uses for its spinner.
"""

from __future__ import annotations

from typing import Any, Callable, Iterable, Mapping

from ..components import Box, Text
from ..hooks import use_input, use_state
from .use_clickable import use_clickable

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]

# Branch markers (open / closed) and the leaf placeholder cell.
_OPEN = "▾"
_CLOSED = "▸"
_LEAF = " "


def _is_node(x: Any) -> bool:
    return isinstance(x, Mapping) or isinstance(x, str)


def _children_of(node: Any) -> list[Any]:
    if isinstance(node, Mapping):
        kids = node.get("children")
        if isinstance(kids, Iterable) and not isinstance(kids, (str, bytes)):
            return [k for k in kids if _is_node(k)]
    return []


def _label_of(node: Any) -> str:
    if isinstance(node, Mapping):
        return str(node.get("label", node.get("value", "")))
    return str(node)


def _value_of(node: Any) -> Any:
    if isinstance(node, Mapping):
        return node["value"] if "value" in node else node.get("label")
    return node


def _initial_expanded(node: Any) -> bool:
    """A branch's starting open state: honour ``expanded``, else default open."""
    if isinstance(node, Mapping) and "expanded" in node:
        return bool(node["expanded"])
    return True


def _flatten(
    nodes: list[Any],
    open_state: dict[str, bool],
) -> list[dict]:
    """Walk the tree into the ordered list of CURRENTLY-VISIBLE rows.

    Each row: ``{node, label, value, depth, is_branch, is_open, path, parent}``
    where ``path`` is a stable positional id (used as the open-state key) and
    ``parent`` is the ABSOLUTE flat index of the row's parent (or ``None`` at the
    root). Uses an explicit stack so parent indices are always absolute.
    """
    rows: list[dict] = []

    def walk(level: list[Any], path: str, depth: int, parent: int | None) -> None:
        for i, node in enumerate(level):
            node_path = f"{path}/{i}"
            kids = _children_of(node)
            is_branch = len(kids) > 0
            is_open = (
                open_state.get(node_path, _initial_expanded(node))
                if is_branch else False
            )
            rows.append({
                "node": node,
                "label": _label_of(node),
                "value": _value_of(node),
                "depth": depth,
                "is_branch": is_branch,
                "is_open": is_open,
                "path": node_path,
                "parent": parent,
            })
            my_index = len(rows) - 1  # absolute index of the row just added
            if is_branch and is_open:
                walk(kids, node_path, depth + 1, my_index)

    walk(nodes, "", 0, None)
    return rows


def _default_label(row: dict, highlighted: bool, highlight_color: str) -> Any:
    return Text(
        row["label"],
        color=highlight_color if highlighted else None,
        bold=highlighted,
    )


def _marker(row: dict) -> str:
    if not row["is_branch"]:
        return _LEAF
    return _OPEN if row["is_open"] else _CLOSED


def _row_cells(
    row: dict,
    highlighted: bool,
    *,
    indicator: str,
    highlight_color: str,
    guide_color: str | None,
    label_component: Callable[[dict, bool], Any] | None,
) -> list[Any]:
    cells: list[Any] = []
    cells.append(Text((indicator + " ") if highlighted else "  "))
    indent = "  " * row["depth"]
    if indent:
        cells.append(Text(indent, color=guide_color, dim_color=guide_color is None))
    cells.append(Text(_marker(row) + " ",
                      color=highlight_color if (highlighted and row["is_branch"]) else None))
    if label_component is not None:
        cells.append(label_component(row, highlighted))
    else:
        cells.append(_default_label(row, highlighted, highlight_color))
    return cells


def _row_box(
    row: dict,
    highlighted: bool,
    *,
    indicator: str,
    highlight_color: str,
    guide_color: str | None,
    label_component: Callable[[dict, bool], Any] | None,
) -> Any:
    """A plain (non-clickable) row Box — used on the static render path."""
    return Box(
        *_row_cells(
            row, highlighted,
            indicator=indicator, highlight_color=highlight_color,
            guide_color=guide_color, label_component=label_component,
        ),
        flex_direction="row",
    )


def _TreeRow(
    *,
    zone_id: Any,
    row: dict,
    selected: bool,
    indicator: str,
    highlight_color: str,
    guide_color: str | None,
    label_component: Callable[[dict, bool], Any] | None,
    on_press: Callable[[], None],
) -> Any:
    """One clickable tree row (its own fiber -> stable use_clickable state).

    A click fires ``on_press`` (highlight + the Enter-equivalent action). The row
    is shown highlighted when it is the selected row OR the pointer hovers it.
    """
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    highlighted = selected or hovered
    body = Box(
        *_row_cells(
            row, highlighted,
            indicator=indicator, highlight_color=highlight_color,
            guide_color=guide_color, label_component=label_component,
        ),
        flex_direction="row",
    )
    return body.with_props(_zone_id=zone_id)


def Tree(
    *,
    nodes: list[Any],
    on_select: Callable[[Any], None] | None = None,
    on_highlight: Callable[[Any], None] | None = None,
    on_toggle: Callable[[Any, bool], None] | None = None,
    focus: bool = True,
    indicator: str = "❯",
    highlight_color: str = "cyan",
    guide_color: str | None = None,
    label_component: Callable[[dict, bool], Any] | None = None,
) -> Any:
    """A navigable, collapsible tree. Returns a column ``Box`` of visible rows.

    ``nodes`` is a list of node mappings (``label`` / optional ``value`` /
    optional ``children`` / optional initial ``expanded``) or plain strings.

    Callbacks receive the node's ``value`` (the mapping's ``value``, or its
    label): ``on_select(value)`` on Enter, ``on_highlight(value)`` when the
    highlighted row changes, ``on_toggle(value, is_open)`` when a branch opens or
    closes. ``focus`` gates keyboard input; ``indicator`` / ``highlight_color``
    style the active row; ``guide_color`` tints the indentation; pass
    ``label_component(row, highlighted)`` to render labels yourself (``row`` is
    the flattened row dict).

    The widget owns expand/collapse and highlight state. Outside a live render it
    degrades to a static tree (no highlight/input) honouring initial ``expanded``.
    """
    from ..reconciler import current_fiber

    node_list = [n for n in nodes if _is_node(n)]

    # Static path (render_to_string / no live fiber): no hooks, honour initial
    # ``expanded`` state with no highlight and no input.
    if current_fiber() is None:
        rows = _flatten(node_list, {})
        return Box(
            *[
                _row_box(
                    r, False,
                    indicator=indicator, highlight_color=highlight_color,
                    guide_color=guide_color, label_component=label_component,
                )
                for r in rows
            ],
            flex_direction="column",
        )

    open_state, set_open_state = use_state(dict)  # path -> bool (overrides)
    index, set_index = use_state(0)
    # A zone-id prefix stable across renders of THIS Tree instance.
    zone_prefix, _ = use_state(lambda: f"tree:{_next_auto()}")

    rows = _flatten(node_list, open_state)
    n = len(rows)
    if n and index >= n:
        index = n - 1
        set_index(index)

    def _highlight(i: int) -> None:
        if i != index:
            set_index(i)
            if on_highlight and 0 <= i < n:
                on_highlight(rows[i]["value"])

    def _set_open(row: dict, value: bool) -> None:
        new = dict(open_state)
        new[row["path"]] = value
        set_open_state(new)
        if on_toggle:
            on_toggle(row["value"], value)

    def _activate(i: int) -> None:
        """The Enter-equivalent action for row ``i``: toggle a branch, select."""
        if not (0 <= i < n):
            return
        row = rows[i]
        if row["is_branch"]:
            _set_open(row, not row["is_open"])
        if on_select:
            on_select(row["value"])

    def _click(i: int) -> None:
        """Mouse click on row ``i``: highlight it, then run its activate action."""
        _highlight(i)
        _activate(i)

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not rows:
            return
        row = rows[index]
        if key.up_arrow:
            _highlight((index - 1) % n)
        elif key.down_arrow:
            _highlight((index + 1) % n)
        elif key.right_arrow:
            if row["is_branch"] and not row["is_open"]:
                _set_open(row, True)
            elif row["is_branch"] and row["is_open"] and index + 1 < n:
                _highlight(index + 1)  # step onto first child
        elif key.left_arrow:
            if row["is_branch"] and row["is_open"]:
                _set_open(row, False)
            elif row["parent"] is not None:
                _highlight(row["parent"])  # step to parent
        elif key.return_:
            _activate(index)

    use_input(handle, is_active=focus)

    # Each visible row is its own clickable component (its own fiber -> stable
    # use_clickable hook state), keyed by the node's stable path so the zone id
    # survives expand/collapse. Props are bound into a zero-arg closure.
    children = []
    for i, r in enumerate(rows):

        def make_row(i=i, r=r):
            def _row():
                return _TreeRow(
                    zone_id=f"{zone_prefix}:{r['path']}",
                    row=r,
                    selected=(i == index) and focus,
                    indicator=indicator,
                    highlight_color=highlight_color,
                    guide_color=guide_color,
                    label_component=label_component,
                    on_press=lambda i=i: _click(i),
                )

            return _row

        children.append(make_row())
    return Box(*children, flex_direction="column")


__all__ = ["Tree"]
