"""Tree: an interactive file-explorer browser.

Draws a collapsible project tree and tracks the highlighted node. Navigate with
the arrow keys (Up/Down to move, Right to expand, Left to collapse / step up),
or use the mouse: click a folder to expand/collapse it, click a file to "open"
it. Press Enter on a file to open it (the example prints the path and exits),
or q to quit.

    python examples/file_explorer.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box, Text, Tree, enable_mouse, use_app, use_input, use_state,
)

PROJECT = [
    {"label": "src", "value": "src", "children": [
        {"label": "pyink_react", "value": "src/pyink_react", "children": [
            {"label": "__init__.py", "value": "src/pyink_react/__init__.py"},
            {"label": "reconciler.py", "value": "src/pyink_react/reconciler.py"},
            {"label": "widgets", "value": "src/pyink_react/widgets",
             "expanded": False, "children": [
                {"label": "tree.py", "value": "src/pyink_react/widgets/tree.py"},
                {"label": "form.py", "value": "src/pyink_react/widgets/form.py"},
                {"label": "select.py", "value": "src/pyink_react/widgets/select.py"},
             ]},
        ]},
    ]},
    {"label": "tests", "value": "tests", "expanded": False, "children": [
        {"label": "test_tree.py", "value": "tests/test_tree.py"},
        {"label": "test_form.py", "value": "tests/test_form.py"},
    ]},
    {"label": "README.md", "value": "README.md"},
    {"label": "pyproject.toml", "value": "pyproject.toml"},
]


def App():
    app = use_app()
    highlighted, set_highlighted = use_state("src")
    opened, set_opened = use_state(None)

    def quit_on_q(inp, key):
        if inp == "q":
            app.exit()

    use_input(quit_on_q)

    def on_open(value):
        # A branch toggles (no file to open); a leaf is a file — "open" it.
        if not str(value).endswith("/") and "." in str(value).rsplit("/", 1)[-1]:
            set_opened(value)
            ink.set_timeout(app.exit, 1.0)

    if opened is not None:
        return Box(
            Text("Opening ", color="green", bold=True),
            Text(opened, color="green"),
            padding=1, border_style="round", border_color="green",
        )

    return Box(
        Text("Project files  ", bold=True, color="cyan"),
        Text("↑↓ move · → expand · ← collapse · click folder/file · Enter open · q quit",
             dim_color=True),
        Tree(
            nodes=PROJECT,
            on_highlight=set_highlighted,
            on_select=on_open,
            guide_color="bright_black",
        ),
        Text(f"→ {highlighted}", dim_color=True),
        flex_direction="column",
        gap=1,
        padding=1,
        border_style="round",
        border_color="cyan",
    )


if __name__ == "__main__":
    enable_mouse()
    ink.render(App).wait_until_exit()
