"""M5: per-component fiber tree.

These assert the property the single-flat-fiber model could NOT provide: hooks
are keyed per component, so conditionally mounting/unmounting a hooked child
between renders no longer corrupts another component's slots, and an unmounted
subtree has its effects cleaned up.
"""
import io

import pyink_react as ink
from pyink_react import Box, Text, use_state, use_effect


def _strip_ansi(s: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)


def test_conditional_hooked_child_does_not_corrupt_siblings():
    """Toggling a hooked child in/out must not shift another component's slots.

    Under the old single-flat-fiber model this crashed: the conditional child's
    use_state slot collided with a sibling's hook slot once the child appeared.
    With per-component fibers each component owns its slots, so this is safe.
    """
    captured: dict[str, object] = {}

    def Toggle():
        # Its own state slot — must stay stable regardless of the sibling.
        on, set_on = use_state(True)
        captured["set_on"] = set_on
        return Text("on" if on else "off")

    def Counter():
        n, set_n = use_state(7)
        captured["set_n"] = set_n
        return Text(f"n={n}")

    def App():
        show, set_show = use_state(False)
        captured["set_show"] = set_show
        children = [Counter]
        if show:
            # A hooked component that appears/disappears between renders,
            # appended AFTER the stable sibling so Counter keeps position 0.
            children.append(Toggle)
        return Box(*children)

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    # Mount the conditional hooked child.
    captured["set_show"](True)  # type: ignore[operator]
    # Now mutate the sibling's state; must not crash or read a wrong slot.
    captured["set_n"](42)       # type: ignore[operator]
    out = _strip_ansi(buf.getvalue())
    assert "n=42" in out
    assert out.rstrip().endswith("n=42") or "on" in out
    inst.unmount()


def test_unmounted_subtree_runs_cleanup():
    """A component removed between renders has its effect cleanup run."""
    log: list[str] = []
    captured: dict[str, object] = {}

    def Child():
        def effect():
            log.append("mount")
            return lambda: log.append("cleanup")

        use_effect(effect, [])
        return Text("child")

    def App():
        show, set_show = use_state(True)
        captured["set_show"] = set_show
        return Box(Child) if show else Box(Text("gone"))

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    assert log == ["mount"]
    # Remove Child from the tree.
    captured["set_show"](False)  # type: ignore[operator]
    assert log == ["mount", "cleanup"], log
    inst.unmount()


def test_sibling_components_keep_independent_state():
    """Two instances of the same component at different positions are isolated."""
    captured: dict[str, object] = {}

    def Item(label):
        n, set_n = use_state(0)
        captured[label] = set_n
        return Text(f"{label}={n}")

    def App():
        return Box(
            lambda: Item("a"),
            lambda: Item("b"),
        )

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    captured["a"](1)  # type: ignore[operator]
    captured["b"](2)  # type: ignore[operator]
    out = _strip_ansi(buf.getvalue())
    assert "a=1" in out
    assert "b=2" in out
    inst.unmount()


def test_effects_run_children_before_parents():
    """Commit order is depth-first post-order: child effects before parent."""
    order: list[str] = []

    def Child():
        use_effect(lambda: order.append("child"), [])
        return Text("c")

    def Parent():
        use_effect(lambda: order.append("parent"), [])
        return Box(Child)

    buf = io.StringIO()
    inst = ink.render(Parent, output=buf)
    assert order == ["child", "parent"], order
    inst.unmount()


def test_positional_keying_cleans_up_the_right_sibling():
    """Toggling an EARLIER sibling off must clean up THAT sibling, not a later one.

    Child fibers are keyed by position in the parent element's child list, so a
    hidden placeholder reserves its index. This is the case the toggle_panels
    example exercises: with A at index 0 and B at index 1, turning A off (its
    slot becomes a non-component placeholder) must run A's cleanup and leave B
    running — NOT silently hand A's fiber to B and prune B instead.
    """
    log: list[str] = []
    captured: dict[str, object] = {}

    def Panel(name):
        def effect():
            log.append(f"mount {name}")
            return lambda: log.append(f"cleanup {name}")

        use_effect(effect, [])
        return Text(name)

    def App():
        a, set_a = use_state(True)
        b, set_b = use_state(True)
        captured["set_a"] = set_a
        captured["set_b"] = set_b

        def slot(show, name):
            # A hidden panel becomes a plain placeholder that still occupies
            # its index, so the visible panels keep stable positional keys.
            return (lambda: Panel(name)) if show else Box()

        return Box(slot(a, "A"), slot(b, "B"))

    buf = io.StringIO()
    inst = ink.render(App, output=buf)
    assert log == ["mount A", "mount B"], log
    # Turn OFF the earlier sibling (A at index 0).
    captured["set_a"](False)  # type: ignore[operator]
    assert log == ["mount A", "mount B", "cleanup A"], log
    inst.unmount()

