"""Table: a bordered data grid with headers and column alignment, like ink-table.

Give it a list of row dicts; columns are inferred from the keys (or passed
explicitly for order, headers, alignment, and fixed widths). Column widths auto-
fit the widest cell (or header) unless a fixed ``width`` is set. Pure
presentational — no hooks.

    Table(data=[
        {"name": "Ada", "role": "Engineer", "commits": 128},
        {"name": "Linus", "role": "Maintainer", "commits": 999},
    ])

    Table(
        data=rows,
        columns=[
            {"key": "name", "header": "Name"},
            {"key": "commits", "header": "Commits", "align": "right"},
        ],
    )

Each column spec is a dict: ``key`` (required), ``header`` (defaults to key),
``align`` (left/center/right, default left), ``width`` (fixed content width),
``color`` (cell text color), and ``on_click`` (a per-column click handler).
``header_color`` / ``border_color`` / ``border_style`` style the frame.

Clicks (mouse mode must be on — ``enable_mouse()`` before ``render``):

- ``on_row_click(row, row_index)`` fires when any data cell in a row is clicked.
- A column's ``on_click(value, row, column, row_index)`` fires when a cell in
  THAT column is clicked. A column click takes precedence over the row click;
  a column without ``on_click`` delegates its clicks to ``on_row_click``.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..borders import get_border
from ..hooks import use_mouse, use_state
from ..mouse import MOUSE_LEFT, MOUSE_MOVE, MOUSE_PRESS
from ..style import visible_width


_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


def _infer_columns(data: list[dict]) -> list[dict]:
    seen: list[str] = []
    for row in data:
        for k in row:
            if k not in seen:
                seen.append(k)
    return [{"key": k} for k in seen]


def _align_cell(text: str, width: int, align: str) -> str:
    pad = max(0, width - visible_width(text))
    if align == "right":
        return " " * pad + text
    if align == "center":
        left = pad // 2
        return " " * left + text + " " * (pad - left)
    return text + " " * pad


def Table(
    *,
    data: list[dict],
    columns: list[dict] | None = None,
    border_style: str = "round",
    border_color: str | None = None,
    header_color: str | None = "cyan",
    cell_renderer: Callable[[Any, dict, dict], str] | None = None,
    on_row_click: Callable[[dict, int], None] | None = None,
    hover_color: str | None = "yellow",
) -> Any:
    """Return a bordered table Box built from ``data`` rows.

    ``cell_renderer(value, row, column)`` may return a custom string for a cell
    (defaults to ``str(value)``). ``on_row_click(row, row_index)`` and each
    column's ``on_click(value, row, column, row_index)`` wire mouse clicks; see
    the module docstring for the precedence rule. ``hover_color`` tints a
    clickable cell while the pointer is over it (``None`` disables the tint).
    """
    cols = columns if columns is not None else _infer_columns(data or [])
    for c in cols:
        c.setdefault("header", str(c["key"]).replace("_", " ").title())
        c.setdefault("align", "left")

    rows_data = data or []

    # Table uses hooks (zone id + hover state + mouse) ONLY when rendered inside
    # a live component tree. render_to_string does a one-shot static render with
    # no fiber, so detect that and fall back to a plain, non-interactive table
    # (no zones, no hover, no click handler) — keeping Table usable in both.
    from ..reconciler import current_fiber

    in_render = current_fiber() is not None
    if in_render:
        zone_prefix, _ = use_state(lambda: f"table:{_next_auto()}")
        hovered, set_hovered = use_state(None)
    else:
        zone_prefix = f"table-static:{_next_auto()}"
        hovered, set_hovered = None, (lambda _v: None)

    # Is any click wiring present at all? If not (or if we are rendering
    # statically), skip the mouse handler and the per-cell zones entirely so a
    # purely presentational table stays zero-cost.
    any_col_click = any(callable(c.get("on_click")) for c in cols)
    interactive = in_render and (on_row_click is not None or any_col_click)

    def cell_text(value: Any, row: dict, col: dict) -> str:
        if cell_renderer is not None:
            return str(cell_renderer(value, row, col))
        return "" if value is None else str(value)

    def is_clickable(ci: int) -> bool:
        # A cell is clickable if its column has on_click, OR there is a row
        # handler to delegate to.
        return callable(cols[ci].get("on_click")) or on_row_click is not None

    def fire_cell(ri: int, ci: int) -> None:
        if ri < 0 or ri >= len(rows_data):
            return
        row = rows_data[ri]
        col = cols[ci]
        handler = col.get("on_click")
        if callable(handler):  # column click wins over row click
            handler(row.get(col["key"]), row, col, ri)
        elif on_row_click is not None:  # delegate to the row
            on_row_click(row, ri)

    def on_mouse(ev: Any) -> None:
        if not interactive:
            return
        from ..reconciler import current_loop

        loop = current_loop()
        if loop is None:
            return
        # Find which data cell, if any, the pointer is over.
        hit = None
        for ri in range(len(rows_data)):
            for ci in range(len(cols)):
                rect = loop.zone_rect(f"{zone_prefix}:{ri}:{ci}")
                if rect is not None and ev.hits(*rect):
                    hit = (ri, ci)
                    break
            if hit is not None:
                break

        if ev.action == MOUSE_MOVE:
            # Only re-render on an actual hover transition (moves are chatty).
            new_hover = hit if (hit is not None and is_clickable(hit[1])) else None
            if new_hover != hovered:
                set_hovered(new_hover)
            return
        if ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT and hit is not None:
            fire_cell(*hit)

    if in_render:
        use_mouse(on_mouse, is_active=interactive)

    # Compute each column's content width: max of header and all cell texts,
    # unless a fixed width is given.
    widths: list[int] = []
    for col in cols:
        if col.get("width") is not None:
            widths.append(int(col["width"]))
            continue
        w = visible_width(str(col["header"]))
        for row in rows_data:
            w = max(w, visible_width(cell_text(row.get(col["key"]), row, col)))
        widths.append(w)

    b = get_border(border_style)
    pad = 1  # one space of padding on each side inside a cell
    # A data row draws N cells (each w + 2*pad wide) plus one vertical
    # separator between every pair of columns (N - 1 of them). The horizontal
    # rule must span that SAME interior width, so include the interior
    # separators or the top/bottom border comes up short (ragged right edge).
    n_cols = len(widths)
    total_fill = sum(w + 2 * pad for w in widths) + max(0, n_cols - 1)

    def rule(left: str, right: str) -> Any:
        # A horizontal rule spanning all columns. The 8-char border set has no
        # interior cross glyph, so the fill runs straight across.
        return Text(left + b.top * total_fill + right, color=border_color)

    def header_row(cells: list[str]) -> Any:
        parts: list[Any] = [Text(b.left, color=border_color)]
        for txt, w, col in zip(cells, widths, cols):
            aligned = _align_cell(txt, w, col.get("align", "left"))
            parts.append(Text(" " * pad + aligned + " " * pad,
                              color=header_color, bold=True))
            parts.append(Text(b.left, color=border_color))
        parts[-1] = Text(b.right, color=border_color)
        return Box(*parts, flex_direction="row")

    def body_row(ri: int, cells: list[str]) -> Any:
        # A data row whose cells each carry a zone id for hit-testing, and whose
        # clickable cells tint on hover.
        parts: list[Any] = [Text(b.left, color=border_color)]
        for ci, (txt, w, col) in enumerate(zip(cells, widths, cols)):
            aligned = _align_cell(txt, w, col.get("align", "left"))
            tinted = (
                hover_color
                if (hovered == (ri, ci) and is_clickable(ci) and hover_color)
                else col.get("color")
            )
            cell = Box(Text(" " * pad + aligned + " " * pad, color=tinted))
            if interactive:
                cell = cell.with_props(_zone_id=f"{zone_prefix}:{ri}:{ci}")
            parts.append(cell)
            parts.append(Text(b.left, color=border_color))  # vertical separator
        parts[-1] = Text(b.right, color=border_color)  # right edge
        return Box(*parts, flex_direction="row")

    rows: list[Any] = []
    # top border
    rows.append(rule(b.top_left, b.top_right))
    # header
    rows.append(header_row([str(c["header"]) for c in cols]))
    # header/body separator (vertical-bar ends, straight fill)
    rows.append(rule(b.left, b.right))
    # data rows
    for ri, row in enumerate(rows_data):
        rows.append(
            body_row(ri, [cell_text(row.get(c["key"]), row, c) for c in cols])
        )
    # bottom border
    rows.append(rule(b.bottom_left, b.bottom_right))

    return Box(*rows, flex_direction="column")
