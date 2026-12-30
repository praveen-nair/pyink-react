"""TaskList: a vertical list of steps, each showing live run status.

The canonical "modern CLI" view — the npm/yarn/CI-runner pattern where a set of
named steps run and each shows pending / running / done / failed, with a spinner
while it runs. Ink leaves this to community packages (listr / ink-tasks); here it
is a first-class, dependency-free widget built from Box, Text and the existing
Spinner.

It is a CONTROLLED, presentational widget: the caller owns the task data and
re-renders when a task changes status (set_state in a use_effect / timer). The
widget itself adds no task-running logic — it just draws whatever state it is
handed, so it stays a pure part of the layout.

A task is a mapping::

    {"label": "Install deps", "status": "running", "note": "npm ci"}

``status`` is one of ``pending`` / ``running`` / ``success`` / ``error`` /
``skipped``. ``note`` (optional) is dim detail shown after the label. ``tasks``
(optional) is a nested list of sub-tasks, drawn indented under the parent.

    from pyink_react import TaskList

    TaskList(tasks=[
        {"label": "Resolve", "status": "success"},
        {"label": "Download", "status": "running", "note": "3 of 8 packages"},
        {"label": "Build",    "status": "pending"},
        {"label": "Lint",     "status": "skipped"},
    ])

Set ``show_summary=True`` for a trailing "N done · M failed · K pending" line.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from ..components import Box, Text
from .spinner import Spinner

# status -> (color, static glyph). ``running`` has no static glyph: it renders a
# live Spinner instead. Palette is shared with StatusMessage / Toast / Alert.
_STATUS: dict[str, tuple[str, str]] = {
    "pending": ("bright_black", "○"),
    "running": ("cyan", ""),          # glyph supplied by the Spinner
    "success": ("green", "✔"),
    "error": ("red", "✖"),
    "skipped": ("yellow", "⊘"),
}

_SUMMARY_ORDER = ("success", "error", "running", "pending", "skipped")
_SUMMARY_WORD = {
    "success": "done",
    "error": "failed",
    "running": "running",
    "pending": "pending",
    "skipped": "skipped",
}


def _normalize(status: Any) -> str:
    s = str(status or "pending").lower()
    return s if s in _STATUS else "pending"


# A static stand-in for the running spinner, used when rendering outside a live
# fiber (render_to_string / static layout), where hooks are not available.
_RUNNING_GLYPH = "▶"


def _RunningMarker(spinner_type: str, color: str) -> Any:
    """A running-task marker: a live Spinner under render(), static otherwise.

    Under the live reconciler there is a current fiber, so Spinner's hooks are
    legal and it animates. Under render_to_string (static layout) there is no
    fiber; calling Spinner would raise, so we fall back to a static glyph. This
    keeps TaskList renderable in both paths.
    """
    from ..reconciler import current_fiber

    if current_fiber() is not None:
        return Spinner(type=spinner_type, color=color)
    return Text(_RUNNING_GLYPH, color=color, bold=True)


def _marker(status: str, *, spinner_type: str) -> Any:
    """The leading glyph/spinner cell for a task, colored by status.

    For a running task we return a zero-arg component (a callable), NOT a called
    Spinner: the Spinner uses hooks and must be mounted by the reconciler in its
    own fiber. Passing a callable child lets the reconciler resolve it in a
    fiber under live render(); render_to_string resolves it without one, where
    _RunningMarker degrades to a static glyph.
    """
    color, glyph = _STATUS[status]
    if status == "running":
        return lambda: _RunningMarker(spinner_type, color)
    return Text(glyph, color=color, bold=True)


def _task_rows(
    task: Mapping[str, Any],
    depth: int,
    *,
    spinner_type: str,
    bold_running: bool,
) -> list[Any]:
    """Render one task (and any nested sub-tasks) to a list of row Boxes."""
    status = _normalize(task.get("status"))
    color, _ = _STATUS[status]
    label = str(task.get("label", ""))
    note = task.get("note")

    indent = "  " * depth
    cells: list[Any] = []
    if indent:
        cells.append(Text(indent))
    cells.append(_marker(status, spinner_type=spinner_type))
    cells.append(Text(" "))
    # Completed/failed labels keep their status color; pending/running stay
    # neutral so the eye tracks the active row by its spinner, not by color.
    label_color = color if status in ("success", "error", "skipped") else None
    cells.append(
        Text(label, color=label_color, bold=(bold_running and status == "running"))
    )
    if note is not None and str(note) != "":
        cells.append(Text(f"  {note}", dim_color=True))

    rows: list[Any] = [Box(*cells, flex_direction="row")]

    subtasks = task.get("tasks")
    if isinstance(subtasks, Iterable) and not isinstance(subtasks, (str, bytes)):
        for sub in subtasks:
            if isinstance(sub, Mapping):
                rows.extend(
                    _task_rows(
                        sub, depth + 1,
                        spinner_type=spinner_type, bold_running=bold_running,
                    )
                )
    return rows


def _flatten_statuses(tasks: Iterable[Any]) -> list[str]:
    out: list[str] = []
    for t in tasks:
        if not isinstance(t, Mapping):
            continue
        out.append(_normalize(t.get("status")))
        sub = t.get("tasks")
        if isinstance(sub, Iterable) and not isinstance(sub, (str, bytes)):
            out.extend(_flatten_statuses(sub))
    return out


def _summary_line(statuses: list[str]) -> Any:
    counts: dict[str, int] = {}
    for s in statuses:
        counts[s] = counts.get(s, 0) + 1
    parts: list[Any] = []
    for key in _SUMMARY_ORDER:
        n = counts.get(key, 0)
        if n == 0:
            continue
        color, _ = _STATUS[key]
        if parts:
            parts.append(Text(" · ", dim_color=True))
        parts.append(Text(f"{n} {_SUMMARY_WORD[key]}", color=color))
    if not parts:
        parts.append(Text("no tasks", dim_color=True))
    return Box(*parts, flex_direction="row")


def TaskList(
    *,
    tasks: Iterable[Mapping[str, Any]],
    title: Any | None = None,
    spinner_type: str = "dots",
    show_summary: bool = False,
    bold_running: bool = True,
) -> Any:
    """Return a column ``Box`` of task rows, one per task.

    ``tasks`` is an iterable of mappings, each with a ``label`` and a ``status``
    (``pending`` / ``running`` / ``success`` / ``error`` / ``skipped``), an
    optional dim ``note``, and optional nested ``tasks``. Running tasks render a
    live :func:`Spinner` (``spinner_type`` selects the frames). Pass a ``title``
    for a bold header, and ``show_summary=True`` for a trailing count line.

    The widget is controlled: it draws the status it is given and never advances
    tasks itself, so the caller stays in charge of when each step transitions.
    """
    task_list = [t for t in tasks if isinstance(t, Mapping)]

    children: list[Any] = []
    if title is not None:
        children.append(Text(str(title), bold=True))
    for task in task_list:
        children.extend(
            _task_rows(
                task, 0, spinner_type=spinner_type, bold_running=bold_running,
            )
        )
    if show_summary:
        children.append(_summary_line(_flatten_statuses(task_list)))

    return Box(*children, flex_direction="column")


__all__ = ["TaskList"]
