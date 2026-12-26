"""FilteredSelect demo: a single-choice list with a type-to-filter box.

Demonstrates the FilteredSelect widget. Type to narrow the list (case-
insensitive substring match against each label); Up/Down move the highlight
within the filtered set; Enter selects; Backspace edits the query. Rows are
also mouse-clickable when mouse mode is on. Run in a real terminal:

    python examples/filtered_select_demo.py

Since FilteredSelect is the only focusable widget here, it owns the keyboard.
``on_highlight`` fires as the cursor moves; ``on_select`` fires on Enter or a
click. ``max_visible`` caps the visible rows and shows a "… N more" footer.

Controls:
    type              filter the list
    Up / Down         move the highlight
    Enter             select the highlighted item
    Backspace         delete a filter character
    click             select a row
    Ctrl+C            quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    FilteredSelect,
    Text,
    enable_mouse,
    use_app,
    use_state,
)

CITIES = [
    {"label": "New York", "value": "ny"},
    {"label": "Newark", "value": "nk"},
    {"label": "Boston", "value": "bo"},
    {"label": "Chicago", "value": "ch"},
    {"label": "Charlotte", "value": "cl"},
    {"label": "Seattle", "value": "se"},
    {"label": "San Diego", "value": "sd"},
    {"label": "San Francisco", "value": "sf"},
    {"label": "Austin", "value": "au"},
    {"label": "Atlanta", "value": "at"},
]


def Demo():
    app = use_app()
    picked, set_picked = use_state(None)
    highlighted, set_highlighted = use_state(CITIES[0]["label"])

    return Box(
        Text("FilteredSelect demo", bold=True, color="cyan"),
        Text("Type to filter · Up/Down · Enter to select · Ctrl+C to quit",
             dim_color=True),
        Text(""),
        FilteredSelect(
            items=CITIES,
            max_visible=6,
            on_select=lambda it: (set_picked(it["label"]), app.exit()),
            on_highlight=lambda it: set_highlighted(it["label"]),
        ),
        Text(""),
        Text(f"highlighted: {highlighted}", dim_color=True),
        Text(
            f"selected: {picked}" if picked else "nothing selected yet",
            color="green" if picked else None,
            dim_color=not picked,
        ),
        flex_direction="column",
        gap=0,
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    enable_mouse()           # opt in to clickable rows BEFORE render
    instance = ink.render(Demo)
    instance.wait_until_exit()
    print("Goodbye.")
