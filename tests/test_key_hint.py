"""Tests for the KeyHint shortcut bar.

KeyHint is purely presentational (no hooks), so these drive it through
render_to_string and assert on the stripped text and layout.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import KeyHint
from pyink_react.style import strip_ansi


def _render(node, **kw):
    return strip_ansi(ink.render_to_string(node, **kw))


def test_exports():
    assert "KeyHint" in ink.__all__
    assert hasattr(ink, "KeyHint")


def test_tuple_hints_render_keys_and_labels():
    out = _render(lambda: KeyHint([("up/down", "Move"), ("enter", "Select")]))
    for token in ("up/down", "Move", "enter", "Select"):
        assert token in out


def test_dict_hints():
    out = _render(lambda: KeyHint([{"keys": "^C", "label": "Cancel"}]))
    assert "^C" in out and "Cancel" in out


def test_bare_string_hint_is_key_only():
    out = _render(lambda: KeyHint(["PgUp"]))
    assert "PgUp" in out


def test_row_layout_is_single_line():
    out = _render(lambda: KeyHint([("a", "Add"), ("d", "Del")]))
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 1
    assert "Add" in lines[0] and "Del" in lines[0]


def test_column_layout_is_one_line_per_hint():
    out = _render(lambda: KeyHint([("a", "Add"), ("d", "Del")], direction="column"))
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 2
    assert "Add" in lines[0] and "Del" in lines[1]


def test_separator_appears_between_row_hints():
    out = _render(lambda: KeyHint([("a", "A"), ("b", "B")], separator=" | "))
    assert "|" in out


def test_separator_not_in_column_layout():
    out = _render(
        lambda: KeyHint([("a", "A"), ("b", "B")], separator=" | ", direction="column")
    )
    assert "|" not in out


def test_plain_cap_has_no_background_padding():
    # With key_background=None the cap is the bare key, no surrounding spaces.
    out = _render(lambda: KeyHint([("q", "Quit")], key_background=None))
    assert out.strip() == "q Quit"


def test_filled_cap_pads_the_key():
    # Default background cap surrounds the key with a space on each side.
    out = _render(lambda: KeyHint([("q", "Quit")]))
    assert " q  Quit" in out or "q  Quit" in out  # cap pad + label gap


def test_empty_list_renders_nothing():
    out = _render(lambda: KeyHint([]))
    assert out.strip() == ""


def test_blank_hints_are_skipped():
    out = _render(lambda: KeyHint([("", ""), ("q", "Quit")]))
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 1
    assert "Quit" in out


def test_key_only_hint_has_no_trailing_label():
    out = _render(lambda: KeyHint([("tab", "")]))
    assert "tab" in out


def test_styled_emits_ansi():
    raw = ink.render_to_string(lambda: KeyHint([("q", "Quit")]), styled=True)
    assert "\x1b[" in raw
