"""Grid: lay out children in a fixed number of columns (pyink-react).

Ink gives you flex ``Box`` rows and columns but no grid. ``Grid`` fills that
gap: it flows its children left-to-right, top-to-bottom into ``columns``
columns, wrapping to a new row every ``columns`` items. It is presentational
(no hooks) and builds on ``Box`` so it composes with everything else.

    from pyink_react import Grid, Badge

    Grid(
        Badge("one"), Badge("two"), Badge("three"),
        Badge("four"), Badge("five"),
        columns=3, column_gap=2, row_gap=1,
    )

The five badges lay out as two rows (3 + 2). The last row is padded with empty
cells so columns stay aligned. ``column_gap`` / ``row_gap`` (or a single
``gap``) space the cells.

By default each cell sizes to its own content. Pass ``cell_width=N`` to give
every cell a fixed width of ``N`` columns -- this is what makes the columns line
up across rows (a true grid), since the terminal lays each row out
independently otherwise.
"""

from __future__ import annotations

from typing import Any

from ..components import Box

__all__ = ["Grid"]


def Grid(
    *children: Any,
    columns: int = 2,
    gap: int = 0,
    column_gap: int | None = None,
    row_gap: int | None = None,
    cell_width: int | None = None,
    align_items: str = "flex-start",
) -> Any:
    """Flow ``children`` into a grid of ``columns`` columns.

    Children fill left-to-right, top-to-bottom, wrapping to a new row every
    ``columns`` items; the final row is padded with empty cells so the columns
    stay aligned. ``column_gap`` / ``row_gap`` (each defaulting to ``gap``) space
    the cells. Pass ``cell_width=N`` to fix every cell to ``N`` columns wide so
    the columns line up across rows; omit it to let each cell size to its
    content. ``align_items`` sets each row's cross-axis alignment.

    Returns a column ``Box`` of row ``Box``es. No children renders an empty Box.
    """
    items = list(children)
    cols = max(1, int(columns))
    col_gap = gap if column_gap is None else column_gap
    r_gap = gap if row_gap is None else row_gap

    if not items:
        return Box()

    # Pad to a whole number of rows so every row has ``cols`` cells.
    n_rows = (len(items) + cols - 1) // cols
    padded = items + [None] * (n_rows * cols - len(items))

    cell_kwargs: dict[str, Any] = {}
    if cell_width is not None:
        cell_kwargs["width"] = max(1, int(cell_width))

    rows: list[Any] = []
    for r in range(n_rows):
        cells: list[Any] = []
        for c in range(cols):
            child = padded[r * cols + c]
            # Each cell is a Box so a fixed width (when given) applies uniformly;
            # an empty padding cell keeps its column slot so later rows align.
            if child is None:
                cells.append(Box(**cell_kwargs))
            else:
                cells.append(Box(child, **cell_kwargs))
        rows.append(Box(
            *cells,
            flex_direction="row",
            gap=col_gap,
            align_items=align_items,
        ))

    return Box(*rows, flex_direction="column", gap=r_gap)
