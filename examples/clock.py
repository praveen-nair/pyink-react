"""A live clock driven by set_interval. Runs for ~5 seconds, then exits.

Demonstrates M2 timers feeding state updates through the event loop without
any keyboard input. Run:

    python examples/clock.py
"""

from __future__ import annotations

import time

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_effect, use_state


def Clock():
    ticks, set_ticks = use_state(0)
    app = use_app()

    def start():
        interval = ink.set_interval(lambda: set_ticks(lambda t: t + 1), 1.0)
        # Stop after 5 ticks.
        timeout = ink.set_timeout(app.exit, 5.2)

        def cleanup():
            ink.clear_interval(interval)
            ink.clear_timeout(timeout)

        return cleanup

    use_effect(start, [])

    bar = "#" * ticks + "." * (5 - ticks)
    return Box(
        Text(f"elapsed: {ticks}s  [{bar}]", color="cyan", bold=True),
        border_style="round",
        border_color="cyan",
        padding=1,
    )


if __name__ == "__main__":
    instance = ink.render(Clock)
    instance.wait_until_exit()
    print("Done.")
