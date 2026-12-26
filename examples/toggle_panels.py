"""Toggle panels: mount/unmount hooked components at runtime (M5 demo).

This exercises the per-component fiber tree. Each panel is its OWN component
with its OWN hooks: a `use_state` tick counter driven by a `set_interval`, and
a `use_effect` that logs mount/unmount. Pressing 1/2/3 toggles a panel in or
out of the tree at runtime.

Why this is the M5 example: before the per-component fiber tree, hooks were
keyed by call order across the WHOLE tree, so adding or removing a hooked
component between renders shifted every later hook's slot and crashed with
`'_FocusSlot'/'StateSlot' object has no attribute ...`. Now each component owns
its slots, so toggling panels is safe — and an unmounted panel's interval is
cleaned up (watch the "live for Ns" counters: a toggled-off panel stops and
resets when toggled back on).

Run in a real terminal:

    python examples/toggle_panels.py

Controls:
    1 / 2 / 3   toggle panel A / B / C
    q / Ctrl+C  quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    Text,
    clear_interval,
    set_interval,
    use_app,
    use_effect,
    use_input,
    use_state,
)


def Panel(name: str, color: str):
    """A self-contained hooked component: its own ticking counter + lifecycle."""
    seconds, set_seconds = use_state(0)

    def start_ticking():
        handle = set_interval(lambda: set_seconds(lambda s: s + 1), 1.0)
        # The returned cleanup runs when THIS panel unmounts (toggled off) or
        # the app exits — proving per-subtree cleanup, not just app-wide.
        return lambda: clear_interval(handle)

    use_effect(start_ticking, [])

    return Box(
        Text(f"Panel {name}", bold=True, color=color),
        Text(f"live for {seconds}s", dim_color=True),
        flex_direction="column",
        border_style="round",
        border_color=color,
        padding=1,
        margin_right=1,
    )


def App():
    # One show/hide flag per panel, all owned by App.
    show_a, set_a = use_state(True)
    show_b, set_b = use_state(False)
    show_c, set_c = use_state(False)
    app = use_app()

    def on_key(inp, key):
        if inp in ("q", "Q"):
            app.exit()
        elif inp == "1":
            set_a(lambda v: not v)
        elif inp == "2":
            set_b(lambda v: not v)
        elif inp == "3":
            set_c(lambda v: not v)

    use_input(on_key)

    # Each panel keeps a STABLE position in the row (we swap in an empty
    # placeholder when hidden rather than removing the entry). With
    # position-based fiber keying this means index == identity, so toggling one
    # panel never disturbs another's hook state. Each visible entry is its own
    # component invocation (its own fiber); the hidden ones are plain Boxes with
    # no hooks, so the toggled-off panel truly unmounts and its interval stops.
    def slot(show: bool, name: str, color: str):
        if show:
            return lambda: Panel(name, color)
        return Box()  # placeholder holds the position; no hooks, no ticking

    row = Box(
        slot(show_a, "A", "green"),
        slot(show_b, "B", "cyan"),
        slot(show_c, "C", "magenta"),
        flex_direction="row",
    )

    def flag(on: bool) -> str:
        return "on " if on else "off"

    return Box(
        Text("M5 toggle panels — mount/unmount hooked components", bold=True),
        row,
        Text(
            f"[1] A={flag(show_a)}  [2] B={flag(show_b)}  [3] C={flag(show_c)}"
            "   ·   q to quit",
            dim_color=True,
        ),
        flex_direction="column",
        padding=1,
    )


if __name__ == "__main__":
    instance = ink.render(App)
    instance.wait_until_exit()
    print("Goodbye.")
