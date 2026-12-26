"""Layout measurement: read a component's own laid-out geometry.

Mirrors Ink's ``measureElement`` / ``useBoxMetrics``. Ink identifies the box
with a React ref; pyink-react has no ref system, so a component tags its Box
with a stable id via ``.with_props(_zone_id=id)`` (the same mechanism mouse
hit-testing uses) and reads the geometry back by that id.

Coordinates are zero-based cells from the top-left of the live frame:

    Metrics(x, y, width, height, client_width, client_height)

``client_width``/``client_height`` exclude the box's border (its content box;
padding is still included, matching Ink). Like Ink, measurement is only valid
AFTER layout — ``measure_element`` returns ``None`` during the first render,
before anything has been painted. Call it from post-render code: a ``use_effect``
callback, an input or mouse handler, or a timer.
"""

from __future__ import annotations

from typing import Any, NamedTuple


class Metrics(NamedTuple):
    """A box's laid-out geometry in frame cells."""

    x: int
    y: int
    width: int
    height: int
    client_width: int
    client_height: int


class Size(NamedTuple):
    """A width/height pair in terminal cells (columns x rows)."""

    width: int
    height: int


def measure_element(zone_id: Any) -> "Metrics | None":
    """Return the last-painted :class:`Metrics` for the box tagged ``zone_id``.

    Returns ``None`` before the first paint, when no element carries that id, or
    when called outside a running render loop. Call it from post-render code
    (an effect, an input/mouse handler, or a timer) — during the initial render,
    before layout, there is nothing to measure yet.
    """
    from .reconciler import current_loop

    loop = current_loop()
    if loop is None:
        return None
    return loop.zone_metrics(zone_id)


def _zone_id_of(target: Any) -> Any:
    """Pull a zone id out of ``target``: an Element, a tagged props object, or
    the id itself. Returns ``None`` when nothing usable is found."""
    if target is None:
        return None
    # An Element (or anything) carrying a ``_zone_id`` prop.
    props = getattr(target, "props", None)
    if isinstance(props, dict) and props.get("_zone_id") is not None:
        return props["_zone_id"]
    zid = getattr(target, "_zone_id", None)
    if zid is not None:
        return zid
    # Otherwise treat the value itself as the zone id (a str/int the caller
    # registered with ``use_zone`` or ``.with_props(_zone_id=...)``).
    return target


def get_screen_size(element: Any = None) -> "Size | None":
    """Return a :class:`Size` (width, height) in terminal cells.

    - ``get_screen_size()`` returns the live terminal size ``Size(columns,
      rows)``. It reads the size fresh, so a component that calls it reacts to a
      window resize (the loop re-renders on resize).
    - ``get_screen_size(element)`` returns the laid-out ``Size(width, height)``
      of a tagged element. Tag the element first with a stable zone id via
      ``Box(...).with_props(_zone_id="my-box")`` (or register one with
      ``use_zone``), then pass either that id or the element. Returns ``None``
      before the first paint (measurement needs a painted layout) or when the
      element has no zone id / is not found.

    Works both inside a render (reads the running loop) and from post-render
    code (effects, input/mouse handlers, timers). Outside any loop it still
    returns the terminal size for the no-argument form.
    """
    from .reconciler import current_loop

    loop = current_loop()

    # Whole-screen form.
    if element is None:
        if loop is not None:
            cols, rows = loop.current_terminal_size()
            return Size(cols, rows)
        # No loop (e.g. called from a plain script): read the terminal directly.
        import sys

        from .painter import terminal_size

        cols, rows = terminal_size(sys.stdout)
        return Size(cols, rows)

    # Element form: resolve a zone id and measure it.
    zone_id = _zone_id_of(element)
    if zone_id is None or loop is None:
        return None
    m = loop.measure_zone_now(zone_id)
    if m is None:
        return None
    return Size(m.width, m.height)
