"""TextArea demo: a multiline, controlled text input with selection.

Demonstrates the TextArea widget. The parent owns the text in use_state and
passes it back via value / on_change (controlled, like React). Enter inserts a
newline; Ctrl+D submits (on_submit fires with the current text). Run in a real
terminal:

    python examples/textarea_demo.py

Up / Down move by visual line keeping the column where possible; Home / End go
to the start / end of the current line; a fixed rows= viewport scrolls to keep
the cursor visible.

Selection: hold Shift with any motion key to extend a selection (Shift+Left
one char, Ctrl+Shift+Left one word, Shift+Up/Down/Home/End across lines).
Ctrl+A selects everything. Click to place the caret, click-drag to select.
Ctrl+Y copies the selection (fires on_copy; nothing touches the OS clipboard).

Controls:
    printable keys       type (replaces the selection)
    Enter                newline
    Ctrl+D               submit (records the text below)
    arrows/Home/End      move the cursor
    Shift + motion       extend selection
    Ctrl+Left/Right      word motion
    Ctrl+A               select all
    Ctrl+Y               copy selection
    mouse click / drag   position caret / select
    Ctrl+C               quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    TextArea,
    Text,
    enable_mouse,
    use_app,
    use_state,
)


def Demo():
    app = use_app()
    text, set_text = use_state("Type here.\nSelect with Shift+arrows or drag.\nCtrl+Y copies, Ctrl+D submits.")
    submitted, set_submitted = use_state(None)
    copied, set_copied = use_state(None)

    def on_submit(value):
        set_submitted(value)

    return Box(
        Text("TextArea demo", bold=True, color="cyan"),
        Text("Shift+arrows select · Ctrl+Y copy · click/drag · Ctrl+D submit · Ctrl+C quit",
             dim_color=True),
        Text(""),
        Box(
            TextArea(
                value=text,
                on_change=set_text,
                on_submit=on_submit,
                on_copy=set_copied,
                rows=5,
                placeholder="start typing...",
            ),
            border_style="round",
            padding_x=1,
        ),
        Text(""),
        Text(f"characters: {len(text)}  ·  lines: {text.count(chr(10)) + 1}",
             dim_color=True),
        Text(
            f"copied ({len(copied)} chars): {copied.replace(chr(10), ' ↵ ')!r}"
            if copied is not None else "nothing copied yet",
            color="yellow" if copied is not None else None,
            dim_color=copied is None,
        ),
        Text(
            f"last submitted ({len(submitted)} chars):" if submitted is not None
            else "nothing submitted yet",
            color="green" if submitted is not None else None,
            dim_color=submitted is None,
        ),
        Text(submitted.replace("\n", " \u21b5 ") if submitted else "", dim_color=True),
        flex_direction="column",
        gap=0,
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    enable_mouse()
    instance = ink.render(Demo)
    instance.wait_until_exit()
    print("Goodbye.")
