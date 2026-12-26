"""Helpers for resolving Ink-style shorthand spacing props.

Ink lets padding/margin be set with a single value, an axis value
(``padding_x`` / ``padding_y``) or a per-side value, with the more specific
winning. These helpers collapse that into four explicit sides.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Edges:
    top: int
    right: int
    bottom: int
    left: int


def _resolve(
    base: int,
    axis_x: int | None,
    axis_y: int | None,
    top: int | None,
    right: int | None,
    bottom: int | None,
    left: int | None,
) -> Edges:
    t = top if top is not None else (axis_y if axis_y is not None else base)
    b = bottom if bottom is not None else (axis_y if axis_y is not None else base)
    r = right if right is not None else (axis_x if axis_x is not None else base)
    left_val = left if left is not None else (axis_x if axis_x is not None else base)
    return Edges(t, r, b, left_val)


def padding_edges(props: dict[str, Any]) -> Edges:
    return _resolve(
        props.get("padding", 0),
        props.get("padding_x"),
        props.get("padding_y"),
        props.get("padding_top"),
        props.get("padding_right"),
        props.get("padding_bottom"),
        props.get("padding_left"),
    )


def margin_edges(props: dict[str, Any]) -> Edges:
    return _resolve(
        props.get("margin", 0),
        props.get("margin_x"),
        props.get("margin_y"),
        props.get("margin_top"),
        props.get("margin_right"),
        props.get("margin_bottom"),
        props.get("margin_left"),
    )
