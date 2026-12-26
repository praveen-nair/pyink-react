"""Clickable: wrap any element(s) in a mouse-clickable zone (pyink-react extension).

Ink has no mouse support; this is the minimal, general answer to "run my own
function when the user clicks here". Wrap any children in a ``Clickable`` and
give it an ``on_click`` callback — no zone id or box tagging to manage.

    Clickable(
        Text("Save"),
        on_click=lambda: save(),
    )

``on_click()`` fires on a left press inside the drawn rectangle. Optional
``on_release()`` and ``on_hover(entering)`` mirror ``use_clickable``. When
``hover`` content is relevant, pass a ``render`` callable instead of children:
``Clickable(render=lambda hovered: Text("Save", color="yellow" if hovered else None),
on_click=...)`` — it is re-invoked with the current hover state so you can
restyle on hover.

Mouse mode must be enabled (``pyink_react.enable_mouse()`` before ``render``);
without it the zone is simply inert. For a focusable, keyboard-activatable
control use ``Button`` instead.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box
from ..hooks import use_state
from .use_clickable import use_clickable

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


def Clickable(
    *children: Any,
    on_click: Callable[[], None] | None = None,
    on_release: Callable[[], None] | None = None,
    on_hover: Callable[[bool], None] | None = None,
    render: Callable[[bool], Any] | None = None,
    disabled: bool = False,
    **box_props: Any,
):
    """A rectangle that calls ``on_click`` when left-clicked inside it.

    Pass either ``*children`` (static content) or a ``render(hovered)`` callable
    (recomputed each frame with the current hover state, for hover styling).
    ``box_props`` are forwarded to the wrapping Box (``border_style``, ``padding``,
    ``flex_direction``, ...). Returns that Box tagged with a stable ``_zone_id``
    so the engine records its rectangle for hit-testing.
    """
    zone_id, _ = use_state(lambda: f"clickable:{_next_auto()}")
    _rect, hovered = use_clickable(
        zone_id,
        on_press=on_click,
        on_release=on_release,
        on_hover=on_hover,
        disabled=disabled,
    )
    content = (render(hovered),) if render is not None else children
    return Box(*content, **box_props).with_props(_zone_id=zone_id)
