"""Tests for the GroupedSelect widget.

GroupedSelect is a single-choice list with section headers. Navigation moves
only over the selectable items and skips the headers. These tests drive it
through a live render loop (FakeTTY + loop._dispatch_input), the same harness
the Select/Tree tests use, plus a static render_to_string check and two mouse
tests.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import GroupedSelect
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


GROUPS = [
    {"title": "Recent", "items": ["app.py", "tree.py"]},
    {"title": "Commands", "items": [
        {"label": "Rebuild", "value": "cmd:build"},
        {"label": "Run tests", "value": "cmd:test"},
    ]},
]


def _mount(groups=GROUPS, **kw):
    hits = {"select": [], "highlight": []}
    kw.setdefault("on_select", lambda it: hits["select"].append(it["value"]))
    kw.setdefault("on_highlight", lambda it: hits["highlight"].append(it["value"]))
    inst = ink.render(lambda: GroupedSelect(groups=groups, **kw), output=FakeTTY())
    return inst, _loop_of(inst), hits


# --- exports ---------------------------------------------------------------

def test_exported():
    assert hasattr(ink, "GroupedSelect")
    assert "GroupedSelect" in ink.__all__


# --- static ----------------------------------------------------------------

def test_static_renders_headers_and_items():
    out = ink.render_to_string(lambda: GroupedSelect(groups=GROUPS))
    for token in ("Recent", "app.py", "tree.py", "Commands", "Rebuild", "Run tests"):
        assert token in out


def test_accepts_plain_strings_and_dicts():
    groups = [{"title": "G", "items": ["x", {"label": "Y", "value": "y"}]}]
    out = ink.render_to_string(lambda: GroupedSelect(groups=groups))
    assert "x" in out and "Y" in out


# --- navigation ------------------------------------------------------------

def test_single_active_handler():
    inst, loop, _ = _mount()
    assert len(loop._active_input_handlers_tree()) == 1
    inst.unmount()


def test_headers_render():
    inst, loop, _ = _mount()
    frame = _frame(loop)
    assert "Recent" in frame and "Commands" in frame
    inst.unmount()


def test_down_skips_header_between_groups():
    inst, loop, hits = _mount()
    loop._dispatch_input(DOWN)  # app.py -> tree.py
    loop._dispatch_input(DOWN)  # tree.py -> Rebuild (skips Commands header)
    assert hits["highlight"][-1] == "cmd:build"
    inst.unmount()


def test_up_wraps_to_last_item():
    inst, loop, hits = _mount()
    loop._dispatch_input(UP)    # from first item wraps to last item
    assert hits["highlight"][-1] == "cmd:test"
    inst.unmount()


def test_enter_selects_highlighted_item():
    inst, loop, hits = _mount()
    loop._dispatch_input(DOWN)  # tree.py
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "tree.py"
    inst.unmount()


def test_enter_on_first_item_selects_it():
    inst, loop, hits = _mount()
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "app.py"
    inst.unmount()


def test_not_focused_ignores_keys():
    inst, loop, hits = _mount(focus=False)
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert hits["select"] == []
    assert hits["highlight"] == []
    inst.unmount()


def test_empty_groups_is_safe():
    inst, loop, _ = _mount(groups=[])
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert isinstance(_frame(loop), str)
    inst.unmount()


def test_group_with_no_items_is_safe():
    inst, loop, hits = _mount(groups=[{"title": "Empty", "items": []},
                                      {"title": "One", "items": ["only"]}])
    assert "Empty" in _frame(loop)
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "only"
    inst.unmount()


# --- mouse -----------------------------------------------------------------

def _item_zones(loop):
    return [z for z in loop._last_zones if str(z).startswith("groupedselect:")]


def _click_zone(loop, zid):
    x, y, w, h = loop.zone_rect(zid)
    loop._dispatch_input(f"\x1b[<0;{x + w // 2 + 1};{y + h // 2 + 1}M")


def test_mouse_only_items_are_clickable():
    from pyink_react import enable_mouse
    enable_mouse()
    inst, loop, _ = _mount()
    # 4 items, 2 headers -> only the 4 items get zones.
    assert len(_item_zones(loop)) == 4
    inst.unmount()


def test_mouse_click_item_selects():
    from pyink_react import enable_mouse
    enable_mouse()
    inst, loop, hits = _mount()
    zs = _item_zones(loop)
    _click_zone(loop, zs[3])    # last item 'Run tests'
    assert hits["select"][-1] == "cmd:test"
    inst.unmount()
