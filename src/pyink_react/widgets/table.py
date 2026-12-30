"""Table: a bordered data grid with headers and column alignment, like ink-table.

Give it a list of row dicts; columns are inferred from the keys (or passed
explicitly for order, headers, alignment, and fixed widths). Column widths auto-
fit the widest cell (or header) unless a fixed ``width`` is set.

Base use is purely presentational (no hooks):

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
``color`` (cell text color), ``on_click`` (a per-column click handler), and
``sortable`` (opt a single column in/out of sorting).
``header_color`` / ``border_color`` / ``border_style`` style the frame.

Clicks (mouse mode must be on -- ``enable_mouse()`` before ``render``):

- ``on_row_click(row, row_index)`` fires when any data cell in a row is clicked.
- A column's ``on_click(value, row, column, row_index)`` fires when a cell in
  THAT column is clicked. A column click takes precedence over the row click;
  a column without ``on_click`` delegates its clicks to ``on_row_click``.

``row_index`` in every callback is the index into the ORIGINAL ``data`` list,
not the on-screen (sorted/paged) position.

Opt-in upgrades (each inert unless its prop is set, so existing tables are
unchanged):

- ``sortable=True`` (or per-column ``sortable``) makes headers clickable: a
  click cycles that column ascending -> descending -> unsorted, with a glyph on
  the active header. Sorting is display-only; ``data`` is not mutated.
- ``selectable=True`` adds a keyboard-navigable highlighted row (Up/Down, Home/
  End, PageUp/PageDown) gated on ``focus``; Enter or Space fires
  ``on_select(row, row_index)`` and movement fires ``on_highlight(row, row_index)``.
  ``highlight_color`` tints the active row. A click also selects.
- ``page_size=N`` shows one page of rows at a time with a dim footer
  (``Page i/j``); selection navigation walks across page boundaries and
  PageUp/PageDown jump a page.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..borders import get_border
from ..hooks import use_input, use_mouse, use_state
from ..mouse import MOUSE_LEFT, MOUSE_MOVE, MOUSE_PRESS
from ..style import visible_width


_counter = {"n": 0}

_ASC = "\u25b2"   # up triangle
_DESC = "\u25bc"  # down triangle
_MID = "\u00b7"   # middot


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


def _sort_key(value: Any):
    """A total ordering key tolerant of mixed/None cells.

    Sorts numbers numerically, everything else by its lowercased string form,
    and keeps Nones together at the start. Returns a ``(bucket, number, text)``
    tuple so unlike types never compare directly.
    """
    if value is None:
        return (0, 0.0, "")
    if isinstance(value, bool):
        return (1, float(value), "")
    if isinstance(value, (int, float)):
        return (1, float(value), "")
    return (2, 0.0, str(value).lower())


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
    sortable: bool = False,
    selectable: bool = False,
    focus: bool = True,
    on_select: Callable[[dict, int], None] | None = None,
    on_highlight: Callable[[dict, int], None] | None = None,
    highlight_color: str | None = "cyan",
    page_size: int | None = None,
) -> Any:
    """Return a bordered table Box built from ``data`` rows.

    ``cell_renderer(value, row, column)`` may return a custom string for a cell
    (defaults to ``str(value)``). ``on_row_click(row, row_index)`` and each
    column's ``on_click(value, row, column, row_index)`` wire mouse clicks; see
    the module docstring for the precedence rule. ``hover_color`` tints a
    clickable cell while the pointer is over it (``None`` disables the tint).

    The opt-in props ``sortable`` / ``selectable`` / ``page_size`` are documented
    in the module docstring; each is inert unless set, so a plain ``Table`` call
    is unchanged. ``row_index`` in callbacks is always the original ``data``
    index, not the on-screen position.
    """
    cols = columns if columns is not None else _infer_columns(data or [])
    for c in cols:
        c.setdefault("header", str(c["key"]).replace("_", " ").title())
        c.setdefault("align", "left")

    rows_data = data or []

    # Table uses hooks (zone id + hover/sort/selection state + mouse/key input)
    # ONLY when rendered inside a live component tree. render_to_string does a
    # one-shot static render with no fiber, so detect that and fall back to a
    # plain, non-interactive table (no zones, no hover, no sort/selection) --
    # keeping Table usable in both.
    from ..reconciler import current_fiber

    in_render = current_fiber() is not None

    col_sortable = [bool(c.get("sortable", sortable)) for c in cols]
    sorting_on = in_render and any(col_sortable)
    selecting_on = in_render and selectable
    paging_on = page_size is not None and page_size > 0

    if in_render:
        zone_prefix, _ = use_state(lambda: f"table:{_next_auto()}")
        hovered, set_hovered = use_state(None)
        sort_state, set_sort_state = use_state(None)  # (col_index, 'asc'|'desc')
        sel_pos, set_sel_pos = use_state(0)           # position into display order
        page, set_page = use_state(0)
    else:
        zone_prefix = f"table-static:{_next_auto()}"
        hovered, set_hovered = None, (lambda _v: None)
        sort_state, set_sort_state = None, (lambda _v: None)
        sel_pos, set_sel_pos = 0, (lambda _v: None)
        page, set_page = 0, (lambda _v: None)

    # Display order: a list of ORIGINAL indices, with the active sort applied.
    order = list(range(len(rows_data)))
    if sorting_on and sort_state is not None:
        sci, direction = sort_state
        if 0 <= sci < len(cols):
            key = cols[sci]["key"]
            order.sort(key=lambda oi: _sort_key(rows_data[oi].get(key)))
            if direction == "desc":
                order.reverse()

    n_rows = len(order)
    if n_rows and sel_pos >= n_rows:
        sel_pos = n_rows - 1
        set_sel_pos(sel_pos)

    # Paging window. When selecting, the page follows the highlight.
    size = max(1, page_size) if paging_on else (n_rows or 1)
    n_pages = max(1, (n_rows + size - 1) // size) if paging_on else 1
    if paging_on:
        if selecting_on:
            page = sel_pos // size
        page = min(max(0, page), n_pages - 1)
    else:
        page = 0

    page_start = page * size if paging_on else 0
    page_end = (page_start + size) if paging_on else n_rows
    visible = order[page_start:page_end]

    any_col_click = any(callable(c.get("on_click")) for c in cols)
    interactive = in_render and (
        on_row_click is not None or any_col_click or sorting_on or selecting_on
    )

    def cell_text(value: Any, row: dict, col: dict) -> str:
        if cell_renderer is not None:
            return str(cell_renderer(value, row, col))
        return "" if value is None else str(value)

    def is_clickable(ci: int) -> bool:
        return (
            callable(cols[ci].get("on_click"))
            or on_row_click is not None
            or selecting_on
        )

    def fire_cell(oi: int, ci: int) -> None:
        if oi < 0 or oi >= len(rows_data):
            return
        row = rows_data[oi]
        col = cols[ci]
        handler = col.get("on_click")
        if callable(handler):  # column click wins over row click
            handler(row.get(col["key"]), row, col, oi)
        elif on_row_click is not None:  # delegate to the row
            on_row_click(row, oi)

    def cycle_sort(ci: int) -> None:
        if not col_sortable[ci]:
            return
        if sort_state is None or sort_state[0] != ci:
            set_sort_state((ci, "asc"))
        elif sort_state[1] == "asc":
            set_sort_state((ci, "desc"))
        else:
            set_sort_state(None)

    def select_pos(pos: int) -> None:
        if not n_rows:
            return
        pos = max(0, min(pos, n_rows - 1))
        if pos != sel_pos:
            set_sel_pos(pos)
            if on_highlight is not None:
                oi = order[pos]
                on_highlight(rows_data[oi], oi)

    def on_mouse(ev: Any) -> None:
        if not interactive:
            return
        from ..reconciler import current_loop

        loop = current_loop()
        if loop is None:
            return
        # Header click -> cycle that column's sort.
        if sorting_on and ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT:
            for ci in range(len(cols)):
                if not col_sortable[ci]:
                    continue
                rect = loop.zone_rect(f"{zone_prefix}:hdr:{ci}")
                if rect is not None and ev.hits(*rect):
                    cycle_sort(ci)
                    return
        # Which visible data cell, if any, is the pointer over?
        hit = None
        for vi, oi in enumerate(visible):
            for ci in range(len(cols)):
                rect = loop.zone_rect(f"{zone_prefix}:{oi}:{ci}")
                if rect is not None and ev.hits(*rect):
                    hit = (vi, oi, ci)
                    break
            if hit is not None:
                break

        if ev.action == MOUSE_MOVE:
            # Only re-render on an actual hover transition (moves are chatty).
            new_hover = (hit[1], hit[2]) if (hit is not None and is_clickable(hit[2])) else None
            if new_hover != hovered:
                set_hovered(new_hover)
            return
        if ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT and hit is not None:
            vi, oi, ci = hit
            if selecting_on:
                select_pos(page_start + vi)
                if not callable(cols[ci].get("on_click")) and on_select is not None:
                    on_select(rows_data[oi], oi)
            if callable(cols[ci].get("on_click")) or on_row_click is not None:
                fire_cell(oi, ci)

    if in_render:
        use_mouse(on_mouse, is_active=interactive)

    def handle_key(inp: str, key) -> None:  # noqa: ANN001
        if not selecting_on or not n_rows:
            return
        if key.up_arrow:
            select_pos(sel_pos - 1)
        elif key.down_arrow:
            select_pos(sel_pos + 1)
        elif key.home:
            select_pos(0)
        elif key.end:
            select_pos(n_rows - 1)
        elif key.page_up:
            select_pos(sel_pos - (size if paging_on else 1))
        elif key.page_down:
            select_pos(sel_pos + (size if paging_on else 1))
        elif key.return_ or inp == " ":
            if on_select is not None:
                oi = order[sel_pos]
                on_select(rows_data[oi], oi)

    if in_render and selecting_on:
        use_input(handle_key, is_active=focus)

    # ---- layout ------------------------------------------------------------
    def header_text(ci: int, col: dict) -> str:
        base = str(col["header"])
        if sorting_on and sort_state is not None and sort_state[0] == ci:
            base = base + (" " + _ASC if sort_state[1] == "asc" else " " + _DESC)
        return base

    # Compute each column's content width: max of header and all cell texts,
    # unless a fixed width is given.
    widths: list[int] = []
    for ci, col in enumerate(cols):
        if col.get("width") is not None:
            widths.append(int(col["width"]))
            continue
        w = visible_width(header_text(ci, col))
        for row in rows_data:
            w = max(w, visible_width(cell_text(row.get(col["key"]), row, col)))
        # Reserve room for the sort glyph so the column width does not jump as
        # the sort is toggled on and off.
        if sorting_on and col_sortable[ci]:
            w = max(w, visible_width(str(col["header"])) + 2)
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

    def header_row() -> Any:
        parts: list[Any] = [Text(b.left, color=border_color)]
        for ci, (w, col) in enumerate(zip(widths, cols)):
            aligned = _align_cell(header_text(ci, col), w, col.get("align", "left"))
            cell = Box(Text(" " * pad + aligned + " " * pad,
                            color=header_color, bold=True))
            if sorting_on and col_sortable[ci]:
                cell = cell.with_props(_zone_id=f"{zone_prefix}:hdr:{ci}")
            parts.append(cell)
            parts.append(Text(b.left, color=border_color))
        parts[-1] = Text(b.right, color=border_color)
        return Box(*parts, flex_direction="row")

    def body_row(vi: int, oi: int, cells: list[str]) -> Any:
        # A data row whose cells each carry a zone id for hit-testing. The
        # selected row (when selecting) and the hovered clickable cell tint.
        is_selected = selecting_on and (page_start + vi) == sel_pos
        parts: list[Any] = [Text(b.left, color=border_color)]
        for ci, (txt, w, col) in enumerate(zip(cells, widths, cols)):
            aligned = _align_cell(txt, w, col.get("align", "left"))
            if is_selected and highlight_color:
                tinted = highlight_color
            elif hovered == (oi, ci) and is_clickable(ci) and hover_color:
                tinted = hover_color
            else:
                tinted = col.get("color")
            cell = Box(Text(" " * pad + aligned + " " * pad,
                            color=tinted, bold=is_selected))
            if interactive:
                cell = cell.with_props(_zone_id=f"{zone_prefix}:{oi}:{ci}")
            parts.append(cell)
            parts.append(Text(b.left, color=border_color))  # vertical separator
        parts[-1] = Text(b.right, color=border_color)  # right edge
        return Box(*parts, flex_direction="row")

    rows: list[Any] = []
    rows.append(rule(b.top_left, b.top_right))          # top border
    rows.append(header_row())                           # header
    rows.append(rule(b.left, b.right))                  # header/body separator
    for vi, oi in enumerate(visible):                   # data rows (visible page)
        row = rows_data[oi]
        rows.append(body_row(vi, oi, [cell_text(row.get(c["key"]), row, c) for c in cols]))
    rows.append(rule(b.bottom_left, b.bottom_right))    # bottom border

    table_box = Box(*rows, flex_direction="column")

    if paging_on:
        footer = Text(
            f"Page {page + 1}/{n_pages} {_MID} {n_rows} row" + ("" if n_rows == 1 else "s"),
            dim_color=True,
        )
        return Box(table_box, footer, flex_direction="column")

    return table_box
