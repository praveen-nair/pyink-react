"""use_clickable: make a widget respond to the mouse (pyink-react extension).

Ink has no mouse support, so this hook has no Ink counterpart — it is the one
piece of reusable widget behaviour pyink-react factors out, because the
hit-test + hover-transition logic is otherwise copied verbatim by every
clickable widget.

A widget calls ``use_clickable`` with a stable zone id, tags its outer Box with
``.with_props(_zone_id=zone_id)``, and gets back the drawn rectangle plus a
``hovered`` flag it can use for styling. The hook:

- resolves the widget's drawn rectangle LIVE from the render loop at dispatch
  time (``use_zone`` returns the PREVIOUS frame's geometry, which is ``None`` on
  the first paint — so a click before any re-render would miss), falling back to
  the render-time rect;
- hit-tests each :class:`~pyink_react.mouse.MouseEvent` against that rectangle;
- tracks hover and fires ``on_hover(entering)`` only on an enter/leave
  transition (moves are chatty, especially on Windows), re-rendering only then;
- calls ``on_press()`` on a left press inside and ``on_release()`` on a left
  release.

Keyboard activation is intentionally NOT handled here — a widget keeps its own
``use_input`` so it stays usable in a keyboard-only session. Mouse mode must be
enabled (``pyink_react.enable_mouse()`` before ``render``) for any event to
arrive; without it this hook is simply inert.

Example — a minimal clickable built from scratch::

    def Clickable(*, label, on_click):
        zone_id, _ = use_state(lambda: f"clickable:{id(label)}")
        rect, hovered = use_clickable(zone_id, on_press=on_click)
        box = Box(Text(label, color="yellow" if hovered else None))
        return box.with_props(_zone_id=zone_id)
"""

from __future__ import annotations

from typing import Any, Callable

from ..hooks import use_state, use_zone
from ..mouse import MOUSE_LEFT, MOUSE_MOVE, MOUSE_PRESS, MOUSE_RELEASE


def use_clickable(
    zone_id: Any,
    *,
    on_press: Callable[[], None] | None = None,
    on_release: Callable[[], None] | None = None,
    on_hover: Callable[[bool], None] | None = None,
    disabled: bool = False,
) -> "tuple[tuple[int, int, int, int] | None, bool]":
    """Wire a zone to the mouse and report its rectangle and hover state.

    ``zone_id`` must match the ``_zone_id`` the widget tags onto its outer Box.
    ``on_press`` fires on a left press inside the rectangle; ``on_release`` on a
    left release; ``on_hover(entering)`` fires once when the pointer enters
    (``True``) or leaves (``False``). When ``disabled`` the handler is inert and
    hover is forced ``False``.

    Returns ``(rect, hovered)`` where ``rect`` is the last-rendered
    ``(x, y, w, h)`` (or ``None`` before the first paint) and ``hovered`` is the
    current pointer-over state.
    """
    # Previous frame's geometry; used as a fallback before the first re-render.
    rect = use_zone(zone_id)
    hovered, set_hovered = use_state(False)

    def handler(event: Any) -> None:
        if disabled:
            return
        # Resolve the rectangle live from the loop (this runs outside a render,
        # with no active fiber), falling back to the render-time rect.
        live = None
        from ..reconciler import current_loop

        loop = current_loop()
        if loop is not None:
            live = loop.zone_rect(zone_id)
        box_rect = live if live is not None else rect
        if box_rect is None:
            return
        x, y, w, h = box_rect
        inside = event.hits(x, y, w, h)

        # Hover: only re-render / notify on an actual enter/leave transition.
        if event.action == MOUSE_MOVE:
            if inside and not hovered:
                set_hovered(True)
                if on_hover is not None:
                    on_hover(True)
            elif not inside and hovered:
                set_hovered(False)
                if on_hover is not None:
                    on_hover(False)
            return

        if event.action == MOUSE_PRESS and event.button == MOUSE_LEFT and inside:
            if on_press is not None:
                on_press()
        elif event.action == MOUSE_RELEASE and event.button == MOUSE_LEFT:
            if on_release is not None:
                on_release()

    # Import here to avoid a circular import at module load (hooks -> widgets).
    from ..hooks import use_mouse

    use_mouse(handler, is_active=not disabled)

    return rect, (hovered and not disabled)
