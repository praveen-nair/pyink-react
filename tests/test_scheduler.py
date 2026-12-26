"""Tests for the timer scheduler (deterministic, no real waiting)."""

from __future__ import annotations

import time

from pyink_react.scheduler import Scheduler


def test_timeout_fires_after_deadline():
    sched = Scheduler()
    fired = []
    sched.set_timeout(lambda: fired.append("x"), 0.01)
    assert sched.run_due() == 0  # not yet
    time.sleep(0.02)
    assert sched.run_due() == 1
    assert fired == ["x"]
    assert sched.run_due() == 0  # one-shot does not refire


def test_interval_refires():
    sched = Scheduler()
    count = {"n": 0}
    sched.set_interval(lambda: count.__setitem__("n", count["n"] + 1), 0.01)
    time.sleep(0.015)
    sched.run_due()
    time.sleep(0.015)
    sched.run_due()
    assert count["n"] >= 2


def test_clear_timeout_prevents_fire():
    sched = Scheduler()
    fired = []
    handle = sched.set_timeout(lambda: fired.append("x"), 0.01)
    sched.clear(handle)
    time.sleep(0.02)
    assert sched.run_due() == 0
    assert fired == []


def test_clear_interval_stops_it():
    sched = Scheduler()
    count = {"n": 0}
    handle = sched.set_interval(lambda: count.__setitem__("n", count["n"] + 1), 0.01)
    time.sleep(0.015)
    sched.run_due()
    sched.clear(handle)
    time.sleep(0.015)
    sched.run_due()
    assert count["n"] == 1


def test_next_deadline_ordering():
    sched = Scheduler()
    sched.set_timeout(lambda: None, 5.0)
    sched.set_timeout(lambda: None, 1.0)
    d = sched.next_deadline()
    assert d is not None
    # Nearest deadline is ~1s out, not 5s.
    assert d - time.monotonic() < 2.0


def test_no_timers_has_no_deadline():
    sched = Scheduler()
    assert sched.next_deadline() is None
    assert sched.has_timers() is False


def test_event_queue_roundtrip():
    sched = Scheduler()
    sched.post(("input", "a"))
    assert sched.wait_event(0.1) == ("input", "a")
    assert sched.wait_event(0.01) is None  # empty -> None on timeout
