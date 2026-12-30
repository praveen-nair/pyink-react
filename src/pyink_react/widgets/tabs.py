"""Tabs: a horizontal tab strip with selectable panels (like ink-tab).

Items is a list of ``{"label": str, "value": Any, "content": element|callable}``
dicts. Left/Right (or, when ``use_tab_key`` is set, Tab/Shift-Tab) move the
active tab, wrapping at the ends; ``on_change(item)`` fires when it changes. The
widget tracks its own active index and only responds to keys while ``focus`` is
True. It renders the header row of labels followed by the active tab's content.

    Tabs(items=[
        {"label": "Home", "content": Text("welcome")},
        {"label": "Stats", "content": lambda: StatsPanel()},
    ])

``content`` may be an element or a zero-arg callable (a component). Only the
active panel is rendered; a hidden panel unmounts (its effects clean up) and
remounts fresh when you switch back. Each panel sits at its own stable position
in the child list, so per-component fiber keying never confuses one panel's
hook state for another's.

Mouse: a left click on a tab's label selects that tab (same effect as moving to
it with the arrows, including firing ``on_change``). Clicking also fires an
optional ``on_click(item, index)`` callback. Mouse mode must be enabled
(``pyink_react.enable_mouse()`` before ``render``); without it the strip stays
fully keyboard-driven.
"""

from __future__ import annotations

from typing import Any, Callable

from ..components import Box, Text
from ..hooks import use_input, use_state, use_theme
from .use_clickable import use_clickable

_counter = {"n": 0}


def _next_auto() -> int:
    _counter["n"] += 1
    return _counter["n"]


def _normalize(items: list[Any]) -> list[dict]:
    out = []
    for it in items:
        if isinstance(it, dict):
            out.append(
                {
                    "label": str(it.get("label", it.get("value"))),
                    "value": it.get("value", it.get("label")),
                    "content": it.get("content"),
                }
            )
        else:
            out.append({"label": str(it), "value": it, "content": None})
    return out


def _TabLabel(
    *,
    zone_id: Any,
    label: str,
    is_active: bool,
    active_color: str,
    hover_color: str,
    muted_color: str,
    on_press: Callable[[], None],
):
    """One clickable header label. Its own fiber so ``use_clickable`` is stable.

    Hover (mouse mode only) tints an inactive label; the active label keeps its
    highlighted background. A left click calls ``on_press`` (select this tab).
    The outer Box is tagged with ``_zone_id`` so the engine records its drawn
    rectangle for hit-testing.
    """
    _rect, hovered = use_clickable(zone_id, on_press=on_press)

    if is_active:
        label_el = Text(
            f" {label} ", color="black", background_color=active_color, bold=True
        )
    elif hovered:
        label_el = Text(f" {label} ", color=hover_color, bold=True)
    else:
        label_el = Text(f" {label} ", color=muted_color)

    return Box(label_el).with_props(_zone_id=zone_id)


def Tabs(
    *,
    items: list[Any],
    on_change: Callable[[dict], None] | None = None,
    on_click: Callable[[dict, int], None] | None = None,
    focus: bool = True,
    use_tab_key: bool = False,
    active_color: str | None = None,
    hover_color: str | None = None,
    separator: str = "  ",
    show_content: bool = True,
):
    """A horizontal tab strip. Returns a column: header row then active content.

    - Left / Right arrows move the active tab (wrapping).
    - With ``use_tab_key=True``, Tab / Shift-Tab move it too (handy when the
      tab strip owns focus for the whole screen).
    - A left click on a label selects that tab (mouse mode only).
    - ``on_change(item)`` fires with the newly-active item on each change
      (keyboard OR a click that actually moves the active tab).
    - ``on_click(item, index)`` additionally fires on a mouse click of a label,
      even when it clicks the already-active tab.
    - ``show_content=False`` renders only the header row (caller draws the body).
    """
    tabs = _normalize(items)
    theme = use_theme()
    if active_color is None:
        active_color = theme.primary
    if hover_color is None:
        hover_color = theme.warning
    muted_color = theme.muted
    index, set_index = use_state(0)
    # A zone-id prefix stable across renders of THIS Tabs instance, so each
    # label's zone id (prefix:i) is also stable.
    zone_prefix, _ = use_state(lambda: f"tabs:{_next_auto()}")

    if tabs and index >= len(tabs):
        index = len(tabs) - 1
        set_index(index)

    def select(new: int, *, via_click: bool = False) -> None:
        if not tabs:
            return
        if new != index:
            set_index(new)
            if on_change:
                on_change(tabs[new])
        if via_click and on_click:
            on_click(tabs[new], new)

    def move(delta: int) -> None:
        if not tabs:
            return
        select((index + delta) % len(tabs))

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if not tabs:
            return
        if key.left_arrow or (use_tab_key and key.tab and key.shift):
            move(-1)
        elif key.right_arrow or (use_tab_key and key.tab and not key.shift):
            move(1)

    use_input(handle, is_active=focus)

    # Header row: each label is its own clickable component (keyed by position
    # so its fiber -- and thus its use_clickable hook state -- is stable), with
    # a plain separator Text between labels. We bind the per-label props into a
    # zero-arg closure placed at a fixed child slot.
    #
    # The header is wrapped in its OWN component (_TabHeader) so its label
    # children get their own fiber namespace. Otherwise the labels (an intrinsic
    # header Box shares the Tabs fiber) would key their child fibers by index
    # 0,2,4... against the SAME fiber as the body panels (index 1,2,3...), and a
    # label's use_clickable MouseSlot would collide with a panel's use_state
    # slot (AttributeError: 'MouseSlot' object has no attribute 'value').
    def make_header():
        def _header():
            parts: list[Any] = []
            for i, tab in enumerate(tabs):

                def make_label(i=i, tab=tab):
                    def _label():
                        return _TabLabel(
                            zone_id=f"{zone_prefix}:{i}",
                            label=tab["label"],
                            is_active=i == index,
                            active_color=active_color,
                            hover_color=hover_color,
                            muted_color=muted_color,
                            on_press=lambda i=i: select(i, via_click=True),
                        )

                    return _label

                parts.append(make_label())
                if i < len(tabs) - 1:
                    parts.append(Text(separator))
            return Box(*parts, flex_direction="row")

        return _header

    header = make_header()

    if not show_content:
        return Box(header)

    # Render ONLY the active panel, but keep its position in the child list
    # STABLE by index so the per-component fiber tree keys it by identity. Each
    # panel lives at its own fixed slot (panel i at child index i+1, after the
    # header); inactive slots render an empty placeholder that reserves the
    # position. This is why switching tabs does not hand one panel's hook state
    # to another: position == identity. (Only the active panel's component is
    # actually invoked, so hidden panels do not run hooks or timers.)
    body_slots: list[Any] = []
    for i, tab in enumerate(tabs):
        if i != index:
            body_slots.append(Box())  # placeholder holds slot i
            continue
        content = tab["content"]
        if content is None:
            body_slots.append(Text(""))
        else:
            # Element or component callable; the reconciler resolves callables
            # in their own fiber.
            body_slots.append(content)

    return Box(header, *body_slots, flex_direction="column", gap=1)
