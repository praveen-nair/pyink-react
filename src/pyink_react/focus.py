"""Focus management for use_focus / use_focus_manager.

Focus is app-global state, so it lives on the render loop (one FocusManager
per app), not in a per-component slot. Each render, every ``use_focus`` call
registers its focus id; after the render the manager commits the new ordered
set of focusables, preserving the currently-focused id when it still exists.

Tab / Shift-Tab (wired by the render loop) advance focus; a component sees its
focus state through the ``{"is_focused": bool}`` dict returned by use_focus,
and can drive focus explicitly through use_focus_manager.

Auto-generated ids are derived from the order of use_focus calls within a
render (``auto:0``, ``auto:1``, ...), mirroring how React keys hooks by call
order. Pass an explicit ``id=`` for stable identity across conditional trees.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _Focusable:
    id: str
    auto_focus: bool


class FocusManager:
    """Tracks the set of focusable ids and which one is focused."""

    def __init__(self) -> None:
        self._focusables: list[_Focusable] = []   # committed, render-to-render
        self._pending: list[_Focusable] = []      # built during current render
        self._focused_id: str | None = None
        self._auto_index = 0
        self._focus_enabled = True
        # True once a real focus (prior commit, or an auto_focus request) owns
        # the focus; a plain "first focusable" default does not set it, so a
        # later auto_focus in the same render can still take over.
        self._focus_is_explicit = False

    # -- per-render registration ----------------------------------------
    def begin_render(self) -> None:
        self._pending = []
        self._auto_index = 0
        # A committed focus from a previous render counts as explicit, so the
        # first-focusable default does not override the user's choice.
        self._focus_is_explicit = self._focused_id is not None

    def register(self, *, auto_focus: bool, id: str | None) -> str:
        """Register a focusable during render; return its resolved id.

        Focus is resolved eagerly here (not deferred to commit) so a component
        that queries ``is_focused`` during this same render sees the right
        value. Rule: the first focusable is the default focus; an explicit
        ``auto_focus=True`` overrides that default; a focus carried over from a
        previous render is preserved.
        """
        if id is None:
            id = f"auto:{self._auto_index}"
        self._auto_index += 1
        if not any(f.id == id for f in self._pending):
            self._pending.append(_Focusable(id, auto_focus))

        if self._focused_id is None:
            # Nothing focused yet: this (the first focusable) is the default.
            self._focused_id = id
            self._focus_is_explicit = auto_focus
        elif auto_focus and not self._focus_is_explicit:
            # A later auto_focus overrides a plain first-focusable default.
            self._focused_id = id
            self._focus_is_explicit = True
        return id

    def commit_render(self) -> None:
        """Swap in the render's registrations, preserving the focused id."""
        self._focusables = self._pending
        ids = [f.id for f in self._focusables]

        if self._focused_id is not None and self._focused_id not in ids:
            # The focused component unmounted; fall back to the first available
            # (or an auto_focus one), or nothing if none remain.
            auto = next((f.id for f in self._focusables if f.auto_focus), None)
            self._focused_id = auto or (ids[0] if ids else None)

    # -- queries ---------------------------------------------------------
    def is_focused(self, id: str) -> bool:
        return self._focus_enabled and self._focused_id == id

    @property
    def focused_id(self) -> str | None:
        return self._focused_id

    def ids(self) -> list[str]:
        return [f.id for f in self._focusables]

    # -- imperative control (use_focus_manager) -------------------------
    def focus(self, id: str) -> None:
        if any(f.id == id for f in self._focusables):
            self._focused_id = id

    def focus_next(self) -> None:
        self._step(1)

    def focus_previous(self) -> None:
        self._step(-1)

    def _step(self, delta: int) -> None:
        ids = self.ids()
        if not ids:
            return
        if self._focused_id not in ids:
            self._focused_id = ids[0] if delta > 0 else ids[-1]
            return
        i = ids.index(self._focused_id)
        self._focused_id = ids[(i + delta) % len(ids)]

    def enable_focus(self) -> None:
        self._focus_enabled = True

    def disable_focus(self) -> None:
        self._focus_enabled = False

    @property
    def focus_enabled(self) -> bool:
        return self._focus_enabled


class FocusManagerHandle:
    """The object returned by use_focus_manager (mirrors Ink's API)."""

    def __init__(self, manager: FocusManager, request_rerender) -> None:
        self._m = manager
        self._rerender = request_rerender

    def focus(self, id: str) -> None:
        self._m.focus(id)
        self._rerender()

    def focus_next(self) -> None:
        self._m.focus_next()
        self._rerender()

    def focus_previous(self) -> None:
        self._m.focus_previous()
        self._rerender()

    def enable_focus(self) -> None:
        self._m.enable_focus()
        self._rerender()

    def disable_focus(self) -> None:
        self._m.disable_focus()
        self._rerender()
