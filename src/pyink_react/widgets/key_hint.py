"""KeyHint: a compact keyboard-shortcut hint bar, like the footer help in many TUIs.

Give it a list of hints; each renders as a styled key cap followed by its label,
and the hints are laid out in a row (or a column) with a separator between them:

    KeyHint([
        ("up/down", "Move"),
        ("enter", "Select"),
        ("q", "Quit"),
    ])

    ->  up/down Move   enter Select   q Quit

Each hint may be a ``(keys, label)`` tuple or a ``{"keys", "label"}`` dict; a
bare string is treated as a key with no label. ``keys`` is shown verbatim, so
pass whatever glyphs you like (``"\u2191/\u2193"``, ``"^C"``, ``"PgUp"``).

Pure presentational -- no hooks, no state -- so it renders the same in a live
app or in ``render_to_string``. Style the caps with ``key_color`` /
``key_background`` / ``key_bold``, the labels with ``label_color`` /
``label_dim``, and the gap between hints with ``separator`` / ``separator_color``.
Set ``direction="column"`` to stack the hints vertically (one per line).
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text


def _normalize(hint: Any) -> tuple[str, str]:
    """Return ``(keys, label)`` for a tuple, dict, or bare-string hint."""
    if isinstance(hint, dict):
        return str(hint.get("keys", "")), str(hint.get("label", ""))
    if isinstance(hint, (tuple, list)):
        keys = str(hint[0]) if len(hint) > 0 else ""
        label = str(hint[1]) if len(hint) > 1 else ""
        return keys, label
    return str(hint), ""


def KeyHint(
    hints: list[Any],
    *,
    key_color: str | None = "black",
    key_background: str | None = "cyan",
    key_bold: bool = True,
    label_color: str | None = None,
    label_dim: bool = True,
    separator: str = "   ",
    separator_color: str | None = "bright_black",
    direction: str = "row",
) -> Any:
    """Return a row (or column) of styled key/label hints.

    ``hints`` is a list of ``(keys, label)`` tuples, ``{"keys","label"}`` dicts,
    or bare key strings. Caps are drawn with ``key_color`` on ``key_background``
    (set ``key_background=None`` for a plain, un-filled cap); labels use
    ``label_color`` and are dimmed when ``label_dim``. In row layout the hints
    are joined by ``separator``; in column layout each hint is its own line.
    """
    hints = hints or []
    column = direction == "column"

    def render_hint(keys: str, label: str) -> Any:
        cap = Text(
            f" {keys} " if key_background else keys,
            color=key_color,
            background_color=key_background,
            bold=key_bold,
        )
        if not label:
            return cap
        # one space between the cap and its label
        return Box(
            cap,
            Text(f" {label}", color=label_color, dim_color=label_dim),
            flex_direction="row",
        )

    parts: list[Any] = []
    for i, hint in enumerate(hints):
        keys, label = _normalize(hint)
        if not keys and not label:
            continue
        if parts and not column:
            parts.append(Text(separator, color=separator_color))
        parts.append(render_hint(keys, label))

    if not parts:
        return Text("")

    return Box(*parts, flex_direction="column" if column else "row")
