"""Unit tests for the FocusManager (pure, no loop)."""

from __future__ import annotations

from pyink_react.focus import FocusManager


def _register(m, *specs):
    """specs: (id, auto_focus) tuples. Runs one begin/commit cycle."""
    m.begin_render()
    for id, auto in specs:
        m.register(id=id, auto_focus=auto)
    m.commit_render()


def test_first_focusable_auto_focused():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    assert m.focused_id == "a"
    assert m.is_focused("a")
    assert not m.is_focused("b")


def test_auto_focus_wins_over_order():
    m = FocusManager()
    _register(m, ("a", False), ("b", True), ("c", False))
    assert m.focused_id == "b"


def test_focus_next_wraps():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    m.focus_next()
    assert m.focused_id == "b"
    m.focus_next()
    assert m.focused_id == "c"
    m.focus_next()  # wrap
    assert m.focused_id == "a"


def test_focus_previous_wraps():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    m.focus_previous()  # from a, wrap to c
    assert m.focused_id == "c"


def test_focus_specific_id():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    m.focus("c")
    assert m.focused_id == "c"
    m.focus("nonexistent")  # ignored
    assert m.focused_id == "c"


def test_focused_preserved_across_rerender():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    m.focus("b")
    _register(m, ("a", False), ("b", False), ("c", False))  # re-render
    assert m.focused_id == "b"


def test_focused_component_unmounts_resets_to_first():
    m = FocusManager()
    _register(m, ("a", False), ("b", False), ("c", False))
    m.focus("c")
    _register(m, ("a", False), ("b", False))  # c gone
    assert m.focused_id == "a"


def test_disable_focus_makes_nothing_focused():
    m = FocusManager()
    _register(m, ("a", False), ("b", False))
    m.disable_focus()
    assert not m.is_focused("a")
    assert m.focus_enabled is False
    m.enable_focus()
    assert m.is_focused("a")


def test_auto_ids_are_positional():
    m = FocusManager()
    m.begin_render()
    id0 = m.register(id=None, auto_focus=False)
    id1 = m.register(id=None, auto_focus=False)
    m.commit_render()
    assert id0 == "auto:0"
    assert id1 == "auto:1"
    assert m.focused_id == "auto:0"


def test_duplicate_id_registered_once():
    m = FocusManager()
    m.begin_render()
    m.register(id="x", auto_focus=False)
    m.register(id="x", auto_focus=False)  # same id again in one render
    m.commit_render()
    assert m.ids() == ["x"]
