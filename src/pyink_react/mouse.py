"""Mouse event model passed to ``use_mouse`` handlers.

A ``MouseEvent`` describes one reported pointer action: a button press or
release, movement, or a wheel scroll, with the cell coordinates where it
happened. Coordinates are ZERO-BASED and measured from the top-left of the
rendered frame (column ``x``, row ``y``), matching the geometry that
``layout.measure_zones`` produces — so a handler can hit-test an event against
a widget's rectangle directly.

The reader (input_reader.py) turns raw terminal mouse reports — SGR sequences
on VT terminals, ``MOUSE_EVENT_RECORD``s on the Windows console — into the SGR
form, and ``key_parser.parse`` decodes that into these events. One code path
handles both platforms.
"""

from __future__ import annotations

from dataclasses import dataclass

# Actions.
MOUSE_PRESS = "press"
MOUSE_RELEASE = "release"
MOUSE_MOVE = "move"
MOUSE_SCROLL = "scroll"

# Buttons. ``MOUSE_NONE`` is used for a plain move with no button held.
MOUSE_LEFT = "left"
MOUSE_MIDDLE = "middle"
MOUSE_RIGHT = "right"
MOUSE_NONE = "none"


@dataclass(frozen=True)
class MouseEvent:
    """A single mouse report.

    ``x``/``y`` are zero-based cell coordinates from the top-left of the frame.
    ``action`` is one of ``press``/``release``/``move``/``scroll``.
    ``button`` is ``left``/``middle``/``right``/``none``.
    For a ``scroll`` action, ``scroll`` is ``-1`` (up / away) or ``1`` (down /
    toward the user); it is ``0`` otherwise.
    ``shift``/``ctrl``/``meta`` report the modifier keys held, when the
    terminal includes them.
    """

    x: int
    y: int
    action: str = MOUSE_PRESS
    button: str = MOUSE_LEFT
    scroll: int = 0
    shift: bool = False
    ctrl: bool = False
    meta: bool = False

    def is_press(self, button: str = MOUSE_LEFT) -> bool:
        return self.action == MOUSE_PRESS and self.button == button

    def is_release(self, button: str = MOUSE_LEFT) -> bool:
        return self.action == MOUSE_RELEASE and self.button == button

    def hits(self, x: int, y: int, width: int, height: int) -> bool:
        """True when this event's cell falls inside the given rectangle."""
        return x <= self.x < x + width and y <= self.y < y + height
