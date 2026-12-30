"""Tests for the Form prompt-wizard widget.

Form composes the input widgets into a one-field-at-a-time flow. These tests
drive it through a live render loop (FakeTTY + loop._dispatch_input), the same
harness the TextInput/Select tests use, and assert on the collected answers and
the rendered frame.
"""

from __future__ import annotations

import io

import pyink_react as ink
from pyink_react import Form
from pyink_react.style import strip_ansi


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _loop_of(inst):
    return inst.unmount.__self__


def _frame(loop):
    return strip_ansi(loop._last_frame)


def _type(loop, s):
    for ch in s:
        loop._dispatch_input(ch)


ENTER = "\r"
DOWN = "\x1b[B"


def test_exported():
    assert hasattr(ink, "Form")
    assert "Form" in ink.__all__


def test_single_text_field_collects_and_submits():
    result = {}

    def App():
        return Form(
            fields=[{"name": "project", "type": "text", "label": "Project"}],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _type(loop, "demo")
    loop._dispatch_input(ENTER)
    assert result == {"project": "demo"}
    inst.unmount()


def test_text_default_used_when_empty():
    result = {}

    def App():
        return Form(
            fields=[{"name": "env", "type": "text", "label": "Env", "default": "prod"}],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input(ENTER)  # accept default without typing
    assert result == {"env": "prod"}
    inst.unmount()


def test_validation_blocks_then_passes():
    result = {}
    seen_error = []

    def must_contain_at(v):
        return None if "@" in v else "must contain @"

    def App():
        return Form(
            fields=[{"name": "email", "type": "text", "label": "Email",
                     "validate": must_contain_at}],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _type(loop, "bad")
    loop._dispatch_input(ENTER)          # rejected
    seen_error.append("must contain @" in _frame(loop))
    assert result == {}                  # not submitted yet
    _type(loop, "@x")                    # now "bad@x"
    loop._dispatch_input(ENTER)
    assert result == {"email": "bad@x"}
    assert seen_error == [True]
    inst.unmount()


def test_select_field_stores_value():
    result = {}

    def App():
        return Form(
            fields=[{"name": "license", "type": "select", "label": "License",
                     "items": [{"label": "MIT", "value": "mit"},
                               {"label": "Apache-2.0", "value": "apache"}]}],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input(DOWN)   # highlight second option
    loop._dispatch_input(ENTER)
    assert result == {"license": "apache"}
    inst.unmount()


def test_confirm_field_stores_bool():
    result = {}

    def App():
        return Form(
            fields=[{"name": "private", "type": "confirm", "label": "Private?",
                     "default": False}],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input("y")
    assert result == {"private": True}
    inst.unmount()


def test_full_multistep_flow():
    result = {}
    changes = []

    def App():
        return Form(
            fields=[
                {"name": "project", "type": "text", "label": "Project"},
                {"name": "license", "type": "select", "label": "License",
                 "items": ["MIT", "Apache-2.0"]},
                {"name": "private", "type": "confirm", "label": "Private?",
                 "default": True},
            ],
            on_submit=lambda a: result.update(a),
            on_change=lambda n, v: changes.append(n),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _type(loop, "myapp")
    loop._dispatch_input(ENTER)      # project -> myapp
    loop._dispatch_input(ENTER)      # license -> MIT (first, plain string => value "MIT")
    loop._dispatch_input("n")        # private -> False
    assert result == {"project": "myapp", "license": "MIT", "private": False}
    assert changes == ["project", "license", "private"]
    inst.unmount()


def test_answered_steps_shown_as_summary():
    def App():
        return Form(
            fields=[
                {"name": "a", "type": "text", "label": "First"},
                {"name": "b", "type": "text", "label": "Second"},
            ],
            on_submit=lambda a: None,
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _type(loop, "hello")
    loop._dispatch_input(ENTER)      # accept first; now on second
    frame = _frame(loop)
    # answered field shows its summary; next field label is visible
    assert "First" in frame and "hello" in frame
    assert "Second" in frame
    inst.unmount()


def test_password_field_masks_in_summary():
    result = {}

    def App():
        return Form(
            fields=[
                {"name": "pw", "type": "password", "label": "Password"},
                {"name": "x", "type": "text", "label": "Then"},
            ],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    _type(loop, "secret")
    loop._dispatch_input(ENTER)      # accept password; now on "Then"
    frame = _frame(loop)
    assert "secret" not in frame     # never shown in clear text
    assert "******" in frame         # summary shows masked
    inst.unmount()


def test_empty_fields_is_safe():
    # Form uses hooks, so (like Button/Spinner) it needs a live render loop,
    # not render_to_string. An empty field list must mount without error.
    inst = ink.render(lambda: Form(fields=[], on_submit=lambda a: None),
                      output=FakeTTY())
    loop = _loop_of(inst)
    assert isinstance(_frame(loop), str)
    inst.unmount()


def test_select_then_text_no_stale_handler():
    # Regression guard: when a select field advances to a following text field,
    # the just-answered select's input handler must NOT linger active and steal
    # the text field's Enter. Earlier this collected an empty value for the text
    # field because two input handlers were active at once.
    result = {}

    def App():
        return Form(
            fields=[
                {"name": "lic", "type": "select", "label": "Lic",
                 "items": ["MIT", "BSD"]},
                {"name": "email", "type": "text", "label": "Email"},
            ],
            on_submit=lambda a: result.update(a),
        )

    inst = ink.render(App, output=FakeTTY())
    loop = _loop_of(inst)
    loop._dispatch_input(ENTER)             # pick MIT, advance to the text field
    assert len(loop._active_input_handlers_tree()) == 1
    _type(loop, "a@b.io")
    loop._dispatch_input(ENTER)
    assert result == {"lic": "MIT", "email": "a@b.io"}
    inst.unmount()
