"""The live renderer entry point: ``render(App)``.

Selects the painter based on screen mode: inline redraw (the default) or the
alternate-screen buffer when ``set_alternate_screen(True)`` was called before
``render``. Both painters share the same start/paint/clear/freeze surface, so
the render loop is unaware of the choice.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any, Callable, TextIO

from .element import Element
from .painter import AlternatePainter, InlinePainter
from .reconciler import RenderLoop
from .screen import uses_alternate_screen


@dataclass
class Instance:
    """Handle returned by ``render``, mirroring Ink's render instance."""

    rerender: Callable[..., None]
    unmount: Callable[[BaseException | None], None]
    wait_until_exit: Callable[[], Any]
    clear: Callable[[], None]


def render(
    app: Element | Callable[..., Any],
    *,
    output: TextIO | None = None,
    input: Any = None,
    exit_on_ctrl_c: bool = True,
    patch_console: bool = True,
    theme: Any = None,
    **props: Any,
) -> Instance:
    """Mount ``app`` and start the live render loop.

    Returns an :class:`Instance` with ``rerender``, ``unmount``,
    ``wait_until_exit`` and ``clear``, matching Ink's API.

    An :class:`~pyink_react.element.Element` or a component callable is
    accepted. A bare Element renders once (it has no hooks to re-run); a
    callable is re-invoked on every state change.

    Pass ``theme=`` a :class:`~pyink_react.theme.Theme` (e.g. ``ink.MONO``) to
    re-skin every themed widget for this app; it defaults to ``ink.DEFAULT``.
    """
    stream = output or sys.stdout
    painter = AlternatePainter(stream) if uses_alternate_screen() else InlinePainter(stream)

    # A plain Element has no component function to re-run, so wrap it.
    root: Callable[..., Any]
    if isinstance(app, Element):
        root = lambda: app  # noqa: E731
    else:
        root = app

    loop = RenderLoop(
        root,
        props,
        painter,
        exit_on_ctrl_c=exit_on_ctrl_c,
        stdin=input,
        theme=theme,
    )
    loop.mount()

    return Instance(
        rerender=loop.rerender,
        unmount=loop.unmount,
        wait_until_exit=loop.wait_until_exit,
        clear=loop.clear,
    )
