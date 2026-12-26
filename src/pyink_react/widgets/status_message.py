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

# variant -> (color, icon) — shared palette with Toast / Alert / Badge.
_VARIANTS: dict[str, tuple[str, str]] = {
    "info": ("cyan", "ℹ"),
    "success": ("green", "✔"),
    "warning": ("yellow", "⚠"),
    "error": ("red", "✖"),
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
    color, default_icon = _VARIANTS.get(variant, _VARIANTS["info"])
    glyph = icon if icon is not None else default_icon
    return Box(
        Text(f"{glyph} ", color=color, bold=True),
        Text(str(message), color=color, bold=bold),
        flex_direction="row",
    )
