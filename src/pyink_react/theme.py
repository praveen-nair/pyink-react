"""Theme: a small named color palette applied globally to pyink-react widgets.

A ``Theme`` is an immutable set of SEMANTIC colors (primary, success, warning,
danger, info, muted) plus a default ``border_style``. Widgets resolve their
colors from the active theme at render time, so one setting re-skins the whole
app without touching any widget.

Apply a theme globally::

    import pyink_react as ink
    ink.render(App, theme=ink.MONO)

or read it inside a component::

    theme = ink.use_theme()
    return ink.Text("hi", color=theme.primary)

Three themes ship built in: ``DEFAULT`` (the original colors), ``MONO``
(grayscale), and ``HIGH_CONTRAST`` (bold, saturated). Build your own by copying
one with overrides::

    MY_THEME = ink.DEFAULT.with_(primary="blue", border_style="double")

Widgets that read the theme default each themed color prop to ``None``; passing
an explicit color on a widget always wins over the theme, so themes are fully
backward compatible with existing code.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Theme:
    """An immutable semantic color palette.

    Colors are rich-compatible color names (or hex like ``"#ff8800"``). The
    six semantic roles cover what pyink-react's widgets actually use:

    - ``primary``   -- focus rings, highlights, carets, active tabs
    - ``success``   -- confirmed/pressed states, success badges
    - ``warning``   -- hover states, warnings
    - ``danger``    -- errors, destructive actions
    - ``info``      -- informational accents
    - ``muted``     -- dim text, inactive borders, separators

    ``border_style`` is the default box border for themed widgets (dialogs,
    toasts, palettes).
    """

    name: str = "default"
    primary: str = "cyan"
    success: str = "green"
    warning: str = "yellow"
    danger: str = "red"
    info: str = "magenta"
    muted: str = "bright_black"
    border_style: str = "round"

    def with_(self, **overrides: str) -> "Theme":
        """Return a copy of this theme with the given fields replaced.

        ``MY = ink.DEFAULT.with_(primary="blue")`` keeps every other color.
        """
        return replace(self, **overrides)


# Built-in themes -----------------------------------------------------------

#: The original pyink-react colors; the default when no theme is set.
DEFAULT = Theme()

#: Grayscale: every accent collapses to shades of white/grey. Good for
#: no-color terminals, logs, or a deliberately plain look.
MONO = Theme(
    name="mono",
    primary="white",
    success="white",
    warning="bright_black",
    danger="white",
    info="bright_black",
    muted="bright_black",
    border_style="round",
)

#: Saturated, high-contrast accents for maximum legibility.
HIGH_CONTRAST = Theme(
    name="high_contrast",
    primary="bright_cyan",
    success="bright_green",
    warning="bright_yellow",
    danger="bright_red",
    info="bright_magenta",
    muted="white",
    border_style="double",
)


# Global fallback theme -----------------------------------------------------
# Used by use_theme()/current_theme() when there is no active render loop
# (e.g. under render_to_string, or a widget constructed outside render()).
# The render loop carries its OWN theme (passed to render(theme=...)); this
# module-level value is only the fallback.

_lock = threading.Lock()
_fallback_theme: Theme = DEFAULT


def set_theme(theme: Theme) -> None:
    """Set the GLOBAL fallback theme used when no render loop is active.

    Prefer ``render(App, theme=...)`` for a running app; this is for widgets
    rendered via ``render_to_string`` or constructed outside a loop.
    """
    global _fallback_theme
    with _lock:
        _fallback_theme = theme


def get_theme() -> Theme:
    """Return the GLOBAL fallback theme (not the active loop's theme).

    Most code wants :func:`current_theme`, which prefers the active loop.
    """
    return _fallback_theme


def current_theme() -> Theme:
    """Return the theme in effect right now: the active render loop's theme if
    a loop is running, else the global fallback theme.

    Safe to call from a widget body or an event handler; never raises.
    """
    from .reconciler import current_loop

    loop = current_loop()
    if loop is not None:
        t = getattr(loop, "theme", None)
        if t is not None:
            return t
    return _fallback_theme


# Semantic status variants -> theme role. Shared by the status-style widgets
# (Toast, Alert, StatusMessage, Badge) so one theme drives them all.
_VARIANT_ROLE = {
    "info": "info",
    "success": "success",
    "warning": "warning",
    "error": "danger",
    "danger": "danger",
    "primary": "primary",
}


def variant_color(variant: str, *, default: str = "info") -> str:
    """Resolve a status ``variant`` name to a color from the active theme.

    Maps the shared status vocabulary (``info``/``success``/``warning``/
    ``error``) onto the active theme's roles; an unknown variant falls back to
    the ``default`` role. Used by Toast, Alert, StatusMessage and Badge.
    """
    theme = current_theme()
    role = _VARIANT_ROLE.get(variant, _VARIANT_ROLE.get(default, "info"))
    return getattr(theme, role)


__all__ = [
    "Theme",
    "DEFAULT",
    "MONO",
    "HIGH_CONTRAST",
    "set_theme",
    "get_theme",
    "current_theme",
    "variant_color",
]
