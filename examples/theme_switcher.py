"""theme_switcher.py -- live theme switching with a global Theme.

Press 1/2/3 to switch between the three built-in themes (DEFAULT, MONO,
HIGH_CONTRAST), or 4 for a CUSTOM theme you register yourself. Every themed
widget below re-skins instantly because they resolve their colors from
``use_theme()`` at render time.

Registering your own theme is just a copy-with-overrides -- no registry, no
subclassing. Start from any built-in and override the semantic roles you care
about:

    MY_THEME = ink.DEFAULT.with_(
        name="ocean",
        primary="bright_blue",
        success="bright_cyan",
        danger="bright_magenta",
        border_style="double",
    )

Then apply it globally with ``ink.render(App, theme=MY_THEME)`` or, as here,
``ink.set_theme(MY_THEME)`` for live switching.

Run:
    PYTHONPATH=src python examples/theme_switcher.py
"""

import pyink_react as ink
from pyink_react import (
    Badge,
    Box,
    Button,
    Collapsible,
    Spinner,
    StatusMessage,
    Tabs,
    Text,
    use_app,
    use_input,
    use_state,
    use_theme,
)

# Register your own theme: copy a built-in and override the roles you want.
# `with_()` returns a new frozen Theme; the original is untouched.
MY_THEME = ink.DEFAULT.with_(
    name="ocean",
    primary="bright_blue",
    success="bright_cyan",
    warning="bright_yellow",
    danger="bright_magenta",
    info="bright_cyan",
    muted="blue",
    border_style="double",
)

THEMES = {
    "1": ink.DEFAULT,
    "2": ink.MONO,
    "3": ink.HIGH_CONTRAST,
    "4": MY_THEME,  # <- your custom theme
}


def App():
    app = use_app()
    # A tick to force a re-render when the global theme changes (set_theme
    # itself does not notify the loop; bumping state does).
    _, bump = use_state(0)

    def on_key(inp, key):
        if inp in THEMES:
            # Re-skin the WHOLE app by applying the chosen theme globally.
            ink.set_theme(THEMES[inp])
            bump(lambda n: n + 1)
        elif inp == "q":
            app.exit()

    use_input(on_key)

    theme = use_theme()
    tabs = [
        {"label": "Home", "content": Text("Welcome.", color=theme.primary)},
        {"label": "Docs", "content": Text("Read me.", color=theme.info)},
        {"label": "About", "content": Text("v0.0.2", color=theme.muted)},
    ]
    sections = [
        {"title": "Details", "body": Text("Themed caret + highlight."), "expanded": True},
        {"title": "More", "body": Text("Collapsed by default."), "expanded": False},
    ]

    return Box(
        Text(f"Active theme: {theme.name}", color=theme.primary, bold=True),
        Text(
            "Press 1 DEFAULT   2 MONO   3 HIGH_CONTRAST   4 custom   q quit",
            color=theme.muted,
        ),
        Text(""),
        Button(label="Themed Button", auto_focus=True),
        Text(""),
        # Variant widgets now resolve their palette from the active theme too.
        Box(
            Badge("NEW", variant="success"),
            Text("  "),
            Badge("3", variant="error"),
            flex_direction="row",
        ),
        StatusMessage("Saved your changes", variant="success"),
        StatusMessage("Low on disk", variant="warning"),
        Box(Spinner(), Text(" Loading (themed)", color=theme.primary),
            flex_direction="row"),
        Text(""),
        Tabs(items=tabs, focus=False),
        Text(""),
        Collapsible(sections=sections, focus=False),
        flex_direction="column",
        border_style=theme.border_style,
        border_color=theme.primary,
        padding=1,
    )


if __name__ == "__main__":
    # Start on DEFAULT; the handler flips the global theme live.
    ink.set_theme(ink.DEFAULT)
    ink.render(App).wait_until_exit()
