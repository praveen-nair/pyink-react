"""Overlays demo: Toast, Dialog, and a slash-command palette.

Run it:

    cd pyink-react
    set PYTHONPATH=src
    .venv_demo\\Scripts\\python.exe examples\\overlays_demo.py

Keys:
    t   show a rotating toast (info -> success -> warning -> error)
    d   open a confirm dialog (Left/Right pick, Enter run, Esc cancel)
    a   open an alert dialog
    /   open the command palette (type to filter, Up/Down, Enter, Esc)
    q   quit

Everything is also mouse-clickable when your terminal reports mouse events
(cmd.exe / conhost does): click dialog buttons and palette rows directly.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pyink_react as ink
from pyink_react import Box, Text, enable_mouse, use_app, use_input, use_state
from pyink_react.widgets import use_command_palette, use_dialog, use_toast

VARIANTS = ["info", "success", "warning", "error"]


def App():
    app = use_app()
    toast = use_toast(position="bottom-right")
    dialog = use_dialog()
    log, set_log = use_state("ready")
    tick, set_tick = use_state(0)

    palette = use_command_palette(
        [
            {"title": "Say hello", "action": lambda: set_log("hello!"), "hint": "demo"},
            {"title": "Toast: success", "action": lambda: toast.show("Done", variant="success")},
            {"title": "Toast: error", "action": lambda: toast.show("Boom", variant="error")},
            {"title": "Open confirm dialog", "action": lambda: ask_delete(), "hint": "d"},
            {"title": "Clear log", "action": lambda: set_log("")},
            {"title": "Quit", "action": lambda: app.exit(), "hint": "q"},
        ],
        title="Commands",
    )

    def ask_delete():
        dialog.confirm(
            "Delete config.yaml?\nThis cannot be undone.",
            title="Confirm",
            ok_label="Delete",
            color="red",
            on_result=lambda ok: set_log("deleted" if ok else "cancelled"),
        )

    def on_key(ch, key):
        if ch == "q":
            app.exit()
        elif ch == "t":
            v = VARIANTS[tick % len(VARIANTS)]
            set_tick(tick + 1)
            toast.show(f"This is a {v} toast #{tick + 1}", variant=v, title=v.title())
        elif ch == "d":
            ask_delete()
        elif ch == "a":
            dialog.alert("Saved successfully.", title="Info", on_result=lambda _: set_log("ack"))
        elif ch == "/":
            palette.open()

    use_input(on_key)

    return Box(
        Text("Overlays demo", bold=True),
        Text(""),
        Text("t toast   d confirm   a alert   /  palette   q quit", color="bright_black"),
        Text(""),
        Text(f"log: {log}", color="cyan"),
        flex_direction="column",
        border_style="round",
        padding_x=2,
        padding_y=1,
        width=60,
    )


if __name__ == "__main__":
    enable_mouse()
    ink.render(App).wait_until_exit()
