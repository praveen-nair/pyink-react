"""Tests for the widgets: TextInput, Select, Spinner, ProgressBar."""

from __future__ import annotations

import io
import threading

import pyink_react as ink
from pyink_react import (
    Box,
    Button,
    Clickable,
    MultiSelect,
    ProgressBar,
    Select,
    Spinner,
    Tabs,
    Text,
    TextArea,
    TextInput,
    enable_mouse,
    use_state,
)
from pyink_react.render_to_string import render_to_string
from pyink_react.style import strip_ansi, visible_width


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def _frame(loop):
    return strip_ansi(loop._last_frame)


# --------------------------------------------------------------------------
# ProgressBar
# --------------------------------------------------------------------------

def test_progress_bar_fill():
    out = strip_ansi(render_to_string(lambda: ProgressBar(value=0.5, width=10)))
    assert len(out) == 10
    assert out.count("█") == 5
    assert out.count("░") == 5


def test_progress_bar_clamps():
    assert strip_ansi(render_to_string(lambda: ProgressBar(value=2.0, width=6))) == "██████"
    assert strip_ansi(render_to_string(lambda: ProgressBar(value=-1.0, width=6))) == "░░░░░░"


def test_disabled_button_renders_without_color_error():
    # Regression: disabled Button used an invalid rich color ("gray") and
    # crashed with ColorParseError on render. Button uses use_focus, so it
    # needs a real render loop (render_to_string has no fiber context).
    inst = ink.render(
        lambda: Button(label="Off", on_click=lambda: None, disabled=True),
        output=FakeTTY(),
    )
    frame = strip_ansi(inst.unmount.__self__._last_frame)
    assert "Off" in frame
    inst.unmount()


# --------------------------------------------------------------------------
# TextInput
# --------------------------------------------------------------------------

def _text_app():
    def App():
        val, setval = use_state("")
        return Box(TextInput(value=val, on_change=setval, placeholder="ph"))
    return App


def test_text_input_placeholder_when_empty():
    buf = FakeTTY()
    inst = ink.render(_text_app(), output=buf)
    loop = _loop_of(inst)
    assert "ph" in _frame(loop)
    inst.unmount()


def test_text_input_typing_inserts():
    buf = FakeTTY()
    inst = ink.render(_text_app(), output=buf)
    loop = _loop_of(inst)
    for ch in "abc":
        loop._dispatch_input(ch)
    assert _frame(loop).startswith("abc")
    inst.unmount()


def test_text_input_cursor_move_and_insert():
    buf = FakeTTY()
    inst = ink.render(_text_app(), output=buf)
    loop = _loop_of(inst)
    for ch in "abc":
        loop._dispatch_input(ch)
    loop._dispatch_input("\x1b[D")  # left (cursor between b and c)
    loop._dispatch_input("X")
    assert _frame(loop).replace(" ", "").startswith("abXc")
    inst.unmount()


def test_text_input_backspace():
    buf = FakeTTY()
    inst = ink.render(_text_app(), output=buf)
    loop = _loop_of(inst)
    for ch in "abc":
        loop._dispatch_input(ch)
    loop._dispatch_input("\x7f")  # delete 'c'
    loop._dispatch_input("\x08")  # alt backspace code, delete 'b'
    assert _frame(loop).replace(" ", "").startswith("a")
    assert "b" not in _frame(loop).replace(" ", "")[:3]
    inst.unmount()


def test_text_input_mask_and_submit():
    submitted = []

    def App():
        val, setval = use_state("")
        return Box(TextInput(value=val, on_change=setval, mask="*",
                             on_submit=lambda v: submitted.append(v)))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    for ch in "pw1":
        loop._dispatch_input(ch)
    assert _frame(loop).startswith("***")
    assert "pw1" not in _frame(loop)  # real value is masked on screen
    loop._dispatch_input("\r")
    assert submitted == ["pw1"]
    inst.unmount()


def test_text_input_inactive_ignores_keys():
    def App():
        val, setval = use_state("x")
        return Box(TextInput(value=val, on_change=setval, focus=False))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("y")  # should be ignored (focus=False)
    assert "y" not in _frame(loop)
    inst.unmount()


# --------------------------------------------------------------------------
# Select
# --------------------------------------------------------------------------

