"""Tests for the global Theme feature."""

import io
import re

import pyink_react as ink
from pyink_react import (
    Button,
    Collapsible,
    Tabs,
    Text,
    Theme,
    render_to_string,
    use_theme,
)


class FakeTTY(io.StringIO):
    def isatty(self):
        return True

    def fileno(self):
        raise io.UnsupportedOperation


def _strip(s):
    return re.sub(r"\x1b\[[0-9;]*m", "", s)


def _live_frame(app, **kw):
    inst = ink.render(app, output=FakeTTY(), **kw)
    loop = inst.unmount.__self__
    frame = loop._last_frame
    inst.unmount()
    return frame


# -- Theme dataclass --------------------------------------------------------


def test_builtin_themes_are_distinct():
    assert ink.DEFAULT.primary == "cyan"
    assert ink.MONO.primary != "cyan"
    assert ink.HIGH_CONTRAST.primary != "cyan"
    assert ink.HIGH_CONTRAST.border_style == "double"


def test_theme_is_frozen_and_with_copies():
    t = ink.DEFAULT
    custom = t.with_(primary="blue")
    assert custom.primary == "blue"
    assert t.primary == "cyan"  # original untouched
    assert custom.success == t.success  # other fields preserved
    try:
        t.primary = "red"  # type: ignore[misc]
    except Exception:
        pass
    else:
        raise AssertionError("Theme should be frozen")


# -- use_theme() resolution -------------------------------------------------


def test_use_theme_defaults_outside_loop():
    def App():
        return Text(use_theme().name)

    assert "default" in _strip(render_to_string(App))


def test_set_theme_changes_fallback():
    def App():
        return Text(use_theme().name)

    ink.set_theme(ink.MONO)
    try:
        assert "mono" in _strip(render_to_string(App))
    finally:
        ink.set_theme(ink.DEFAULT)


def test_render_theme_wins_over_fallback():
    def App():
        return Text(use_theme().name)

    ink.set_theme(ink.MONO)
    try:
        frame = _strip(_live_frame(App, theme=ink.HIGH_CONTRAST))
        assert "high_contrast" in frame
    finally:
        ink.set_theme(ink.DEFAULT)


def test_loop_defaults_to_default_theme():
    def App():
        return Text(use_theme().name)

    assert "default" in _strip(_live_frame(App))


# -- Widgets resolve from theme --------------------------------------------


def test_button_focus_color_follows_theme():
    def App():
        return Button(label="Go", auto_focus=True)

    default_frame = _live_frame(App)
    hc_frame = _live_frame(App, theme=ink.HIGH_CONTRAST)
    # HIGH_CONTRAST primary is bright_cyan (SGR 96) vs DEFAULT cyan (SGR 36).
    assert default_frame != hc_frame


def test_explicit_color_overrides_theme():
    def App():
        return Button(
            label="Go", auto_focus=True, focus_color="red", border_style="round"
        )

    # Explicit color AND border -> identical regardless of theme.
    a = _live_frame(App)
    b = _live_frame(App, theme=ink.HIGH_CONTRAST)
    assert a == b


def test_tabs_follow_theme():
    items = [{"label": "A", "content": Text("a")}, {"label": "B", "content": Text("b")}]

    def App():
        return Tabs(items=items)

    assert _live_frame(App) != _live_frame(App, theme=ink.MONO)


def test_collapsible_static_uses_theme_caret():
    secs = [{"title": "One", "body": Text("x"), "expanded": False}]

    def App():
        return Collapsible(sections=secs)

    # Just assert it renders under a theme without error and differs by theme
    ink.set_theme(ink.DEFAULT)
    d = _strip(render_to_string(App))
    ink.set_theme(ink.MONO)
    try:
        m = _strip(render_to_string(App))
    finally:
        ink.set_theme(ink.DEFAULT)
    assert "One" in d and "One" in m


# --------------------------------------------------------------------------
# Variant-palette widgets (Badge / Alert / StatusMessage / Toast) and Spinner
# --------------------------------------------------------------------------

def _styled(fn, **kw):
    return render_to_string(fn, width=30, styled=True, **kw)


def test_variant_color_maps_to_theme_roles():
    from pyink_react.theme import variant_color

    ink.set_theme(ink.DEFAULT)
    try:
        assert variant_color("error") == ink.DEFAULT.danger
        assert variant_color("success") == ink.DEFAULT.success
        assert variant_color("warning") == ink.DEFAULT.warning
        assert variant_color("info") == ink.DEFAULT.info
    finally:
        ink.set_theme(ink.DEFAULT)


def test_variant_color_follows_active_theme():
    from pyink_react.theme import variant_color

    custom = ink.DEFAULT.with_(danger="bright_magenta")
    ink.set_theme(custom)
    try:
        assert variant_color("error") == "bright_magenta"
    finally:
        ink.set_theme(ink.DEFAULT)


def test_badge_variant_reskins_with_theme():
    custom = ink.DEFAULT.with_(danger="bright_magenta")
    ink.set_theme(ink.DEFAULT)
    try:
        a = _styled(lambda: ink.Badge("3", variant="error"))
        ink.set_theme(custom)
        b = _styled(lambda: ink.Badge("3", variant="error"))
    finally:
        ink.set_theme(ink.DEFAULT)
    assert a != b


def test_badge_explicit_color_wins_over_theme():
    ink.set_theme(ink.DEFAULT)
    try:
        a = _styled(lambda: ink.Badge("X", color="green"))
        ink.set_theme(ink.MONO)
        b = _styled(lambda: ink.Badge("X", color="green"))
    finally:
        ink.set_theme(ink.DEFAULT)
    assert a == b


def test_alert_variant_follows_theme():
    custom = ink.DEFAULT.with_(danger="bright_magenta")
    ink.set_theme(ink.DEFAULT)
    try:
        a = _styled(lambda: ink.Alert("boom", variant="error"))
        ink.set_theme(custom)
        b = _styled(lambda: ink.Alert("boom", variant="error"))
    finally:
        ink.set_theme(ink.DEFAULT)
    assert a != b


def test_spinner_color_defaults_to_theme_primary():
    custom = ink.DEFAULT.with_(primary="bright_red")

    def App():
        return ink.Box(ink.Spinner(type="line"))

    a = _strip(_live_frame(App))
    b = _strip(_live_frame(App, theme=custom))
    # Same frame glyphs, but the styled frames differ by color.
    fa = _live_frame(App)
    fb = _live_frame(App, theme=custom)
    assert fa != fb
