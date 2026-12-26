"""A live, self-updating counter driven by use_state.

M1 has no timers or keyboard input yet (those are M2), so this example drives
re-renders itself: it mounts the app, then calls the captured set_count a few
times with a small sleep, so you can watch the inline region redraw in place.

Run: python examples/live_counter.py
"""

from __future__ import annotations

import time

import pyink_react as ink
from pyink_react import Box, Text, use_state

_setter: dict[str, object] = {}


def Counter():
    count, set_count = use_state(0)
    _setter["set"] = set_count
    return Box(
        Text(f"{count} tests passed", color="green", bold=True),
        border_style="round",
        border_color="green",
        padding=1,
    )


if __name__ == "__main__":
    instance = ink.render(Counter)
    try:
        for _ in range(10):
            time.sleep(0.2)
            _setter["set"](lambda c: c + 1)  # type: ignore[operator]
    finally:
        instance.unmount()
