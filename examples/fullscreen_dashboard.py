"""Alternate-screen demo (vim/htop style).

Unlike the inline examples, this takes over the WHOLE terminal: on start it
switches to the alternate screen buffer, and on exit it switches back, so the
UI vanishes and whatever was on your terminal before reappears — nothing is
left in scrollback. That is the way to tell alternate mode from inline mode.

    python examples/fullscreen_dashboard.py

How to confirm it is really the alternate screen:
  - While running, the entire terminal is cleared and the app owns the screen.
  - Press 'q' (or Ctrl+C). The app disappears and your previous prompt/output
    returns, with NO leftover frame in the scrollback.
Compare with examples/interactive_counter.py (inline): there the final frame
stays printed above the prompt after exit.

Controls:
    space / +   add a bar
    -           remove a bar
    q / Ctrl+C  quit (screen restores)
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_effect, use_input, use_state

# IMPORTANT: switch to the alternate screen BEFORE calling render().
ink.set_alternate_screen()


def Dashboard():
    bars, set_bars = use_state(3)
    secs, set_secs = use_state(0)
    app = use_app()

    def tick():
        h = ink.set_interval(lambda: set_secs(lambda s: s + 1), 1.0)
        return lambda: ink.clear_interval(h)

    use_effect(tick, [])

    def on_key(inp, key):
        if inp in ("q", "Q"):
            app.exit()
        elif inp in (" ", "+"):
            set_bars(lambda b: min(b + 1, 20))
        elif inp == "-":
            set_bars(lambda b: max(b - 1, 0))

    use_input(on_key)

    rows = [Text("#" * (i + 1), color="green") for i in range(bars)]
    return Box(
        Box(
            Text("pyink-react — ALTERNATE SCREEN", bold=True, color="cyan"),
            Text(f"uptime: {secs}s    bars: {bars}", dim_color=True),
            Text(""),
            Box(*rows, flex_direction="column") if rows else Text("(no bars)"),
            Text(""),
            Text("space/+ add   - remove   q quit", dim_color=True),
            flex_direction="column",
        ),
        border_style="double",
        border_color="cyan",
        padding=1,
        width=50,
    )


if __name__ == "__main__":
    instance = ink.render(Dashboard)
    instance.wait_until_exit()
    # Back on the normal screen now; this prints to the restored terminal.
    print("Exited alternate screen. Your terminal is back to normal.")
