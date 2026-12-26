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

# variant -> background color (shared palette with Toast / StatusMessage)
_VARIANT_COLORS: dict[str, str] = {
    "info": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red",
}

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
    """Return a styled pill Text. Give ``color`` OR ``variant`` (variant wins)."""
    bg = _VARIANT_COLORS.get(variant, color) if variant else (color or "cyan")
    if text_color is None:
        text_color = "black" if bg in _LIGHT_BACKGROUNDS else "white"
    return Text(f" {label} ", color=text_color, background_color=bg, bold=True)
