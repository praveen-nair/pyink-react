"""Interactive counter: arrow keys adjust, 'q' or Ctrl+C quits.

Demonstrates M2: use_input for the keyboard, use_app for exit, and the event
loop via wait_until_exit. Run in a real terminal:

    python examples/interactive_counter.py

Controls:
    up / +     increment
    down / -   decrement
    r          reset to 0
    q / Ctrl+C quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_input, use_state


def Counter():
    count, set_count = use_state(0)
    app = use_app()

    def on_key(inp, key):
        if inp in ("q", "Q"):
            app.exit()
        elif key.up_arrow or inp == "+":
            set_count(lambda c: c + 1)
        elif key.down_arrow or inp == "-":
            set_count(lambda c: c - 1)
        elif inp in ("r", "R"):
            set_count(0)

    use_input(on_key)

    color = "green" if count > 0 else "red" if count < 0 else "yellow"
    return Box(
        Box(
            Text(f"count: {count}", bold=True, color=color),
            Text("up/+  down/-  r=reset  q=quit", dim_color=True),
            flex_direction="column",
        ),
        border_style="round",
        border_color=color,
        padding=1,
    )


if __name__ == "__main__":
    instance = ink.render(Counter)
    instance.wait_until_exit()
    print("Goodbye.")
