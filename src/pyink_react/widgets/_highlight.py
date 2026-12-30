"""Shared syntax-highlighting helper (pyink-react internal).

Both :func:`Markdown` (fenced code blocks) and :func:`CodeBlock` turn source
code into a list of ANSI-colored strings with this module. We use rich's
``Syntax`` (Pygments) purely as a string colorizer, then wrap each line in an
ordinary ``Text`` row so the code stays a first-class part of the layout. When
rich/Pygments is unavailable, the language is unknown, or styling is off (plain
/ snapshot mode), the highlighters return ``None`` and callers fall back to
plain text.
"""

from __future__ import annotations

import re

try:  # pragma: no cover - import guard
    from rich.console import Console as _RichConsole
    from rich.syntax import Syntax as _RichSyntax

    _HIGHLIGHT_AVAILABLE = True
except Exception:  # pragma: no cover - rich should always be present
    _HIGHLIGHT_AVAILABLE = False

# Strip ANSI escapes, matching the engine's stripper, so we can trim the
# trailing padding Syntax bakes INTO a styled span (spaces before the reset).
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _styling_on() -> bool:
    """Read the renderer's live styling flag (off in plain/snapshot mode).

    Imported lazily each call because ``set_styling_enabled`` mutates the module
    global in ``style`` at render time; a value captured at import would be stale.
    """
    from .. import style as _style

    return _style._STYLING_ENABLED


def _trim_trailing_pad(line: str) -> str:
    """Drop trailing spaces, even when they sit inside a trailing ANSI span.

    Syntax pads a line as ``<style>code    <reset>``; the spaces are visible
    columns that would inflate the layout. We split off any trailing run of
    escapes, rstrip the visible tail, and reattach the escapes.
    """
    m = re.search(r"((?:\x1b\[[0-9;?]*[A-Za-z])+)$", line)
    trailing_escapes = m.group(1) if m else ""
    body = line[: len(line) - len(trailing_escapes)]
    return body.rstrip(" ") + trailing_escapes


def highlight_lines(code: str, lang: str | None) -> list[str] | None:
    """Return ``code`` as a list of ANSI-highlighted lines, or ``None``.

    ``None`` means "do not highlight" (no language, highlighting disabled/off in
    plain mode, unavailable, or an error) and the caller falls back to plain
    rows. Trailing padding that Syntax adds inside each styled span is trimmed so
    the code block does not balloon to a fixed width. Unlike the Markdown path,
    blank trailing lines are preserved except for a single Syntax-added final
    empty line, so authored trailing blank lines in a standalone block survive.
    """
    if not (_HIGHLIGHT_AVAILABLE and lang and _styling_on()):
        return None
    try:
        import io

        console = _RichConsole(
            force_terminal=True,
            color_system="truecolor",
            width=10_000,
            file=io.StringIO(),
            legacy_windows=False,
        )
        syntax = _RichSyntax(
            code,
            lang,
            theme="ansi_dark",
            background_color="default",
            word_wrap=False,
            code_width=None,
        )
        console.print(syntax, end="", soft_wrap=True)
        rendered = console.file.getvalue()
    except Exception:  # unknown lexer, etc.
        return None
    out = [_trim_trailing_pad(line) for line in rendered.split("\n")]
    # Syntax appends exactly one trailing newline -> one empty final line; drop it.
    if out and _ANSI.sub("", out[-1]).strip() == "":
        out.pop()
    return out or None


__all__ = ["highlight_lines", "_ANSI"]
