"""Widget showcase: a small form driven by the M4 widgets.

Tab / Shift-Tab move focus between the two text fields and the color list.
The focused field edits; the others are inert. A ProgressBar reflects how many
fields are filled, and a Spinner shows while "submitting" after you press Enter
on the list.

    python examples/signup_form.py

Controls:
    Tab / Shift-Tab   move focus
    (typing)          edit the focused text field
    Up / Down         move the color highlight (when the list is focused)
    Enter             on the list: submit
    Ctrl+C            quit
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Box,
    ProgressBar,
    Select,
    Spinner,
    Text,
    TextInput,
    use_focus,
    use_state,
)


def Labeled(label, fid, value, on_change, placeholder, active=True):
    focus = use_focus(id=fid)["is_focused"] and active
    marker = "›" if focus else " "
    return Box(
        Text(f"{marker} {label:<8}", color="green" if focus else "bright_black"),
        TextInput(value=value, on_change=on_change, placeholder=placeholder, focus=focus),
        flex_direction="row",
    )


def ColorField(on_pick, active=True):
    focus = use_focus(id="color")["is_focused"] and active
    marker = "›" if focus else " "
    return Box(
        Text(f"{marker} Color  ", color="green" if focus else "bright_black"),
        Select(items=["red", "green", "blue"], on_select=on_pick, focus=focus),
        flex_direction="row",
    )


def App():
    name, set_name = use_state("")
    email, set_email = use_state("")
    color, set_color = use_state(None)
    submitting, set_submitting = use_state(False)

    def pick(it):
        set_color(it["value"])
        set_submitting(True)

    filled = sum(1 for v in (name, email, color) if v)
    progress = filled / 3

    # Each field is its own component with its own hooks (per-component fiber
    # tree), so showing/hiding or reordering them is safe. ``submitting`` only
    # toggles which status line is shown and disables edits.
    fields = [
        Labeled("Name", "name", name, set_name, "your name", active=not submitting),
        Labeled("Email", "email", email, set_email, "you@example.com", active=not submitting),
        ColorField(pick, active=not submitting),
    ]
    spinner = StatusLine(submitting, name, email, color)

    return Box(
        Text("Sign up", bold=True),
        *fields,
        Box(Text("progress "), ProgressBar(value=progress, width=20), flex_direction="row"),
        spinner,
        flex_direction="column",
        gap=0,
        border_style="round",
        padding_x=1,
    )


def StatusLine(submitting, name, email, color):
    spin = Spinner(type="dots", color="cyan")
    if submitting:
        return Box(spin, Text(f" Submitting {name} <{email}> as {color} ...", color="cyan"),
                   flex_direction="row")
    return Text("Tab to move · type to edit · Enter on the list to submit · Ctrl+C quit",
                dim_color=True)


if __name__ == "__main__":
    instance = ink.render(App)
    instance.wait_until_exit()
    print("Done.")
