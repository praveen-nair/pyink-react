"""StatusMessage: a labeled, icon-prefixed status line.

A single inline line: a colored variant icon followed by the message, matching
the info/success/warning/error palette used by Toast. For a bordered callout
box use :func:`pyink_react.widgets.Alert` instead.

    StatusMessage("Build passed", variant="success")
    StatusMessage("2 warnings", variant="warning")
    StatusMessage("Connection failed", variant="error")
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text

# variant -> icon (shared with Toast / Alert / Badge). The color is resolved
# from the active theme at render time via pyink_react.theme.variant_color.
_VARIANT_ICONS: dict[str, str] = {
    "info": "ℹ",
    "success": "✔",
    "warning": "⚠",
    "error": "✖",
}


def StatusMessage(
    message: Any,
    *,
    variant: str = "info",
    icon: str | None = None,
    bold: bool = False,
) -> Any:
    """Return a row: ``<icon> message`` colored by ``variant``.

    Override the glyph with ``icon``; set ``bold`` to embolden the message.
    """
    from ..theme import variant_color

    color = variant_color(variant)
    default_icon = _VARIANT_ICONS.get(variant, _VARIANT_ICONS["info"])
    glyph = icon if icon is not None else default_icon
    return Box(
        Text(f"{glyph} ", color=color, bold=True),
        Text(str(message), color=color, bold=bold),
        flex_direction="row",
    )
