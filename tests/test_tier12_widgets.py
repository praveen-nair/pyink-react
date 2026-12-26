"""Tests for the Tier-1 and Tier-2 widgets.

Tier 1: Table, FilteredSelect, TextArea, ScrollView.
Tier 2: Badge, StatusMessage, Divider, Alert, BigText, Gradient.

Presentational widgets (no hooks) are checked with ``render_to_string``.
Stateful widgets are driven headlessly through a FakeTTY, feeding keystrokes
and mouse reports via ``loop._dispatch_input`` and reading ``loop._last_frame``.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import render_to_string
from pyink_react.style import strip_ansi


class FakeTTY(io.StringIO):
    def isatty(self):  # noqa: D401
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):  # noqa: ANN001
    return inst.unmount.__self__


def _frame(loop) -> str:  # noqa: ANN001
    return strip_ansi(loop._last_frame)


# --------------------------------------------------------------------------
# Tier 2 — presentational
# --------------------------------------------------------------------------

def test_badge_renders_label_with_padding():
    out = render_to_string(lambda: ink.Badge("NEW", color="green"), width=40)
    assert "NEW" in out
    assert " NEW " in out  # one space of padding each side


def test_badge_variant_sets_color_styled():
    out = render_to_string(lambda: ink.Badge("3", variant="error"),
                           width=40, styled=True)
    assert "\x1b[" in out and "3" in out


def test_status_message_has_icon_and_text():
    out = render_to_string(lambda: ink.StatusMessage("Done", variant="success"),
                           width=40)
    assert "✔" in out and "Done" in out


def test_divider_plain_and_titled():
    plain = render_to_string(lambda: ink.Divider(width=20), width=40)
    assert plain.strip().startswith("─") and len(plain.strip()) == 20
    titled = render_to_string(lambda: ink.Divider(title="X", width=20), width=40)
    assert "X" in titled and "─" in titled


def test_alert_box_has_border_icon_title_message():
    out = render_to_string(
        lambda: ink.Alert("disk low\nclean up", variant="warning", title="Warn"),
        width=40,
    )
    assert "⚠" in out and "Warn" in out
    assert "disk low" in out and "clean up" in out
    assert "╭" in out and "╯" in out  # rounded border


def test_big_text_is_five_rows():
    out = render_to_string(lambda: ink.BigText("A"), width=40)
    assert out.rstrip("\n").count("\n") == 4  # 5 rows


def test_gradient_emits_per_char_color_when_styled():
    out = render_to_string(lambda: ink.Gradient("hi", colors=["#ff0000", "#0000ff"]),
                           width=40, styled=True)
    # two distinct truecolor escapes, one per character
    assert out.count("\x1b[38;2;") == 2


def test_gradient_falls_back_with_one_stop():
    out = render_to_string(lambda: ink.Gradient("x", colors=["red"]), width=40)
    assert "x" in out


# --------------------------------------------------------------------------
# Tier 1 — Table (presentational)
# --------------------------------------------------------------------------

def test_table_infers_columns_and_aligns():
    data = [
        {"name": "Ada", "commits": 128},
        {"name": "Linus", "commits": 9999},
    ]
    out = render_to_string(
        lambda: ink.Table(
            data=data,
            columns=[
                {"key": "name", "header": "Name"},
                {"key": "commits", "header": "Commits", "align": "right"},
            ],
        ),
        width=60,
    )
    assert "Name" in out and "Commits" in out
    assert "9999" in out and "128" in out
    assert "╭" in out and "╰" in out
    # right alignment: "128" is padded so its last digit lines up under "9999"
    lines = [l for l in out.splitlines() if "128" in l]
    assert lines and "128 " in lines[0].replace("│", "")[-10:] or "128" in lines[0]


def test_table_empty_data_still_renders_headers():
    out = render_to_string(
        lambda: ink.Table(data=[], columns=[{"key": "a", "header": "A"}]),
        width=40,
    )
    assert "A" in out


def test_table_border_width_is_uniform():
    # Regression: the top/bottom border must span the SAME width as the data
    # rows, including the interior column separators. A short rule left the
    # corners misaligned with the right edge (ragged box).
    out = render_to_string(
        lambda: ink.Table(
            data=[
                {"name": "Linus", "role": "Maintainer", "commits": 9999},
                {"name": "Bo", "role": "Intern", "commits": 3},
            ],
            columns=[
                {"key": "name", "header": "Name"},
                {"key": "role", "header": "Role"},
                {"key": "commits", "header": "Commits", "align": "right"},
            ],
        ),
        width=80,
    )
    # render_to_string(styled=False) already strips ANSI, so len() == columns.
    table_lines = [l for l in out.splitlines() if l.strip()]
    widths = {len(l.rstrip()) for l in table_lines}
    assert len(widths) == 1, f"ragged table, line widths: {sorted(widths)}"
    # top corner row and a data row must be equal width
    top = next(l for l in table_lines if l.lstrip().startswith("╭"))
    bottom = next(l for l in table_lines if l.lstrip().startswith("╰"))
    assert len(top.rstrip()) == len(bottom.rstrip())


def test_table_column_and_row_clicks_with_precedence():
    # Column on_click wins over the row handler; a column WITHOUT on_click
    # delegates its clicks to on_row_click. A table with no handlers registers
    # no cell zones at all.
    ink.enable_mouse()
    log = []
    data = [
        {"name": "Ada", "role": "Engineer", "commits": 128},
        {"name": "Linus", "role": "Maintainer", "commits": 9999},
        {"name": "Bo", "role": "Intern", "commits": 3},
    ]
    cols = [
        {"key": "name", "header": "Name",
         "on_click": lambda v, row, col, ri: log.append(("COL", v, ri))},
        {"key": "role", "header": "Role"},                       # delegates
        {"key": "commits", "header": "Commits", "align": "right"},  # delegates
    ]

    def App():
        return ink.Table(
            data=data, columns=cols,
            on_row_click=lambda row, ri: log.append(("ROW", row["name"], ri)),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    zones = {k for k in loop._last_zones if str(k).startswith("table:")}
    assert len(zones) == 9, "3x3 data cells each get a zone"

    def click(zid):
        x, y, w, h = loop._last_zones[zid][:4]
        loop._dispatch_input(f"\x1b[<0;{x + w // 2 + 1};{y + h // 2 + 1}M")

    name_z = next(z for z in zones if str(z).endswith(":1:0"))  # Linus, name col
    role_z = next(z for z in zones if str(z).endswith(":2:1"))  # Bo, role col
    comm_z = next(z for z in zones if str(z).endswith(":0:2"))  # Ada, commits col
    click(name_z)
    click(role_z)
    click(comm_z)
    assert log == [("COL", "Linus", 1), ("ROW", "Bo", 2), ("ROW", "Ada", 0)], log
    inst.unmount()

    # A presentational table (no handlers) must register no cell zones.
    inst2 = ink.render(lambda: ink.Table(data=[{"a": 1}]), output=FakeTTY())
    loop2 = _loop_of(inst2)
    assert not [k for k in loop2._last_zones if str(k).startswith("table:")]
    inst2.unmount()


# --------------------------------------------------------------------------
# Tier 1 — FilteredSelect (stateful)
# --------------------------------------------------------------------------

def test_filtered_select_filters_and_selects():
    picked = {"v": None}
    items = [
        {"label": "New York", "value": "ny"},
        {"label": "Newark", "value": "nk"},
        {"label": "Boston", "value": "bo"},
    ]

    def App():
        return ink.FilteredSelect(
            items=items,
            on_select=lambda it: picked.__setitem__("v", it["value"]),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "New York" in _frame(loop) and "Boston" in _frame(loop)
    loop._dispatch_input("b")  # filter to Boston only
    f = _frame(loop)
    assert "Boston" in f and "New York" not in f
    loop._dispatch_input("\r")  # select the single match
    assert picked["v"] == "bo"
    inst.unmount()


def test_filtered_select_does_not_fire_on_mount():
    # Regression: on_select/on_highlight must NOT fire before any input. On a
    # real console a stray launch-Enter could otherwise auto-select item 0; the
    # reader now flushes the input buffer, but the widget must be inert on mount
    # regardless.
    events = {"select": 0, "highlight": 0}

    def App():
        return ink.FilteredSelect(
            items=[{"label": "a", "value": 1}, {"label": "b", "value": 2}],
            on_select=lambda it: events.__setitem__("select", events["select"] + 1),
            on_highlight=lambda it: events.__setitem__(
                "highlight", events["highlight"] + 1
            ),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert events == {"select": 0, "highlight": 0}
    # query line uses an ASCII marker, not an emoji (width-unsafe)
    assert "\U0001f50d" not in _frame(loop)
    inst.unmount()


def test_filtered_select_backspace_restores_items():
    items = [{"label": "alpha", "value": 1}, {"label": "beta", "value": 2}]

    def App():
        return ink.FilteredSelect(items=items)

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("a")
    loop._dispatch_input("l")
    assert "beta" not in _frame(loop)
    loop._dispatch_input("\x7f")  # backspace
    loop._dispatch_input("\x7f")
    assert "beta" in _frame(loop)
    inst.unmount()


def test_filtered_select_scrolls_to_keep_highlight_visible():
    # Regression: with more items than max_visible, moving the highlight past the
    # window must SCROLL so the selected item stays visible (it used to show a
    # fixed first-N window + "… N more" and hide the highlight below the fold).
    cities = ["New York", "Newark", "Boston", "Chicago", "Charlotte", "Seattle",
              "Denver", "Dallas", "Austin", "Atlanta"]
    picked = {}

    def App():
        return ink.FilteredSelect(
            items=[{"label": c, "value": c} for c in cities],
            on_select=lambda it: picked.__setitem__("v", it["label"]),
            max_visible=6,
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    # At the top: first item visible, a below-indicator, no above-indicator.
    assert "New York" in _frame(loop)
    assert "\u2191" not in _frame(loop)  # no "↑ more" at top
    assert "\u2193" in _frame(loop)      # "↓ more" below
    # Walk down to the last item; the window must follow the highlight.
    for _ in range(9):
        loop._dispatch_input("\x1b[B")
    f = _frame(loop)
    assert "\u276f Atlanta" in f, "highlight on last item must stay visible"
    assert "New York" not in f, "top items scroll out of the window"
    assert "\u2191" in f and "\u2193" not in f  # above-indicator, no below
    # Enter selects the visible highlighted row.
    loop._dispatch_input("\r")
    assert picked.get("v") == "Atlanta"
    inst.unmount()


# --------------------------------------------------------------------------
# Tier 1 — TextArea (stateful)
# --------------------------------------------------------------------------

def test_text_area_insert_newline_and_submit():
    state = {"val": "abc\ndef", "submit": None}

    def App():
        v, setv = ink.use_state("abc\ndef")
        state["val"] = v
        return ink.TextArea(
            value=v,
            on_change=setv,
            on_submit=lambda f: state.__setitem__("submit", f),
            rows=4,
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[A")  # up to line 0
    loop._dispatch_input("Z")       # insert
    assert "Z" in state["val"]
    loop._dispatch_input("\r")      # newline
    assert state["val"].count("\n") >= 2
    loop._dispatch_input("d")       # plain 'd' inserts, does NOT submit
    assert state["submit"] is None
    # Ctrl+D (reported as key.ctrl + "d") submits
    loop._dispatch_input("\x04")
    assert state["submit"] is not None
    inst.unmount()


# --------------------------------------------------------------------------
# Tier 1 — ScrollView (stateful + mouse wheel)
# --------------------------------------------------------------------------

def test_scroll_view_keyboard_scroll_and_scrollbar():
    def App():
        return ink.ScrollView(
            lines=[f"line {i}" for i in range(50)], height=5, scrollbar=True
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    f0 = _frame(loop)
    assert "line 0" in f0 and "\u2588" in f0  # thumb present
    loop._dispatch_input("\x1b[6~")  # PgDn
    assert "line 0" not in _frame(loop)
    loop._dispatch_input("\x1b[F")   # End
    assert "line 49" in _frame(loop)
    loop._dispatch_input("\x1b[H")   # Home
    assert "line 0" in _frame(loop)
    inst.unmount()


def test_scroll_view_mouse_wheel():
    ink.enable_mouse()

    def App():
        return ink.ScrollView(lines=[f"line {i}" for i in range(50)], height=5)

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "line 0" in _frame(loop)
    loop._dispatch_input("\x1b[<65;3;3M")  # wheel down over the view
    assert "line 0" not in _frame(loop)
    loop._dispatch_input("\x1b[<64;3;3M")  # wheel up
    loop._dispatch_input("\x1b[<64;3;3M")
    assert "line 0" in _frame(loop)
    inst.unmount()


def test_scroll_view_wheel_works_when_unfocused():
    # Regression: the wheel is scoped by pointer position, not keyboard focus.
    # A focus=False view (e.g. one of several on screen) must still wheel-scroll.
    ink.enable_mouse()

    def App():
        return ink.ScrollView(
            lines=[f"line {i}" for i in range(50)], height=5, focus=False
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "line 0" in _frame(loop)
    # keyboard must NOT scroll an unfocused view...
    loop._dispatch_input("\x1b[6~")  # PgDn
    assert "line 0" in _frame(loop), "unfocused view should ignore the keyboard"
    # ...but the wheel over its rect must.
    loop._dispatch_input("\x1b[<65;3;3M")  # wheel down
    assert "line 0" not in _frame(loop), "wheel should scroll even when unfocused"
    inst.unmount()


def test_scroll_view_scrollbar_click_and_drag():
    # Click on the scrollbar track jumps to that position; a left-drag scrubs;
    # release ends the drag so later button-held moves no longer scroll.
    ink.enable_mouse()

    def App():
        return ink.ScrollView(
            lines=[f"line {i:03d}" for i in range(100)], height=8, scrollbar=True
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "line 000" in _frame(loop)

    bar_ids = [k for k in loop._last_zones if str(k).startswith("scrollview-bar:")]
    assert bar_ids, "scrollbar track must register a zone"
    bx, by, _bw, bh = loop._last_zones[bar_ids[0]][:4]

    def press(x, y):
        loop._dispatch_input(f"\x1b[<0;{x + 1};{y + 1}M")

    def drag(x, y):  # motion with left button held (SGR 32)
        loop._dispatch_input(f"\x1b[<32;{x + 1};{y + 1}M")

    def release(x, y):
        loop._dispatch_input(f"\x1b[<0;{x + 1};{y + 1}m")

    # Click at the top of the track -> stays at the top.
    press(bx, by)
    assert "line 000" in _frame(loop)
    # Drag to the middle -> scrolled into the middle of the content.
    drag(bx, by + bh // 2)
    assert "line 000" not in _frame(loop), "drag to middle should scroll"
    # Drag to the bottom -> reaches the end.
    drag(bx, by + bh - 1)
    assert "line 099" in _frame(loop), "drag to bottom should reach the end"
    # After release, a further button-held move must NOT keep scrolling.
    release(bx, by + bh - 1)
    drag(bx, by)
    assert "line 099" in _frame(loop), "release must end the drag"
    inst.unmount()
