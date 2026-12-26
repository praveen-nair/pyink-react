"""Tests for mouse support: SGR parsing, Button, and the Windows decoder.

These cover the three layers that are exercisable headlessly:
  * key_parser.parse() turning SGR reports into MouseEvent objects,
  * the Button widget reacting to keyboard and synthesized mouse events,
  * InputReader._decode_mouse_event turning a Windows MOUSE_EVENT_RECORD's
    fields into the same SGR string the parser consumes.

Live cmd.exe behavior (a real mouse delivering MOUSE_EVENT_RECORDs) still
needs manual confirmation on the user's console, as with Shift-Tab.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import (
    MOUSE_LEFT,
    MOUSE_MOVE,
    MOUSE_PRESS,
    MOUSE_RELEASE,
    MOUSE_RIGHT,
    MOUSE_SCROLL,
    Box,
    Button,
    Text,
    enable_mouse,
    use_state,
)
from pyink_react.key_parser import parse
from pyink_react.mouse import MouseEvent


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


# --------------------------------------------------------------------------
# SGR parsing
# --------------------------------------------------------------------------

def _one(data: str):
    events = parse(data)
    assert len(events) == 1, events
    return events[0]


def test_sgr_left_press_zero_based():
    ev = _one("\x1b[<0;6;3M")
    assert isinstance(ev, MouseEvent)
    assert ev.action == MOUSE_PRESS
    assert ev.button == MOUSE_LEFT
    assert (ev.x, ev.y) == (5, 2)  # 1-based 6,3 -> 0-based 5,2


def test_sgr_negative_coords_parse_as_mouse_not_text():
    # Regression: Windows conhost reports a NEGATIVE row/col when the pointer
    # moves above/left of the window origin (e.g. "ESC[<35;69;-1M"). Those must
    # still parse as mouse events and be swallowed; otherwise they fall through
    # to the keyboard path and get inserted as literal text into a TextInput.
    raw = (
        "\x1b[<35;69;-1M\x1b[<35;68;-1M\x1b[<35;67;-1M"
        "\x1b[<35;65;-2M\x1b[<35;64;-2M"
    )
    events = parse(raw)
    assert len(events) == 5
    assert all(isinstance(e, MouseEvent) for e in events), "no text should leak"
    # negative rows/cols clamp to the 0 origin, never go negative
    assert all(e.y == 0 and e.x >= 0 for e in events)
    # a lone '-' field must not crash the parser
    assert isinstance(parse("\x1b[<35;-;-M")[0], MouseEvent)


def test_sgr_left_release():
    ev = _one("\x1b[<0;6;3m")
    assert ev.action == MOUSE_RELEASE
    assert ev.button == MOUSE_LEFT


def test_sgr_right_press():
    ev = _one("\x1b[<2;1;1M")
    assert ev.button == MOUSE_RIGHT
    assert ev.action == MOUSE_PRESS


def test_sgr_wheel_up_and_down():
    up = _one("\x1b[<64;1;1M")
    dn = _one("\x1b[<65;1;1M")
    assert up.action == MOUSE_SCROLL and up.scroll == -1
    assert dn.action == MOUSE_SCROLL and dn.scroll == 1


def test_sgr_drag_is_move_with_button():
    ev = _one("\x1b[<32;7;8M")
    assert ev.action == MOUSE_MOVE
    assert ev.button == MOUSE_LEFT


def test_sgr_ctrl_modifier():
    ev = _one("\x1b[<16;2;2M")
    assert ev.ctrl is True


def test_mixed_key_and_mouse_in_one_chunk():
    events = parse("a\x1b[<0;1;1M")
    assert events[0][0] == "a"          # key tuple
    assert isinstance(events[1], MouseEvent)


def test_arrow_key_still_parses_alongside_mouse_path():
    inp, key = _one("\x1b[C")
    assert key.right_arrow is True


def test_hits_rectangle():
    assert MouseEvent(x=5, y=2).hits(4, 1, 4, 3) is True
    assert MouseEvent(x=8, y=2).hits(4, 1, 4, 3) is False   # x past right edge
    assert MouseEvent(x=5, y=4).hits(4, 1, 4, 3) is False   # y below bottom


# --------------------------------------------------------------------------
# Button widget
# --------------------------------------------------------------------------

def _button_app(clicks):
    def App():
        count, set_count = use_state(0)

        def bump():
            clicks["n"] += 1
            set_count(count + 1)

        return Box(
            Text("header"),
            Button(label=f"Go {count}", on_click=bump, auto_focus=True),
            flex_direction="column",
        )

    return App


def test_button_keyboard_enter_activates():
    enable_mouse()
    clicks = {"n": 0}
    inst = ink.render(_button_app(clicks), output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\r")
    assert clicks["n"] == 1
    inst.unmount()


def test_button_space_activates():
    enable_mouse()
    clicks = {"n": 0}
    inst = ink.render(_button_app(clicks), output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input(" ")
    assert clicks["n"] == 1
    inst.unmount()


def test_button_records_a_zone():
    enable_mouse()
    clicks = {"n": 0}
    inst = ink.render(_button_app(clicks), output=FakeTTY())
    loop = _loop_of(inst)
    zids = [z for z in loop._last_zones if str(z).startswith("button:")]
    assert zids, loop._last_zones
    x, y, w, h = loop.zone_rect(zids[0])
    assert w > 0 and h > 0
    assert y >= 1  # drawn below the header line
    inst.unmount()


def test_button_click_inside_activates_outside_does_not():
    enable_mouse()
    clicks = {"n": 0}
    inst = ink.render(_button_app(clicks), output=FakeTTY())
    loop = _loop_of(inst)
    zids = [z for z in loop._last_zones if str(z).startswith("button:")]
    x, y, w, h = loop.zone_rect(zids[0])
    cx, cy = x + w // 2 + 1, y + h // 2 + 1  # 1-based center
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}M")
    loop._dispatch_input(f"\x1b[<0;{cx};{cy}m")
    assert clicks["n"] == 1
    # A click at the very top-left corner is outside the button.
    loop._dispatch_input("\x1b[<0;1;1M")
    loop._dispatch_input("\x1b[<0;1;1m")
    assert clicks["n"] == 1
    inst.unmount()


# --------------------------------------------------------------------------
# Windows MOUSE_EVENT_RECORD decoding (platform-independent math)
# --------------------------------------------------------------------------

def _decoder():
    from pyink_react.input_reader import InputReader

    r = InputReader.__new__(InputReader)
    r._win_mouse_buttons = 0
    r.painter = None
    return r


def test_windows_decode_left_press_and_release():
    r = _decoder()
    # left button down at console (5, 2): button_state=1, no flags
    seq = r._decode_mouse_event(5, 2, 0x0001, 0x0000, 0)
    assert seq == "\x1b[<0;6;3M"            # 0-based 5,2 -> 1-based 6,3
    # next record: button released (state 0)
    seq2 = r._decode_mouse_event(5, 2, 0x0000, 0x0000, 0)
    assert seq2 == "\x1b[<0;6;3m"           # lowercase m = release
    # round-trips back through the parser
    ev = parse(seq)[0]
    assert ev.action == MOUSE_PRESS and (ev.x, ev.y) == (5, 2)


def test_windows_decode_wheel_up():
    r = _decoder()
    # MOUSE_WHEELED flag, positive delta in high word
    seq = r._decode_mouse_event(0, 0, 0x00780000, 0x0004, 0)
    ev = parse(seq)[0]
    assert ev.action == MOUSE_SCROLL and ev.scroll == -1


def test_windows_decode_wheel_down():
    r = _decoder()
    # negative high word (0xFF88 << 16) -> scroll down
    seq = r._decode_mouse_event(0, 0, 0xFF880000, 0x0004, 0)
    ev = parse(seq)[0]
    assert ev.action == MOUSE_SCROLL and ev.scroll == 1


def test_windows_decode_bare_move_emits_motion():
    r = _decoder()
    # MOUSE_MOVED with no button held -> SGR motion, no-button code (35 = 32|3),
    # so hover handlers can track the pointer.
    seq = r._decode_mouse_event(3, 3, 0x0000, 0x0001, 0)
    assert seq == "\x1b[<35;4;4M"
    ev = parse(seq)[0]
    assert ev.action == "move" and ev.button == "none"


def test_button_hover_sets_color_via_move(monkeypatch):
    import pyink_react as ink
    from pyink_react import Box, Button, enable_mouse
    from pyink_react.style import strip_ansi

    enable_mouse()

    def App():
        # two buttons so the first (auto-focused) does not mask hover on the
        # second; focus color would otherwise win over hover color.
        return Box(
            Button(label="A", id="a", hover_color="yellow"),
            Button(label="B", id="b", hover_color="yellow"),
            flex_direction="row",
        )

    inst = ink.render(App, output=FakeTTY())
    loop = inst.unmount.__self__
    rb = loop.zone_rect("button:b")
    assert rb is not None
    before = loop._last_frame
    x, y, _w, _h = rb
    # bare move (SGR button 35 = motion, no button) into button B
    loop._dispatch_input(f"\x1b[<35;{x + 2 + 1};{y + 1 + 1}M")
    after = loop._last_frame
    assert after != before                      # hover triggered a re-render
    assert "33" in after                        # yellow ANSI appeared
    # move away -> hover clears, frame reverts
    loop._dispatch_input("\x1b[<35;200;200M")
    assert loop._last_frame == before
    inst.unmount()


def test_windows_decode_subtracts_frame_origin():
    # When the inline frame starts partway down the buffer, a click's absolute
    # row must be shifted into frame-relative space before becoming SGR.
    class _FakePainter:
        frame_origin_y = 13

    r = _decoder()
    r.painter = _FakePainter()
    # Click at absolute row 20 -> frame-relative row 7 -> SGR 1-based row 8.
    seq = r._decode_mouse_event(5, 20, 0x0001, 0x0000, 0)
    assert seq == "\x1b[<0;6;8m"[:-1] + "M"  # press, col 6, row 8
    ev = parse(seq)[0]
    assert (ev.x, ev.y) == (5, 7)
