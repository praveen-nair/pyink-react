"""Grid: flow items into a fixed number of aligned columns.

Grid flows its children left-to-right, top-to-bottom into N columns, wrapping to
a new row every N items and padding the last row so columns stay aligned. Pass
cell_width to fix the column width so cells line up across rows.

Run:
    PYTHONPATH=src python examples/grid_dashboard.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Badge, Box, Grid, Text


STATUSES = [
    ("api", "green", "ok"),
    ("web", "green", "ok"),
    ("db", "yellow", "slow"),
    ("cache", "green", "ok"),
    ("queue", "red", "down"),
    ("cron", "green", "ok"),
    ("auth", "green", "ok"),
    ("search", "yellow", "slow"),
]


def tile(name, color, state):
    return Box(
        Text(name, bold=True),
        Badge(state, color=color),
        flex_direction="column",
    )


def App():
    return Box(
        Text("Service status (Grid, 4 columns)", color="cyan", bold=True),
        Text(""),
        Grid(
            *[tile(n, c, s) for (n, c, s) in STATUSES],
            columns=4,
            column_gap=3,
            row_gap=1,
            cell_width=10,
        ),
        flex_direction="column",
    )


if __name__ == "__main__":
    print(ink.render_to_string(App, styled=True))
