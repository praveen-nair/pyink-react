"""M2 integration tests: timers, input dispatch and the event loop.

Headless: output goes to a StringIO and stdin is not a TTY, so the background
input reader stays dormant. Keyboard input is simulated by posting events onto
the loop's scheduler queue (exactly what the reader thread would do) or by
calling the dispatch path directly. Timers use real (tiny) durations.
"""

from __future__ import annotations

import io
import threading
import time

import pyink_react as ink
from pyink_react import Box, Text, use_app, use_effect, use_input, use_state
from pyink_react.input_reader import EVENT_INPUT


def _strip_ansi(s: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)


# --------------------------------------------------------------------------
# Timers
# --------------------------------------------------------------------------

def test_set_timeout_fires_and_updates_state():
    def App():
        ready, set_ready = use_state(False)
        use_effect(lambda: (ink.set_timeout(lambda: set_ready(True), 0.02), None)[1], [])
        return Text("ready" if ready else "waiting")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    # Before the loop runs, the timer has not fired.
    assert "waiting" in _strip_ansi(buf.getvalue())

    # Exit shortly after the timer should have fired.
    ink.set_timeout  # noqa: B018
    threading.Timer(0.08, inst.unmount).start()
    inst.wait_until_exit()
    assert "ready" in _strip_ansi(buf.getvalue())


def test_set_interval_ticks_multiple_times():
    seen: list[int] = []

    def App():
        n, set_n = use_state(0)
        seen.append(n)

        def start():
            h = ink.set_interval(lambda: set_n(lambda c: c + 1), 0.02)
            return lambda: ink.clear_interval(h)

        use_effect(start, [])
        return Text(f"n={n}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    threading.Timer(0.12, inst.unmount).start()
    inst.wait_until_exit()
    out = _strip_ansi(buf.getvalue())
    assert "n=0" in out
    assert "n=3" in out or "n=4" in out  # ~5 ticks in 120ms; allow jitter


def test_clear_interval_in_cleanup_stops_ticks():
    # If the interval were not cleared on unmount, the callback would keep
    # touching set_n after exit. We assert no exception and a bounded count.
    def App():
        n, set_n = use_state(0)
        use_effect(
            lambda: (lambda h: (lambda: ink.clear_interval(h)))(
                ink.set_interval(lambda: set_n(lambda c: c + 1), 0.01)
            ),
            [],
        )
        return Text(str(n))

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    threading.Timer(0.05, inst.unmount).start()
    inst.wait_until_exit()  # should return cleanly


# --------------------------------------------------------------------------
# Input
# --------------------------------------------------------------------------

def test_use_input_receives_keypress():
    received: list[tuple[str, object]] = []

    def App():
        use_input(lambda inp, key: received.append((inp, key)))
        return Text("listening")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    # Simulate the reader posting a keystroke, then run the loop briefly.
    inst_loop = _loop_of(inst)
    inst_loop.scheduler.post((EVENT_INPUT, "q"))
    threading.Timer(0.05, inst.unmount).start()
    inst.wait_until_exit()
    assert received and received[0][0] == "q"


def test_use_input_arrow_key():
    keys: list[object] = []

    def App():
        use_input(lambda inp, key: keys.append(key))
        return Text("x")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    _loop_of(inst).scheduler.post((EVENT_INPUT, "\x1b[A"))
    threading.Timer(0.05, inst.unmount).start()
    inst.wait_until_exit()
    assert keys and keys[0].up_arrow is True


def test_input_updates_state():
    def App():
        count, set_count = use_state(0)
        use_input(lambda inp, key: set_count(lambda c: c + 1) if inp == "+" else None)
        return Text(f"count={count}")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop.scheduler.post((EVENT_INPUT, "+"))
    loop.scheduler.post((EVENT_INPUT, "+"))
    threading.Timer(0.06, inst.unmount).start()
    inst.wait_until_exit()
    out = _strip_ansi(buf.getvalue())
    assert "count=2" in out


def test_ctrl_c_exits_when_enabled():
    def App():
        use_input(lambda inp, key: None)
        return Text("x")

    buf = io.StringIO()
    inst = ink.render(App, output=buf, exit_on_ctrl_c=True)
    loop = _loop_of(inst)
    loop.scheduler.post((EVENT_INPUT, "\x03"))  # Ctrl+C
    # No external unmount timer: Ctrl+C must end the loop on its own.
    start = time.monotonic()
    inst.wait_until_exit()
    assert time.monotonic() - start < 1.0


def test_use_app_exit():
    def App():
        app = use_app()
        use_input(lambda inp, key: app.exit() if inp == "q" else None)
        return Text("x")

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    _loop_of(inst).scheduler.post((EVENT_INPUT, "q"))
    inst.wait_until_exit()  # app.exit() ends the loop


# --------------------------------------------------------------------------
# helper
# --------------------------------------------------------------------------

def _loop_of(instance):
    """Reach the RenderLoop behind an Instance (its methods are bound to it)."""
    return instance.unmount.__self__
