"""CodeBlock: a standalone syntax-highlighted code block (pyink-react).

A presentational widget (no hooks, no new dependencies) that renders a chunk of
source code with syntax highlighting, optionally boxed and with line numbers. It
shares its highlighter with :func:`Markdown` (rich/Pygments as a string
colorizer), so a ``language`` tag colors the code and anything unknown or
unavailable degrades gracefully to plain dim text.

Usage::

    from pyink_react import CodeBlock

    CodeBlock(
        "def hello(name):\\n    return f'hi {name}'",
        language="python",
        line_numbers=True,
    )

``language`` is a Pygments lexer name (``python``, ``json``, ``bash``, ``rust``,
...). Pass ``border=False`` for a bare block with no frame, ``line_numbers=True``
to prefix each line with a dim right-aligned number, and ``highlight=False`` to
force plain text. It is purely presentational, so it renders the same inside a
live app or under ``render_to_string``.
"""

from __future__ import annotations

from typing import Any

from ..components import Box, Text
from ._highlight import highlight_lines

__all__ = ["CodeBlock"]


def _as_lines(code: str) -> list[str]:
    # Drop a single trailing newline (common in file reads) but keep interior
    # blanks so the block matches the source.
    if code.endswith("\n"):
        code = code[:-1]
    return code.split("\n")


def CodeBlock(
    code: str,
    *,
    language: str | None = None,
    line_numbers: bool = False,
    highlight: bool = True,
    border: bool = True,
    border_style: str = "round",
    border_color: str = "bright_black",
    number_color: str = "bright_black",
) -> Any:
    """Render ``code`` as a syntax-highlighted block. Returns a ``Box``.

    ``language`` is a Pygments lexer name; when set (and ``highlight`` is True)
    the code is colorized, otherwise it falls back to plain dim text. Set
    ``line_numbers=True`` to prefix each row with a dim, right-aligned line
    number. ``border`` wraps the block in a frame (``border_style`` /
    ``border_color``); pass ``border=False`` for a bare block. Line numbers use
    ``number_color``.
    """
    plain_lines = _as_lines(code)

    highlighted = highlight_lines(code.rstrip("\n"), language) if highlight else None
    if highlighted is not None:
        # Keep the highlighted/plain line counts aligned for numbering: pad or
        # trim the highlighted list to the plain line count.
        if len(highlighted) < len(plain_lines):
            highlighted = highlighted + [""] * (len(plain_lines) - len(highlighted))
        elif len(highlighted) > len(plain_lines):
            highlighted = highlighted[: len(plain_lines)]
        body_cells = [Text(ln or " ") for ln in highlighted]
    else:
        body_cells = [Text(ln or " ", dim_color=True) for ln in plain_lines]

    if line_numbers:
        width = len(str(len(plain_lines)))
        rows: list[Any] = []
        for n, cell in enumerate(body_cells, start=1):
            gutter = Text(f"{n:>{width}} ", color=number_color, dim_color=True)
            rows.append(Box(gutter, cell, flex_direction="row"))
    else:
        rows = body_cells

    if not rows:
        rows = [Text(" ")]

    box_kw: dict[str, Any] = {"flex_direction": "column", "padding_x": 1}
    if border:
        box_kw["border_style"] = border_style
        box_kw["border_color"] = border_color
    return Box(*rows, **box_kw)
