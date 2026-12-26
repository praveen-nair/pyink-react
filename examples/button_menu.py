"""Button menu: a focusable, clickable button row driven by keyboard or mouse.

Demonstrates M6: the Button widget, the use_mouse hook, and enable_mouse().
Tab / Shift-Tab move focus between buttons; Enter or Space fires the focused
one; a left click fires whichever button you click. Run in a real terminal:

    python examples/button_menu.py

Mouse clicks require mouse mode, enabled below with enable_mouse() BEFORE
render. Keyboard activation works with or without the mouse, so the menu is
fully usable from the keyboard alone.

Controls:
    Tab / Shift-Tab   move focus
    Enter / Space      activate the focused button
    left click         activate any button
    q / Ctrl+C         quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    Button,
    Text,
    enable_mouse,
    use_app,
    use_input,
    use_state,
)


def Menu():
    app = use_app()
    count, set_count = use_state(0)
    last, set_last = use_state("nothing yet")

    def on_key(inp, _key):
        if inp in ("q", "Q"):
            app.exit()

    use_input(on_key)

    def pick(name):
        def handler():
            set_last(name)
            if name == "Increment":
                set_count(lambda c: c + 1)
            elif name == "Reset":
                set_count(0)
            elif name == "Quit":
                app.exit()
        return handler

    return Box(
        Box(
            Text("Button menu", bold=True),
            Text(f"count: {count}", color="green"),
            Text(f"last action: {last}", dim_color=True),
            flex_direction="column",
        ),
        Box(
            Button(label="Increment", on_click=pick("Increment"), auto_focus=True),
            Button(label="Reset", on_click=pick("Reset")),
            Button(label="Quit", on_click=pick("Quit")),
            gap=2,
        ),
        Text(
            "Tab to move focus · Enter/Space or click to activate · q to quit",
            dim_color=True,
        ),
        flex_direction="column",
        gap=1,
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    enable_mouse()           # opt in to mouse reporting BEFORE render
    instance = ink.render(Menu)
    instance.wait_until_exit()
    print("Goodbye.")
