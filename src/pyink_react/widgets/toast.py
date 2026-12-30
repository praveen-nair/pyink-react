"""Toast notifications: transient, auto-dismissing messages that float.

``use_toast()`` returns a handle whose ``show(message, ...)`` pops a small
notification in a corner of the screen; it disappears on its own after
``duration`` seconds (or stays until dismissed when ``duration=None``). Several
toasts stack in the corner, newest nearest the edge.

Built on the overlay primitive (``use_overlay``) plus the loop timers
(``set_timeout``). Toasts are NON-modal: they never block input to the app.

Example::

    toast = use_toast()
    toast.show("Saved.", variant="success")
    toast.show("Disk almost full", variant="warning", duration=5)
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_overlay
from ..reconciler import current_fiber
from ..timers import clear_timeout, set_timeout

# variant -> icon. The color is resolved from the active theme at render time
# (see pyink_react.theme.variant_color); the icon is fixed per variant.
_VARIANT_ICONS: dict[str, str] = {
    "info": "ℹ",
    "success": "✔",
    "warning": "⚠",
    "error": "✖",
}

_POSITIONS = {
    "bottom-right",
    "bottom-left",
    "top-right",
    "top-left",
    "top",
    "bottom",
}


def _toast_box(message: str, variant: str, title: str | None) -> Any:
    from ..theme import variant_color

    color = variant_color(variant)
    icon = _VARIANT_ICONS.get(variant, _VARIANT_ICONS["info"])
    head = f"{icon} {title}" if title else icon
    lines = [Text(f"{head}  ", color=color, bold=True)]
    for ln in str(message).split("\n"):
        lines.append(Text(ln, color="white"))
    return Box(
        *lines,
        flex_direction="column",
        border_style="round",
        border_color=color,
        padding_x=1,
    )


class ToastHandle:
    """Imperative handle for showing toasts. Returned by :func:`use_toast`."""

    def __init__(
        self,
        overlay: Any,
        store: dict[str, Any],
        position: str,
        gap: int,
    ) -> None:
        self._overlay = overlay
        self._store = store  # {"items": [toast,...], "oid": str|None, "timers": {}}
        self._position = position
        self._gap = gap

    def _rerender(self) -> None:
        """(Re)open the single stacking overlay that draws all live toasts."""
        items = self._store["items"]
        if not items:
            oid = self._store.get("oid")
            if oid is not None:
                self._overlay.close(oid)
                self._store["oid"] = None
            return

        # Newest toast sits nearest the screen edge, which for a column anchored
        # to the bottom is naturally LAST, and for the top is naturally FIRST;
        # insertion order already matches, so draw items in order.
        children: list[Any] = []
        for i, t in enumerate(items):
            if i:
                for _ in range(self._gap):
                    children.append(Text(""))
            children.append(_toast_box(t["message"], t["variant"], t.get("title")))

        def render() -> Any:
            return Box(*children, flex_direction="column")

        oid = self._store.get("oid")
        if oid is None:
            self._store["oid"] = self._overlay.open(
                render,
                position=self._position,
                offset=(_sign_x(self._position) * -2 or 0, _sign_y(self._position)),
                modal=False,
            )
        else:
            self._overlay.update(oid, render=render)

    def show(
        self,
        message: str,
        *,
        variant: str = "info",
        title: str | None = None,
        duration: float | None = 3.0,
    ) -> str:
        """Show a toast; returns its id. Auto-dismisses after ``duration`` s."""
        self._store["seq"] = self._store.get("seq", 0) + 1
        tid = f"toast:{self._store['seq']}"
        self._store["items"].append(
            {"id": tid, "message": message, "variant": variant, "title": title}
        )
        self._rerender()
        if duration is not None:
            self._store["timers"][tid] = set_timeout(
                lambda: self.dismiss(tid), duration
            )
        return tid

    def dismiss(self, tid: str) -> None:
        items = self._store["items"]
        self._store["items"] = [t for t in items if t["id"] != tid]
        handle = self._store["timers"].pop(tid, None)
        if handle is not None:
            clear_timeout(handle)
        self._rerender()

    def clear(self) -> None:
        for tid in [t["id"] for t in self._store["items"]]:
            self.dismiss(tid)


def _sign_x(position: str) -> int:
    if position.endswith("right"):
        return 1
    if position.endswith("left"):
        return -1
    return 0


def _sign_y(position: str) -> int:
    return -1 if position.startswith("bottom") else 1


def use_toast(
    *, position: str = "bottom-right", gap: int = 0
) -> "ToastHandle":
    """Return a stable toast handle. ``position`` is a screen corner/edge."""
    if position not in _POSITIONS:
        raise ValueError(
            f"toast position must be one of {sorted(_POSITIONS)}, got {position!r}"
        )
    fiber = current_fiber()
    if fiber is None:  # pragma: no cover - defensive
        raise RuntimeError("use_toast must be called inside a render")
    overlay = use_overlay()
    store, _ = fiber.use_state(lambda: {"items": [], "oid": None, "timers": {}})
    handle, _ = fiber.use_state(
        lambda: ToastHandle(overlay, store, position, gap)
    )
    return handle
