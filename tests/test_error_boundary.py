"""Tests for ErrorBoundary.

ErrorBoundary catches exceptions raised while RENDERING its subtree and shows a
fallback instead of crashing the app. Catching happens in the reconciler's
resolve pass, so these tests drive the live render loop (headless StringIO
output), not the shallow render_to_string path.
"""

from __future__ import annotations

import io
import re
import threading

import pyink_react as ink
from pyink_react import Box, ErrorBoundary, Text, use_input, use_state

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _strip(s: str) -> str:
    return _ANSI.sub("", s or "")


def _loop_of(instance):
    return instance.unmount.__self__


def _frame(app, *, settle=0.06) -> str:
    """Render ``app`` live, return the final frame (ANSI stripped)."""
    buf = io.StringIO()
    inst = ink.render(app, output=buf)
    threading.Timer(settle, inst.unmount).start()
    inst.wait_until_exit()
    return _strip(buf.getvalue())


def _Good():
    return Text("hello")


def _Boom():
    raise ValueError("kaboom")


# --------------------------------------------------------------------------

def test_passthrough_when_no_error():
    out = _frame(lambda: ErrorBoundary(_Good))
    assert "hello" in out


def test_default_fallback_shows_error():
    out = _frame(lambda: ErrorBoundary(_Boom))
    assert "kaboom" in out and "ValueError" in out


def test_custom_element_fallback():
    out = _frame(lambda: ErrorBoundary(_Boom, fallback=Text("safe mode")))
    assert "safe mode" in out
    assert "kaboom" not in out


def test_callable_fallback_receives_error():
    out = _frame(
        lambda: ErrorBoundary(
            _Boom, fallback=lambda e: Text(f"caught {type(e).__name__}")
        )
    )
    assert "caught ValueError" in out


def test_on_error_is_called():
    seen: list[str] = []
    _frame(lambda: ErrorBoundary(_Boom, on_error=lambda e: seen.append(str(e))))
    assert seen == ["kaboom"]


def test_siblings_outside_boundary_survive():
    def App():
        return Box(
            Text("header"),
            ErrorBoundary(_Boom, fallback=Text("[failed]")),
            Text("footer"),
            flex_direction="column",
        )

    out = _frame(App)
    assert "header" in out and "[failed]" in out and "footer" in out


def test_nested_boundaries_inner_catches():
    def App():
        return Box(
            Text("top"),
            ErrorBoundary(
                ErrorBoundary(_Boom, fallback=Text("inner-caught")),
                fallback=Text("outer"),
            ),
            flex_direction="column",
        )

    out = _frame(App)
    assert "inner-caught" in out
    assert "outer" not in out
    assert "top" in out


def test_on_error_that_raises_does_not_crash():
    def bad_logger(_e):
        raise RuntimeError("logger blew up")

    # The boundary must still render its fallback despite a throwing on_error.
    out = _frame(lambda: ErrorBoundary(_Boom, fallback=Text("ok"), on_error=bad_logger))
    assert "ok" in out


def test_hook_bearing_child_that_throws_is_cleaned_up():
    # A child that registers an effect and then throws must not crash the app;
    # the boundary unmounts the half-built subtree and shows the fallback.
    def Hooky():
        ink.use_effect(lambda: (lambda: None), [])
        raise ValueError("after-hook")

    out = _frame(lambda: ErrorBoundary(Hooky, fallback=Text("recovered")))
    assert "recovered" in out


def test_live_recovery_when_error_clears():
    def App():
        fail, set_fail = use_state(True)

        def on_key(inp, key):
            if inp == "r":
                set_fail(False)

        use_input(on_key)

        def Child():
            if fail:
                raise RuntimeError("boom-live")
            return Text("recovered!")

        return Box(
            ErrorBoundary(Child, fallback=Text("boundary-active")),
            flex_direction="column",
        )

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    import time

    # First paint: failing -> fallback shown.
    time.sleep(0.06)
    first = _strip(loop._last_frame)
    # Fix the error and re-render (dispatch synchronously on this thread).
    loop._dispatch_input("r")
    time.sleep(0.06)
    second = _strip(loop._last_frame)
    inst.unmount()

    assert "boundary-active" in first
    assert "recovered!" in second
    assert "boundary-active" not in second
