"""Element node types: the output of calling a component or Box/Text.

An ``Element`` is a plain, immutable description of what to render. It mirrors
Ink's virtual DOM nodes. Components are plain callables that return Elements
(or nested components), so there is no JSX: children are positional arguments.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Union

# A child may be another element, a raw string (becomes Text content), a
# number, None (skipped), or a component callable to be invoked during render.
Child = Union["Element", str, int, float, None, Callable[..., "ElementLike"]]
ElementLike = Union["Element", str, int, float, None]


@dataclass(frozen=True)
class Element:
    """A node in the render tree.

    ``kind`` is the intrinsic type ("box", "text", "static", ...). Props hold
    layout and style attributes; children are positional sub-nodes.
    """

    kind: str
    props: dict[str, Any] = field(default_factory=dict)
    children: tuple[Child, ...] = ()

    def with_props(self, **overrides: Any) -> "Element":
        merged = {**self.props, **overrides}
        return Element(self.kind, merged, self.children)
