"""KeyHint footer: a live shortcut bar under an interactive view.

Shows a KeyHint bar pinned under the content, the way many TUIs put a help
footer at the bottom of the screen. The hints change with the current mode:
press Tab to toggle between "list" and "edit" mode, and the footer updates to
show the keys available in that mode. Press q to quit.

Run:
    PYTHONPATH=src python examples/keyhint_footer.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, KeyHint, Text, use_app, use_input, use_state


LIST_HINTS = [
    ("\u2191/\u2193", "Move"),
    ("enter", "Open"),
    ("tab", "Edit mode"),
    ("q", "Quit"),
]

EDIT_HINTS = [
    ("type", "Change text"),
    ("esc", "Discard"),
    ("tab", "List mode"),
    ("q", "Quit"),
]


def App():
    app = use_app()
    mode, set_mode = use_state("list")

    def on_key(inp, key):
        if inp == "q":
            app.exit()
        elif key.tab:
            set_mode("edit" if mode == "list" else "list")

    use_input(on_key)

    return Box(
        Text("KeyHint footer demo", color="cyan", bold=True),
        Text(""),
        Text(f"Mode: {mode}", color="green" if mode == "edit" else "yellow"),
        Text("(press Tab to switch modes, q to quit)", dim_color=True),
        Text(""),
        KeyHint(LIST_HINTS if mode == "list" else EDIT_HINTS),
        flex_direction="column",
    )


if __name__ == "__main__":
    ink.render(App).wait_until_exit()
