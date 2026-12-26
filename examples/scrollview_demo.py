"""ScrollView demo: a fixed-height viewport over long content.

Demonstrates the ScrollView widget as the ONLY focusable thing on screen, so
it owns the keyboard: Up/Down scroll a line, PgUp/PgDn a page, Home/End jump to
the ends. With mouse mode on, the wheel scrolls when the pointer is over the
view (the wheel works regardless of keyboard focus). A right-hand scrollbar
thumb tracks the position. Run in a real terminal:

    python examples/scrollview_demo.py

Note: when several focusable widgets share a screen (as in the gallery), only
one holds keyboard focus at a time, so a non-focused ScrollView is wheel-only.
Here it is the sole focusable, so every key works.

Controls:
    Up / Down         scroll one line
    PgUp / PgDn       scroll one page
    Home / End        jump to top / bottom
    mouse wheel       scroll when hovering the view
    q / Ctrl+C        quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    ScrollView,
    Text,
    enable_mouse,
    use_app,
    use_input,
)

LINES = [f"log line {i:03d}  —  event payload {i * 7 % 1000:03d}" for i in range(120)]


def Demo():
    app = use_app()

    def on_key(inp, _key):
        if inp in ("q", "Q"):
            app.exit()

    # This handler only quits; ScrollView's own handler consumes the arrows
    # because it is focused (the single focusable on screen).
    use_input(on_key)

    return Box(
        Text("ScrollView demo", bold=True, color="cyan"),
        Text("Up/Down · PgUp/PgDn · Home/End · wheel · q to quit", dim_color=True),
        Text(""),
        ScrollView(lines=LINES, height=10, focus=True),
        flex_direction="column",
        gap=0,
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    enable_mouse()           # opt in to the wheel BEFORE render
    instance = ink.render(Demo)
    instance.wait_until_exit()
    print("Goodbye.")
