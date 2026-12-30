"""Tests for the Markdown widget.

Markdown is presentational (no hooks), so each case renders it with
``render_to_string`` and asserts on the plain (ANSI-stripped) text.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Markdown, render_to_string
from pyink_react.style import strip_ansi


def _plain(source: str, **kw) -> str:
    return strip_ansi(render_to_string(lambda: Markdown(source, **kw), width=80))


def test_exported_from_top_level():
    assert hasattr(ink, "Markdown")
    assert "Markdown" in ink.__all__


def test_heading_text_present():
    out = _plain("# Title")
    assert "Title" in out


def test_paragraph_text_present():
    out = _plain("just a plain paragraph")
    assert "just a plain paragraph" in out


def test_inline_bold_italic_strip_markers():
    # The ** / * markers should be consumed, leaving the inner text.
    out = _plain("some **bold** and *italic* words")
    assert "bold" in out
    assert "italic" in out
    assert "**" not in out
    assert "*italic*" not in out


def test_inline_code_strips_backticks():
    out = _plain("call `use_state` now")
    assert "use_state" in out
    assert "`" not in out


def test_unordered_list_bullets():
    out = _plain("- one\n- two")
    assert "one" in out
    assert "two" in out
    assert "•" in out  # bullet glyph


def test_ordered_list_numbers():
    out = _plain("1. first\n2. second")
    assert "1." in out
    assert "2." in out
    assert "first" in out
    assert "second" in out


def test_blockquote_bar():
    out = _plain("> a quoted line")
    assert "a quoted line" in out
    assert "┃" in out  # quote bar


def test_fenced_code_block_content_and_border():
    out = _plain("```\nx = 1\ny = 2\n```")
    assert "x = 1" in out
    assert "y = 2" in out
    # fenced blocks are boxed with a round border
    assert "╭" in out or "│" in out


def test_horizontal_rule_uses_rule_char_and_width():
    out = _plain("---", width=12, rule_char="=")
    assert "=" * 12 in out


def test_empty_source_is_safe():
    # Must not raise and must render to an empty-ish frame.
    out = _plain("")
    assert isinstance(out, str)


def test_unknown_syntax_falls_back_to_paragraph():
    # A table row is not supported; it should render as plain text, not crash.
    out = _plain("| a | b |")
    assert "a" in out and "b" in out


# --------------------------------------------------------------------------
# Syntax highlighting of fenced code blocks (```python, ```json, ...)
# --------------------------------------------------------------------------

_PY_DOC = "```python\ndef greet(name):\n    return name\n```"
_JSON_DOC = '```json\n{"a": 1, "b": [2, 3]}\n```'


def test_highlighted_styled_output_has_ansi():
    # In STYLED mode, a language-tagged block should carry ANSI color escapes.
    styled = render_to_string(lambda: Markdown(_PY_DOC), styled=True)
    assert "\x1b[" in styled
    assert "greet" in strip_ansi(styled)


def test_highlighted_plain_output_is_clean_and_keeps_content():
    # In PLAIN mode no ANSI must leak, and the code text must survive.
    out = _plain(_PY_DOC)
    assert "\x1b" not in out
    assert "def greet(name):" in out
    assert "return name" in out


def test_json_block_content_preserved():
    out = _plain(_JSON_DOC)
    assert '"a": 1' in out
    assert "[2, 3]" in out


def test_highlight_false_still_renders_code():
    out = strip_ansi(render_to_string(lambda: Markdown(_PY_DOC, highlight=False), width=80))
    assert "def greet(name):" in out


def test_unknown_language_falls_back_without_error():
    doc = "```wat\nsome ::: weird\n```"
    styled = render_to_string(lambda: Markdown(doc), styled=True)
    assert "weird" in strip_ansi(styled)


def test_untagged_fence_is_not_highlighted():
    # No language after the fence -> plain dim text, never ANSI in plain mode.
    out = _plain("```\nraw text here\n```")
    assert "raw text here" in out
    assert "\x1b" not in out


def test_highlight_code_helper_styled_vs_plain():
    # Directly exercise the helper: ON when styling enabled, None when disabled.
    from pyink_react import style as _style
    from pyink_react.widgets.markdown import _highlight_code

    prev = _style._STYLING_ENABLED
    try:
        _style.set_styling_enabled(True)
        lines = _highlight_code("x = 1", "python")
        assert lines is not None
        assert any("x" in line for line in lines)

        _style.set_styling_enabled(False)
        assert _highlight_code("x = 1", "python") is None  # off in plain mode

        _style.set_styling_enabled(True)
        assert _highlight_code("x = 1", None) is None  # no language
    finally:
        _style.set_styling_enabled(prev)


def test_highlighted_code_block_not_absurdly_wide():
    # Regression: Syntax pads lines to a fixed width; we trim it so the box
    # tracks visible content, not hundreds of trailing spaces.
    out = _plain(_PY_DOC, width=40)
    widest = max((len(line) for line in out.splitlines()), default=0)
    assert widest < 120


def test_styled_code_block_box_sized_by_visible_width():
    # Regression (engine): a code block carries ANSI escapes; the layout must
    # measure it by VISIBLE width, not raw byte length, or the box balloons.
    styled = render_to_string(lambda: Markdown(_PY_DOC, width=50), styled=True)
    widest_visible = max(
        (len(strip_ansi(line)) for line in styled.splitlines()), default=0
    )
    # 'def greet(name):' is ~16 cols; box + border + padding stays well under 60.
    assert widest_visible < 60
