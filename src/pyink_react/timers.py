"""Timer helpers wired to the active render loop.

``set_timeout`` / ``set_interval`` schedule a callback on the loop's
scheduler; the callback runs on the main loop thread, so it may call state
setters safely. They are only valid inside a rendered component (or an effect
/ handler of one), where a loop is active.
"""

from __future__ import annotations

from typing import Any, Callable

_NO_LOOP_MSG = (
    "Timers require an active render loop. set_timeout/set_interval are only "
    "valid inside a rendered component, effect, or input handler."
)


def set_timeout(callback: Callable[[], Any], seconds: float) -> object:
    from .reconciler import current_loop

    loop = current_loop()
    if loop is None:
        raise RuntimeError(_NO_LOOP_MSG)
    return loop.set_timeout(callback, seconds)


def clear_timeout(handle: object) -> None:
    from .reconciler import current_loop

    loop = current_loop()
    if loop is not None:
        loop.clear_timeout(handle)


def set_interval(callback: Callable[[], Any], seconds: float) -> object:
    from .reconciler import current_loop

    loop = current_loop()
    if loop is None:
        raise RuntimeError(_NO_LOOP_MSG)
    return loop.set_interval(callback, seconds)


def clear_interval(handle: object) -> None:
    from .reconciler import current_loop

    loop = current_loop()
    if loop is not None:
        loop.clear_interval(handle)
