"""Charts: Sparkline trends and a BarChart, in a small dashboard.

Shows both chart widgets together. The sparklines summarize a week of request
latency and error counts inline, and the BarChart compares traffic per service.

Run:
    PYTHONPATH=src python examples/charts_dashboard.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import BarChart, Box, Sparkline, Text


LATENCY_MS = [120, 118, 134, 160, 145, 150, 190, 170, 155, 148]
ERRORS = [0, 1, 0, 3, 2, 0, 5, 1, 0, 0]

TRAFFIC = [
    {"label": "api", "value": 1280, "color": "cyan"},
    {"label": "web", "value": 640, "color": "green"},
    {"label": "jobs", "value": 2010, "color": "magenta"},
    {"label": "cron", "value": 95, "color": "yellow"},
]


def App():
    return Box(
        Text("Service dashboard", color="cyan", bold=True),
        Text(""),
        Box(
            Text("latency ", dim_color=True),
            Sparkline(LATENCY_MS, color="yellow"),
            Text(f"  {LATENCY_MS[-1]}ms", dim_color=True),
            flex_direction="row",
        ),
        Box(
            Text("errors  ", dim_color=True),
            Sparkline(ERRORS, color="red"),
            Text(f"  {sum(ERRORS)} total", dim_color=True),
            flex_direction="row",
        ),
        Text(""),
        Text("Requests per service (last hour)", bold=True),
        BarChart(TRAFFIC, width=24),
        flex_direction="column",
    )


if __name__ == "__main__":
    print(ink.render_to_string(App, styled=True))
