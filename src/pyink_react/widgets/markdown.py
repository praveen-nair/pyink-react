"""Markdown: render a common subset of Markdown to terminal elements.

A presentational widget (no hooks, no new dependencies) that parses a Markdown
string and returns a column ``Box`` of styled ``Text``/``Box`` rows. It covers
the everyday subset:

    # / ## / ###      headings (colored, bold; h1 underlined)
    **bold**          inline bold
    *italic*          inline italic
    `code`            inline code (inverse)
    - item / * item   bullet lists
    1. item           numbered lists
    > quote           blockquote (dim italic, left bar)
    ```               fenced code block (boxed, dim)
    ---               horizontal rule

Usage::

    from pyink_react import Markdown

    Markdown("# Title\\n\\nSome **bold** and `code`.")
    Markdown(text, width=60, rule_char="─")

It is intentionally NOT a full CommonMark implementation: no tables, nested
lists, link syntax ``[text](url)``, or paragraph reflow. Unknown lines render
as plain paragraphs, so arbitrary text is always safe to pass.
"""

from __future__ import annotations

import re
from typing import Any

from ..components import Box, Text

__all__ = ["Markdown"]

# Syntax highlighting is factored into ``_highlight`` so Markdown and CodeBlock
# share one colorizer. Markdown keeps its original "strip all trailing blank
# lines" behavior by trimming further after the shared pass.
from ._highlight import _ANSI, highlight_lines


def _highlight_code(code: str, lang: str | None) -> list[str] | None:
    """Return ``code`` as ANSI-highlighted lines, or ``None`` (plain fallback).

    Delegates to the shared highlighter, then drops any remaining trailing blank
    lines so a fenced block never ends with empty rows.
    """
    out = highlight_lines(code, lang)
    if out is None:
        return None
    while out and _ANSI.sub("", out[-1]).strip() == "":
        out.pop()
    return out or None


# Inline spans: **bold**, *italic*, `code`. Ordered so ** is tried before *.
_INLINE = re.compile(
    r"(\*\*.+?\*\*)"   # bold
    r"|(\*.+?\*)"      # italic
    r"|(`[^`]+?`)"     # code
)

_HEADING_COLORS = {1: "magenta", 2: "cyan", 3: "green"}

_HEADING_RE = re.compile(r"(#{1,6})\s+(.*)")
_UL_RE = re.compile(r"[-*]\s+(.*)")
_OL_RE = re.compile(r"(\d+)\.\s+(.*)")
_HR_RE = re.compile(r"-{3,}|\*{3,}|_{3,}")


def _inline(text: str) -> list[Any]:
    """Split a line into styled ``Text`` children for bold/italic/code spans."""
    parts: list[Any] = []
    pos = 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            parts.append(Text(text[pos : m.start()]))
        token = m.group(0)
        if token.startswith("**"):
            parts.append(Text(token[2:-2], bold=True))
        elif token.startswith("*"):
            parts.append(Text(token[1:-1], italic=True))
        else:  # `code`
            parts.append(Text(f" {token[1:-1]} ", inverse=True))
        pos = m.end()
    if pos < len(text):
        parts.append(Text(text[pos:]))
    return parts or [Text(text)]


def Markdown(
    source: str,
    *,
    width: int = 60,
    highlight: bool = True,
    rule_char: str = "─",
    code_border_color: str = "bright_black",
    quote_bar_color: str = "yellow",
    bullet_color: str = "cyan",
) -> Any:
    """Parse ``source`` Markdown and return a column ``Box`` of styled rows.

    ``width`` sets the horizontal-rule length. ``highlight`` turns on syntax
    highlighting for fenced code blocks that carry a language tag (```` ```python ````,
    ```` ```json ````, etc.) via rich/Pygments; it degrades to plain dim text when
    highlighting is unavailable or the language is unknown. Colors for the
    code-block border, blockquote bar, and list bullets are configurable;
    heading colors follow a fixed magenta/cyan/green scheme for h1/h2/h3.
    """
    lines = source.splitlines()
    blocks: list[Any] = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        # fenced code block
        if stripped.startswith("```"):
            # Capture the language tag after the opening fence (```python, ```json).
            lang = stripped[3:].strip() or None
            code: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1  # skip closing fence (if present)
            highlighted = _highlight_code("\n".join(code), lang) if highlight else None
            if highlighted is not None:
                # Each highlighted line is a pre-ANSI'd string; wrap it in an
                # UNSTYLED Text so style_segment passes it through verbatim.
                rows = [Text(ln or " ") for ln in highlighted] or [Text(" ")]
            else:
                # Fallback: plain dim text (no language, highlighting off/failed).
                rows = [Text(c or " ", dim_color=True) for c in code] or [Text(" ")]
            blocks.append(
                Box(
                    *rows,
                    flex_direction="column",
                    border_style="round",
                    border_color=code_border_color,
                    padding_x=1,
                )
            )
            continue

        # blank line -> spacer
        if not stripped:
            blocks.append(Text(""))
            i += 1
            continue

        # horizontal rule
        if _HR_RE.fullmatch(stripped):
            blocks.append(Text(rule_char * max(1, width), dim_color=True))
            i += 1
            continue

        # heading (h1..h6; h4+ styled like h3)
        h = _HEADING_RE.match(stripped)
        if h:
            level = len(h.group(1))
            color = _HEADING_COLORS.get(level, "green")
            prefix = "" if level == 1 else ("  " if level >= 3 else " ")
            blocks.append(
                Text(
                    prefix,
                    Text(h.group(2), bold=True, color=color, underline=(level == 1)),
                )
            )
            i += 1
            continue

        # blockquote
        if stripped.startswith(">"):
            quote = stripped.lstrip(">").strip()
            blocks.append(
                Box(
                    Text("┃ ", color=quote_bar_color),
                    Text(*_inline(quote), italic=True, dim_color=True),
                    flex_direction="row",
                )
            )
            i += 1
            continue

        # unordered list
        ul = _UL_RE.match(stripped)
        if ul:
            blocks.append(
                Box(
                    Text("  • ", color=bullet_color),
                    Text(*_inline(ul.group(1))),
                    flex_direction="row",
                )
            )
            i += 1
            continue

        # ordered list
        ol = _OL_RE.match(stripped)
        if ol:
            blocks.append(
                Box(
                    Text(f"  {ol.group(1)}. ", color=bullet_color),
                    Text(*_inline(ol.group(2))),
                    flex_direction="row",
                )
            )
            i += 1
            continue

        # paragraph
        blocks.append(Text(*_inline(stripped)))
        i += 1

    return Box(*blocks, flex_direction="column")
