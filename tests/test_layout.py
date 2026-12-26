"""M0 snapshot tests for static layout via render_to_string."""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Newline, Text


def test_plain_text():
    assert ink.render_to_string(Text("hello")) == "hello"


def test_text_concatenates_children():
    assert ink.render_to_string(Text("a", "b", "c")) == "abc"


def test_column_stacks_vertically():
    out = ink.render_to_string(
        Box(Text("one"), Text("two"), flex_direction="column")
    )
    assert out == "one\ntwo"


def test_row_joins_horizontally_with_gap():
    out = ink.render_to_string(
        Box(Text("a"), Text("b"), flex_direction="row", gap=1)
    )
    assert out == "a b"


def test_column_gap_rows_span_full_width():
    """Gap rows in a column must be padded to the content width, so a border
    wraps them at full width (not the narrow `│  │` regression)."""
    from pyink_react.style import strip_ansi

    out = ink.render_to_string(
        Box(
            Text("a long-ish header"),
            Text("short"),
            flex_direction="column",
            gap=1,
            border_style="round",
            padding=1,
        )
    )
    widths = {len(strip_ansi(ln)) for ln in out.splitlines()}
    assert len(widths) == 1, f"uneven line widths: {widths}\n{out}"


def test_column_pads_to_widest_child():
    out = ink.render_to_string(
        Box(Text("short"), Text("longer line"), flex_direction="column")
    )
    lines = out.split("\n")
    assert lines[0] == "short".ljust(len("longer line"))
    assert lines[1] == "longer line"


def test_padding_adds_space():
    out = ink.render_to_string(Box(Text("x"), padding=1))
    lines = out.split("\n")
    assert len(lines) == 3  # top pad, content, bottom pad
    assert lines[0] == "   "  # 1 left + 1 content + 1 right
    assert lines[1] == " x "
    assert lines[2] == "   "


def test_border_round_wraps_content():
    out = ink.render_to_string(Box(Text("hi"), border_style="round"))
    lines = out.split("\n")
    assert lines[0] == "╭──╮"
    assert lines[1] == "│hi│"
    assert lines[2] == "╰──╯"


def test_border_with_padding():
    out = ink.render_to_string(Box(Text("hi"), border_style="single", padding_x=1))
    lines = out.split("\n")
    assert lines[0] == "┌────┐"
    assert lines[1] == "│ hi │"
    assert lines[2] == "└────┘"


def test_fixed_width_pads():
    out = ink.render_to_string(Box(Text("hi"), width=6))
    assert out == "hi    "


def test_newline_component():
    out = ink.render_to_string(Box(Text("a"), Newline(), Text("b"), flex_direction="column"))
    # The blank line is padded to the column's content width (1 col here).
    assert out == "a\n \nb"
    # Line count is what matters: one blank row between the two texts.
    assert [line.strip() for line in out.split("\n")] == ["a", "", "b"]


def test_wrap_breaks_long_text():
    out = ink.render_to_string(Text("one two three four"), width=8)
    lines = out.split("\n")
    assert all(len(line) <= 8 for line in lines)
    assert "one" in lines[0]


def test_truncate_end():
    out = ink.render_to_string(Text("abcdefghij", wrap="truncate-end"), width=5)
    assert out == "abcd…"


def test_nested_boxes():
    inner = Box(Text("x"), border_style="single")
    out = ink.render_to_string(Box(inner, padding=1))
    lines = out.split("\n")
    # inner box is 3x3; padding adds a 1-cell frame -> 5 wide, 5 tall
    assert len(lines) == 5
    assert all(len(line) == 5 for line in lines)


def test_display_none_hides():
    out = ink.render_to_string(
        Box(Text("visible"), Box(Text("hidden"), display="none"), flex_direction="column")
    )
    assert out == "visible"


def test_component_callable_root():
    def App():
        return Text("from component")

    assert ink.render_to_string(App) == "from component"


def test_component_with_props():
    def Greeting(name="world"):
        return Text(f"hello {name}")

    assert ink.render_to_string(Greeting, name="ink") == "hello ink"


def _strip(s: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)


def test_align_items_stretch_fills_bordered_child_to_box_width():
    # A column box with a fixed width and align_items="stretch" lays a bordered
    # child out at the box's content width, so the child border closes on the
    # right (outer width == box width).
    out = _strip(
        ink.render_to_string(
            Box(
                Box(Text("inner"), border_style="round"),
                flex_direction="column",
                width=20,
                align_items="stretch",
            )
        )
    )
    lines = out.splitlines()
    assert all(len(ln) == 20 for ln in lines)  # every line spans the box width
    assert lines[0].startswith("╭") and lines[0].endswith("╮")
    assert lines[-1].startswith("╰") and lines[-1].endswith("╯")


def test_align_items_flex_start_does_not_stretch_child():
    # The default (flex-start) leaves the child at its natural width.
    out = _strip(
        ink.render_to_string(
            Box(
                Box(Text("x"), border_style="round"),
                flex_direction="column",
                width=20,
                align_items="flex-start",
            )
        )
    )
    top = out.splitlines()[0]
    # child border is only ~3 wide, then blanks to the box width
    assert top.startswith("╭─╮")


def test_align_self_opts_child_out_of_stretch():
    out = _strip(
        ink.render_to_string(
            Box(
                Box(Text("x"), border_style="round", align_self="flex-start"),
                flex_direction="column",
                width=20,
                align_items="stretch",
            )
        )
    )
    assert out.splitlines()[0].startswith("╭─╮")


def test_stretch_does_not_override_explicit_child_width():
    out = _strip(
        ink.render_to_string(
            Box(
                Box(Text("x"), border_style="round", width=8),
                flex_direction="column",
                width=20,
                align_items="stretch",
            )
        )
    )
    top = out.splitlines()[0]
    # explicit width=8 content -> outer 10 (border adds 2), not 20
    assert top.startswith("╭" + "─" * 8 + "╮")
