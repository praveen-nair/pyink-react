"""Badge: a small colored pill, like ink-badge.

A short inline label with a background color and padding, used for statuses,
counts, or tags. Pure presentational — no hooks, no state.

    Badge("NEW", color="green")
    Badge("3", color="red")
    Badge("beta", color="magenta")

``color`` names the pill's background; the text color is chosen automatically
for contrast (black on light backgrounds, white otherwise) unless ``text_color``
is given. Set ``variant`` instead of ``color`` to use one of the standard
info/success/warning/error palette colors.
"""

from __future__ import annotations

from typing import Any

from ..components import Text

# backgrounds that read better with black text than white.
_LIGHT_BACKGROUNDS = {"yellow", "green", "cyan", "white", "bright_yellow",
                      "bright_green", "bright_cyan", "bright_white"}


def Badge(
    label: Any,
    *,
    color: str | None = None,
    variant: str | None = None,
    text_color: str | None = None,
) -> Any:
    """Return a styled pill Text. Give ``color`` OR ``variant`` (variant wins).

    A ``variant`` (``info``/``success``/``warning``/``error``) resolves its
    background from the active theme (``info``->info, ``success``->success,
    ``warning``->warning, ``error``->danger). An explicit ``color`` overrides;
    a bare ``Badge(label)`` with neither uses the theme's primary color.
    """
    from ..theme import current_theme, variant_color

    if variant:
        bg = variant_color(variant)
    else:
        bg = color if color is not None else current_theme().primary
    if text_color is None:
        text_color = "black" if bg in _LIGHT_BACKGROUNDS else "white"
    return Text(f" {label} ", color=text_color, background_color=bg, bold=True)
