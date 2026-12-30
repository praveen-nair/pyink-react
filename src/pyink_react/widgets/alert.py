"""Alert: a bordered, icon-prefixed inline callout, like ink-alert.

An inline box (NOT a modal — see Dialog for that) that draws attention to a
message, colored by variant with a matching icon and optional title.

    Alert("Changes saved.", variant="success")
    Alert("Low disk space.", variant="warning", title="Warning")
    Alert("Build failed. See logs.", variant="error", title="Error")
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text

# variant -> icon (shared with Toast / StatusMessage). The color is resolved
# from the active theme at render time via pyink_react.theme.variant_color.
_VARIANT_ICONS: dict[str, str] = {
    "info": "ℹ",
    "success": "✔",
    "warning": "⚠",
    "error": "✖",
}


def Alert(
    message: Any,
    *,
    variant: str = "info",
    title: Any | None = None,
    icon: str | None = None,
    border_style: str = "round",
    width: int | None = None,
) -> Any:
    """Return a bordered callout Box colored by ``variant``.

    ``title`` renders bold on the first line next to the icon; the message
    follows (indented to align under the title text). Override the glyph with
    ``icon``; set ``width`` for a fixed content width (else it fits content).
    """
    from ..theme import variant_color

    color, default_icon = variant_color(variant), _VARIANT_ICONS.get(
        variant, _VARIANT_ICONS["info"]
    )
    glyph = icon if icon is not None else default_icon

    lines: list[Any] = []
    if title:
        lines.append(
            Box(
                Text(f"{glyph} ", color=color, bold=True),
                Text(str(title), color=color, bold=True),
                flex_direction="row",
            )
        )
        # message lines indented two cells to sit under the title text.
        for ln in str(message).split("\n"):
            lines.append(Text(f"  {ln}", color=color))
    else:
        first, *rest = str(message).split("\n")
        lines.append(
            Box(
                Text(f"{glyph} ", color=color, bold=True),
                Text(first, color=color),
                flex_direction="row",
            )
        )
        for ln in rest:
            lines.append(Text(f"  {ln}", color=color))

    box_kwargs: dict[str, Any] = dict(
        flex_direction="column",
        border_style=border_style,
        border_color=color,
        padding_x=1,
    )
    if width is not None:
        box_kwargs["width"] = width
    return Box(*lines, **box_kwargs)
