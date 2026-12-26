"""The event loop pieces for M2: a timer scheduler and an event queue.

The render loop is single-threaded for state safety: all callbacks (timer
expiries, keypress handlers) run on the main thread inside ``wait_until_exit``.
Input is read on a background thread and posted onto a thread-safe queue; the
main loop waits on that queue with a timeout set by the next timer deadline.
"""

from __future__ import annotations

import heapq
import itertools
import queue
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(order=True)
class _TimerEntry:
    deadline: float
    seq: int
    interval: float | None = field(compare=False, default=None)
    callback: Callable[[], Any] = field(compare=False, default=lambda: None)
    cancelled: bool = field(compare=False, default=False)


class TimerHandle:
    """Opaque handle returned by set_timeout / set_interval."""

    __slots__ = ("_entry",)

    def __init__(self, entry: _TimerEntry) -> None:
        self._entry = entry


class Scheduler:
    """A min-heap of timers keyed by deadline, plus a thread-safe event queue.

    ``next_deadline`` tells the loop how long it may block on the input queue
    before a timer is due. ``run_due`` fires every timer whose deadline has
    passed and re-arms intervals.
    """

    def __init__(self) -> None:
        self._heap: list[_TimerEntry] = []
        self._counter = itertools.count()
        self.events: "queue.Queue[Any]" = queue.Queue()

    # -- timers ----------------------------------------------------------
    def set_timeout(self, callback: Callable[[], Any], seconds: float) -> TimerHandle:
        entry = _TimerEntry(
            deadline=time.monotonic() + max(0.0, seconds),
            seq=next(self._counter),
            interval=None,
            callback=callback,
        )
        heapq.heappush(self._heap, entry)
        return TimerHandle(entry)

    def set_interval(self, callback: Callable[[], Any], seconds: float) -> TimerHandle:
        seconds = max(0.0, seconds)
        entry = _TimerEntry(
            deadline=time.monotonic() + seconds,
            seq=next(self._counter),
            interval=seconds,
            callback=callback,
        )
        heapq.heappush(self._heap, entry)
        return TimerHandle(entry)

    def clear(self, handle: TimerHandle | None) -> None:
        if handle is not None:
            handle._entry.cancelled = True

    def next_deadline(self) -> float | None:
        while self._heap and self._heap[0].cancelled:
            heapq.heappop(self._heap)
        if not self._heap:
            return None
        return self._heap[0].deadline

    def run_due(self) -> int:
        """Fire all timers whose deadline has passed. Returns how many fired."""
        fired = 0
        now = time.monotonic()
        while self._heap and self._heap[0].deadline <= now:
            entry = heapq.heappop(self._heap)
            if entry.cancelled:
                continue
            entry.callback()
            fired += 1
            if entry.interval is not None and not entry.cancelled:
                entry.deadline = time.monotonic() + entry.interval
                heapq.heappush(self._heap, entry)
        return fired

    def has_timers(self) -> bool:
        return self.next_deadline() is not None

    # -- events ----------------------------------------------------------
    def post(self, event: Any) -> None:
        self.events.put(event)

    def wait_event(self, timeout: float | None) -> Any | None:
        try:
            return self.events.get(timeout=timeout)
        except queue.Empty:
            return None
