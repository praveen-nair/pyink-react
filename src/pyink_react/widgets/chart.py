"""Chart: tiny terminal charts -- Sparkline and BarChart (pyink-react).

Two presentational widgets (no hooks, no new dependencies) for showing numbers
without leaving the terminal.

``Sparkline`` draws a compact single-line trend from a list of numbers using the
eight Unicode block ticks (▁▂▃▄▅▆▇█):

    Sparkline([3, 7, 2, 8, 5, 9, 4])   ->  ▂▆▁▇▄█▃

``BarChart`` draws a horizontal labeled bar per value, scaled to the largest, so
you can compare magnitudes at a glance:

    BarChart([
        {"label": "api",  "value": 128},
        {"label": "web",  "value": 64},
        {"label": "jobs", "value": 200},
    ])

Both scale to the data: a Sparkline maps min..max onto the eight tick heights,
and a BarChart maps 0..max (or an explicit ``max_value``) onto ``width`` cells,
using fractional end-blocks for sub-cell precision.
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text
from ..style import visible_width

__all__ = ["Sparkline", "BarChart"]

# Eight block heights, from one eighth to full, for sparkline ticks.
_TICKS = "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588"  # ▁▂▃▄▅▆▇█
# Eight horizontal eighths, from empty..full, for a bar's fractional last cell.
_H_EIGHTHS = " \u258f\u258e\u258d\u258c\u258b\u258a\u2589\u2588"  # '' ▏▎▍▌▋▊▉█
_FULL = "\u2588"


def _as_numbers(values: Any) -> list[float]:
    out: list[float] = []
    for v in values or []:
        try:
            out.append(float(v))
        except (TypeError, ValueError):
            out.append(0.0)
    return out


def Sparkline(
    data: Any,
    *,
    color: str | None = "cyan",
    min_value: float | None = None,
    max_value: float | None = None,
) -> Any:
    """Return a single-line sparkline Text for the numbers in ``data``.

    The values are mapped onto the eight block-tick heights. By default the
    range is the data's own min..max; pass ``min_value`` / ``max_value`` to pin
    the scale (useful to keep several sparklines comparable). An empty ``data``
    renders an empty Text; a flat series renders all mid-height ticks.
    """
    nums = _as_numbers(data)
    if not nums:
        return Text("")

    lo = min(nums) if min_value is None else float(min_value)
    hi = max(nums) if max_value is None else float(max_value)
    span = hi - lo

    chars: list[str] = []
    last = len(_TICKS) - 1
    for v in nums:
        if span <= 0:  # flat line -> a consistent mid tick
            idx = last // 2
        else:
            frac = (v - lo) / span
            frac = 0.0 if frac < 0 else (1.0 if frac > 1 else frac)
            idx = round(frac * last)
        chars.append(_TICKS[idx])
    return Text("".join(chars), color=color)


def _bar_cells(frac: float, width: int) -> str:
    """Render a 0..1 fraction as ``width`` cells, with a fractional last block."""
    frac = 0.0 if frac < 0 else (1.0 if frac > 1 else frac)
    total_eighths = round(frac * width * 8)
    full = total_eighths // 8
    rem = total_eighths - full * 8
    bar = _FULL * full
    if rem:
        bar += _H_EIGHTHS[rem]
    # Pad with spaces so every bar occupies the same width (keeps values aligned).
    return bar + " " * max(0, width - visible_width(bar))


def BarChart(
    data: Any,
    *,
    width: int = 20,
    color: str | None = "cyan",
    label_color: str | None = None,
    value_color: str | None = "bright_black",
    show_values: bool = True,
    max_value: float | None = None,
    value_format: Any = None,
) -> Any:
    """Return a column Box of horizontal labeled bars for ``data``.

    ``data`` is a list of ``{"label", "value"}`` mappings (a ``color`` per item
    overrides the chart ``color``); a bare number or ``(label, value)`` tuple is
    also accepted. Bars are scaled to the largest value (or ``max_value``) across
    ``width`` cells. Labels are right-padded to a common width so the bars line
    up; set ``show_values=False`` to hide the trailing numbers, or pass
    ``value_format(value) -> str`` to format them.
    """
    items: list[dict] = []
    for i, entry in enumerate(data or []):
        if isinstance(entry, dict):
            items.append({
                "label": str(entry.get("label", i)),
                "value": float(entry.get("value", 0) or 0),
                "color": entry.get("color"),
            })
        elif isinstance(entry, (tuple, list)) and len(entry) >= 2:
            items.append({"label": str(entry[0]), "value": float(entry[1] or 0),
                          "color": None})
        else:
            try:
                items.append({"label": str(i), "value": float(entry), "color": None})
            except (TypeError, ValueError):
                items.append({"label": str(i), "value": 0.0, "color": None})

    if not items:
        return Text("")

    hi = max((it["value"] for it in items), default=0.0)
    if max_value is not None:
        hi = float(max_value)

    label_w = max(visible_width(it["label"]) for it in items)
    width = max(1, int(width))

    def fmt(v: float) -> str:
        if value_format is not None:
            return str(value_format(v))
        # Drop a trailing .0 so whole numbers read cleanly.
        return str(int(v)) if float(v).is_integer() else f"{v:g}"

    rows: list[Any] = []
    for it in items:
        frac = (it["value"] / hi) if hi > 0 else 0.0
        bar = _bar_cells(frac, width)
        cells: list[Any] = [
            Text(f"{it['label']:<{label_w}} ", color=label_color),
            Text(bar, color=it["color"] or color),
        ]
        if show_values:
            cells.append(Text(f" {fmt(it['value'])}", color=value_color))
        rows.append(Box(*cells, flex_direction="row"))

    return Box(*rows, flex_direction="column")
