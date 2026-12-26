"""A panel that measures itself and reports its own laid-out geometry.

Demonstrates M7 measurement (use_box_metrics / measure_element): a component
reads the position and size it was actually laid out with, straight from the
rendered frame. The panel prints its own dimensions. The frame is re-laid-out
when you resize the terminal, so the box stays correct (no ragged border).

Runs until you press q (or Esc, or Ctrl+C).

Run:

    python examples/responsive_panel.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    Text,
    use_app,
    use_box_metrics,
    use_input,
    use_state,
    use_terminal_size,
)


def Panel():
    zid, _ = use_state(lambda: "panel")
    metrics, measured = use_box_metrics(zid)
    cols, rows = use_terminal_size()
    app = use_app()

    def on_key(_input, key):
        if _input in ("q", "Q") or getattr(key, "escape", False):
            app.exit()

    use_input(on_key)

    if not measured:
        body = Text("measuring...", color="bright_black")
    else:
        body = Text(
            f"outer {metrics.width}x{metrics.height}   "
            f"content {metrics.client_width}x{metrics.client_height}   "
            f"at ({metrics.x},{metrics.y})",
            color="cyan",
        )

    # Size the panel to the terminal: full width minus a small margin, with a
    # sane minimum. Because use_terminal_size() updates on resize and the box
    # width is derived from it, the panel grows and shrinks with the window.
    # content box = width prop; border adds 2, so outer = content + 2.
    panel_content_width = max(10, cols - 4)

    # A CHILD that inherits the resize: align_items="stretch" lays this nested
    # bordered bar out at the panel's content width, so it grows and shrinks
    # with the window WITHOUT reading use_terminal_size() itself. It fills the
    # panel because the parent stretches it, not because it measured anything.
    stretch_child = Box(
        Text("I stretch to fill the panel (align_items=stretch).", color="green"),
        border_style="single",
        border_color="green",
        padding=0,
    )

    inner = Box(
        body,
        stretch_child,
        border_style="round",
        border_color="cyan",
        padding=1,
        width=panel_content_width,
        flex_direction="column",
        align_items="stretch",
        gap=1,
    ).with_props(_zone_id=zid)

    return Box(
        Text(
            f"Responsive panel — terminal {cols}x{rows}. Resize me. Press q to quit.",
            bold=True,
        ),
        inner,
        flex_direction="column",
        gap=1,
    )


if __name__ == "__main__":
    instance = ink.render(Panel)
    instance.wait_until_exit()
    print("Done.")
