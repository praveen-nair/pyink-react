"""Public component constructors: Box, Text and the parity primitives.

These return :class:`~pyink_react.element.Element` nodes. Children are passed
positionally; layout and style attributes are keyword arguments whose names
match Ink's props converted to snake_case.
"""

from __future__ import annotations

from typing import Any, Callable

from .element import Child, Element
from .types import (
    AlignItems,
    AlignSelf,
    BorderStyle,
    Color,
    Display,
    FlexDirection,
    FlexWrap,
    JustifyContent,
    TextWrap,
)


def Box(
    *children: Child,
    # flex
    flex_direction: FlexDirection = "row",
    flex_grow: float = 0,
    flex_shrink: float = 1,
    flex_basis: int | str | None = None,
    flex_wrap: FlexWrap = "nowrap",
    align_items: AlignItems = "flex-start",
    align_self: AlignSelf = "auto",
    justify_content: JustifyContent = "flex-start",
    gap: int = 0,
    column_gap: int | None = None,
    row_gap: int | None = None,
    # dimensions
    width: int | str | None = None,
    height: int | str | None = None,
    min_width: int | str | None = None,
    min_height: int | str | None = None,
    # spacing
    padding: int = 0,
    padding_top: int | None = None,
    padding_bottom: int | None = None,
    padding_left: int | None = None,
    padding_right: int | None = None,
    padding_x: int | None = None,
    padding_y: int | None = None,
    margin: int = 0,
    margin_top: int | None = None,
    margin_bottom: int | None = None,
    margin_left: int | None = None,
    margin_right: int | None = None,
    margin_x: int | None = None,
    margin_y: int | None = None,
    # border
    border_style: BorderStyle | None = None,
    border_color: Color | None = None,
    border_top: bool = True,
    border_bottom: bool = True,
    border_left: bool = True,
    border_right: bool = True,
    # misc
    display: Display = "flex",
    overflow: str = "visible",
) -> Element:
    """A layout container, analogous to Ink's ``<Box>``."""
    props: dict[str, Any] = {
        "flex_direction": flex_direction,
        "flex_grow": flex_grow,
        "flex_shrink": flex_shrink,
        "flex_basis": flex_basis,
        "flex_wrap": flex_wrap,
        "align_items": align_items,
        "align_self": align_self,
        "justify_content": justify_content,
        "gap": gap,
        "column_gap": column_gap,
        "row_gap": row_gap,
        "width": width,
        "height": height,
        "min_width": min_width,
        "min_height": min_height,
        "padding": padding,
        "padding_top": padding_top,
        "padding_bottom": padding_bottom,
        "padding_left": padding_left,
        "padding_right": padding_right,
        "padding_x": padding_x,
        "padding_y": padding_y,
        "margin": margin,
        "margin_top": margin_top,
        "margin_bottom": margin_bottom,
        "margin_left": margin_left,
        "margin_right": margin_right,
        "margin_x": margin_x,
        "margin_y": margin_y,
        "border_style": border_style,
        "border_color": border_color,
        "border_top": border_top,
        "border_bottom": border_bottom,
        "border_left": border_left,
        "border_right": border_right,
        "display": display,
        "overflow": overflow,
    }
    return Element("box", props, children)


def Text(
    *children: Child,
    color: Color | None = None,
    background_color: Color | None = None,
    dim_color: bool = False,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    strikethrough: bool = False,
    inverse: bool = False,
    wrap: TextWrap = "wrap",
    link: str | None = None,
) -> Element:
    """Styled inline text, analogous to Ink's ``<Text>``."""
    props: dict[str, Any] = {
        "color": color,
        "background_color": background_color,
        "dim_color": dim_color,
        "bold": bold,
        "italic": italic,
        "underline": underline,
        "strikethrough": strikethrough,
        "inverse": inverse,
        "wrap": wrap,
        "link": link,
    }
    return Element("text", props, children)


def Static(
    items: list[Any],
    render_item: Callable[[Any, int], Child],
    *,
    style: dict[str, Any] | None = None,
) -> Element:
    """Permanently render a list of items above the live output (Ink ``<Static>``)."""
    props: dict[str, Any] = {"items": items, "render_item": render_item, "style": style or {}}
    return Element("static", props, ())


def Transform(
    transform: Callable[[str, int], str],
    *children: Child,
) -> Element:
    """Transform the string output of its children (Ink ``<Transform>``)."""
    return Element("transform", {"transform": transform}, children)


def Newline(count: int = 1) -> Element:
    """Insert one or more newlines (Ink ``<Newline>``)."""
    return Element("newline", {"count": count}, ())


def Spacer() -> Element:
    """Flexible space that pushes siblings apart (Ink ``<Spacer>``)."""
    return Element("spacer", {}, ())


def ErrorBoundary(
    *children: Child,
    fallback: Any = None,
    on_error: Callable[[BaseException], None] | None = None,
) -> Element:
    """Render ``children``, but show ``fallback`` if any of them raise.

    If resolving the protected subtree raises during a render, the boundary
    renders ``fallback`` instead of crashing the whole app:

    - ``fallback`` may be an element/component, a plain string, or a callable
      ``fallback(error)`` that returns what to render. If omitted, a default
      one-line red error message is shown.
    - ``on_error(error)`` is called once each render the subtree fails (handy
      for logging). It must not raise.

    The boundary re-evaluates every render: if a later render's children no
    longer raise, it recovers automatically and shows them again. Errors from
    event handlers, effects or timers are NOT caught here (only errors raised
    while rendering the subtree) — those paths have their own handling.
    """
    return Element(
        "errorboundary",
        {"fallback": fallback, "on_error": on_error},
        children,
    )
