"""Button: a focusable, clickable button.

A Button joins the Tab focus order (via ``use_focus``) AND responds to mouse
clicks (via ``use_mouse``). Enter or Space activates it while focused; a left
click inside its drawn rectangle activates it too. It shows distinct focused,
hover and pressed visuals.

    def App():
        count, set_count = use_state(0)
        return Box(
            Button(label=f"Clicked {count}x", on_click=lambda: set_count(count + 1)),
            flex_direction="column",
        )

Mouse clicks require mouse mode — call ``pyink_react.enable_mouse()`` before
``render``. Keyboard activation (Enter/Space while focused) works without it,
so a Button is still usable in a keyboard-only session.

Hit-testing: the button tags its outer Box with a stable ``_zone_id``; the
engine records where that box is drawn each frame, and the button's
``use_mouse`` handler checks whether a click landed inside via ``use_zone``.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_effect, use_focus, use_input, use_state, use_theme
from .use_clickable import use_clickable

_counter = {"n": 0}


def Button(
    *,
    label: str = "Button",
    on_click: Callable[[], None] | None = None,
    id: str | None = None,
    auto_focus: bool = False,
    focus: bool | None = None,
    color: str | None = None,
    focus_color: str | None = None,
    hover_color: str | None = None,
    pressed_color: str | None = None,
    disabled: bool = False,
    border_style: str | None = None,
):
    """A focusable, clickable button.

    ``label`` is the text shown. ``on_click`` fires on activation (Enter/Space
    while focused, or a left click inside the button). ``focus`` forces the
    focused state when given (otherwise the shared focus manager decides via
    Tab). ``hover_color`` is used while the pointer is over the button (mouse
    mode only). ``disabled`` greys it out and ignores activation.

    Colors default to the active theme (``focus_color`` -> primary,
    ``hover_color`` -> warning, ``pressed_color`` -> success, ``border_style``
    -> theme border). Pass any explicitly to override the theme.
    """
    theme = use_theme()
    if focus_color is None:
        focus_color = theme.primary
    if hover_color is None:
        hover_color = theme.warning
    if pressed_color is None:
        pressed_color = theme.success
    if border_style is None:
        border_style = theme.border_style
    # Stable identity for focus + hit-testing. Prefer an explicit id; else a
    # per-render-stable auto id anchored to the focus slot.
    focus_state = use_focus(auto_focus=auto_focus, id=id)
    is_focused = focus if focus is not None else focus_state["is_focused"]

    # A zone id stable across renders of THIS button instance. We derive it
    # from the fiber's own id via a slot so it survives re-renders.
    zone_id, _ = use_state(lambda: f"button:{id}" if id else f"button:{_next_auto()}")

    pressed, set_pressed = use_state(False)

    def activate() -> None:
        if not disabled and on_click is not None:
            on_click()

    # Keyboard: Enter / Space activate while focused.
    def on_key(input_str: str, key: Any) -> None:
        if disabled or not is_focused:
            return
        if key.return_ or input_str == " ":
            set_pressed(True)
            activate()

    use_input(on_key, is_active=bool(is_focused) and not disabled)

    # Clear a keyboard-driven pressed flash shortly after it is shown.
    def flash_effect():
        if not pressed:
            return None
        from ..timers import clear_timeout, set_timeout

        handle = set_timeout(lambda: set_pressed(False), 0.12)
        return lambda: clear_timeout(handle)

    use_effect(flash_effect, [pressed])

    # Mouse: delegate hit-testing + hover tracking to use_clickable. A left
    # press inside activates and shows the pressed flash; a left release clears
    # it. The hook owns the hover state and returns it for styling.
    def on_press() -> None:
        set_pressed(True)
        activate()

    _rect, hovered = use_clickable(
        zone_id,
        on_press=on_press,
        on_release=lambda: set_pressed(False),
        disabled=disabled,
    )

    # Visual state.
    if disabled:
        text_color = "bright_black"
        border_color = "bright_black"
    elif pressed:
        text_color = "black"
        border_color = pressed_color
    elif is_focused:
        text_color = focus_color
        border_color = focus_color
    elif hovered:
        text_color = hover_color
        border_color = hover_color
    else:
        text_color = color
        border_color = color

    inner = Text(
        f" {label} ",
        color=text_color,
        bold=(bool(is_focused) or bool(hovered)) and not disabled,
        inverse=bool(pressed) and not disabled,
    )
    box = Box(
        inner,
        border_style=border_style,
        border_color=border_color,
    )
    # Tag the outer box so measure_zones records its rectangle for hit-testing.
    return box.with_props(_zone_id=zone_id)


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]
