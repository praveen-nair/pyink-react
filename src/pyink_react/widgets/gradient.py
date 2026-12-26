"""Gradient: color text across a smooth left-to-right color ramp, like ink-gradient.

Interpolates RGB between two or more stop colors and applies one color per
character, emitted as styled segments inside a single Text (the renderer
preserves per-segment styling). Multi-line text restarts the ramp per line.

    Gradient("pyink-react", colors=["#ff0080", "#7928ca"])
    Gradient("RAINBOW", colors=["red", "yellow", "green", "cyan", "blue"])
    Gradient("hello", colors=["cyan", "magenta"], bold=True)

Stops may be ``#rrggbb`` hex or any named color the backend resolves to RGB.
A named color that cannot be resolved to RGB falls back to being applied as-is
to its span (no interpolation across it).
"""

from __future__ import annotations

from typing import Any

from ..components import Text

# A small name->RGB table so common names interpolate without a backend probe.
_NAMED_RGB: dict[str, tuple[int, int, int]] = {
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 200, 0),
    "yellow": (255, 215, 0),
    "blue": (0, 100, 255),
    "magenta": (255, 0, 255),
    "cyan": (0, 220, 220),
    "white": (255, 255, 255),
    "orange": (255, 140, 0),
    "purple": (150, 0, 200),
    "pink": (255, 105, 180),
}


def _to_rgb(color: str) -> tuple[int, int, int] | None:
    c = color.strip().lower()
    if c.startswith("#") and len(c) == 7:
        try:
            return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
        except ValueError:
            return None
    return _NAMED_RGB.get(c)


def _hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, v)) for v in rgb))


def _ramp_color(stops: list[tuple[int, int, int]], t: float) -> str:
    """Color at position ``t`` in [0, 1] across evenly-spaced ``stops``."""
    if len(stops) == 1:
        return _hex(stops[0])
    span = len(stops) - 1
    pos = t * span
    i = min(int(pos), span - 1)
    f = pos - i
    a, b = stops[i], stops[i + 1]
    return _hex(tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3)))


def Gradient(
    text: Any,
    *,
    colors: list[str],
    bold: bool = False,
) -> Any:
    """Return a Text whose characters ramp through ``colors`` left to right."""
    s = str(text)
    stops = [rgb for c in colors if (rgb := _to_rgb(c)) is not None]
    if len(stops) < 2:
        # Not enough resolvable stops to interpolate: apply the first as-is.
        return Text(s, color=(colors[0] if colors else None), bold=bold)

    segments: list[Any] = []
    for line in s.split("\n"):
        n = len(line)
        for j, ch in enumerate(line):
            t = 0.0 if n <= 1 else j / (n - 1)
            segments.append(Text(ch, color=_ramp_color(stops, t), bold=bold))
        segments.append(Text("\n"))
    if segments:
        segments.pop()  # drop trailing newline
    return Text(*segments)
