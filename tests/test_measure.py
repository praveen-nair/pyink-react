"""Tests for measure_element / use_box_metrics (M7)."""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import (
    Box,
    Metrics,
    Text,
    measure_element,
    use_box_metrics,
    use_effect,
    use_state,
)


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def test_use_box_metrics_reports_fixed_width_and_height():
    def App():
        zid, _ = use_state(lambda: "panel")
        use_box_metrics(zid)  # register measurement
        return Box(Text("hi"), width=20, height=3).with_props(_zone_id=zid)

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    m = loop.zone_metrics("panel")
    assert isinstance(m, Metrics)
    assert m.width == 20
    assert m.height == 3
    inst.unmount()


def test_client_size_excludes_border():
    def App():
        zid, _ = use_state(lambda: "bordered")
        use_box_metrics(zid)
        return Box(Text("x"), width=10, height=4, border_style="round").with_props(
            _zone_id=zid
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    m = loop.zone_metrics("bordered")
    # width/height set the CONTENT box (content-box sizing, like Yoga/Ink); the
    # 1-cell border adds around it, so outer is 2 larger in each axis and the
    # client (content) size equals the set width/height.
    assert (m.width, m.height) == (12, 6)
    assert (m.client_width, m.client_height) == (10, 4)
    inst.unmount()


def test_client_size_equals_outer_without_border():
    def App():
        zid, _ = use_state(lambda: "plain")
        use_box_metrics(zid)
        return Box(Text("x"), width=10, height=4).with_props(_zone_id=zid)

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    m = loop.zone_metrics("plain")
    assert (m.client_width, m.client_height) == (m.width, m.height) == (10, 4)
    inst.unmount()


def test_measure_runs_without_any_mouse_handler():
    # A measurement request alone must make the engine compute zones, even
    # though no use_mouse handler is mounted.
    seen = {}

    def App():
        zid, _ = use_state(lambda: "m")
        metrics, measured = use_box_metrics(zid)

        def grab():
            seen["m"] = measure_element(zid)
            return None

        use_effect(grab, [measured])
        return Box(Text("hello"), width=12).with_props(_zone_id=zid)

    inst = ink.render(App, output=FakeTTY())
    _loop_of(inst)
    assert isinstance(seen.get("m"), Metrics)
    assert seen["m"].width == 12
    inst.unmount()


def test_nested_box_offset_is_correct():
    def App():
        zid, _ = use_state(lambda: "inner")
        use_box_metrics(zid)
        # outer column with a 2-line header, then the measured inner box
        return Box(
            Box(Text("line1"), Text("line2"), flex_direction="column"),
            Box(Text("inner"), width=15).with_props(_zone_id=zid),
            flex_direction="column",
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    m = loop.zone_metrics("inner")
    assert m.x == 0
    assert m.y == 2  # drawn below the 2-line header
    assert m.width == 15
    inst.unmount()


def test_measure_element_none_when_no_loop():
    assert measure_element("nope") is None


def test_use_box_metrics_has_measured_true_after_paint():
    # On the first render use_box_metrics returns None (nothing painted yet);
    # after a re-render it returns real metrics with has_measured True.
    captured = {"renders": []}

    def App():
        zid, _ = use_state(lambda: "p")
        metrics, measured = use_box_metrics(zid)
        captured["renders"].append(measured)
        # trigger exactly one extra render so the second read sees metrics
        count, set_count = use_state(0)
        use_effect(lambda: (set_count(1) if count == 0 else None) or None, [count])
        return Box(Text("hi"), width=8).with_props(_zone_id=zid)

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    # first render had no metrics yet; a later render measured it
    assert captured["renders"][0] is False
    assert True in captured["renders"]
    m = loop.zone_metrics("p")
    assert m is not None and m.width == 8
    inst.unmount()


def test_has_measured_flips_without_manual_rerender():
    # The engine auto-reconverges: a mounted measure request that produces new
    # geometry schedules one more render, so a component sees has_measured True
    # by mount time with NO external state change / timer.
    renders = []

    def App():
        zid, _ = use_state(lambda: "p")
        _metrics, measured = use_box_metrics(zid)
        renders.append(measured)
        return Box(Text("hi"), width=8).with_props(_zone_id=zid)

    inst = ink.render(App, output=FakeTTY())
    assert renders[0] is False
    assert renders[-1] is True  # converged by mount, no manual trigger
    inst.unmount()


def test_resize_triggers_rerender_and_relayout(monkeypatch):
    # Simulate a terminal resize: _check_resize compares the live terminal size
    # against the size used for the last frame and re-renders on a change.
    renders = {"n": 0}

    def App():
        zid, _ = use_state(lambda: "full")
        use_box_metrics(zid)
        renders["n"] += 1
        return Box(Text("x"), width=10).with_props(_zone_id=zid)

    import pyink_react.painter as painter_mod

    size = {"cols": 80, "rows": 24}
    # Both _render_and_paint and _check_resize do `from .painter import
    # terminal_size`, so patching the painter module's function covers both.
    monkeypatch.setattr(
        painter_mod, "terminal_size", lambda *a, **k: (size["cols"], size["rows"])
    )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert loop._last_size == (80, 24)
    before = renders["n"]

    # No size change -> no extra render.
    assert loop._check_resize() is False
    assert renders["n"] == before

    # Shrink the terminal -> _check_resize re-renders at the new size.
    size["cols"] = 40
    assert loop._check_resize() is True
    if loop._dirty:
        loop._drain()
    assert renders["n"] > before
    assert loop._last_size == (40, 24)
    inst.unmount()


def test_use_terminal_size_tracks_resize(monkeypatch):
    # A component that sizes itself from use_terminal_size() must see the new
    # width after a resize, so a width derived from it changes the layout.
    from pyink_react import use_terminal_size

    widths = []

    def App():
        cols, _rows = use_terminal_size()
        zid, _ = use_state(lambda: "panel")
        use_box_metrics(zid)
        return Box(Text("x"), width=max(5, cols - 4)).with_props(_zone_id=zid)

    import pyink_react.painter as painter_mod

    size = {"cols": 60, "rows": 24}
    monkeypatch.setattr(
        painter_mod, "terminal_size", lambda *a, **k: (size["cols"], size["rows"])
    )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    widths.append(loop.zone_metrics("panel").width)  # content + border

    size["cols"] = 40
    loop._check_resize()
    if loop._dirty:
        loop._drain()
    widths.append(loop.zone_metrics("panel").width)

    size["cols"] = 80
    loop._check_resize()
    if loop._dirty:
        loop._drain()
    widths.append(loop.zone_metrics("panel").width)

    # width prop = cols - 4; zone width here is 56/36/76 across the three sizes.
    assert widths == [56, 36, 76]
    inst.unmount()
