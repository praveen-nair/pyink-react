"""ProgressBar: a horizontal progress indicator.

Stateless and controlled: the parent passes ``value`` in 0..1 (clamped) and a
``width`` in columns. Renders a filled portion and an empty remainder, like
the common ink progress-bar widgets.

    ProgressBar(value=0.42, width=30)
    ProgressBar(value=downloaded / total, width=40, color="green")
"""

from __future__ import annotations

from ..components import Text


def ProgressBar(
    *,
    value: float = 0.0,
    width: int = 20,
    color: str | None = "cyan",
    filled_char: str = "█",
    empty_char: str = "░",
):
    """A single-line progress bar. Returns a Text element ``width`` columns wide."""
    v = max(0.0, min(1.0, float(value)))
    width = max(0, int(width))
    filled = round(v * width)
    bar = filled_char * filled + empty_char * (width - filled)
    return Text(bar, color=color)
