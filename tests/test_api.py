"""Tests for the public API surface and not-yet-implemented guards."""

from __future__ import annotations

import pytest

import pyink_react as ink


def test_version_present():
    assert isinstance(ink.__version__, str)


def test_exports_exist():
    for name in ["Box", "Text", "render", "render_to_string", "use_state", "set_alternate_screen"]:
        assert hasattr(ink, name), name


def test_set_alternate_screen_toggles():
    from pyink_react import screen

    ink.set_alternate_screen()
    assert screen.uses_alternate_screen() is True
    ink.set_alternate_screen(False)
    assert screen.uses_alternate_screen() is False


def test_render_alternate_screen_uses_alternate_painter():
    # Selecting the alternate screen makes render() pick the AlternatePainter.
    import io

    from pyink_react.painter import AlternatePainter

    ink.set_alternate_screen()
    try:
        inst = ink.render(ink.Text("x"), output=io.StringIO())
        loop = inst.unmount.__self__  # reach the RenderLoop
        assert isinstance(loop.painter, AlternatePainter)
        inst.unmount()
    finally:
        ink.set_alternate_screen(False)


def test_hook_outside_render_raises():
    with pytest.raises(RuntimeError):
        ink.use_state(0)


def test_styled_output_contains_ansi():
    out = ink.render_to_string(ink.Text("hi", color="green"), styled=True)
    assert "\x1b[" in out  # ANSI escape present when styled
    assert "hi" in out


def test_unstyled_output_has_no_ansi():
    out = ink.render_to_string(ink.Text("hi", color="green"))
    assert "\x1b[" not in out
    assert out == "hi"
