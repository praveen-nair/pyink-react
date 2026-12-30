"""Collapsible: an interactive accordion of expand/collapse sections.

Up/Down move the highlight between section titles, Enter or Space toggles the
highlighted section open or closed, and q quits. Set accordion=True to keep at
most one section open at a time.

Run:
    PYTHONPATH=src python examples/collapsible_faq.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Collapsible, KeyHint, Text
from pyink_react.hooks import use_app, use_input


SECTIONS = [
    {
        "title": "What is pyink-react?",
        "body": Text("A Python port of Ink: build terminal UIs with function\n"
                     "components and hooks, rendered with rich.", dim_color=True),
        "expanded": True,
    },
    {
        "title": "Does it need a build step?",
        "body": Text("No. Plain Python functions return elements; there is no\n"
                     "JSX and no transpile.", dim_color=True),
    },
    {
        "title": "What are the dependencies?",
        "body": Text("Just rich. Widgets like charts, images and this accordion\n"
                     "add no new dependencies.", dim_color=True),
    },
]


def App():
    app = use_app()

    def on_key(inp, key):
        if inp == "q":
            app.exit()

    use_input(on_key)

    return Box(
        Text("FAQ (accordion mode)", color="cyan", bold=True),
        Collapsible(sections=SECTIONS, accordion=True),
        Text(""),
        KeyHint([
            ("up/down", "Move"),
            ("enter/space", "Toggle"),
            ("q", "Quit"),
        ]),
        flex_direction="column",
    )


if __name__ == "__main__":
    ink.render(App).wait_until_exit()
