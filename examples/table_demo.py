"""Table demo: a bordered data grid with inferred and explicit columns.

Demonstrates the Table widget, including mouse clicks. Press s to re-sort the
rows by commits, click a cell to select it, and q to quit. Run in a real
terminal:

    python examples/table_demo.py

Columns can be inferred from the row dicts, or passed explicitly with
key / header / align / width / color / on_click. Clicking the Name column fires
that column's own handler (column clicks take precedence); clicking any other
column delegates to the table's on_row_click.

Controls:
    s          sort by commits (toggle asc/desc)
    click      select a cell (Name column vs. the rest show different messages)
    q / Ctrl+C quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    Table,
    Text,
    enable_mouse,
    use_app,
    use_input,
    use_state,
)

ROWS = [
    {"name": "Ada", "role": "Engineer", "commits": 128},
    {"name": "Linus", "role": "Maintainer", "commits": 9999},
    {"name": "Bo", "role": "Intern", "commits": 3},
    {"name": "Grace", "role": "Architect", "commits": 742},
]


def Demo():
    app = use_app()
    desc, set_desc = use_state(True)
    status, set_status = use_state("Click a cell (Name is special) · s to sort")

    def on_key(inp, _key):
        if inp in ("q", "Q"):
            app.exit()
        elif inp in ("s", "S"):
            set_desc(lambda d: not d)

    use_input(on_key)

    rows = sorted(ROWS, key=lambda r: r["commits"], reverse=desc)

    return Box(
        Text("Table demo", bold=True, color="cyan"),
        Text("Explicit columns (click Name vs. other cells):", dim_color=True),
        Table(
            data=rows,
            columns=[
                # Name has its own on_click -> takes precedence over the row.
                {"key": "name", "header": "Name",
                 "on_click": lambda v, row, col, ri:
                     set_status(f"NAME clicked: {v} (row {ri})")},
                {"key": "role", "header": "Role"},
                {"key": "commits", "header": "Commits", "align": "right"},
            ],
            # Role/Commits have no on_click, so their clicks land here.
            on_row_click=lambda row, ri:
                set_status(f"row clicked: {row['name']} — {row['role']}"),
        ),
        Text(""),
        Text("Inferred columns (keys become headers):", dim_color=True),
        Table(
            data=[
                {"id": 1, "status": "ok", "ms": 12},
                {"id": 2, "status": "slow", "ms": 430},
                {"id": 3, "status": "ok", "ms": 8},
            ],
        ),
        Text(""),
        Text(status, color="green"),
        Text(
            f"sorted by commits: {'desc' if desc else 'asc'}  ·  "
            "s to re-sort · q to quit",
            dim_color=True,
        ),
        flex_direction="column",
        gap=0,
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    enable_mouse()
    instance = ink.render(Demo)
    instance.wait_until_exit()
    print("Goodbye.")
