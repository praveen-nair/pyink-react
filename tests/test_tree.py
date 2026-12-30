"""Tests for the Tree hierarchy widget.

Tree draws a navigable, collapsible hierarchy. The interactive tests drive it
through a live render loop (FakeTTY + loop._dispatch_input), the same harness
the Select/Form tests use, and assert on the rendered frame, the collected
callbacks, and the active-input-handler count. The static tests cover the
render_to_string degrade path (no hooks, honour initial ``expanded``).
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Tree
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
RIGHT = "\x1b[C"
LEFT = "\x1b[D"
ENTER = "\r"


SAMPLE = [
    {"label": "src", "children": [
        {"label": "app.py"},
        {"label": "widgets", "expanded": False, "children": ["tree.py", "form.py"]},
    ]},
    {"label": "README.md"},
]


def _mount(nodes, **kw):
    hits = {"select": [], "highlight": [], "toggle": []}
    kw.setdefault("on_select", lambda v: hits["select"].append(v))
    kw.setdefault("on_highlight", lambda v: hits["highlight"].append(v))
    kw.setdefault("on_toggle", lambda v, o: hits["toggle"].append((v, o)))
    inst = ink.render(lambda: Tree(nodes=nodes, **kw), output=FakeTTY())
    return inst, _loop_of(inst), hits


# --- exports ---------------------------------------------------------------

def test_exported():
    assert hasattr(ink, "Tree")
    assert "Tree" in ink.__all__


# --- static (render_to_string) --------------------------------------------

def test_static_render_no_crash():
    out = ink.render_to_string(lambda: Tree(nodes=SAMPLE))
    assert "src" in out
    assert "README.md" in out


def test_static_honours_initial_expanded():
    # widgets is expanded=False, so its children must be hidden; src is open.
    out = ink.render_to_string(lambda: Tree(nodes=SAMPLE))
    assert "app.py" in out          # src open
    assert "tree.py" not in out     # widgets collapsed


def test_static_accepts_plain_strings():
    out = ink.render_to_string(lambda: Tree(nodes=["one", "two"]))
    assert "one" in out and "two" in out


# --- markers ---------------------------------------------------------------

def test_branch_and_leaf_markers():
    inst, loop, _ = _mount(SAMPLE)
    frame = _frame(loop)
    assert "▾ src" in frame         # open branch
    assert "▸ widgets" in frame     # collapsed branch
    inst.unmount()


# --- navigation ------------------------------------------------------------

def test_single_active_handler():
    inst, loop, _ = _mount(SAMPLE)
    assert len(loop._active_input_handlers_tree()) == 1
    inst.unmount()


def test_down_wraps_and_highlights():
    inst, loop, hits = _mount(SAMPLE)
    loop._dispatch_input(DOWN)  # src -> app.py
    assert hits["highlight"][-1] == "app.py"
    inst.unmount()


def test_right_expands_collapsed_branch():
    inst, loop, hits = _mount(SAMPLE)
    loop._dispatch_input(DOWN)   # app.py
    loop._dispatch_input(DOWN)   # widgets (collapsed)
    assert "tree.py" not in _frame(loop)
    loop._dispatch_input(RIGHT)  # expand widgets
    assert "tree.py" in _frame(loop)
    assert hits["toggle"][-1] == ("widgets", True)
    inst.unmount()


def test_left_collapses_open_branch():
    inst, loop, hits = _mount(SAMPLE)
    # src starts open; Left on it should collapse it.
    loop._dispatch_input(LEFT)
    assert "app.py" not in _frame(loop)
    assert hits["toggle"][-1] == ("src", False)
    inst.unmount()


def test_left_on_leaf_steps_to_parent():
    inst, loop, hits = _mount(SAMPLE)
    loop._dispatch_input(DOWN)   # app.py (child of src)
    assert hits["highlight"][-1] == "app.py"
    loop._dispatch_input(LEFT)   # leaf -> step to parent (src)
    assert hits["highlight"][-1] == "src"
    inst.unmount()


def test_enter_selects_and_toggles_branch():
    inst, loop, hits = _mount(SAMPLE)
    # Enter on src (a branch) toggles it closed AND fires on_select.
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "src"
    assert hits["toggle"][-1] == ("src", False)
    inst.unmount()


def test_enter_on_leaf_selects_only():
    inst, loop, hits = _mount(SAMPLE)
    loop._dispatch_input(DOWN)   # app.py
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "app.py"
    # No toggle for a leaf.
    assert hits["toggle"] == []
    inst.unmount()


def test_value_distinct_from_label():
    nodes = [{"label": "Home", "value": "/home"},
             {"label": "Work", "value": "/work"}]
    inst, loop, hits = _mount(nodes)
    loop._dispatch_input(ENTER)
    assert hits["select"][-1] == "/home"
    inst.unmount()


def test_empty_nodes_is_safe():
    inst, loop, _ = _mount([])
    # No rows, no crash; dispatching a key is a no-op.
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert isinstance(_frame(loop), str)
    inst.unmount()


def test_not_focused_ignores_keys():
    inst, loop, hits = _mount(SAMPLE, focus=False)
    loop._dispatch_input(DOWN)
    loop._dispatch_input(ENTER)
    assert hits["select"] == []
    assert hits["highlight"] == []
    inst.unmount()


# --- mouse -----------------------------------------------------------------

def _row_zones(loop):
    return [z for z in loop._last_zones if str(z).startswith("tree:")]


def _click_zone(loop, zid):
    x, y, w, h = loop.zone_rect(zid)
    cx, cy = x + w // 2 + 1, y + h // 2 + 1  # 1-based center
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")


def test_mouse_click_branch_toggles():
    from pyink_react import enable_mouse
    enable_mouse()
    inst, loop, hits = _mount(SAMPLE)
    zs = _row_zones(loop)
    assert len(zs) == 4            # src, app.py, widgets, README.md
    _click_zone(loop, zs[2])       # click 'widgets' (collapsed) -> expand
    assert "tree.py" in _frame(loop)
    assert hits["toggle"][-1] == ("widgets", True)
    inst.unmount()


def test_mouse_click_leaf_selects():
    from pyink_react import enable_mouse
    enable_mouse()
    inst, loop, hits = _mount(SAMPLE)
    zs = _row_zones(loop)
    _click_zone(loop, zs[1])       # click 'app.py' (a leaf)
    assert hits["select"][-1] == "app.py"
    inst.unmount()

