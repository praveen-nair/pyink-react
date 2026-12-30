"""Collapsible: an accordion of titled, expand/collapse sections (pyink-react).

Ink has no accordion. ``Collapsible`` draws a flat list of sections, each with a
clickable title row (an open/closed caret) and a body that shows only while the
section is open. Up/Down move a highlight between titles, Enter or Space toggles
the highlighted section, and in ``accordion`` mode opening one section closes the
others. Built from ``Box``, ``Text`` and the existing hooks -- no new
dependencies, no engine changes.

A section is a mapping::

    {"title": "Details", "body": <element or callable>, "expanded": False}

``title`` is the header text. ``body`` is either a pyink-react element or a
zero-argument callable returning one (called only while the section is open, so
an expensive body is not built until needed). ``expanded`` (optional, default
``False``) sets the section's INITIAL open state; after that the widget owns it.
A ``(title, body)`` tuple is also accepted.

    from pyink_react import Collapsible, Text

    Collapsible(sections=[
        {"title": "Overview", "body": Text("A short summary.")},
        {"title": "Logs", "body": lambda: Text(load_logs()), "expanded": False},
    ], accordion=True)

Keys (while ``focus`` is True): Up/Down move the highlight (wrapping),
Enter/Space toggle the highlighted section. Mouse (opt-in via
``pyink_react.enable_mouse()``): a left click on a title toggles that section and
highlights it; hovering a title highlights it.

Outside a live render (``render_to_string`` / static layout) there are no hooks,
so it draws with no highlight and no input, honouring each section's initial
``expanded`` state -- the same degrade-to-static approach Tree uses.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping

from ..components import Box, Text
from ..hooks import use_input, use_state, use_theme
from .use_clickable import use_clickable

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


_OPEN = "\u25be"    # ▾
_CLOSED = "\u25b8"  # ▸


def _normalize(sections: Any) -> list[dict]:
    out: list[dict] = []
    for i, s in enumerate(sections or []):
        if isinstance(s, Mapping):
            out.append({
                "title": str(s.get("title", s.get("label", i))),
                "body": s.get("body"),
                "expanded": bool(s.get("expanded", False)),
            })
        elif isinstance(s, (tuple, list)) and len(s) >= 2:
            out.append({"title": str(s[0]), "body": s[1], "expanded": False})
        else:
            out.append({"title": str(s), "body": None, "expanded": False})
    return out


def _render_body(body: Any) -> Any:
    """Resolve a section body: call it if it is a zero-arg callable factory.

    A pyink-react Element is a (frozen) dataclass carrying ``props``; a body
    factory is a plain callable. So treat a callable WITHOUT ``props`` as a
    factory to invoke, and anything else (an Element, a string, None) as-is.
    """
    if body is None:
        return None
    if callable(body) and not hasattr(body, "props"):
        return body()
    return body


def _title_cells(
    section: dict, is_open: bool, highlighted: bool, *,
    title_color: str | None, highlight_color: str, caret_color: str | None,
) -> list[Any]:
    caret = _OPEN if is_open else _CLOSED
    if highlighted:
        return [
            Text(f"{caret} ", color=highlight_color, bold=True),
            Text(section["title"], color=highlight_color, bold=True),
        ]
    return [
        Text(f"{caret} ", color=caret_color),
        Text(section["title"], color=title_color),
    ]


def _StaticSection(section: dict, is_open: bool, *, title_color, caret_color,
                   indent: int) -> Any:
    rows = [Box(*_title_cells(section, is_open, False, title_color=title_color,
                              highlight_color="cyan", caret_color=caret_color),
                flex_direction="row")]
    if is_open:
        body = _render_body(section["body"])
        if body is not None:
            rows.append(Box(body, padding_left=indent))
    return Box(*rows, flex_direction="column")


def _Section(
    *, zone_id: Any, section: dict, is_open: bool, selected: bool,
    title_color, highlight_color, caret_color, indent: int,
    on_press: Callable[[], None],
) -> Any:
    """One clickable section (own fiber -> stable use_clickable state)."""
    _rect, hovered = use_clickable(zone_id, on_press=on_press)
    highlighted = selected or hovered
    title = Box(
        *_title_cells(section, is_open, highlighted, title_color=title_color,
                      highlight_color=highlight_color, caret_color=caret_color),
        flex_direction="row",
    ).with_props(_zone_id=zone_id)
    rows = [title]
    if is_open:
        body = _render_body(section["body"])
        if body is not None:
            rows.append(Box(body, padding_left=indent))
    return Box(*rows, flex_direction="column")


def Collapsible(
    *,
    sections: Any,
    accordion: bool = False,
    focus: bool = True,
    title_color: str | None = None,
    highlight_color: str | None = None,
    caret_color: str | None = None,
    indent: int = 2,
    on_toggle: Callable[[Any, bool], None] | None = None,
) -> Any:
    """An accordion of expand/collapse sections. Returns a column ``Box``.

    ``sections`` is a list of ``{"title", "body", "expanded"}`` mappings (or
    ``(title, body)`` tuples). ``body`` is an element or a zero-arg callable
    returning one (called only while open). ``accordion=True`` keeps at most one
    section open. ``focus`` gates keyboard input; ``highlight_color`` styles the
    active title; ``indent`` left-pads bodies; ``on_toggle(title, is_open)``
    fires when a section opens or closes.

    ``highlight_color`` defaults to the theme primary and ``caret_color`` to the
    theme muted color; pass either to override.

    The widget owns open/highlight state. Outside a live render it degrades to a
    static view (no highlight/input) honouring each initial ``expanded``.
    """
    from ..reconciler import current_fiber

    theme = use_theme()
    if highlight_color is None:
        highlight_color = theme.primary
    if caret_color is None:
        caret_color = theme.muted

    secs = _normalize(sections)

    # Static path: no hooks, honour initial expanded, no highlight/input.
    if current_fiber() is None:
        return Box(
            *[
                _StaticSection(s, s["expanded"], title_color=title_color,
                               caret_color=caret_color, indent=indent)
                for s in secs
            ],
            flex_direction="column",
        )

    # open_state: index -> bool override; defaults to each section's initial.
    open_state, set_open_state = use_state(
        lambda: {i: s["expanded"] for i, s in enumerate(secs)}
    )
    index, set_index = use_state(0)
    zone_prefix, _ = use_state(lambda: f"collapsible:{_next_auto()}")

    n = len(secs)
    if n and index >= n:
        index = n - 1
        set_index(index)

    def _is_open(i: int) -> bool:
        return bool(open_state.get(i, secs[i]["expanded"])) if 0 <= i < n else False

    def _highlight(i: int) -> None:
        if i != index:
            set_index(i)

    def _toggle(i: int) -> None:
        if not (0 <= i < n):
            return
        now_open = not _is_open(i)
        if accordion and now_open:
            new = {j: False for j in range(n)}
            new[i] = True
        else:
            new = dict(open_state)
            new[i] = now_open
        set_open_state(new)
        if on_toggle:
            on_toggle(secs[i]["title"], now_open)

    def _click(i: int) -> None:
        _highlight(i)
        _toggle(i)

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not secs:
            return
        if key.up_arrow:
            _highlight((index - 1) % n)
        elif key.down_arrow:
            _highlight((index + 1) % n)
        elif key.return_ or inp == " ":
            _toggle(index)

    use_input(handle, is_active=focus)

    children = []
    for i, s in enumerate(secs):

        def make(i=i, s=s):
            def _sec():
                return _Section(
                    zone_id=f"{zone_prefix}:{i}",
                    section=s,
                    is_open=_is_open(i),
                    selected=(i == index) and focus,
                    title_color=title_color,
                    highlight_color=highlight_color,
                    caret_color=caret_color,
                    indent=indent,
                    on_press=lambda i=i: _click(i),
                )
            return _sec

        children.append(make())
    return Box(*children, flex_direction="column")


__all__ = ["Collapsible"]
