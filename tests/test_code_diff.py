"""Tests for the CodeDiff unified-diff view.

CodeDiff is presentational (no hooks), so these drive it through
render_to_string and assert on stripped text, line structure, and (for color)
the raw ANSI output.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import CodeDiff
from pyink_react.style import strip_ansi


def _render(node, **kw):
    return strip_ansi(ink.render_to_string(node, **kw))


BEFORE = "line one\nline two\nline three\nline four\n"
AFTER = "line one\nline 2\nline three\nline four\nline five\n"


def test_exports():
    assert "CodeDiff" in ink.__all__
    assert hasattr(ink, "CodeDiff")


def test_before_after_produces_add_and_remove_lines():
    out = _render(lambda: CodeDiff(before=BEFORE, after=AFTER))
    assert "-line two" in out
    assert "+line 2" in out
    assert "+line five" in out
    assert "line three" in out  # context kept


def test_hunk_header_present():
    out = _render(lambda: CodeDiff(before=BEFORE, after=AFTER))
    assert "@@" in out


def test_file_headers_use_from_to():
    out = _render(lambda: CodeDiff(before=BEFORE, after=AFTER,
                                   from_file="old.py", to_file="new.py"))
    assert "--- old.py" in out
    assert "+++ new.py" in out


def test_raw_diff_string_is_rendered_verbatim():
    raw = "--- a/f.txt\n+++ b/f.txt\n@@ -1,3 +1,3 @@\n ctx\n-old\n+new\n ctx2\n"
    out = _render(lambda: CodeDiff(diff=raw))
    assert "-old" in out and "+new" in out and "ctx2" in out


def test_identical_inputs_show_no_changes():
    out = _render(lambda: CodeDiff(before="same\n", after="same\n"))
    assert "(no changes)" in out


def test_empty_raw_diff_shows_no_changes():
    out = _render(lambda: CodeDiff(diff=""))
    assert "(no changes)" in out


def test_line_numbers_old_only_for_removed_new_only_for_added():
    out = _render(lambda: CodeDiff(before=BEFORE, after=AFTER, line_numbers=True))
    lines = out.splitlines()
    removed = [ln for ln in lines if "-line two" in ln][0]
    added = [ln for ln in lines if "+line 2" in ln][0]
    context = [ln for ln in lines if "line three" in ln][0]
    # removed line: old number 2 present, no new number before it
    assert removed.split("-line two")[0].split() == ["2"]
    # added line: only the new number
    assert added.split("+line 2")[0].split() == ["2"]
    # context line: both old and new numbers
    assert context.split("line three")[0].split() == ["3", "3"]


def test_context_size_controls_surrounding_lines():
    # With n=0 context there should be no unchanged "line three" context row.
    out = _render(lambda: CodeDiff(before=BEFORE, after=AFTER, context=0))
    assert "line three" not in out
    assert "-line two" in out and "+line 2" in out


def test_border_wraps_in_a_frame():
    out = _render(lambda: CodeDiff(before="a\n", after="b\n", border=True))
    assert any(ch in out for ch in "\u256d\u2570\u2502\u2500")


def test_no_border_by_default():
    out = _render(lambda: CodeDiff(before="a\n", after="b\n"))
    assert not any(ch in out for ch in "\u256d\u2570")


def test_styled_emits_ansi_color():
    raw = ink.render_to_string(lambda: CodeDiff(before=BEFORE, after=AFTER), styled=True)
    assert "\x1b[" in raw


def test_addition_only_diff():
    out = _render(lambda: CodeDiff(before="a\n", after="a\nb\n"))
    assert "+b" in out
    # No content-removal rows: no line is a bare '-<text>' (the '---' file
    # header and '@@' hunk header do not count).
    body = [ln.strip() for ln in out.splitlines()]
    assert not any(
        ln.startswith("-") and not ln.startswith("---") for ln in body
    )


def test_removal_only_diff():
    out = _render(lambda: CodeDiff(before="a\nb\n", after="a\n"))
    assert "-b" in out
