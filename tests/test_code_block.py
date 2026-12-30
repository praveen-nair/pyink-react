"""Tests for the CodeBlock widget.

CodeBlock is presentational (no hooks): it renders source code with optional
syntax highlighting, a border, and line numbers. Content/structure is checked
through render_to_string (styling off -> plain text, stable to assert on), and
a live FakeTTY render confirms ANSI color actually appears when a language is
given.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import CodeBlock
from pyink_react.style import strip_ansi

PY = 'def hello(name):\n    return f"hi {name}"\n'


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _static(fn):
    return ink.render_to_string(fn)


# --- exports ---------------------------------------------------------------

def test_exported():
    assert hasattr(ink, "CodeBlock")
    assert "CodeBlock" in ink.__all__


# --- content ---------------------------------------------------------------

def test_renders_all_source_lines():
    out = _static(lambda: CodeBlock(PY, language="python"))
    assert "def hello(name):" in out
    assert 'return f"hi {name}"' in out


def test_default_has_border():
    out = _static(lambda: CodeBlock(PY, language="python"))
    # round border corners
    assert "╭" in out and "╯" in out


def test_border_false_is_bare():
    out = _static(lambda: CodeBlock(PY, language="python", border=False))
    assert "╭" not in out and "╮" not in out
    assert "def hello(name):" in out


def test_line_numbers_prefix_rows():
    out = _static(lambda: CodeBlock(PY, language="python", line_numbers=True))
    lines = [ln for ln in out.splitlines() if "hello" in ln or "return" in ln]
    assert any(ln.lstrip("│ ").startswith("1 ") for ln in lines)
    assert any(ln.lstrip("│ ").startswith("2 ") for ln in lines)


def test_line_numbers_right_aligned_for_multidigit():
    code = "\n".join(f"line{i}" for i in range(1, 13))  # 12 lines -> width 2
    out = _static(lambda: CodeBlock(code, language=None, line_numbers=True))
    # single-digit numbers are right-padded to width 2: " 1 line1"
    assert any(" 1 line1" in ln for ln in out.splitlines())
    assert any("12 line12" in ln for ln in out.splitlines())


def test_multiline_json_preserves_structure():
    code = '{\n  "a": 1,\n  "b": 2\n}'
    out = _static(lambda: CodeBlock(code, language="json"))
    for tok in ("{", '"a": 1', '"b": 2', "}"):
        assert tok in out


# --- fallbacks / safety ----------------------------------------------------

def test_no_language_renders_plain():
    out = _static(lambda: CodeBlock(PY))
    assert "def hello(name):" in out  # still renders, just no color


def test_unknown_language_does_not_crash():
    out = _static(lambda: CodeBlock("x = 1", language="definitely-not-a-lexer"))
    assert "x = 1" in out


def test_empty_code_is_safe():
    out = _static(lambda: CodeBlock("", language="python"))
    assert isinstance(out, str)
    assert "╭" in out  # still draws a (tiny) box


def test_trailing_newline_does_not_add_blank_row():
    # "a\nb\n" is two logical lines, not three.
    out = _static(lambda: CodeBlock("a\nb\n", language=None, line_numbers=True))
    nums = [ln for ln in out.splitlines() if ("1 a" in ln or "2 b" in ln or "3 " in ln)]
    assert any("1 a" in ln for ln in nums)
    assert any("2 b" in ln for ln in nums)
    assert not any(ln.lstrip("│ ").startswith("3 ") for ln in out.splitlines())


# --- live highlighting -----------------------------------------------------

def test_live_render_emits_ansi_color():
    inst = ink.render(lambda: CodeBlock(PY, language="python"), output=FakeTTY())
    loop = inst.unmount.__self__
    frame = loop._last_frame
    # color codes present, and stripping them recovers the source text
    assert "\x1b[" in frame
    assert "def hello(name):" in strip_ansi(frame)
    inst.unmount()


def test_highlight_false_forces_plain_live():
    inst = ink.render(
        lambda: CodeBlock(PY, language="python", highlight=False, border=False),
        output=FakeTTY(),
    )
    loop = inst.unmount.__self__
    assert "def hello(name):" in strip_ansi(loop._last_frame)
    inst.unmount()
