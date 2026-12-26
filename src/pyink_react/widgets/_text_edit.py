"""Shared text-editing helpers for TextInput and TextArea.

Pure functions (no hooks, no rendering) so they stay unit-testable and both
widgets share one implementation of word motion, selection ranges, and
selection-aware edits. Offsets are flat indices into the full value string
(TextArea's value may contain ``\\n``).
"""

from __future__ import annotations


def _is_word_char(c: str) -> bool:
    return c.isalnum() or c == "_"


def word_left(value: str, pos: int) -> int:
    """Offset one word to the LEFT of ``pos`` (like ctrl+left)."""
    i = pos
    # Skip any run of non-word chars immediately to the left.
    while i > 0 and not _is_word_char(value[i - 1]):
        i -= 1
    # Then skip the word itself.
    while i > 0 and _is_word_char(value[i - 1]):
        i -= 1
    return i


def word_right(value: str, pos: int) -> int:
    """Offset one word to the RIGHT of ``pos`` (like ctrl+right)."""
    n = len(value)
    i = pos
    while i < n and not _is_word_char(value[i]):
        i += 1
    while i < n and _is_word_char(value[i]):
        i += 1
    return i


def selection_range(cursor: int, anchor: int | None) -> tuple[int, int] | None:
    """Return the (lo, hi) selected span, or None when nothing is selected."""
    if anchor is None or anchor == cursor:
        return None
    return (min(cursor, anchor), max(cursor, anchor))


def selected_text(value: str, cursor: int, anchor: int | None) -> str:
    span = selection_range(cursor, anchor)
    if span is None:
        return ""
    lo, hi = span
    return value[lo:hi]


def delete_selection(value: str, cursor: int, anchor: int | None) -> tuple[str, int]:
    """Remove the selected span. Returns (new_value, new_cursor).

    When there is no selection the value and cursor are returned unchanged.
    """
    span = selection_range(cursor, anchor)
    if span is None:
        return value, cursor
    lo, hi = span
    return value[:lo] + value[hi:], lo


def replace_selection(
    value: str, cursor: int, anchor: int | None, insert: str
) -> tuple[str, int]:
    """Replace the selected span (or insert at the cursor) with ``insert``.

    Returns (new_value, new_cursor) with the cursor placed after the inserted
    text.
    """
    span = selection_range(cursor, anchor)
    if span is None:
        return value[:cursor] + insert + value[cursor:], cursor + len(insert)
    lo, hi = span
    return value[:lo] + insert + value[hi:], lo + len(insert)
