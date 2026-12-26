"""Tab-focus demo: three fields, Tab / Shift-Tab to move focus.

Demonstrates M3 focus: use_focus marks each field focusable, the render loop
moves focus on Tab (forward) and Shift-Tab (backward), and the focused field
is highlighted. use_focus_manager drives focus explicitly on digit keys.

    python examples/focus_fields.py

Controls:
    Tab / Shift-Tab   move focus between fields
    1 / 2 / 3         jump focus straight to that field
    q / Ctrl+C        quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_focus, use_focus_manager, use_input


def Field(label: str, fid: str):
    focus = use_focus(id=fid)
    focused = focus["is_focused"]
    marker = "›" if focused else " "
    color = "green" if focused else "bright_black"
    return Box(
        Text(f"{marker} {label}", color=color, bold=focused),
        border_style="round",
        border_color=color,
        padding_x=1,
    )


def App():
    app = use_app()
    fm = use_focus_manager()

    def on_key(inp, key):
        if inp in ("q", "Q"):
            app.exit()
        elif inp == "1":
            fm.focus("name")
        elif inp == "2":
            fm.focus("email")
        elif inp == "3":
            fm.focus("phone")

    use_input(on_key)

    return Box(
        Text("Tab / Shift-Tab to move focus · 1/2/3 to jump · q to quit", dim_color=True),
        Field("Name", "name"),
        Field("Email", "email"),
        Field("Phone", "phone"),
        flex_direction="column",
        gap=0,
    )


if __name__ == "__main__":
    instance = ink.render(App)
    instance.wait_until_exit()
    print("Goodbye.")
