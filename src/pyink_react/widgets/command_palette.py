"""CommandPalette: a slash-command / command-palette popup.

``use_command_palette(commands)`` returns a handle; call ``.open()`` (typically
from a key handler, e.g. when the user presses ``/`` or Ctrl+K) to float a
filterable list of commands over the app. Type to fuzzy-filter by title, Up/Down
to move the selection, Enter to run the highlighted command's ``action``, Esc to
dismiss. Rows are also mouse-clickable.

A command is a dict: ``{"title": str, "action": callable, "hint": str|None,
"keywords": list[str]|None}``. ``action`` is called with no arguments when the
command is chosen; the palette closes first.

The palette is a MODAL overlay (background input is blocked while it is open),
anchored near the top-center like an editor command palette.

Example::

    palette = use_command_palette([
        {"title": "New file",  "action": new_file,  "hint": "Ctrl+N"},
        {"title": "Open...",   "action": open_file, "hint": "Ctrl+O"},
        {"title": "Quit",      "action": quit_app},
    ])
    use_input(lambda ch, key: ch == "/" and palette.open())
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_overlay
from ..reconciler import current_fiber


def _matches(command: dict[str, Any], query: str) -> bool:
    if not query:
        return True
    q = query.lower()
    hay = command["title"].lower()
    for kw in command.get("keywords") or ():
        hay += " " + str(kw).lower()
    # Simple subsequence match (fuzzy): every char of q appears in order.
    it = iter(hay)
    return all(c in it for c in q)


def _PaletteView(
    *,
    commands: list[dict[str, Any]],
    placeholder: str,
    title: str | None,
    color: str,
    width: int,
    max_rows: int,
    zone_prefix: str,
    on_choose: Callable[[dict[str, Any]], None],
    on_cancel: Callable[[], None],
) -> Any:
    from ..hooks import use_input, use_state
    from .clickable import Clickable

    query, set_query = use_state("")
    index, set_index = use_state(0)

    filtered = [c for c in commands if _matches(c, query)]
    if not filtered:
        idx = 0
    else:
        idx = max(0, min(index, len(filtered) - 1))

    def choose(i: int) -> None:
        if 0 <= i < len(filtered):
            on_choose(filtered[i])

    def handle(ch: str, key: Any) -> None:
        if key.escape:
            on_cancel()
            return
        if key.return_:
            choose(idx)
            return
        if key.up_arrow:
            set_index((idx - 1) % max(1, len(filtered)))
            return
        if key.down_arrow:
            set_index((idx + 1) % max(1, len(filtered)))
            return
        if key.backspace or key.delete:
            set_query(query[:-1])
            set_index(0)
            return
        if ch and not key.ctrl and not key.meta and ch.isprintable():
            set_query(query + ch)
            set_index(0)

    use_input(handle)

    # Search line.
    shown_query = query if query else placeholder
    q_color = "white" if query else "bright_black"
    rows: list[Any] = []
    if title:
        rows.append(Text(title, color=color, bold=True))
    rows.append(
        Box(
            Text("❯ ", color=color, bold=True),
            Text(shown_query, color=q_color),
            flex_direction="row",
        )
    )
    rows.append(Text("─" * (width - 2), color="bright_black"))

    if not filtered:
        rows.append(Text("  (no matches)", color="bright_black"))
    else:
        # Window the list around the selection so long command sets scroll.
        start = 0
        if len(filtered) > max_rows:
            start = max(0, min(idx - max_rows // 2, len(filtered) - max_rows))
        window = filtered[start : start + max_rows]
        for offset, cmd in enumerate(window):
            i = start + offset
            selected = i == idx

            def make(i=i, cmd=cmd, selected=selected):
                title_txt = cmd["title"]
                hint = cmd.get("hint")

                def render(hovered: bool) -> Any:
                    if selected:
                        fg, bg = "black", color
                    elif hovered:
                        fg, bg = color, None
                    else:
                        fg, bg = "white", None
                    prefix = "❯ " if selected else "  "
                    parts = [Text(prefix + title_txt, color=fg, background_color=bg)]
                    if hint:
                        pad = width - 4 - len(prefix) - len(title_txt) - len(hint)
                        parts.append(
                            Text(
                                " " * max(1, pad) + hint,
                                color="bright_black" if not selected else fg,
                                background_color=bg,
                            )
                        )
                    return Box(*parts, flex_direction="row")

                return Clickable(render=render, on_click=lambda i=i: choose(i))

            rows.append(make())

    return Box(
        *rows,
        flex_direction="column",
        width=width,
        border_style="round",
        border_color=color,
        padding_x=1,
    )


class CommandPaletteHandle:
    """Imperative handle for a command palette. From :func:`use_command_palette`."""

    def __init__(self, overlay: Any, commands: list[dict[str, Any]], opts: dict[str, Any]) -> None:
        self._overlay = overlay
        self._commands = commands
        self._opts = opts
        self._oid: str | None = None

    @property
    def is_open(self) -> bool:
        return self._oid is not None

    def open(self) -> str | None:
        if self._oid is not None:
            return self._oid
        holder: dict[str, Any] = {}

        def close() -> None:
            oid = holder.get("oid")
            self._oid = None
            if oid is not None:
                self._overlay.close(oid)

        def choose(cmd: dict[str, Any]) -> None:
            close()
            action = cmd.get("action")
            if callable(action):
                action()

        def render() -> Any:
            return _PaletteView(
                commands=self._commands,
                placeholder=self._opts["placeholder"],
                title=self._opts["title"],
                color=self._opts["color"],
                width=self._opts["width"],
                max_rows=self._opts["max_rows"],
                zone_prefix="palette",
                on_choose=choose,
                on_cancel=close,
            )

        holder["oid"] = self._overlay.open(
            render,
            position=self._opts["position"],
            offset=self._opts["offset"],
            modal=True,
        )
        self._oid = holder["oid"]
        return self._oid

    def close(self) -> None:
        if self._oid is not None:
            self._overlay.close(self._oid)
            self._oid = None

    def toggle(self) -> None:
        self.close() if self._oid is not None else self.open()


def use_command_palette(
    commands: list[dict[str, Any]],
    *,
    placeholder: str = "Type a command...",
    title: str | None = None,
    color: str = "cyan",
    width: int = 48,
    max_rows: int = 8,
    position: str = "top",
    offset: tuple[int, int] = (0, 2),
) -> "CommandPaletteHandle":
    """Return a stable command-palette handle. Open it from a key handler."""
    fiber = current_fiber()
    if fiber is None:  # pragma: no cover - defensive
        raise RuntimeError("use_command_palette must be called inside a render")
    overlay = use_overlay()
    opts = {
        "placeholder": placeholder,
        "title": title,
        "color": color,
        "width": width,
        "max_rows": max_rows,
        "position": position,
        "offset": offset,
    }
    # Keep the handle stable, but refresh the command list + opts each render so
    # callers can pass freshly-built closures without stale captures.
    handle, _ = fiber.use_state(
        lambda: CommandPaletteHandle(overlay, commands, opts)
    )
    handle._commands = commands
    handle._opts = opts
    return handle
