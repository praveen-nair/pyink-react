"""Keyboard key model passed to ``use_input`` handlers.

Mirrors Ink's ``key`` object: a set of booleans describing modifier and
special keys alongside the raw ``input`` string. See ``input_reader.py`` for
the parser that produces ``(input, Key)`` from raw terminal bytes.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Key:
    up_arrow: bool = False
    down_arrow: bool = False
    left_arrow: bool = False
    right_arrow: bool = False
    page_down: bool = False
    page_up: bool = False
    return_: bool = False  # Enter; trailing underscore avoids the keyword
    escape: bool = False
    ctrl: bool = False
    shift: bool = False
    tab: bool = False
    backspace: bool = False
    delete: bool = False
    meta: bool = False
    home: bool = False
    end: bool = False
