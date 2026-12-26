"""Apply Text/border styling via rich, returning ANSI-styled strings.

Kept isolated so the layout engine can stay string-based and the renderer can
choose whether to emit ANSI (a real terminal) or plain text (snapshot tests).
"""

from __future__ import annotations

import re
from typing import Any

from rich.console import Console
from rich.style import Style
from rich.text import Text as RichText

_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
# OSC sequences (e.g. OSC 8 hyperlinks: ESC ] 8 ; params ; URI ST). These carry
# zero visible width, so they MUST be stripped before any width/padding math or
# a link's URL bytes get counted as visible columns. Terminated by BEL (\x07) or
# the String Terminator ST (ESC \).
_OSC_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


def strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences (CSI and OSC) from ``text``."""
    return _ANSI_RE.sub("", _OSC_RE.sub("", text))


def visible_width(text: str) -> int:
    """Number of visible columns in ``text`` (ANSI escapes excluded)."""
    return len(strip_ansi(text))

# A dedicated console with color forced on; we only use it to render markup
# to ANSI strings, never to write to a stream.
_console = Console(
    force_terminal=True,
    color_system="truecolor",
    no_color=False,
    width=10_000,
    legacy_windows=False,
)

# When styling is disabled (snapshot/plain mode) we short-circuit.
_STYLING_ENABLED = True


def set_styling_enabled(enabled: bool) -> None:
    global _STYLING_ENABLED
    _STYLING_ENABLED = enabled


def _build_style(props: dict[str, Any]) -> Style:
    return Style(
        color=props.get("color") or None,
        bgcolor=props.get("background_color") or None,
        bold=bool(props.get("bold")),
        italic=bool(props.get("italic")),
        underline=bool(props.get("underline")),
        strike=bool(props.get("strikethrough")),
        reverse=bool(props.get("inverse")),
        dim=bool(props.get("dim_color")),
        link=props.get("link") or None,
    )


def _has_style(props: dict[str, Any]) -> bool:
    return any(
        props.get(k)
        for k in (
            "color",
            "background_color",
            "bold",
            "italic",
            "underline",
            "strikethrough",
            "inverse",
            "dim_color",
            "link",
        )
    )


def style_segment(text: str, props: dict[str, Any]) -> str:
    """Return ``text`` wrapped in ANSI codes for the given style props."""
    if not _STYLING_ENABLED or not _has_style(props):
        return text
    rich_text = RichText(text, style=_build_style(props))
    with _console.capture() as capture:
        _console.print(rich_text, end="", soft_wrap=True, markup=False, highlight=False)
    return capture.get()
