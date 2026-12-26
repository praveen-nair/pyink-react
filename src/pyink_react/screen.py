"""Screen-mode flag. Inline by default; alternate-screen is opt-in.

Mirrors the decision that ``set_alternate_screen()`` is called before
``render(...)``. The flag is read by the painter when the live renderer starts.
"""

from __future__ import annotations

_use_alternate_screen = False
_use_mouse = False


def set_alternate_screen(enabled: bool = True) -> None:
    """Switch the next ``render(...)`` to the alternate screen (or back).

    Call before :func:`pyink_react.render`. ``set_alternate_screen()`` turns it
    on; ``set_alternate_screen(False)`` turns it off again.
    """
    global _use_alternate_screen
    _use_alternate_screen = bool(enabled)


def uses_alternate_screen() -> bool:
    return _use_alternate_screen


def enable_mouse(enabled: bool = True) -> None:
    """Enable mouse reporting for the next ``render(...)`` (or disable it).

    Call before :func:`pyink_react.render`, mirroring
    :func:`set_alternate_screen`. When on, the renderer puts the terminal into
    mouse-reporting mode so clicks, movement and the wheel reach ``use_mouse``
    handlers and clickable widgets (:class:`~pyink_react.Button`).

    Note: while mouse mode is on, the terminal's own text selection / copy is
    suspended (the app receives the drags instead). It is opt-in for that
    reason, and it is restored automatically when the app exits.
    """
    global _use_mouse
    _use_mouse = bool(enabled)


def uses_mouse() -> bool:
    return _use_mouse
