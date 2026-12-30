"""Hooks: use_state, use_effect, use_input and friends.

The hook dispatcher pattern mirrors React/Ink: during a component render, a
module-level "current fiber" holds the ordered hook slots for that component
instance. Hooks read and advance a cursor into those slots. The reconciler
(M1) sets up the fiber before each render and tears it down after.

Until the reconciler is wired in (M1), calling a hook outside a render raises
a clear error, so component code written now behaves predictably.
"""

from __future__ import annotations

from typing import Any, Callable, Sequence, TypeVar

T = TypeVar("T")

_NO_RENDER = (
    "{name} was called outside a render. Hooks are only valid inside a "
    "component function invoked by pyink_react.render(...) (milestone M1)."
)


def _require_fiber(name: str) -> Any:
    from .reconciler import current_fiber

    fiber = current_fiber()
    if fiber is None:
        raise RuntimeError(_NO_RENDER.format(name=name))
    return fiber


def use_state(initial: T | Callable[[], T]) -> tuple[T, Callable[[T | Callable[[T], T]], None]]:
    """State hook. Returns ``(value, set_value)``.

    ``set_value`` accepts a new value or an updater ``fn(prev) -> next`` and
    schedules a re-render.
    """
    fiber = _require_fiber("use_state")
    return fiber.use_state(initial)


def use_effect(
    effect: Callable[[], Callable[[], None] | None],
    deps: Sequence[Any] | None = None,
) -> None:
    """Run ``effect`` after render when ``deps`` change; its return is cleanup."""
    fiber = _require_fiber("use_effect")
    fiber.use_effect(effect, deps)


def use_input(
    handler: Callable[[str, "Key"], None],
    *,
    is_active: bool = True,
) -> None:
    """Call ``handler(input, key)`` on each keypress while mounted."""
    fiber = _require_fiber("use_input")
    fiber.use_input(handler, is_active=is_active)


def use_mouse(
    handler: Callable[["MouseEvent"], None],
    *,
    is_active: bool = True,
) -> None:
    """Call ``handler(event)`` on each mouse report while mounted.

    Requires mouse mode: call :func:`pyink_react.enable_mouse` before
    ``render``. ``event`` is a :class:`~pyink_react.mouse.MouseEvent` with
    zero-based frame coordinates; hit-test it against a widget rectangle with
    :func:`use_zone` or ``event.hits(x, y, w, h)``.
    """
    fiber = _require_fiber("use_mouse")
    fiber.use_mouse(handler, is_active=is_active)


def use_zone(zone_id: Any) -> "tuple[int, int, int, int] | None":
    """Return the last-rendered rectangle ``(x, y, w, h)`` for ``zone_id``.

    A component tags a Box with ``.with_props(_zone_id=...)``; this returns
    where that box was drawn in the most recent frame (or ``None`` before the
    first paint), for hit-testing a :class:`~pyink_react.mouse.MouseEvent`.
    """
    fiber = _require_fiber("use_zone")
    return fiber.zone_rect(zone_id)


def use_box_metrics(zone_id: Any):  # noqa: ANN201
    """Track and return the laid-out metrics of the box tagged ``zone_id``.

    Returns ``(metrics, has_measured)`` where ``metrics`` is a
    :class:`~pyink_react.metrics.Metrics` ``(x, y, width, height, client_width,
    client_height)`` from the most recent frame (or ``None`` before the first
    paint) and ``has_measured`` is ``True`` once it has been measured. The
    component re-renders on layout changes (resize, content/sibling changes), so
    reading this each render keeps it current.

    Tag the box you want measured with ``.with_props(_zone_id=zone_id)``::

        zid, _ = use_state(lambda: "panel")
        metrics, measured = use_box_metrics(zid)
        label = f"{metrics.width}x{metrics.height}" if measured else "..."
        return Box(Text(label)).with_props(_zone_id=zid)
    """
    fiber = _require_fiber("use_box_metrics")
    metrics = fiber.use_box_metrics(zone_id)
    return metrics, (metrics is not None)


def use_app() -> "AppHandle":
    """Access app-level controls, notably ``exit()``."""
    fiber = _require_fiber("use_app")
    return fiber.use_app()


def use_stdin() -> Any:
    fiber = _require_fiber("use_stdin")
    return fiber.use_stdin()


