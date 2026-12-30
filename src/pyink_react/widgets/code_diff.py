"""CodeDiff: a colored unified-diff view (pyink-react).

Renders a diff the way ``git diff`` does in a terminal: added lines in green
with a ``+`` gutter, removed lines in red with a ``-`` gutter, context lines
dim, and ``@@`` hunk headers in cyan. It is presentational (no hooks, no new
dependencies) so it renders the same in a live app or under ``render_to_string``.

Two ways to feed it:

    # 1. Give it the two texts and let it compute the diff.
    CodeDiff(before=old_source, after=new_source, from_file="a.py", to_file="b.py")

    # 2. Give it a ready-made unified-diff string (e.g. from `git diff`).
    CodeDiff(diff=patch_text)

Options: ``line_numbers=True`` adds an old/new line-number gutter (blank on the
side a line does not exist in), ``context`` sets the unified-diff context size
when diffing from ``before``/``after``, and ``border`` wraps the view in a frame.
Colors are overridable (``add_color`` / ``remove_color`` / ``context_color`` /
``header_color``).
"""

from __future__ import annotations

import difflib
from typing import Any

from ..components import Box, Text

__all__ = ["CodeDiff"]


def _split(text: str) -> list[str]:
    if text.endswith("\n"):
        text = text[:-1]
    return text.split("\n") if text else []


def _classify(line: str) -> str:
    """Return a diff line's kind from its leading marker."""
    if line.startswith("@@"):
        return "hunk"
    if line.startswith("+++") or line.startswith("---"):
        return "file"
    if line.startswith("+"):
        return "add"
    if line.startswith("-"):
        return "remove"
    if line.startswith("\\"):  # "\ No newline at end of file"
        return "meta"
    return "context"


def _parse_hunk_header(line: str) -> tuple[int, int] | None:
    """Parse ``@@ -a,b +c,d @@`` -> starting (old_line, new_line), or None."""
    try:
        body = line.split("@@")[1].strip()  # "-a,b +c,d"
        old_part, new_part = [p for p in body.split() if p]
        old_start = int(old_part[1:].split(",")[0])
        new_start = int(new_part[1:].split(",")[0])
        return old_start, new_start
    except Exception:
        return None


def CodeDiff(
    *,
    before: str | None = None,
    after: str | None = None,
    diff: str | None = None,
    from_file: str = "a",
    to_file: str = "b",
    context: int = 3,
    line_numbers: bool = False,
    border: bool = False,
    border_style: str = "round",
    border_color: str | None = "bright_black",
    add_color: str | None = "green",
    remove_color: str | None = "red",
    context_color: str | None = None,
    header_color: str | None = "cyan",
    number_color: str | None = "bright_black",
) -> Any:
    """Return a colored unified-diff view.

    Provide either ``diff`` (a ready-made unified-diff string) or both
    ``before`` and ``after`` (diffed here with ``difflib.unified_diff`` at
    ``context`` lines of context). ``line_numbers=True`` prefixes each row with
    an old/new line-number gutter. See the module docstring for the color props.
    """
    if diff is None:
        before_lines = _split(before or "")
        after_lines = _split(after or "")
        diff_lines = list(
            difflib.unified_diff(
                before_lines,
                after_lines,
                fromfile=from_file,
                tofile=to_file,
                lineterm="",
                n=context,
            )
        )
    else:
        diff_lines = _split(diff)

    # Walk the lines, tracking old/new line counters so a line-number gutter can
    # show the right side's number (blank where a line does not exist there).
    old_no = new_no = 0
    rows: list[Any] = []

    gutter_w = 0
    if line_numbers:
        # Width the gutter to the largest line number that will appear.
        max_old = len(_split(before or "")) if diff is None else 0
        max_new = len(_split(after or "")) if diff is None else 0
        # When fed a raw diff, fall back to scanning hunk headers for a width.
        if diff is not None:
            for ln in diff_lines:
                if _classify(ln) == "hunk":
                    h = _parse_hunk_header(ln)
                    if h:
                        max_old = max(max_old, h[0])
                        max_new = max(max_new, h[1])
        gutter_w = max(2, len(str(max(max_old, max_new, 1))))

    for line in diff_lines:
        kind = _classify(line)

        if kind == "hunk":
            parsed = _parse_hunk_header(line)
            if parsed:
                old_no, new_no = parsed
            color = header_color
        elif kind == "file":
            color = header_color
        elif kind == "add":
            color = add_color
        elif kind == "remove":
            color = remove_color
        elif kind == "meta":
            color = context_color
        else:
            color = context_color

        if line_numbers and kind in ("add", "remove", "context"):
            if kind == "add":
                left = ""
                right = str(new_no)
                new_no += 1
            elif kind == "remove":
                left = str(old_no)
                right = ""
                old_no += 1
            else:  # context advances both sides
                left = str(old_no)
                right = str(new_no)
                old_no += 1
                new_no += 1
            gutter = f"{left:>{gutter_w}} {right:>{gutter_w}} "
            rows.append(
                Box(
                    Text(gutter, color=number_color),
                    Text(line, color=color, dim_color=(kind == "context" and context_color is None)),
                    flex_direction="row",
                )
            )
        else:
            dim = kind in ("context", "meta") and context_color is None
            rows.append(Text(line, color=color, dim_color=dim))

    if not rows:
        rows.append(Text("(no changes)", dim_color=True))

    body = Box(*rows, flex_direction="column")

    if border:
        return Box(body, border_style=border_style, border_color=border_color,
                   padding_x=1)
    return body