def _select_app(chosen):
    def App():
        return Box(Select(
            items=[{"label": "A", "value": 1}, {"label": "B", "value": 2}, {"label": "C", "value": 3}],
            on_select=lambda it: chosen.append(it["value"]),
        ))
    return App


def test_select_initial_highlights_first():
    buf = FakeTTY()
    inst = ink.render(_select_app([]), output=buf)
    loop = _loop_of(inst)
    lines = _frame(loop).split("\n")
    assert lines[0].startswith("❯")
    inst.unmount()


def test_select_down_and_enter():
    chosen = []
    buf = FakeTTY()
    inst = ink.render(_select_app(chosen), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[B")  # down -> B
    loop._dispatch_input("\r")
    assert chosen == [2]
    inst.unmount()


def test_select_up_wraps():
    chosen = []
    buf = FakeTTY()
    inst = ink.render(_select_app(chosen), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[A")  # up from first -> wraps to C
    loop._dispatch_input("\r")
    assert chosen == [3]
    inst.unmount()


def test_select_accepts_plain_strings():
    chosen = []

    def App():
        return Box(Select(items=["one", "two"], on_select=lambda it: chosen.append(it["value"])))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\r")
    assert chosen == ["one"]
    inst.unmount()


def test_select_custom_item_component():
    # Ink-style component injection: item_component overrides label rendering.
    def item_component(item, selected):
        return Text(("[x] " if selected else "[ ] ") + item["label"])

    def App():
        return Box(Select(
            items=[{"label": "A", "value": 1}, {"label": "B", "value": 2}],
            item_component=item_component,
        ))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    frame = _frame(loop)
    assert "[x] A" in frame   # selected row uses the custom renderer
    assert "[ ] B" in frame   # unselected row too
    inst.unmount()


def test_select_custom_indicator_component():
    def indicator_component(item, selected):
        return Text("> " if selected else ". ")

    def App():
        return Box(Select(
            items=["one", "two"],
            indicator_component=indicator_component,
        ))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    lines = _frame(loop).split("\n")
    assert lines[0].startswith("> ")   # selected uses custom indicator
    assert lines[1].startswith(". ")   # unselected uses custom indicator
    inst.unmount()


def test_select_defaults_unchanged_without_injection():
    # No injection props -> identical to the previous built-in rendering.
    buf = FakeTTY()
    inst = ink.render(_select_app([]), output=buf)
    loop = _loop_of(inst)
    lines = _frame(loop).split("\n")
    assert lines[0].startswith("❯ A")
    assert lines[1].startswith("  B")
    inst.unmount()


# --------------------------------------------------------------------------
# Spinner
# --------------------------------------------------------------------------

def test_spinner_animates_on_loop():
    def App():
        return Box(Spinner(type="line"), Text(" loading"))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    threading.Timer(0.4, inst.unmount).start()
    inst.wait_until_exit()
    out = strip_ansi(buf.getvalue())
    seen = {c for c in out if c in "|/-\\"}
    assert len(seen) > 1  # more than one frame rendered => it animated


def test_spinner_renders_a_frame():
    # Spinner uses hooks, so it must render inside a render context.
    def App():
        return Box(Spinner(type="dots"))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    out = _frame(loop)
    assert out and out[0] in "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    inst.unmount()


# --------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------

def _tabs_app(on_change=None):
    def App():
        return Tabs(
            items=[
                {"label": "One", "content": Text("content-1")},
                {"label": "Two", "content": Text("content-2")},
                {"label": "Three", "content": Text("content-3")},
            ],
            on_change=on_change,
        )

    return App


def test_tabs_shows_first_tab_content_by_default():
    buf = FakeTTY()
    inst = ink.render(_tabs_app(), output=buf)
    loop = _loop_of(inst)
    frame = _frame(loop)
    assert "One" in frame and "Two" in frame and "Three" in frame  # all headers
    assert "content-1" in frame
    assert "content-2" not in frame
    inst.unmount()


def test_tabs_right_arrow_switches_and_wraps():
    changes = []
    buf = FakeTTY()
    inst = ink.render(_tabs_app(on_change=lambda it: changes.append(it["label"])),
                      output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[C")  # right -> Two
    assert "content-2" in _frame(loop)
    loop._dispatch_input("\x1b[C")  # right -> Three
    assert "content-3" in _frame(loop)
    loop._dispatch_input("\x1b[C")  # right -> wraps to One
    assert "content-1" in _frame(loop)
    assert changes == ["Two", "Three", "One"]
    inst.unmount()


def test_tabs_left_arrow_wraps_backwards():
    buf = FakeTTY()
    inst = ink.render(_tabs_app(), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[D")  # left from first -> wraps to Three
    assert "content-3" in _frame(loop)
    inst.unmount()


def test_tabs_content_component_keeps_its_own_hook_state():
    """A tab panel that is a component keeps its state; switching away and back
    re-mounts it fresh (its fiber is pruned when not shown)."""
    def Counter():
        n, set_n = use_state(0)
        return Text(f"count-{n}")

    def App():
        return Tabs(items=[
            {"label": "A", "content": Counter},
            {"label": "B", "content": Text("plain-b")},
        ])

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    assert "count-0" in _frame(loop)
    loop._dispatch_input("\x1b[C")  # -> B
    assert "plain-b" in _frame(loop)
    assert "count-0" not in _frame(loop)
    loop._dispatch_input("\x1b[C")  # wraps -> A again, fresh mount
    assert "count-0" in _frame(loop)
    inst.unmount()


# --------------------------------------------------------------------------
# PasswordInput
# --------------------------------------------------------------------------

def test_password_input_masks_and_submits():
    from pyink_react import PasswordInput

    submitted = []

    def App():
        val, setval = use_state("")
        return Box(PasswordInput(value=val, on_change=setval,
                                 on_submit=lambda v: submitted.append(v)))

    buf = FakeTTY()
    inst = ink.render(App, output=buf)
    loop = _loop_of(inst)
    for ch in "s3cret":
        loop._dispatch_input(ch)
    frame = _frame(loop)
    assert frame.startswith("******")       # masked on screen
    assert "s3cret" not in frame             # real value never shown
    loop._dispatch_input("\r")
    assert submitted == ["s3cret"]           # parent still gets the real value
    inst.unmount()


# --------------------------------------------------------------------------
# ConfirmInput
# --------------------------------------------------------------------------

def _confirm_app(answers, default=True):
    from pyink_react import ConfirmInput

    def App():
        return Box(ConfirmInput(label="OK?", default=default,
                                on_submit=lambda a: answers.append(a)))
    return App


def test_confirm_input_shows_hint_for_default():
    buf = FakeTTY()
    inst = ink.render(_confirm_app([], default=True), output=buf)
    assert "(Y/n)" in _frame(_loop_of(inst))
    inst.unmount()

    buf2 = FakeTTY()
    inst2 = ink.render(_confirm_app([], default=False), output=buf2)
    assert "(y/N)" in _frame(_loop_of(inst2))
    inst2.unmount()


def test_confirm_input_y_and_n():
    answers = []
    buf = FakeTTY()
    inst = ink.render(_confirm_app(answers), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("y")
    assert answers == [True]
    loop._dispatch_input("n")
    assert answers == [True, False]
    inst.unmount()


def test_confirm_input_enter_uses_default():
    answers = []
    buf = FakeTTY()
    inst = ink.render(_confirm_app(answers, default=False), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\r")
    assert answers == [False]   # Enter picks the default
    inst.unmount()


def test_confirm_input_ignores_other_keys():
    answers = []
    buf = FakeTTY()
    inst = ink.render(_confirm_app(answers), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("q")   # not y/n/Enter -> no answer yet
    assert answers == []
    inst.unmount()


# --------------------------------------------------------------------------
# MultiSelect
# --------------------------------------------------------------------------

def _multi_app(submitted, defaults=None):
    from pyink_react import MultiSelect

    def App():
        return Box(MultiSelect(
            items=[{"label": "Py", "value": "py"},
                   {"label": "Rs", "value": "rs"},
                   {"label": "Go", "value": "go"}],
            defaults=defaults,
            on_submit=lambda chosen: submitted.append([c["value"] for c in chosen]),
        ))
    return App


def test_multi_select_toggle_and_submit():
    submitted = []
    buf = FakeTTY()
    inst = ink.render(_multi_app(submitted), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input(" ")        # check Py (highlighted first)
    loop._dispatch_input("\x1b[B")   # down -> Rs
    loop._dispatch_input("\x1b[B")   # down -> Go
    loop._dispatch_input(" ")        # check Go
    loop._dispatch_input("\r")       # submit
    assert submitted == [["py", "go"]]
    inst.unmount()


def test_multi_select_toggle_off():
    submitted = []
    buf = FakeTTY()
    inst = ink.render(_multi_app(submitted), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input(" ")   # check Py
    loop._dispatch_input(" ")   # uncheck Py
    loop._dispatch_input("\r")
    assert submitted == [[]]
    inst.unmount()


def test_multi_select_defaults_start_checked():
    submitted = []
    buf = FakeTTY()
    inst = ink.render(_multi_app(submitted, defaults=["rs"]), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\r")   # submit immediately
    assert submitted == [["rs"]]
    inst.unmount()


def test_multi_select_up_wraps():
    submitted = []
    buf = FakeTTY()
    inst = ink.render(_multi_app(submitted), output=buf)
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[A")   # up from first -> wraps to Go
    loop._dispatch_input(" ")        # check Go
    loop._dispatch_input("\r")
    assert submitted == [["go"]]
    inst.unmount()


# --------------------------------------------------------------------------
# Link
# --------------------------------------------------------------------------

def test_link_emits_osc8_hyperlink():
    from pyink_react import Link
    from pyink_react import style as style_mod
    from pyink_react.style import set_styling_enabled, visible_width

    prev = style_mod._STYLING_ENABLED
    set_styling_enabled(True)
    try:
        buf = FakeTTY()
        inst = ink.render(lambda: Box(Link("docs", url="https://example.com")),
                          output=buf)
        loop = _loop_of(inst)
        raw = loop._last_frame
        assert "\x1b]8;" in raw                    # OSC 8 hyperlink present
        assert "https://example.com" in raw        # url carried in the escape
        assert "docs" in strip_ansi(raw)           # label visible
        # the hyperlink escape must carry zero visible width
        link_line = [ln for ln in raw.split("\n") if "docs" in strip_ansi(ln)][0]
        assert visible_width(link_line) == len("docs")
        inst.unmount()
    finally:
        set_styling_enabled(prev)


def test_link_defaults_label_to_url():
    from pyink_react import Link

    out = strip_ansi(render_to_string(lambda: Link(url="https://x.io")))
    assert "x.io" in out


# --- mouse clicks on widgets -------------------------------------------------
# Zones are measured in zero-based cell coords from the frame's top-left; SGR
# mouse reports are 1-based, so a click on cell (x, y) is sent as x+1 / y+1.
# Button 0 = left; trailing "M" = press, "m" = release.

def _click_zone(loop, zone_id):
    """Dispatch a left press+release at the centre of a measured zone."""
    x, y, w, h = loop._last_zones[zone_id][:4]
    cx, cy = x + w // 2, y + h // 2
    loop._dispatch_input(f"\x1b[<0;{cx + 1};{cy + 1}M")
    loop._dispatch_input(f"\x1b[<0;{cx + 1};{cy + 1}m")


def _zone_ending(loop, suffix):
    return [k for k in loop._last_zones if str(k).endswith(suffix)][0]


def test_tabs_click_selects_tab_and_fires_callbacks():
    enable_mouse()
    changes, clicks = [], []

    def App():
        return Tabs(
            items=[
                {"label": "Home", "content": Text("home-body")},
                {"label": "Stats", "content": Text("stats-body")},
            ],
            on_change=lambda it: changes.append(it["label"]),
            on_click=lambda it, i: clicks.append((it["label"], i)),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "home-body" in _frame(loop)
    _click_zone(loop, _zone_ending(loop, ":1"))  # click the Stats tab
    assert "stats-body" in _frame(loop)
    assert changes == ["Stats"]
    assert clicks == [("Stats", 1)]
    inst.unmount()


def test_select_click_highlights_and_selects_row():
    enable_mouse()
    picked = []

    def App():
        return Select(
            items=[{"label": "A", "value": 1},
                   {"label": "B", "value": 2},
                   {"label": "C", "value": 3}],
            on_select=lambda it: picked.append(it["value"]),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _click_zone(loop, _zone_ending(loop, ":2"))  # click row C
    assert picked == [3]
    # the clicked row is now the highlighted one (indicator moved to it)
    lines = [ln for ln in _frame(loop).splitlines() if ln.strip()]
    assert lines[2].lstrip().startswith("\u276f")  # ❯ on row C
    inst.unmount()


def test_multiselect_click_toggles_checkbox():
    enable_mouse()
    submitted = []

    def App():
        return MultiSelect(
            items=["x", "y", "z"],
            on_submit=lambda items: submitted.append([i["value"] for i in items]),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _click_zone(loop, _zone_ending(loop, ":0"))  # check x
    _click_zone(loop, _zone_ending(loop, ":2"))  # check z
    frame = _frame(loop)
    assert "\u25c9 x" in frame   # ◉ x checked
    assert "\u25ef y" in frame   # ◯ y unchecked
    assert "\u25c9 z" in frame   # ◉ z checked
    loop._dispatch_input("\r")   # Enter submits
    assert submitted == [["x", "z"]]
    inst.unmount()


def test_clickable_fires_on_click_and_on_hover():
    enable_mouse()
    hits, hovers = [], []

    def App():
        return Clickable(
            Text("CLICK ME"),
            on_click=lambda: hits.append(1),
            on_hover=lambda entering: hovers.append(entering),
            border_style="round",
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    zid = [k for k in loop._last_zones if str(k).startswith("clickable")][0]
    _click_zone(loop, zid)
    x, y, w, h = loop._last_zones[zid][:4]
    # button code 35 = pointer move with no button held
    loop._dispatch_input(f"\x1b[<35;{x + 2};{y + 1}M")        # move inside -> enter
    loop._dispatch_input(f"\x1b[<35;{x + 100};{y + 100}M")    # move away -> leave
    assert hits == [1]
    assert hovers == [True, False]
    inst.unmount()


def test_tabs_click_into_panel_with_clickable_widget_no_slot_collision():
    """Regression: clicking a tab whose panel is a hooked component that itself
    uses use_clickable (Select) must not collide fiber slots.

    The header labels (clickable components) and the body panels live under the
    Tabs component; if the header is a bare intrinsic Box, its labels key child
    fibers 0,2,4... against the SAME fiber as the panels (1,2,3...), so a label's
    use_clickable MouseSlot lands where a panel's use_state slot is expected
    ('MouseSlot' object has no attribute 'value'). The header is wrapped in its
    own component to isolate those fibers.
    """
    enable_mouse()
    picked = []

    def ListPanel():
        return Select(
            items=[{"label": "Red", "value": "red"},
                   {"label": "Green", "value": "green"}],
            on_select=lambda it: picked.append(it["value"]),
        )

    def App():
        return Tabs(items=[
            {"label": "Text", "content": Text("text-body")},
            {"label": "List", "content": ListPanel},
            {"label": "Done", "content": Text("done-body")},
        ])

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    assert "text-body" in _frame(loop)
    # Click the List tab -> resolves ListPanel (-> Select -> use_clickable rows).
    _click_zone(loop, _zone_ending(loop, ":1"))          # the List tab label
    frame = _frame(loop)
    assert "Red" in frame and "Green" in frame            # panel rendered, no crash
    assert "text-body" not in frame                       # switched away from Text
    inst.unmount()


def test_tabs_click_panel_row_after_switch():
    enable_mouse()
    picked = []

    def ListPanel():
        return Select(
            items=[{"label": "Red", "value": "red"},
                   {"label": "Green", "value": "green"},
                   {"label": "Blue", "value": "blue"}],
            on_select=lambda it: picked.append(it["value"]),
        )

    def App():
        return Tabs(items=[
            {"label": "Text", "content": Text("text-body")},
            {"label": "List", "content": ListPanel},
        ])

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _click_zone(loop, _zone_ending(loop, ":1"))          # switch to List tab
    # click the Blue row (select zone ending ":2")
    sel = [k for k in loop._last_zones if str(k).startswith("select") and str(k).endswith(":2")][0]
    _click_zone(loop, sel)
    assert picked == ["blue"]
    inst.unmount()


# --- TextInput / TextArea caret placement & selection -------------------------
# Copy is bound to Ctrl+Y (0x19); Ctrl+C is reserved by the loop for interrupt.
_COPY = "\x19"


def _ti_zone(loop):
    return [k for k in loop._last_zones if str(k).startswith("textinput:")][0]


def _ta_zone(loop):
    return [k for k in loop._last_zones if str(k).startswith("textarea:")][0]


def test_textinput_shift_arrow_selects_and_copies():
    enable_mouse()
    copied = []

    def App():
        v, sv = use_state("hello world")
        return Box(TextInput(value=v, on_change=sv, on_copy=copied.append))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    for _ in range(3):            # shift+left x3 -> select the last 3 chars
        loop._dispatch_input("\x1b[1;2D")
    loop._dispatch_input(_COPY)
    assert copied[-1] == "rld"
    inst.unmount()


def test_textinput_ctrl_shift_arrow_selects_word():
    enable_mouse()
    copied = []

    def App():
        v, sv = use_state("hello world")
        return Box(TextInput(value=v, on_change=sv, on_copy=copied.append))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[1;6D")   # ctrl+shift+left -> select the whole word
    loop._dispatch_input(_COPY)
    assert copied[-1] == "world"
    inst.unmount()


def test_textinput_ctrl_a_then_type_replaces_all():
    enable_mouse()
    seen = {}

    def App():
        v, sv = use_state("hello world")

        def oc(nv):
            seen["v"] = nv
            sv(nv)

        return Box(TextInput(value=v, on_change=oc))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x01")   # ctrl+a selects everything
    loop._dispatch_input("X")      # typing replaces the selection
    assert seen["v"] == "X"
    inst.unmount()


def test_textinput_click_positions_caret():
    enable_mouse()
    seen = {}

    def App():
        v, sv = use_state("hello world")

        def oc(nv):
            seen["v"] = nv
            sv(nv)

        return Box(TextInput(value=v, on_change=oc))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = loop._last_zones[_ti_zone(loop)][:4]
    # Click on column 5 (between "hello" and " world"), then insert a dash.
    loop._dispatch_input(f"\x1b[<0;{x + 5 + 1};{y + 1}M")
    loop._dispatch_input(f"\x1b[<0;{x + 5 + 1};{y + 1}m")
    loop._dispatch_input("-")
    assert seen["v"] == "hello- world"
    inst.unmount()


def test_textinput_drag_selects_range():
    enable_mouse()
    copied = []

    def App():
        v, sv = use_state("hello world")
        return Box(TextInput(value=v, on_change=sv, on_copy=copied.append))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = loop._last_zones[_ti_zone(loop)][:4]
    loop._dispatch_input(f"\x1b[<0;{x + 0 + 1};{y + 1}M")    # press at col 0
    loop._dispatch_input(f"\x1b[<32;{x + 5 + 1};{y + 1}M")   # drag (motion+left) to col 5
    loop._dispatch_input(f"\x1b[<0;{x + 5 + 1};{y + 1}m")    # release
    loop._dispatch_input(_COPY)
    assert copied[-1] == "hello"
    inst.unmount()


def test_textinput_copy_uses_real_value_not_mask():
    enable_mouse()
    copied = []

    def App():
        v, sv = use_state("secret")
        return Box(TextInput(value=v, on_change=sv, on_copy=copied.append, mask="*"))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x01")       # select all
    loop._dispatch_input(_COPY)
    assert copied[-1] == "secret"      # not "******"
    inst.unmount()


def test_textarea_shift_up_selects_across_lines():
    enable_mouse()
    copied = []

    def App():
        v, sv = use_state("abc\ndef\nghi")
        return Box(TextArea(value=v, on_change=sv, on_copy=copied.append))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("\x1b[1;2A")   # shift+up from end -> selects "\nghi"
    loop._dispatch_input(_COPY)
    assert copied[-1] == "\nghi"
    inst.unmount()


def test_textarea_click_positions_caret_on_line():
    enable_mouse()
    seen = {}

    def App():
        v, sv = use_state("abc\ndef\nghi")

        def oc(nv):
            seen["v"] = nv
            sv(nv)

        return Box(TextArea(value=v, on_change=oc))

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    x, y, w, h = loop._last_zones[_ta_zone(loop)][:4]
    # Click line index 1 ("def"), column 1 -> flat offset 5, then insert "*".
    loop._dispatch_input(f"\x1b[<0;{x + 1 + 1};{y + 1 + 1}M")
    loop._dispatch_input(f"\x1b[<0;{x + 1 + 1};{y + 1 + 1}m")
    loop._dispatch_input("*")
    assert seen["v"] == "abc\nd*ef\nghi"
    inst.unmount()


# --------------------------------------------------------------------------
# Line
# --------------------------------------------------------------------------


def test_line_plain_fills_width():
    from pyink_react import Line

    out = strip_ansi(render_to_string(lambda: Line(width=20))).rstrip()
    assert out == "─" * 20
    assert visible_width(out) == 20


def test_line_left_align():
    from pyink_react import Line

    out = strip_ansi(render_to_string(lambda: Line("Hi", align="left", width=20))).rstrip()
    assert out.startswith("Hi")
    assert visible_width(out) == 20


def test_line_right_align():
    from pyink_react import Line

    out = strip_ansi(render_to_string(lambda: Line("End", align="right", width=20, char="="))).rstrip()
    assert out.endswith("End")
    assert out.startswith("=")
    assert visible_width(out) == 20


def test_line_center_align():
    from pyink_react import Line

    out = strip_ansi(render_to_string(lambda: Line("Mid", align="center", width=21))).rstrip()
    assert "Mid" in out
    assert out.index("Mid") > 0  # fill before the label
    assert visible_width(out) == 21


def test_line_truncates_overlong_label():
    from pyink_react import Line

    out = strip_ansi(render_to_string(lambda: Line("way too long a label", width=8))).rstrip()
    assert visible_width(out) <= 8


def test_line_styled_has_ansi():
    from pyink_react import Line

    styled = render_to_string(
        lambda: Line("Build", color="cyan", text_color="yellow", bold=True, width=24),
        styled=True,
    )
    assert "\x1b[" in styled  # fill/text color produce escapes


# --------------------------------------------------------------------------
# get_screen_size
# --------------------------------------------------------------------------


def test_get_screen_size_no_loop_returns_terminal_size():
    from pyink_react import Size, get_screen_size

    s = get_screen_size()
    assert isinstance(s, Size)
    assert s.width > 0 and s.height > 0


def test_get_screen_size_in_loop_and_element():
    from pyink_react import Box, Size, Text, get_screen_size, use_effect

    captured = {}

    def App():
        def after():
            captured["screen"] = get_screen_size()
            captured["box"] = get_screen_size("szbox")

        use_effect(after, [])
        return Box(
            Box(Text("x"), width=10, height=4).with_props(_zone_id="szbox"),
            flex_direction="column",
        )

    inst = ink.render(App, output=FakeTTY())
    import time

    time.sleep(0.2)
    inst.unmount()
    assert isinstance(captured.get("screen"), Size)
    assert isinstance(captured.get("box"), Size)
    assert captured["box"].width == 10
    assert captured["box"].height == 4


def test_get_screen_size_unknown_element_is_none():
    from pyink_react import Box, Text, get_screen_size, use_effect

    captured = {}

    def App():
        def after():
            captured["missing"] = get_screen_size("nope")

        use_effect(after, [])
        return Box(Text("x"))

    inst = ink.render(App, output=FakeTTY())
    import time

    time.sleep(0.15)
    inst.unmount()
    assert captured.get("missing") is None


def test_get_screen_size_accepts_element_object():
    from pyink_react import Box, Size, Text, get_screen_size, use_effect

    captured = {}
    tagged = Box(Text("x"), width=6, height=2).with_props(_zone_id="obj1")

    def App():
        def after():
            captured["via_obj"] = get_screen_size(tagged)

        use_effect(after, [])
        return Box(tagged, flex_direction="column")

    inst = ink.render(App, output=FakeTTY())
    import time

    time.sleep(0.15)
    inst.unmount()
    assert isinstance(captured.get("via_obj"), Size)
    assert captured["via_obj"].width == 6
    assert captured["via_obj"].height == 2


# --------------------------------------------------------------------------
# Placeholder support (TextInput / TextArea)
# --------------------------------------------------------------------------


def test_textinput_placeholder_renders_when_empty():
    from pyink_react import TextInput

    inst = ink.render(
        lambda: TextInput(value="", placeholder="enter name", focus=False),
        output=FakeTTY(),
    )
    import time

    time.sleep(0.1)
    frame = _frame(_loop_of(inst))
    inst.unmount()
    assert "enter name" in frame


def test_textarea_placeholder_renders_when_empty():
    from pyink_react import TextArea

    inst = ink.render(
        lambda: TextArea(value="", placeholder="write here", focus=False),
        output=FakeTTY(),
    )
    import time

    time.sleep(0.1)
    frame = _frame(_loop_of(inst))
    inst.unmount()
    assert "write here" in frame



