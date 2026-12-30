"""GroupedSelect: a grouped command palette.

Shows actions organised into labelled sections. Navigate with Up/Down (the
highlight skips the section headers and wraps across groups), or click an item
with the mouse. Enter (or a click) runs the highlighted action — the example
prints it and exits. Press q to quit.

    python examples/command_menu.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box, GroupedSelect, Text, enable_mouse, use_app, use_input, use_state,
)

GROUPS = [
    {"title": "Recent", "items": [
        {"label": "Reopen app.py", "value": "open:app.py"},
        {"label": "Reopen tree.py", "value": "open:tree.py"},
    ]},
    {"title": "Build", "items": [
        {"label": "Rebuild package", "value": "cmd:build"},
        {"label": "Run tests", "value": "cmd:test"},
        {"label": "Check with twine", "value": "cmd:twine"},
    ]},
    {"title": "Git", "items": [
        {"label": "Status", "value": "git:status"},
        {"label": "Commit all", "value": "git:commit"},
    ]},
]


def App():
    app = use_app()
    chosen, set_chosen = use_state(None)

    def quit_on_q(inp, key):
        if inp == "q":
            app.exit()

    use_input(quit_on_q)

    def run(item):
        set_chosen(item["value"])
        ink.set_timeout(app.exit, 1.0)

    if chosen is not None:
        return Box(
            Text("Running ", color="green", bold=True),
            Text(chosen, color="green"),
            padding=1, border_style="round", border_color="green",
        )

    return Box(
        Text("Command palette", bold=True, color="cyan"),
        Text("↑↓ move · click · Enter run · q quit", dim_color=True),
        GroupedSelect(groups=GROUPS, on_select=run),
        flex_direction="column",
        gap=1,
        padding=1,
        border_style="round",
        border_color="cyan",
    )


if __name__ == "__main__":
    enable_mouse()
    ink.render(App).wait_until_exit()
