"""Dialog: a modal window floated over the app, returning a result.

``use_dialog()`` returns a handle with imperative openers:

- ``alert(message, ...)``            -> one "OK" button
- ``confirm(message, on_result)``    -> "Cancel"/"OK"; on_result(True|False)
- ``custom(render, ...)``            -> arbitrary content you render

Dialogs are MODAL: while one is open the background stops receiving input and
the dialog traps keyboard focus (Left/Right or Tab cycles the buttons, Enter
activates the selected one, Esc cancels). They render through the overlay
primitive, centered by default. Mouse clicks on the buttons work when mouse
mode is enabled.

Because pyink-react is synchronous, the result is delivered via an
``on_result`` callback rather than ``await`` -- call it from any handler::

    dialog = use_dialog()
    dialog.confirm("Delete file?", on_result=lambda ok: ok and delete())
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_overlay
from ..reconciler import current_fiber


def _DialogView(
    *,
    message: Any,
    buttons: list[dict[str, Any]],
    title: str | None,
    color: str,
    zone_prefix: str,
    on_close: Callable[[Any], None],
) -> Any:
    """The modal body: message + a focus-trapped row of buttons.

    Owns its own selection index (Left/Right/Tab cycle, Enter activates, Esc
    triggers the button flagged ``cancel`` if any). Rendered inside the overlay
    fiber, so its hooks are isolated from the app.
    """
    from ..hooks import use_input, use_state
    from .clickable import Clickable

    index, set_index = use_state(
        lambda: next((i for i, b in enumerate(buttons) if b.get("default")), 0)
    )

    def activate(i: int) -> None:
        on_close(buttons[i]["value"])

    def handle(ch: str, key: Any) -> None:
        if key.left_arrow or (key.tab and key.shift):
            set_index((index - 1) % len(buttons))
        elif key.right_arrow or key.tab:
            set_index((index + 1) % len(buttons))
        elif key.return_:
            activate(index)
        elif key.escape:
            cancel = next(
                (i for i, b in enumerate(buttons) if b.get("cancel")), None
            )
            if cancel is not None:
                activate(cancel)

    use_input(handle)

    # Build the button row. Each button is a Clickable (own fiber / zone) so it
    # is mouse-clickable; the selected one is highlighted.
    btn_children: list[Any] = []
    for i, b in enumerate(buttons):
        selected = i == index

        def make(i=i, selected=selected, b=b):
            label = f" {b['label']} "

            def render(hovered: bool) -> Any:
                if selected:
                    return Text(label, color="black", background_color=color, bold=True)
                if hovered:
                    return Text(label, color=color, bold=True)
                return Text(label, color="white")

            return Clickable(
                render=render,
                on_click=lambda i=i: activate(i),
            )

        if i:
            btn_children.append(Text("  "))
        btn_children.append(make())

    msg_lines = (
        [Text(ln) for ln in str(message).split("\n")]
        if not isinstance(message, (list, tuple))
        else list(message)
    )
    body: list[Any] = []
    if title:
        body.append(Text(title, color=color, bold=True))
        body.append(Text(""))
    body.extend(msg_lines)
    body.append(Text(""))
    body.append(Box(*btn_children, flex_direction="row", justify_content="flex-end"))

    return Box(
        *body,
        flex_direction="column",
        border_style="round",
        border_color=color,
        padding_x=2,
        padding_y=1,
    )


class DialogHandle:
    """Imperative handle for modal dialogs. Returned by :func:`use_dialog`."""

    def __init__(self, overlay: Any, state: dict[str, Any]) -> None:
        self._overlay = overlay
        self._state = state

    def _open(
        self,
        *,
        message: Any,
        buttons: list[dict[str, Any]],
        title: str | None,
        color: str,
        on_result: Callable[[Any], None] | None,
    ) -> str:
        self._state["seq"] += 1
        zone_prefix = f"dialog:{self._state['seq']}"
        holder: dict[str, Any] = {}

        def close(value: Any) -> None:
            oid = holder.get("oid")
            if oid is not None:
                self._overlay.close(oid)
            if on_result is not None:
                on_result(value)

        def render() -> Any:
            return _DialogView(
                message=message,
                buttons=buttons,
                title=title,
                color=color,
                zone_prefix=zone_prefix,
                on_close=close,
            )

        holder["oid"] = self._overlay.open(
            render, position="center", modal=True
        )
        return holder["oid"]

    def alert(
        self,
        message: Any,
        *,
        title: str | None = None,
        ok_label: str = "OK",
        color: str | None = None,
        on_result: Callable[[Any], None] | None = None,
    ) -> str:
        if color is None:
            from ..theme import current_theme

            color = current_theme().primary
        return self._open(
            message=message,
            buttons=[{"label": ok_label, "value": True, "default": True, "cancel": True}],
            title=title,
            color=color,
            on_result=on_result,
        )

    def confirm(
        self,
        message: Any,
        *,
        on_result: Callable[[bool], None] | None = None,
        title: str | None = None,
        ok_label: str = "OK",
        cancel_label: str = "Cancel",
        color: str | None = None,
        default: bool = True,
    ) -> str:
        if color is None:
            from ..theme import current_theme

            color = current_theme().primary
        return self._open(
            message=message,
            buttons=[
                {"label": cancel_label, "value": False, "cancel": True,
                 "default": not default},
                {"label": ok_label, "value": True, "default": default},
            ],
            title=title,
            color=color,
            on_result=on_result,
        )

    def custom(
        self,
        render: Callable[[], Any],
        *,
        modal: bool = True,
        position: str = "center",
    ) -> str:
        """Open an arbitrary component as a modal. YOU close it via the returned
        id (``dialog.close(id)``) from inside your own handlers."""
        return self._overlay.open(render, position=position, modal=modal)

    def close(self, oid: str) -> None:
        self._overlay.close(oid)


def use_dialog() -> "DialogHandle":
    """Return a stable dialog handle for opening modal windows."""
    fiber = current_fiber()
    if fiber is None:  # pragma: no cover - defensive
        raise RuntimeError("use_dialog must be called inside a render")
    overlay = use_overlay()
    state, _ = fiber.use_state(lambda: {"seq": 0})
    handle, _ = fiber.use_state(lambda: DialogHandle(overlay, state))
    return handle
