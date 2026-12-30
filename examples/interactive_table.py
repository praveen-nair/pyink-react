"""Interactive Table: sortable, selectable, paginated.

Shows the opt-in Table upgrades together. Click a column header to sort it
(ascending, then descending, then off). Use Up/Down (or Home/End, PageUp/
PageDown) to move the highlight, and Enter or Space to pick a row. The table
pages three rows at a time.

Run:
    PYTHONPATH=src python examples/interactive_table.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Table, Text, enable_mouse, use_app, use_state


PEOPLE = [
    {"name": "Ada", "team": "Core", "commits": 128, "open_prs": 2},
    {"name": "Linus", "team": "Kernel", "commits": 9999, "open_prs": 11},
    {"name": "Bo", "team": "Docs", "commits": 3, "open_prs": 0},
    {"name": "Grace", "team": "Core", "commits": 540, "open_prs": 4},
    {"name": "Ken", "team": "Tools", "commits": 76, "open_prs": 1},
    {"name": "Rob", "team": "Kernel", "commits": 312, "open_prs": 7},
    {"name": "Margaret", "team": "Core", "commits": 1024, "open_prs": 3},
]

COLUMNS = [
    {"key": "name", "header": "Name", "sortable": True},
    {"key": "team", "header": "Team", "sortable": True},
    {"key": "commits", "header": "Commits", "align": "right", "sortable": True},
    {"key": "open_prs", "header": "Open PRs", "align": "right", "sortable": True},
]


def App():
    app = use_app()
    picked, set_picked = use_state(None)

    def on_select(row, index):
        set_picked(f"{row['name']} (row #{index})")
        app.exit()

    return Box(
        Text("Contributors  ", color="cyan", bold=True),
        Text("click a header to sort; Up/Down to move; Enter to pick",
             dim_color=True),
        Text(""),
        Table(
            data=PEOPLE,
            columns=COLUMNS,
            selectable=True,
            on_select=on_select,
            page_size=3,
            highlight_color="cyan",
        ),
        Text(""),
        Text(f"Picked: {picked}" if picked else "Nothing picked yet",
             color="green" if picked else None, dim_color=not picked),
        flex_direction="column",
    )


if __name__ == "__main__":
    enable_mouse()
    ink.render(App).wait_until_exit()
