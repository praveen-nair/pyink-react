"""Text wrapping and truncation, matching Ink's Text ``wrap`` modes."""

from __future__ import annotations

import textwrap


def wrap_text(raw: str, width: int | None, mode: str) -> list[str]:
    """Split ``raw`` into display lines under the given wrap mode.

    ``width`` is the available content width in columns, or None for unbounded
    (each explicit line stays whole).
    """
    # Explicit newlines always split first.
    source_lines = raw.split("\n")

    if width is None or width <= 0:
        return source_lines if source_lines != [""] else [""]

    out: list[str] = []
    for line in source_lines:
        if len(line) <= width:
            out.append(line)
            continue
        if mode == "wrap":
            wrapped = textwrap.wrap(
                line,
                width=width,
                break_long_words=True,
                break_on_hyphens=False,
                drop_whitespace=False,
            )
            out.extend(wrapped or [""])
        elif mode == "truncate" or mode == "truncate-end":
            out.append(_truncate_end(line, width))
        elif mode == "truncate-start":
            out.append(_truncate_start(line, width))
        elif mode == "truncate-middle":
            out.append(_truncate_middle(line, width))
        else:
            out.append(line[:width])
    return out


def _truncate_end(s: str, width: int) -> str:
    if width <= 1:
        return "…"[:width]
    return s[: width - 1] + "…"


def _truncate_start(s: str, width: int) -> str:
    if width <= 1:
        return "…"[:width]
    return "…" + s[-(width - 1):]


def _truncate_middle(s: str, width: int) -> str:
    if width <= 1:
        return "…"[:width]
    keep = width - 1
    left = keep // 2
    right = keep - left
    return s[:left] + "…" + (s[-right:] if right else "")
