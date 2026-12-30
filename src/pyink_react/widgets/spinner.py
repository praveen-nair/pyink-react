"""Spinner: an animated loading indicator (like ink-spinner).

Cycles through a set of frames on a timer while mounted. Defaults to the
classic braille dots. Pure composition: use_state for the frame index,
set_interval to advance it, cleared on unmount.

    Spinner()                       # dots
    Spinner(type="line")            # | / - \\
    Box(Spinner(), Text(" Loading"))
"""

from __future__ import annotations

from ..components import Text
from ..hooks import use_effect, use_state, use_theme
from ..timers import clear_interval, set_interval

_FRAMES: dict[str, list[str]] = {
    "dots": ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"],
    "line": ["|", "/", "-", "\\"],
    "arrow": ["←", "↖", "↑", "↗", "→", "↘", "↓", "↙"],
    "bounce": ["⠁", "⠂", "⠄", "⠂"],
}
_INTERVAL = {"dots": 0.08, "line": 0.13, "arrow": 0.1, "bounce": 0.12}


def Spinner(*, type: str = "dots", color: str | None = None):
    """A spinner that animates while mounted. Returns a Text element.

    ``color`` defaults to the active theme's primary color; pass an explicit
    color to override.
    """
    frames = _FRAMES.get(type, _FRAMES["dots"])
    interval = _INTERVAL.get(type, 0.1)
    if color is None:
        color = use_theme().primary
    index, set_index = use_state(0)

    def start():
        handle = set_interval(lambda: set_index(lambda i: (i + 1) % len(frames)), interval)
        return lambda: clear_interval(handle)

    use_effect(start, [type])

    return Text(frames[index % len(frames)], color=color)
