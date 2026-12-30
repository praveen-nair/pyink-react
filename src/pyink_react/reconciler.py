"""Reconciler, fibers and the render loop.

The reconciler owns a hook dispatcher (``use_state``, ``use_effect``,
``use_input``), a component-tree walker that resolves component callables into
an Element tree, and a ``RenderLoop`` that commits renders and drives the
painter.

The reconciler owns a per-component fiber tree: each component invocation gets
its own ``Fiber`` (its own hook-slot list + cursor), with child fibers keyed by
position in the parent element's child list. Hooks therefore read slots per
component, so the rules of hooks apply per component, not across the whole tree.
The ``RenderLoop`` resolves the component tree into a pure Element tree, commits
renders, and drives the painter.

The loop is single-threaded for state safety: timer callbacks and keypress
handlers all run on the main thread inside ``wait_until_exit``. Input is read
on a background thread (input_reader.py) and posted to the scheduler's queue;
timers live in the scheduler's heap. ``wait_until_exit`` blocks on the queue
with a timeout set by the next timer deadline, so it services both.

Without a running ``wait_until_exit`` (a fire-and-forget ``render`` call),
state updates still repaint synchronously, and timers fire the next time the
loop is pumped.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Sequence, TypeVar

T = TypeVar("T")

# The fiber currently rendering and the active loop. Thread-local so a future
# background render does not clobber the main thread's dispatcher.
_state = threading.local()


def current_fiber() -> "Fiber | None":
    return getattr(_state, "fiber", None)


def current_loop() -> "RenderLoop | None":
    return getattr(_state, "loop", None)


def _set_fiber(fiber: "Fiber | None") -> None:
    _state.fiber = fiber


def _set_loop(loop: "RenderLoop | None") -> None:
    _state.loop = loop


# ---------------------------------------------------------------------------
# Hook slots
# ---------------------------------------------------------------------------

@dataclass
class StateSlot:
    value: Any


@dataclass
class EffectSlot:
    effect: Callable[[], Callable[[], None] | None]
    deps: Sequence[Any] | None
    cleanup: Callable[[], None] | None = None
    pending: bool = True        # run on next commit
    initialised: bool = False


@dataclass
class InputSlot:
    handler: Callable[..., None]
    is_active: bool = True


@dataclass
class MouseSlot:
    handler: Callable[..., None]
    is_active: bool = True


@dataclass
class _FocusSlot:
    id: str


@dataclass
class MeasureSlot:
    zone_id: Any = None


class Fiber:
    """Hook slots for ONE component instance, plus its child fibers.

    The render tree is a tree of fibers: each component invocation owns a
    fiber, keyed within its parent by (child-index, component-function) so the
    same component at the same tree position keeps its hook state across
    re-renders (position-based identity, React-without-keys). Hooks read slots
    by call order WITHIN this fiber, so the rules of hooks are per-component,
    not tree-wide.
    """

    def __init__(self, loop: "RenderLoop") -> None:
        self.loop = loop
        self.slots: list[Any] = []
        self.cursor = 0
        # Child fibers keyed by position (the child's index in its parent
        # Element's child list); insertion order preserved so a pre-order walk
        # yields visual (and focus/Tab) order.
        self.children: "dict[Any, Fiber]" = {}
        self._child_order: list[Any] = []
        self._visited = False        # set each pass a parent resolves this fiber

    # -- tree lifecycle --------------------------------------------------
    def begin(self) -> None:
        """Reset the hook cursor and per-pass child bookkeeping before a render.

        Also marks this fiber's direct children unvisited, so any that are not
        re-rendered in the upcoming pass get pruned afterwards.
        """
        self.cursor = 0
        for fiber in self.children.values():
            fiber._visited = False

    def child_fiber(self, key: Any) -> "Fiber":
        """Get or create the child fiber at ``key`` (its position among siblings).

        Keyed by POSITION — the child's index within its PARENT ELEMENT's child
        list, passed in by the resolver — not by call order among components.
        This is deliberate: a non-component sibling (e.g. a hidden placeholder
        Box) still occupies its index, so a component after it keeps a stable
        key and its hook state survives a sibling toggling in or out. (If we
        keyed by call-order-among-components instead, removing an earlier
        component would shift every later one down a slot and silently hand its
        fiber to a different component.)

        The component function is intentionally NOT part of the key: inline
        ``lambda``/closure children are recreated every render, so keying on
        function identity would thrash their hook state. The remaining caveat —
        if the component TYPE at a fixed position changes between renders, it
        reuses the previous occupant's slots — is accepted React-without-keys
        behavior; user code gives a shifting list stable positions (or, later,
        explicit keys).
        """
        fiber = self.children.get(key)
        if fiber is None:
            fiber = Fiber(self.loop)
            self.children[key] = fiber
            self._child_order.append(key)
        fiber._visited = True
        return fiber

    def prune_unvisited_children(self) -> None:
        """Unmount child fibers not visited in the last resolve pass.

        A component that disappeared from the tree between renders has its
        effects cleaned up (depth-first) and its fiber dropped, so stale timers
        / intervals / focus registrations do not linger.
        """
        surviving: list[Any] = []
        for key in self._child_order:
            fiber = self.children[key]
            if fiber._visited:
                fiber.prune_unvisited_children()
                surviving.append(key)
            else:
                fiber.unmount_subtree()
                del self.children[key]
        self._child_order = surviving

    def unmount_subtree(self) -> None:
        """Run cleanups for this fiber and all descendants (children first)."""
        for key in self._child_order:
            self.children[key].unmount_subtree()
        self.children.clear()
        self._child_order.clear()
        self.run_all_cleanups()

    def mark_children_unvisited(self) -> None:  # retained for explicit resets
        """Clear the visited flag on direct children before a resolve pass."""
        for fiber in self.children.values():
            fiber._visited = False

    def iter_tree_preorder(self) -> "list[Fiber]":
        """This fiber then its children, depth-first, in registration order."""
        out: list[Fiber] = [self]
        for key in self._child_order:
            out.extend(self.children[key].iter_tree_preorder())
        return out

    def iter_tree_postorder(self) -> "list[Fiber]":
        """Children (depth-first) before this fiber — effect-commit order."""
        out: list[Fiber] = []
        for key in self._child_order:
            out.extend(self.children[key].iter_tree_postorder())
        out.append(self)
        return out

    def _next_slot(self, factory: Callable[[], Any]) -> Any:
        if self.cursor >= len(self.slots):
            self.slots.append(factory())
        slot = self.slots[self.cursor]
        self.cursor += 1
        return slot

    # -- hooks -----------------------------------------------------------
    def use_state(
        self, initial: "T | Callable[[], T]"
    ) -> "tuple[T, Callable[[T | Callable[[T], T]], None]]":
        def make() -> StateSlot:
            value = initial() if callable(initial) else initial
            return StateSlot(value)

        slot: StateSlot = self._next_slot(make)

        def set_value(new: Any) -> None:
            next_value = new(slot.value) if callable(new) else new
            if next_value is slot.value or next_value == slot.value:
                return  # bail out of no-op updates, like React
            slot.value = next_value
            self.loop.schedule_rerender()

        return slot.value, set_value

    def use_effect(
        self,
        effect: Callable[[], Callable[[], None] | None],
        deps: Sequence[Any] | None,
    ) -> None:
        slot: EffectSlot = self._next_slot(
            lambda: EffectSlot(effect, deps, pending=True, initialised=False)
        )
        if not slot.initialised:
            should_run = True
            slot.initialised = True
        elif deps is None:
            should_run = True  # no dep array: run every commit
        elif slot.deps is None:
            should_run = True
        else:
            should_run = list(slot.deps) != list(deps)
        slot.effect = effect
        slot.deps = deps
        if should_run:
            slot.pending = True

    def use_input(self, handler: Callable[..., None], *, is_active: bool = True) -> None:
        slot: InputSlot = self._next_slot(lambda: InputSlot(handler, is_active))
        slot.handler = handler
        slot.is_active = is_active

    def use_mouse(self, handler: Callable[..., None], *, is_active: bool = True) -> None:
        slot: MouseSlot = self._next_slot(lambda: MouseSlot(handler, is_active))
        slot.handler = handler
        slot.is_active = is_active

    def use_box_metrics(self, zone_id: Any):  # noqa: ANN201
        """Register a measurement request and return current metrics.

        Allocating a MeasureSlot tells the loop to compute zone geometry each
        render even with no mouse handler mounted. Returns the previous frame's
        ``Metrics`` for ``zone_id`` (``None`` before the first paint).
        """
        slot: MeasureSlot = self._next_slot(lambda: MeasureSlot(zone_id))
        slot.zone_id = zone_id
        return self.loop.zone_metrics(zone_id)

    def use_app(self):  # noqa: ANN201
        return self.loop.app_handle()

    def zone_rect(self, zone_id: Any):  # noqa: ANN201
        return self.loop.zone_rect(zone_id)

    def use_stdout(self):  # noqa: ANN201
        return self.loop.stdout_handle()

    def use_terminal_size(self):  # noqa: ANN201
        return self.loop.current_terminal_size()

    def use_stdin(self):  # noqa: ANN201
        return self.loop.stdin_handle()

    def use_stderr(self):  # noqa: ANN201
        return self.loop.stderr_handle()

    def use_focus(self, *, auto_focus: bool = False, id: str | None = None):  # noqa: ANN201
        """Register this component as focusable; return ``{"is_focused": bool}``.

        The id is registered with the app's FocusManager each render. An
        explicit ``id`` gives stable identity; otherwise one is derived from
        the use_focus call order within the render.
        """
        resolved = self.loop.focus_manager.register(auto_focus=auto_focus, id=id)
        # Remember the resolved id in a slot so focus() can address auto ids
        # by position without the component needing to know them.
        slot = self._next_slot(lambda: _FocusSlot(resolved))
        slot.id = resolved
        return {"is_focused": self.loop.focus_manager.is_focused(resolved)}

    def use_focus_manager(self):  # noqa: ANN201
        from .focus import FocusManagerHandle

        return FocusManagerHandle(self.loop.focus_manager, self.loop.schedule_rerender)

    def active_input_handlers(self) -> "list[InputSlot]":
        return [s for s in self.slots if isinstance(s, InputSlot) and s.is_active]

    def active_mouse_handlers(self) -> "list[MouseSlot]":
        return [s for s in self.slots if isinstance(s, MouseSlot) and s.is_active]

    # -- effects ---------------------------------------------------------
    def run_pending_effects(self) -> None:
        for slot in self.slots:
            if isinstance(slot, EffectSlot) and slot.pending:
                if slot.cleanup is not None:
                    try:
                        slot.cleanup()
                    except Exception:
                        pass
                    slot.cleanup = None
                result = slot.effect()
                slot.cleanup = result if callable(result) else None
                slot.pending = False

    def run_all_cleanups(self) -> None:
        for slot in self.slots:
            if isinstance(slot, EffectSlot) and slot.cleanup is not None:
                try:
                    slot.cleanup()
                except Exception:
                    pass
                slot.cleanup = None


# ---------------------------------------------------------------------------
# Render loop
# ---------------------------------------------------------------------------

class RenderLoop:
    """Drives render -> paint -> effect commits and re-renders on state change.

    M1 is single-threaded and synchronous: a state update sets a dirty flag
    and, if a loop is running (``wait_until_exit``), the loop repaints; if no
    loop is running (a fire-and-forget ``render`` call), the update repaints
    immediately. Timers and async input move this to a real event loop in M2.
    """

    def __init__(
        self,
        root: Callable[..., Any],
        props: dict[str, Any],
        painter: Any,
        *,
        exit_on_ctrl_c: bool = True,
        stdin: Any = None,
        stderr: Any = None,
        theme: Any = None,
    ) -> None:
        from .app import AppHandle
        from .focus import FocusManager
        from .input_reader import InputReader
        from .scheduler import Scheduler

        self.root = root
        self.props = props
        self.painter = painter
        self.exit_on_ctrl_c = exit_on_ctrl_c
        # The theme explicitly passed to render(theme=...), or None to defer to
        # the global fallback (ink.set_theme / ink.DEFAULT). Kept None when no
        # theme was given so a later set_theme() can re-skin a running app.
        self.theme = theme
        self._stdin = stdin
        self._stderr = stderr
        self.fiber = Fiber(self)
        self.scheduler = Scheduler()
        self.input_reader = InputReader(self.scheduler, stdin, painter=painter)
        self.focus_manager = FocusManager()
        self._dirty = False
        self._rendering = False
        self._exited = threading.Event()
        self._exit_error: BaseException | None = None
        self._last_frame = ""
        # (cols, rows) used for the last layout; a change means the terminal was
        # resized and the frame must be re-laid-out at the new width.
        self._last_size: "tuple[int, int] | None" = None
        self._loop_running = False
        self._static_counts: dict[int, int] = {}
        # Per-render geometry: zone id -> (x, y, w, h, client_w, client_h). Used
        # for mouse hit-testing (zone_rect, first 4) and measurement
        # (zone_metrics, all 6).
        self._last_zones: dict[Any, tuple[int, int, int, int, int, int]] = {}
        # Last laid-out tree + width, retained for on-demand measurement.
        self._last_tree: Any = None
        self._last_cols: int = 0
        # Active overlays (floating layers drawn ON TOP of the base frame):
        # ordered id -> entry dict {render, position, offset, on_dismiss, ...}.
        # Stored on the loop (not in the tree) because there is no React context;
        # use_overlay/use_toast/use_dialog push and pop entries here, and
        # _render_and_paint composites them over the base surface each paint.
        self._overlays: "dict[str, dict[str, Any]]" = {}
        self._overlay_seq = 0
        # One isolated fiber per overlay id (its hooks live here, separate from
        # the main tree and from other overlays). Pruned when an overlay closes.
        self._overlay_fibers: "dict[str, Fiber]" = {}
        self._app_handle = AppHandle(exit=self.unmount, extras={})
        # Safety cap on synchronous re-render cascades (e.g. an effect that
        # setStates every commit). Mirrors React's "too many re-renders".
        self._max_sync_passes = 100

    # -- handles exposed to hooks ---------------------------------------
    def app_handle(self) -> Any:
        return self._app_handle

    def stdout_handle(self) -> Any:
        return self.painter.stream

    def current_terminal_size(self) -> "tuple[int, int]":
        """Live (columns, rows) of the terminal.

        Reads the size fresh so a component re-rendered after a resize sees the
        new dimensions. Falls back to the size used for the last frame, then a
        sane default. The loop re-renders on a resize, so a component that reads
        this reacts to window changes automatically.
        """
        from .painter import terminal_size

        try:
            return terminal_size(self.painter.stream)
        except Exception:
            return self._last_size or (80, 24)

    def stdin_handle(self) -> Any:
        import sys

        return self._stdin or sys.stdin

    def stderr_handle(self) -> Any:
        import sys

        return self._stderr or sys.stderr

    # -- scheduling ------------------------------------------------------
    def schedule_rerender(self) -> None:
        self._dirty = True
        # Re-entrant guard: if a set_state fires while we are already inside
        # _render_and_paint (e.g. from an effect), just mark dirty and let the
        # running drain loop pick it up. Otherwise drive the drain here.
        if self._rendering or self._exited.is_set():
            return
        self._drain()

    def _drain(self) -> None:
        passes = 0
        while self._dirty and not self._exited.is_set():
            passes += 1
            if passes > self._max_sync_passes:
                self.unmount(
                    RuntimeError(
                        "Too many synchronous re-renders. An effect or render "
                        "is updating state every commit without a stable "
                        "dependency array."
                    )
                )
                return
            self._render_and_paint()

    # -- render pipeline -------------------------------------------------
    def _resolve_tree(self) -> Any:
        """Resolve the component tree to a pure Element tree.

        Walks components depth-first, giving each its own child fiber (keyed by
        position), so every component's hooks live in an isolated slot list.
        Components run in pre-order, matching visual order — so focus
        registration order equals Tab order. After the pass, child fibers that
        were not re-rendered are pruned (their effects cleaned up).
        """
        from .element import Element

        self.focus_manager.begin_render()
        _set_loop(self)
        self.fiber.begin()               # reset root cursor + mark children unvisited
        resolved = self._resolve_node(self.root, self.fiber, self.props)
        self.fiber.prune_unvisited_children()
        self.focus_manager.commit_render()
        if not isinstance(resolved, Element):
            raise TypeError(
                f"render target must resolve to an Element, got "
                f"{type(resolved).__name__}"
            )
        return resolved

    def _resolve_node(
        self,
        node: Any,
        fiber: "Fiber",
        props: dict[str, Any] | None = None,
        key: Any = "root",
    ) -> Any:
        """Resolve one node against ``fiber``, returning a pure Element/str/None.

        ``key`` is this node's stable position among its siblings (the index in
        the parent Element's child list), used to look up the component's own
        child fiber. A component callable runs inside that child fiber (hooks
        isolated). Intrinsic Elements (box/text/...) keep the current fiber and
        have their children resolved in order, each with its own positional key.
        """
        from .element import Element

        # Component callable: resolve in a dedicated child fiber keyed by
        # position. A component that returns another component chains on the
        # same positional key (single child of its own fiber).
        while callable(node) and not isinstance(node, Element):
            child = fiber.child_fiber(key)
            child.begin()
            _set_fiber(child)
            try:
                node = node(**props) if props else node()
            finally:
                _set_fiber(None)
            fiber = child       # the component's returned subtree belongs to it
            props = None
            key = 0             # its resolved child is that fiber's sole child

        if node is None or node is False:
            return None
        if isinstance(node, (str, int, float)):
            return str(node)
        if not isinstance(node, Element):
            return str(node)

        # Error boundary: resolve the protected children, but if resolving them
        # raises, render the fallback instead so the whole app does not crash.
        if node.kind == "errorboundary":
            return self._resolve_error_boundary(node, fiber, key)

        # Intrinsic element: resolve each child in order against this fiber,
        # keying each child by its index so a non-component sibling still
        # reserves its slot.
        if node.children:
            new_children = []
            for index, child_node in enumerate(node.children):
                resolved = self._resolve_node(child_node, fiber, key=index)
                if resolved is not None:
                    new_children.append(resolved)
            return Element(node.kind, node.props, tuple(new_children))
        return node

    def _resolve_error_boundary(
        self, node: Any, fiber: "Fiber", key: Any
    ) -> Any:
        """Resolve an ErrorBoundary element to a Box of its children or fallback.

        Children are resolved under a dedicated child fiber so their hook state
        is isolated and, on failure, does not collide with the fallback's. If
        resolving the subtree raises, ``on_error`` is called and the fallback is
        rendered instead; a missing fallback yields a default error message.
        """
        from .element import Element

        on_error = node.props.get("on_error")
        fallback = node.props.get("fallback")

        # Resolve the protected subtree under its own fiber (isolated hooks).
        body_fiber = fiber.child_fiber(key)
        body_fiber.begin()
        try:
            children = []
            for index, child_node in enumerate(node.children):
                resolved = self._resolve_node(child_node, body_fiber, key=index)
                if resolved is not None:
                    children.append(resolved)
            body_fiber.prune_unvisited_children()
            return Element("box", {"flex_direction": "column"}, tuple(children))
        except Exception as err:  # noqa: BLE001 - boundary catches render errors
            # The failed subtree's fiber may be half-built; unmount it (runs
            # cleanups depth-first) and drop it from this fiber's child maps so
            # a later successful render rebuilds it clean.
            try:
                body_fiber.unmount_subtree()
            except Exception:  # noqa: BLE001
                pass
            if key in fiber.children:
                del fiber.children[key]
                if key in fiber._child_order:
                    fiber._child_order.remove(key)
            if on_error is not None:
                try:
                    on_error(err)
                except Exception:  # noqa: BLE001 - never let logging crash us
                    pass
            fb = self._error_fallback_node(fallback, err)
            # Resolve the fallback under a distinct key so it gets a fresh fiber.
            return self._resolve_node(fb, fiber, key=("__errboundary_fallback__", key))

    def _error_fallback_node(self, fallback: Any, err: BaseException) -> Any:
        """Build the node to render when a boundary's subtree failed."""
        from .components import Box, Text

        if callable(fallback) and not isinstance(fallback, type):
            # A fallback(error) factory OR a plain component; try the error form
            # first, fall back to a no-arg call for a bare component.
            try:
                return fallback(err)
            except TypeError:
                return fallback()
        if fallback is not None:
            return fallback
        return Box(
            Text(f"\u26a0 {type(err).__name__}: {err}", color="red", bold=True),
            flex_direction="column",
        )

    # -- fiber-tree aggregation -----------------------------------------
    def _run_pending_effects_tree(self) -> None:
        """Run pending effects across the fiber tree, children before parents.

        Overlay fibers run after the main tree so an overlay's mount effect
        (e.g. a toast's auto-dismiss timer) fires on the paint that showed it.
        """
        for fiber in self.fiber.iter_tree_postorder():
            fiber.run_pending_effects()
        for oid in list(self._overlays):
            fiber = self._overlay_fibers.get(oid)
            if fiber is not None:
                for f in fiber.iter_tree_postorder():
                    f.run_pending_effects()

    def _active_input_handlers_tree(self) -> "list[InputSlot]":
        """All active use_input handlers across the tree, in visual order.

        When a MODAL or INERT-PARENT overlay is open, base-tree handlers are
        suppressed so keystrokes do not leak to background widgets; only the
        topmost blocking overlay (and anything opened after it) receive input.
        Non-blocking overlays (toasts) add their handlers on top without
        blocking the base.
        """
        handlers: list[InputSlot] = []
        blocking = self._blocking_overlay_indices()
        if not blocking:
            for fiber in self.fiber.iter_tree_preorder():
                handlers.extend(fiber.active_input_handlers())
        # Overlay handlers, in open order. If a blocking overlay is open,
        # restrict to the topmost blocker and anything opened after it (they
        # sit above it in the z-order).
        oids = list(self._overlays)
        if blocking:
            oids = oids[max(blocking):]
        for oid in oids:
            fiber = self._overlay_fibers.get(oid)
            if fiber is not None:
                for f in fiber.iter_tree_preorder():
                    handlers.extend(f.active_input_handlers())
        return handlers

    def _active_mouse_handlers_tree(self) -> "list[MouseSlot]":
        """All active use_mouse handlers across the tree, in visual order.

        Overlay fibers are appended AFTER the main tree so overlay widgets (which
        paint on top) hit-test last — matching their visual z-order. Within the
        overlays, later-opened ones come last so a modal on top wins.

        When a MODAL or INERT-PARENT overlay is open the base tree's mouse
        handlers are suppressed, so background widgets cannot be clicked while
        the overlay is up (the parent is fully inactive, not just keyboard-deaf).
        """
        handlers: list[MouseSlot] = []
        if not self._blocking_overlay_indices():
            for fiber in self.fiber.iter_tree_preorder():
                handlers.extend(fiber.active_mouse_handlers())
        for oid in self._overlays:
            fiber = self._overlay_fibers.get(oid)
            if fiber is not None:
                for f in fiber.iter_tree_preorder():
                    handlers.extend(f.active_mouse_handlers())
        return handlers

    def _iter_all_fibers(self):  # noqa: ANN201
        """Main-tree fibers followed by every active overlay's fibers."""
        yield from self.fiber.iter_tree_preorder()
        for oid in self._overlays:
            fiber = self._overlay_fibers.get(oid)
            if fiber is not None:
                yield from fiber.iter_tree_preorder()

    def _has_mouse_handlers(self) -> bool:
        for fiber in self._iter_all_fibers():
            if any(isinstance(s, MouseSlot) for s in fiber.slots):
                return True
        return False

    def _has_measure_requests(self) -> bool:
        for fiber in self._iter_all_fibers():
            if any(isinstance(s, MeasureSlot) for s in fiber.slots):
                return True
        return False

    def zone_rect(self, zone_id: Any) -> "tuple[int, int, int, int] | None":
        """The last-rendered rectangle ``(x, y, w, h)`` for ``zone_id``, if any.

        Clickable widgets register a stable zone id on their outer Box and call
        this from a ``use_mouse`` handler to hit-test an event against where the
        widget was actually drawn.
        """
        rec = self._last_zones.get(zone_id)
        return rec[:4] if rec is not None else None

    def zone_metrics(self, zone_id: Any):  # noqa: ANN201
        """Full layout metrics for ``zone_id`` as a ``Metrics``, or ``None``.

        Returns ``(x, y, width, height, client_width, client_height)``; the
        client size excludes the box's border. ``None`` before the first paint
        or when nothing with that id was drawn.
        """
        rec = self._last_zones.get(zone_id)
        if rec is None:
            return None
        from .metrics import Metrics

        return Metrics(*rec)

    def measure_zone_now(self, zone_id: Any):  # noqa: ANN201
        """Metrics for ``zone_id``, measuring on demand if not already recorded.

        ``zone_metrics`` only has data when a mouse handler or ``use_box_metrics``
        request forced a measurement pass. This fills the gap for
        ``get_screen_size(element)``: if the id is not in the last recorded
        zones, re-measure the last laid-out tree once. Returns ``None`` before
        the first paint or when nothing carries that id.
        """
        rec = self._last_zones.get(zone_id)
        if rec is None and self._last_tree is not None:
            from .layout import measure_zones

            zones = measure_zones(self._last_tree, self._last_cols)
            rec = zones.get(zone_id)
        if rec is None:
            return None
        from .metrics import Metrics

        return Metrics(*rec)

    def _check_resize(self) -> bool:
        """Re-render if the terminal size changed since the last layout.

        Windows has no SIGWINCH, so the loop polls: compare the current
        terminal size against the size used for the last frame and, on a change,
        mark dirty and drain. Returns True if a resize triggered a re-render.
        """
        if self._last_size is None or self._rendering or self._exited.is_set():
            return False
        from .painter import terminal_size

        size = terminal_size(self.painter.stream)
        if size != self._last_size:
            # Match Ink's resize strategy: a full clear is only needed on
            # SHRINK (width OR height decreasing), where conhost rewraps the
            # already-printed wide lines and makes cursor-up rewind math stale
            # (frame would draw over wrapped remnants). On GROW the old frame
            # is still valid, so re-render in place without clearing — avoids
            # scrollback loss and flicker.
            old_w, old_h = self._last_size
            new_w, new_h = size
            shrank = new_w < old_w or new_h < old_h
            on_resize = getattr(self.painter, "on_resize", None)
            if callable(on_resize):
                on_resize(shrank)
            self.schedule_rerender()
            return True
        return False

    def _render_and_paint(self) -> None:
        from .layout import layout
        from .painter import terminal_size

        self._dirty = False
        self._rendering = True
        try:
            tree = self._resolve_tree()
            # Static: promote newly-appended items to permanent scrollback above
            # the live region (inline mode only). Returns the tree with Static
            # nodes emptied so they do not also appear in the live frame.
            wrote_static = False
            if getattr(self.painter, "promotes_static", False):
                tree, static_text = self._collect_new_static(tree)
                if static_text:
                    self.painter.write_above(static_text)
                    wrote_static = True
            cols, rows = terminal_size(self.painter.stream)
            self._last_size = (cols, rows)
            surface = layout(tree, cols)
            # Retain the last laid-out tree + width so get_screen_size(element)
            # can run an on-demand measurement pass even when no measure hook or
            # mouse handler is mounted.
            self._last_tree = tree
            self._last_cols = cols
            # Record zone geometry for mouse hit-testing. Only pay the cost when
            # a clickable/mouse handler is actually mounted.
            zones_on = self._has_mouse_handlers() or self._has_measure_requests()
            if zones_on:
                from .layout import measure_zones

                prev_zones = self._last_zones
                base_zones = measure_zones(tree, cols)
                # If a measurement request is mounted and the geometry changed
                # (including the first paint, when it was empty), re-render so
                # components reading use_box_metrics / measure_element see the
                # new values. Converges in one extra frame, then stabilizes.
                if (
                    self._has_measure_requests()
                    and base_zones != prev_zones
                ):
                    self._dirty = True
            else:
                base_zones = {}

            # Composite any active overlays on top of the base surface. Overlay
            # components resolve in their own fibers; their zones (offset to the
            # overlay's drawn origin) are merged over the base zones so overlay
            # widgets are clickable and sit ABOVE base widgets at the same cell.
            if self._overlays:
                surface, overlay_zones = self._composite_overlays(surface, cols)
                if zones_on or overlay_zones:
                    base_zones = {**base_zones, **overlay_zones}
            else:
                # Drop fibers for overlays that are no longer present.
                self._overlay_fibers.clear()

            self._last_zones = base_zones
            frame = surface.to_string()
            # Skip the repaint entirely when the frame is byte-identical to the
            # one already on screen: cheapest flicker/CPU guard, and it stops a
            # real-terminal artifact where an idle re-render (resize poll, a
            # no-op dirty tick) repaints the same frame and the inline rewind
            # strands the top border on consoles that scroll/wrap differently
            # than the rewind math assumes (stacked top borders on conhost).
            # Still paint when the painter flagged a resize: the text may match
            # but the frame needs a full clear-and-redraw recovery.
            resized = getattr(self.painter, "_resized", False)
            if frame != self._last_frame or resized or wrote_static:
                self._last_frame = frame
                self.painter.paint(frame)
            else:
                self._last_frame = frame
            # Commit phase: run effects queued during this render, children
            # before parents (React order). An effect may call set_state, which
            # sets _dirty; the drain loop repaints.
            self._run_pending_effects_tree()
        finally:
            self._rendering = False

    def _composite_overlays(self, surface: Any, cols: int) -> "tuple[Any, dict]":
        """Resolve + layout + composite each active overlay over ``surface``.

        Each overlay renders in its own isolated fiber (so its hooks never
        collide with the main tree or sibling overlays). Returns the merged
        surface and a dict of overlay zone geometry already OFFSET to each
        overlay's drawn top-left, so hit-testing matches the final frame.
        """
        from .element import Element
        from .layout import layout, measure_zones
        from .overlay import composite, _position_xy
        from .style import visible_width

        base_w = surface.width or max(
            (visible_width(l) for l in surface.lines), default=cols
        )
        base_h = len(surface.lines)
        merged_zones: dict = {}
        want_zones = self._has_mouse_handlers() or self._has_measure_requests()

        for oid, entry in list(self._overlays.items()):
            render = entry.get("render")
            if render is None:
                continue
            fiber = self._overlay_fibers.get(oid)
            if fiber is None:
                fiber = Fiber(self)
                self._overlay_fibers[oid] = fiber
            fiber.begin()
            _set_fiber(fiber)
            try:
                node = render() if not isinstance(render, Element) else render
                # A component may return another component; resolve fully.
                resolved = self._resolve_node(node, fiber, key=oid)
            finally:
                _set_fiber(None)
            fiber.prune_unvisited_children()
            if not isinstance(resolved, Element):
                continue

            max_w = entry.get("max_width", base_w)
            ov_surface = layout(resolved, min(max_w, base_w) if max_w else base_w)
            ov_w = ov_surface.width or max(
                (visible_width(l) for l in ov_surface.lines), default=0
            )
            ov_h = len(ov_surface.lines)
            position = entry.get("position", "center")
            offset = entry.get("offset", (0, 0))
            anchor = entry.get("anchor")
            # Recompute origin against the CURRENT merged surface size so stacked
            # overlays position against the growing surface consistently.
            cur_w = surface.width or base_w
            cur_h = len(surface.lines)
            ox, oy = _position_xy(
                position, offset, anchor, cur_w, max(cur_h, base_h), ov_w, ov_h
            )
            ox = max(0, ox)
            oy = max(0, oy)
            surface = composite(
                surface, ov_surface, position="anchor", anchor=(ox, oy)
            )
            # Offset this overlay's zones to its drawn origin and merge (later
            # overlays overwrite earlier ones at the same id — distinct ids keep
            # both; z-order is handled by the base-vs-overlay merge order).
            if want_zones:
                for zid, rect in measure_zones(resolved, ov_w).items():
                    x, y, w, h = rect[:4]
                    rest = rect[4:]
                    merged_zones[zid] = (x + ox, y + oy, w, h, *rest)
        return surface, merged_zones

    def _collect_new_static(self, tree: Any) -> "tuple[Any, str]":
        """Find Static nodes, render their NEW items, and strip them from the tree.

        A Static node renders a list of items that, once shown, are permanent
        (never redrawn). We track how many items each Static (keyed by its
        pre-order position) has already emitted, render only the items beyond
        that count, and replace the Static node with an empty placeholder so it
        does not occupy the live frame. Returns ``(new_tree, text_to_write)``.
        """
        from .element import Element
        from .layout import layout

        chunks: list[str] = []
        counter = {"i": 0}

        def visit(node: Any) -> Any:
            if not isinstance(node, Element):
                return node
            if node.kind == "static":
                idx = counter["i"]
                counter["i"] += 1
                items = list(node.props.get("items", []))
                render_item = node.props["render_item"]
                already = self._static_counts.get(idx, 0)
                new_items = items[already:]
                for offset, item in enumerate(new_items):
                    el = render_item(item, already + offset)
                    if el is not None:
                        chunks.append(layout(el).to_string())
                self._static_counts[idx] = len(items)
                # Remove from the live tree.
                return Element("box", {}, ())
            if node.children:
                new_children = tuple(visit(c) for c in node.children)
                return Element(node.kind, node.props, new_children)
            return node

        new_tree = visit(tree)
        return new_tree, "\n".join(chunks)

    # -- public lifecycle ------------------------------------------------
    def mount(self) -> None:
        _set_loop(self)
        self.painter.start()
        self.input_reader.start()
        self._render_and_paint()
        # An initial effect may have scheduled a state update.
        if self._dirty:
            self._drain()

    def rerender(self, app: Callable[..., Any] | None = None, **props: Any) -> None:
        if app is not None:
            self.root = app
        if props:
            self.props = props
        self._render_and_paint()

    def unmount(self, error: BaseException | None = None) -> None:
        if self._exited.is_set():
            return
        self._exit_error = error
        self.fiber.unmount_subtree()
        self.input_reader.stop()
        self.painter.freeze()
        self._exited.set()
        # Release the thread-local loop so current_loop()/current_theme() do
        # not keep pointing at a dead loop after unmount (test isolation and
        # correct theme fallback).
        if current_loop() is self:
            _set_loop(None)
        # Wake a blocked wait_until_exit.
        self.scheduler.post(("exit", None))

    def clear(self) -> None:
        self.painter.clear()

    # -- input dispatch --------------------------------------------------
    def _dispatch_input(self, raw: str) -> None:
        from .key_parser import parse
        from .mouse import MouseEvent

        # Guarantee the thread-local loop is set for whatever thread services
        # the input queue, so handlers that call current_loop() (e.g. Button's
        # hit-test) resolve the loop regardless of where dispatch runs.
        _set_loop(self)

        for event in parse(raw):
            if isinstance(event, MouseEvent):
                for mslot in self._active_mouse_handlers_tree():
                    mslot.handler(event)
                continue
            input_str, key = event
            if self.exit_on_ctrl_c and key.ctrl and input_str == "c":
                self.unmount()
                return
            # Tab / Shift-Tab drive focus traversal (like Ink), when focus is
            # enabled and there is more than one focusable. Consumed here, so
            # user handlers do not also see the Tab.
            if key.tab and self.focus_manager.focus_enabled and len(self.focus_manager.ids()) > 1:
                if key.shift:
                    self.focus_manager.focus_previous()
                else:
                    self.focus_manager.focus_next()
                self.schedule_rerender()
                continue
            for slot in self._active_input_handlers_tree():
                slot.handler(input_str, key)
        # Handlers may have called set_state.
        if self._dirty:
            self._drain()

    # -- event loop ------------------------------------------------------
    def wait_until_exit(self) -> None:
        """Run the event loop until the app unmounts.

        Services the input queue and the timer heap on this (main) thread, so
        all state updates stay serialized. Returns — re-raising any stored
        exit error — once ``unmount`` is called (by Ctrl+C, an effect, a
        handler, or externally).
        """
        from .input_reader import EVENT_INPUT

        # Max time to block on the input queue. Caps the idle wait so the loop
        # wakes periodically to poll for a terminal resize (no SIGWINCH on
        # Windows). Small enough to feel responsive, large enough to stay idle.
        resize_poll_s = 0.2

        self._loop_running = True
        try:
            while not self._exited.is_set():
                # Fire any due timers first, then compute how long we may block.
                if self.scheduler.run_due():
                    if self._dirty:
                        self._drain()
                    if self._exited.is_set():
                        break
                deadline = self.scheduler.next_deadline()
                if deadline is None:
                    timeout: float | None = resize_poll_s
                    # No timers: still wake every resize_poll_s to check size.
                else:
                    timeout = max(0.0, deadline - time.monotonic())
                    timeout = min(timeout, resize_poll_s)

                event = self.scheduler.wait_event(timeout)
                if event is None:
                    # Timed out: a timer may be due, or the terminal resized.
                    self._check_resize()
                    if self._dirty:
                        self._drain()
                    continue
                kind, payload = event
                if kind == EVENT_INPUT:
                    self._dispatch_input(payload)
                elif kind == "exit":
                    break
        except KeyboardInterrupt:
            # On Windows (and POSIX when raw mode is not fully swallowing it)
            # Ctrl+C arrives as a SIGINT to the main thread blocked on the
            # queue, not as a keystroke through the reader. Treat it as a clean
            # exit (like Ink's default) so the terminal is restored instead of
            # dumping a traceback over the live region.
            self.unmount()
            if not self.exit_on_ctrl_c:
                raise
        finally:
            self._loop_running = False
        if self._exit_error is not None:
            raise self._exit_error

    # -- timers ----------------------------------------------------------
    def set_timeout(self, callback: Callable[[], Any], seconds: float) -> object:
        return self.scheduler.set_timeout(self._wrap_timer(callback), seconds)

    def clear_timeout(self, handle: object) -> None:
        self.scheduler.clear(handle)  # type: ignore[arg-type]

    def set_interval(self, callback: Callable[[], Any], seconds: float) -> object:
        return self.scheduler.set_interval(self._wrap_timer(callback), seconds)

    def clear_interval(self, handle: object) -> None:
        self.scheduler.clear(handle)  # type: ignore[arg-type]

    def _wrap_timer(self, callback: Callable[[], Any]) -> Callable[[], None]:
        """Run a timer callback, then flush any state update it triggered.

        When the loop is running, ``run_due`` already drains after firing; this
        wrapper covers timers fired outside the loop (e.g. a manual pump).
        """

        def runner() -> None:
            callback()
            if self._dirty and not self._loop_running:
                self._drain()

        return runner

    # -- overlays --------------------------------------------------------
    def open_overlay(self, entry: "dict[str, Any]") -> str:
        """Register a floating overlay layer and request a repaint.

        ``entry`` carries at least ``render`` (a zero-arg component callable
        returning an Element). Optional keys: ``position`` ('center',
        'top', 'bottom', 'top-left', 'top-right', 'bottom-left',
        'bottom-right', or 'anchor'), ``offset`` ((dx, dy) cells), ``anchor``
        ((x, y) cells for position='anchor'), ``modal`` (bool; makes the parent
        tree inactive — suppresses the base tree's keyboard AND mouse handlers
        and traps focus, so background widgets can be neither typed into nor
        clicked; ``inert_parent`` is an accepted synonym), and ``on_dismiss``
        (called when closed).
        Returns the overlay id used to close it. Overlays stack in insertion
        order (later ones paint on top).
        """
        self._overlay_seq += 1
        oid = entry.get("id") or f"overlay:{self._overlay_seq}"
        entry["id"] = oid
        self._overlays[oid] = entry
        self.schedule_rerender()
        return oid

    def close_overlay(self, oid: str) -> None:
        entry = self._overlays.pop(oid, None)
        if entry is not None:
            cb = entry.get("on_dismiss")
            if callable(cb):
                cb()
            self.schedule_rerender()

    def update_overlay(self, oid: str, **changes: Any) -> None:
        entry = self._overlays.get(oid)
        if entry is not None:
            entry.update(changes)
            self.schedule_rerender()

    def has_modal_overlay(self) -> bool:
        return any(e.get("modal") for e in self._overlays.values())

    def has_inert_parent_overlay(self) -> bool:
        """True if any open overlay was opened with ``inert_parent=True``."""
        return any(e.get("inert_parent") for e in self._overlays.values())

    def _blocking_overlay_indices(self) -> "list[int]":
        """Open-order indices of overlays that block base-tree keyboard input.

        An overlay blocks keyboard input to the base tree when it is ``modal``
        OR ``inert_parent`` (the latter also blocks the mouse). The caller uses
        ``max(...)`` of these to keep only the topmost blocker and the overlays
        above it in the input routing.
        """
        return [
            i
            for i, e in enumerate(self._overlays.values())
            if e.get("modal") or e.get("inert_parent")
        ]
