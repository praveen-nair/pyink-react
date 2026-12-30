"""Tests for the opt-in Table upgrades: sorting, selection, pagination.

The base Table tests live in test_tier12_widgets.py and must keep passing
(back-compat). These cover the new opt-in props only, driven through a live
FakeTTY render loop.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Table
from pyink_react.style import strip_ansi


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def _frame(loop):
    return strip_ansi(loop._last_frame)


UP = "\x1b[A"
DOWN = "\x1b[B"
ENTER = "\r"
SPACE = " "
HOME = "\x1b[H"
END = "\x1b[F"

DATA = [
    {"name": "Ada", "commits": 128},
    {"name": "Linus", "commits": 9999},
    {"name": "Bo", "commits": 3},
]


def _name_order(loop):
    rows = []
    for ln in _frame(loop).splitlines():
        for n in ("Ada", "Linus", "Bo"):
            if n in ln:
                rows.append(n)
    return rows


def _hdr_zones(loop):
    return [z for z in loop._last_zones if ":hdr:" in str(z)]


def _click_zone(loop, zid):
    x, y, w, h = loop._last_zones[zid][:4]
    loop._dispatch_input(f"\x1b[<0;{x + w // 2 + 1};{y + h // 2 + 1}M")


# --- sorting ---------------------------------------------------------------

def test_sortable_true_marks_all_headers_clickable():
    ink.enable_mouse()
    inst = ink.render(lambda: Table(data=DATA, sortable=True), output=FakeTTY())
    loop = _loop_of(inst)
    assert len(_hdr_zones(loop)) == 2  # both columns sortable
    inst.unmount()


def test_per_column_sortable_opts_in_one_column():
    ink.enable_mouse()
    cols = [{"key": "name"}, {"key": "commits", "sortable": True}]
    inst = ink.render(lambda: Table(data=DATA, columns=cols), output=FakeTTY())
    loop = _loop_of(inst)
    zones = _hdr_zones(loop)
    assert len(zones) == 1
    assert str(zones[0]).endswith(":1")  # the commits column
    inst.unmount()


def test_header_click_cycles_asc_desc_off():
    ink.enable_mouse()
    cols = [{"key": "name"}, {"key": "commits", "align": "right", "sortable": True}]
    inst = ink.render(lambda: Table(data=DATA, columns=cols), output=FakeTTY())
    loop = _loop_of(inst)
    z = _hdr_zones(loop)[0]

    _click_zone(loop, z)  # asc by commits -> Bo(3), Ada(128), Linus(9999)
    assert _name_order(loop) == ["Bo", "Ada", "Linus"]
    assert "\u25b2" in _frame(loop)

    _click_zone(loop, z)  # desc
    assert _name_order(loop) == ["Linus", "Ada", "Bo"]
    assert "\u25bc" in _frame(loop)

    _click_zone(loop, z)  # off -> original order
    assert _name_order(loop) == ["Ada", "Linus", "Bo"]
    assert "\u25b2" not in _frame(loop) and "\u25bc" not in _frame(loop)
    inst.unmount()


def test_sort_does_not_mutate_data():
    ink.enable_mouse()
    data = [dict(r) for r in DATA]
    cols = [{"key": "name"}, {"key": "commits", "sortable": True}]
    inst = ink.render(lambda: Table(data=data, columns=cols), output=FakeTTY())
    loop = _loop_of(inst)
    _click_zone(loop, _hdr_zones(loop)[0])
    assert [r["name"] for r in data] == ["Ada", "Linus", "Bo"]  # unchanged
    inst.unmount()


# --- selection -------------------------------------------------------------

def _mount_select(**kw):
    hits = {"sel": [], "hi": []}
    kw.setdefault("on_select", lambda r, i: hits["sel"].append((r["name"], i)))
    kw.setdefault("on_highlight", lambda r, i: hits["hi"].append((r["name"], i)))
    inst = ink.render(
        lambda: Table(data=DATA, columns=[{"key": "name"}, {"key": "commits"}],
                      selectable=True, **kw),
        output=FakeTTY(),
    )
    return inst, _loop_of(inst), hits


def test_selectable_registers_one_input_handler():
    inst, loop, _ = _mount_select()
    assert len(loop._active_input_handlers_tree()) == 1
    inst.unmount()


def test_arrow_navigation_and_enter_select():
    inst, loop, hits = _mount_select()
    loop._dispatch_input(DOWN)
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert hits["hi"] == [("Linus", 1), ("Bo", 2)]
    assert hits["sel"] == [("Bo", 2)]
    inst.unmount()


def test_space_also_selects():
    inst, loop, hits = _mount_select()
    loop._dispatch_input(SPACE)
    assert hits["sel"] == [("Ada", 0)]
    inst.unmount()


def test_end_and_home_jump():
    inst, loop, hits = _mount_select()
    loop._dispatch_input(END)
    assert hits["hi"][-1] == ("Bo", 2)
    loop._dispatch_input(HOME)
    assert hits["hi"][-1] == ("Ada", 0)
    inst.unmount()


def test_not_focused_ignores_keys():
    inst, loop, hits = _mount_select(focus=False)
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert hits["sel"] == [] and hits["hi"] == []
    inst.unmount()


def test_select_reports_original_index_after_sort():
    ink.enable_mouse()
    hits = {"sel": []}
    cols = [{"key": "name"}, {"key": "commits", "sortable": True}]
    inst = ink.render(
        lambda: Table(data=DATA, columns=cols, selectable=True,
                      on_select=lambda r, i: hits["sel"].append((r["name"], i))),
        output=FakeTTY(),
    )
    loop = _loop_of(inst)
    _click_zone(loop, _hdr_zones(loop)[0])  # asc -> Bo first
    loop._dispatch_input(ENTER)             # select displayed row 0 = Bo
    assert hits["sel"] == [("Bo", 2)]       # original data index, not 0
    inst.unmount()


# --- pagination ------------------------------------------------------------

def test_page_size_shows_footer_and_windows_rows():
    big = [{"i": k} for k in range(7)]
    inst = ink.render(lambda: Table(data=big, columns=[{"key": "i"}], page_size=3),
                      output=FakeTTY())
    loop = _loop_of(inst)
    frame = _frame(loop)
    assert "Page 1/3" in frame
    assert "7 rows" in frame
    # only the first 3 rows (0,1,2) are visible
    cells = [ln.strip().strip("\u2502").strip() for ln in frame.splitlines()]
    assert "0" in cells and "2" in cells and "3" not in cells
    inst.unmount()


def test_selection_follows_pages():
    big = [{"i": k} for k in range(7)]
    hi = []
    inst = ink.render(
        lambda: Table(data=big, columns=[{"key": "i"}], selectable=True, page_size=3,
                      on_highlight=lambda r, i: hi.append(i)),
        output=FakeTTY(),
    )
    loop = _loop_of(inst)
    loop._dispatch_input(END)  # jump to last row -> page 3
    frame = _frame(loop)
    assert "Page 3/3" in frame
    cells = [ln.strip().strip("\u2502").strip() for ln in frame.splitlines()]
    assert "6" in cells
    inst.unmount()


def test_singular_row_count_in_footer():
    inst = ink.render(lambda: Table(data=[{"i": 1}], columns=[{"key": "i"}], page_size=5),
                      output=FakeTTY())
    loop = _loop_of(inst)
    assert "1 row" in _frame(loop) and "1 rows" not in _frame(loop)
    inst.unmount()


# --- static degrade --------------------------------------------------------

def test_static_render_is_plain_and_safe():
    out = ink.render_to_string(
        lambda: Table(data=DATA, sortable=True, selectable=True, page_size=2)
    )
    assert "Name" in out and "Commits" in out
    assert "Ada" in out
