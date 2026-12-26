"""Tests for the pure key parser (no TTY needed)."""

from __future__ import annotations

from pyink_react.key_parser import parse


def _one(data: str):
    events = parse(data)
    assert len(events) == 1, events
    return events[0]


def test_printable_char():
    inp, key = _one("a")
    assert inp == "a"
    assert not any(vars(key).values())


def test_enter():
    inp, key = _one("\r")
    assert inp == ""
    assert key.return_ is True


def test_newline_is_return():
    _inp, key = _one("\n")
    assert key.return_ is True


def test_tab():
    _inp, key = _one("\t")
    assert key.tab is True


def test_backspace_del_and_bs():
    assert parse("\x7f")[0][1].backspace is True
    assert parse("\x08")[0][1].backspace is True


def test_ctrl_letter():
    inp, key = _one("\x03")  # Ctrl+C
    assert inp == "c"
    assert key.ctrl is True

    inp, key = _one("\x01")  # Ctrl+A
    assert inp == "a"
    assert key.ctrl is True


def test_arrow_keys_csi():
    assert _one("\x1b[A")[1].up_arrow is True
    assert _one("\x1b[B")[1].down_arrow is True
    assert _one("\x1b[C")[1].right_arrow is True
    assert _one("\x1b[D")[1].left_arrow is True


def test_arrow_keys_ss3():
    assert _one("\x1bOA")[1].up_arrow is True
    assert _one("\x1bOD")[1].left_arrow is True


def test_home_end_delete_pageupdown():
    assert _one("\x1b[H")[1].home is True
    assert _one("\x1b[F")[1].end is True
    assert _one("\x1b[3~")[1].delete is True
    assert _one("\x1b[5~")[1].page_up is True
    assert _one("\x1b[6~")[1].page_down is True


def test_shift_tab():
    _inp, key = _one("\x1b[Z")
    assert key.shift is True and key.tab is True


def test_lone_escape():
    _inp, key = _one("\x1b")
    assert key.escape is True


def test_meta_char():
    inp, key = _one("\x1bx")
    assert inp == "x"
    assert key.meta is True


def test_multiple_chars_in_one_chunk():
    events = parse("abc")
    assert [e[0] for e in events] == ["a", "b", "c"]


def test_mixed_chunk():
    events = parse("a\x1b[Bz")
    assert events[0][0] == "a"
    assert events[1][1].down_arrow is True
    assert events[2][0] == "z"


# Modified CSI: xterm/conhost encode held modifiers as ESC[1;<mod><final> for
# arrows/home/end and ESC[3;<mod>~ for Delete, where mod = 1 + bitmask
# (shift=1, alt/meta=2, ctrl=4).
def test_shift_arrow():
    _inp, key = _one("\x1b[1;2C")
    assert key.right_arrow and key.shift and not key.ctrl
    _inp, key = _one("\x1b[1;2D")
    assert key.left_arrow and key.shift and not key.ctrl


def test_ctrl_arrow():
    _inp, key = _one("\x1b[1;5C")
    assert key.right_arrow and key.ctrl and not key.shift
    _inp, key = _one("\x1b[1;5D")
    assert key.left_arrow and key.ctrl and not key.shift


def test_ctrl_shift_arrow():
    _inp, key = _one("\x1b[1;6D")
    assert key.left_arrow and key.ctrl and key.shift


def test_shift_home_end():
    assert _one("\x1b[1;2H")[1].home and _one("\x1b[1;2H")[1].shift
    assert _one("\x1b[1;2F")[1].end and _one("\x1b[1;2F")[1].shift


def test_ctrl_delete():
    _inp, key = _one("\x1b[3;5~")
    assert key.delete and key.ctrl


def test_modified_csi_does_not_leak_text_into_stream():
    events = parse("\x1b[1;2C\x1b[1;5Dx")
    assert len(events) == 3
    assert events[0][1].right_arrow and events[0][1].shift
    assert events[1][1].left_arrow and events[1][1].ctrl
    assert events[2][0] == "x"
