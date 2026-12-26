"""PasswordInput: a masked single-line field (ink-text-input ``mask`` preset).

A thin convenience wrapper over :func:`TextInput` that masks every character,
so the typed value never appears on screen. The parent still owns the real
value via ``on_change`` — only the on-screen rendering is masked.

    value, set_value = use_state("")
    PasswordInput(value=value, on_change=set_value, on_submit=login)

Pass a different single character to change the mask glyph (default ``"*"``).
Note: an empty ``mask`` would reveal the value (TextInput treats ``""`` as "no
mask"), so keep ``mask`` non-empty to stay masked.
"""

from __future__ import annotations

from typing import Callable

from .text_input import TextInput


def PasswordInput(
    *,
    value: str = "",
    on_change: Callable[[str], None] | None = None,
    on_submit: Callable[[str], None] | None = None,
    placeholder: str = "",
    focus: bool = True,
    mask: str = "*",
    show_cursor: bool = True,
):
    """A masked text field. Identical to TextInput but ``mask`` defaults to ``*``."""
    return TextInput(
        value=value,
        on_change=on_change,
        on_submit=on_submit,
        placeholder=placeholder,
        focus=focus,
        mask=mask,
        show_cursor=show_cursor,
    )
