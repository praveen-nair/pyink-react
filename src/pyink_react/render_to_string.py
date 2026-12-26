"""render_to_string: lay out a component tree and return a plain string.

This is the M0 entry point and the basis for snapshot tests. It does not
touch the terminal, run hooks, or start an event loop. Styling (ANSI) is off
by default here so snapshots are stable; pass ``styled=True`` for ANSI output.
"""

from __future__ import annotations

from typing import Any, Callable

from .element import Element
from .layout import layout
from .style import set_styling_enabled


def _resolve_root(app: Element | Callable[..., Any], props: dict[str, Any]) -> Element:
    """Turn a component callable or an Element into a root Element."""
    node: Any = app
    # Invoke component callables until we reach an intrinsic Element.
    while callable(node) and not isinstance(node, Element):
        node = node(**props) if props else node()
        props = {}
    if not isinstance(node, Element):
        raise TypeError(
            f"render target must resolve to an Element, got {type(node).__name__}"
        )
    return node


def render_to_string(
    app: Element | Callable[..., Any],
    *,
    width: int | None = None,
    styled: bool = False,
    **props: Any,
) -> str:
    """Render ``app`` to a string.

    ``width`` bounds text wrapping (None = unbounded). ``styled`` emits ANSI
    color codes; leave it False for deterministic snapshots.
    """
    previous = None
    if not styled:
        from . import style as _style_mod

        previous = _style_mod._STYLING_ENABLED
        set_styling_enabled(False)
    try:
        root = _resolve_root(app, props)
        surface = layout(root, width)
        return surface.to_string()
    finally:
        if previous is not None:
            set_styling_enabled(previous)
