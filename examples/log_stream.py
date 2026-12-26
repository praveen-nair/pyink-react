"""Static log stream + a Spacer-justified status bar.

Demonstrates two M3 parity components in the live loop:

  - Static: each log line is printed ONCE, permanently, into scrollback above
    the live region, and is never redrawn (the Ink <Static> log pattern).
  - Spacer: pushes the left and right halves of the status bar apart to fill a
    fixed width.

    python examples/log_stream.py

Controls:
    a         append a log line
    q         quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Spacer, Static, Text, use_app, use_input, use_state


def App():
    app = use_app()
    logs, set_logs = use_state(["process started"])

    def on_key(inp, key):
        if inp == "a":
            set_logs(lambda L: L + [f"event #{len(L)} at step {len(L)}"])
        elif inp in ("q", "Q"):
            app.exit()

    use_input(on_key)

    return Box(
        # Permanent log history (printed once each, never redrawn).
        Static(logs, lambda item, idx: Text(f"  {idx:>3}  {item}", color="bright_black")),
        # Live status bar, justified with a Spacer across a fixed width.
        Box(
            Text(f"{len(logs)} events", color="cyan"),
            Spacer(),
            Text("a add · q quit", dim_color=True),
            width=50,
            flex_direction="row",
            border_style="round",
            padding_x=1,
        ),
        flex_direction="column",
    )


if __name__ == "__main__":
    instance = ink.render(App)
    instance.wait_until_exit()
    print("Done.")