def use_stdout() -> Any:
    fiber = _require_fiber("use_stdout")
    return fiber.use_stdout()


def use_terminal_size() -> "tuple[int, int]":
    """Return the terminal's current (columns, rows).

    The value updates on resize: the render loop detects a terminal resize and
    re-renders, and this hook reads the size live, so a component that sizes
    itself from it (e.g. ``width=cols - 4``) grows and shrinks with the window
    while the app runs.
    """
    fiber = _require_fiber("use_terminal_size")
    return fiber.use_terminal_size()


def use_stderr() -> Any:
    fiber = _require_fiber("use_stderr")
    return fiber.use_stderr()


def use_focus(*, auto_focus: bool = False, id: str | None = None) -> dict[str, Any]:
    fiber = _require_fiber("use_focus")
    return fiber.use_focus(auto_focus=auto_focus, id=id)


def use_focus_manager() -> Any:
    fiber = _require_fiber("use_focus_manager")
    return fiber.use_focus_manager()


class OverlayHandle:
    """Imperative handle to open/close floating overlays from a component.

    Returned by :func:`use_overlay`. ``open(render, ...)`` registers a floating
    layer (a zero-arg component callable returning an Element) drawn ON TOP of
    the normal frame and returns its id; ``close(id)`` removes it. All overlays
    opened through a given handle are closed automatically when the owning
    component unmounts. See the ``Toast``/``Dialog`` widgets for higher-level
    wrappers built on this.

    Passing ``modal=True`` (or ``inert_parent=True``, a synonym) to ``open``
    makes the parent (base) tree INACTIVE while that overlay is open: the base
    tree's keyboard AND mouse handlers are suppressed and focus is trapped in the
    overlay, so background widgets can be neither typed into nor clicked. A
    non-modal overlay (a toast) leaves the base tree fully live.
    """

    def __init__(self, loop: Any, owned: set[str]) -> None:
        self._loop = loop
        self._owned = owned

    def open(
        self,
        render: Callable[[], Any],
        *,
        position: str = "center",
        offset: tuple[int, int] = (0, 0),
        anchor: "tuple[int, int] | None" = None,
        modal: bool = False,
        inert_parent: bool = False,
        max_width: "int | None" = None,
        on_dismiss: "Callable[[], Any] | None" = None,
    ) -> str:
        oid = self._loop.open_overlay(
            {
                "render": render,
                "position": position,
                "offset": offset,
                "anchor": anchor,
                "modal": modal,
                "inert_parent": inert_parent,
                "max_width": max_width,
                "on_dismiss": on_dismiss,
            }
        )
        self._owned.add(oid)
        return oid

    def close(self, oid: str) -> None:
        self._owned.discard(oid)
        self._loop.close_overlay(oid)

    def update(self, oid: str, **changes: Any) -> None:
        self._loop.update_overlay(oid, **changes)

    def close_all(self) -> None:
        for oid in list(self._owned):
            self.close(oid)


def use_overlay() -> "OverlayHandle":
    """Return a stable handle for opening floating overlays (dialogs/toasts).

    Overlays are stored on the render loop (not in the element tree), so this
    handle can open or close them from any event handler or effect. Overlays
    opened through the handle are closed automatically on unmount.
    """
    from .reconciler import current_loop

    fiber = _require_fiber("use_overlay")
    loop = current_loop()
    if loop is None:  # pragma: no cover - defensive
        raise RuntimeError("use_overlay requires an active render loop")
    owned, _ = fiber.use_state(set)
    handle, _ = fiber.use_state(lambda: OverlayHandle(loop, owned))
    # Close owned overlays when the owning component unmounts.
    fiber.use_effect(lambda: (lambda: handle.close_all()), ())
    return handle


def use_theme() -> "Theme":
    """Return the active :class:`~pyink_react.theme.Theme`.

    The theme is whatever was passed to ``render(App, theme=...)`` for the
    running app, or the global fallback (``ink.DEFAULT`` unless changed via
    ``set_theme``) when there is no active loop. Unlike most hooks this is safe
    to call outside a render too, so themed widgets also work under
    ``render_to_string``.
    """
    from .theme import current_theme

    return current_theme()


# Imported lazily for typing only; defined in key.py / app.py (M2).
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .app import AppHandle
    from .key import Key
    from .mouse import MouseEvent
    from .theme import Theme
