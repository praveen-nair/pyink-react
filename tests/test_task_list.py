"""Tests for the TaskList widget.

TaskList is a controlled, presentational widget: it draws whatever task state
it is handed. Each case renders it with ``render_to_string`` and asserts on the
plain (ANSI-stripped) text and status glyphs. Running tasks embed a live
Spinner, whose current frame is one of a known set of glyphs.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import TaskList, render_to_string
from pyink_react.style import strip_ansi

# glyphs used by the status markers (running uses a Spinner, excluded here)
DONE, FAIL, PENDING, SKIP = "✔", "✖", "○", "⊘"
SPINNER_FRAMES = set("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏|/-\\←↖↑↗→↘↓↙⠁⠂⠄")


RUNNING = "▶"  # static running glyph used in snapshot (render_to_string) mode


def _plain(**kw) -> str:
    return strip_ansi(render_to_string(lambda: TaskList(**kw), width=80))


def test_exported_from_top_level():
    assert hasattr(ink, "TaskList")
    assert "TaskList" in ink.__all__


def test_labels_rendered_in_order():
    out = _plain(tasks=[
        {"label": "First", "status": "success"},
        {"label": "Second", "status": "pending"},
    ])
    assert "First" in out and "Second" in out
    assert out.index("First") < out.index("Second")


def test_status_glyphs():
    out = _plain(tasks=[
        {"label": "a", "status": "success"},
        {"label": "b", "status": "error"},
        {"label": "c", "status": "pending"},
        {"label": "d", "status": "skipped"},
    ])
    assert DONE in out
    assert FAIL in out
    assert PENDING in out
    assert SKIP in out


def test_running_task_renders_marker():
    out = _plain(tasks=[{"label": "working", "status": "running"}])
    assert "working" in out
    # In snapshot mode (no live fiber) the running marker is the static glyph;
    # under live render() it would animate as a Spinner frame instead.
    assert RUNNING in out


def test_note_is_rendered():
    out = _plain(tasks=[
        {"label": "Download", "status": "running", "note": "3 of 8 packages"},
    ])
    assert "Download" in out
    assert "3 of 8 packages" in out


def test_title_rendered():
    out = _plain(tasks=[{"label": "x", "status": "pending"}], title="Setup")
    assert "Setup" in out
    assert out.index("Setup") < out.index("x")


def test_nested_subtasks_indented():
    out = _plain(tasks=[
        {"label": "Parent", "status": "running", "tasks": [
            {"label": "Child", "status": "success"},
        ]},
    ])
    lines = [ln for ln in out.splitlines() if ln.strip()]
    parent_line = next(ln for ln in lines if "Parent" in ln)
    child_line = next(ln for ln in lines if "Child" in ln)
    # child is indented further than parent
    assert len(child_line) - len(child_line.lstrip()) > \
        len(parent_line) - len(parent_line.lstrip())


def test_summary_counts():
    out = _plain(
        tasks=[
            {"label": "a", "status": "success"},
            {"label": "b", "status": "success"},
            {"label": "c", "status": "error"},
            {"label": "d", "status": "pending"},
        ],
        show_summary=True,
    )
    assert "2 done" in out
    assert "1 failed" in out
    assert "1 pending" in out


def test_summary_counts_nested_tasks():
    out = _plain(
        tasks=[
            {"label": "p", "status": "running", "tasks": [
                {"label": "c1", "status": "success"},
                {"label": "c2", "status": "success"},
            ]},
        ],
        show_summary=True,
    )
    assert "2 done" in out


def test_empty_tasks_is_safe():
    out = _plain(tasks=[])
    assert isinstance(out, str)


def test_empty_with_summary_says_no_tasks():
    out = _plain(tasks=[], show_summary=True)
    assert "no tasks" in out


def test_unknown_status_falls_back_to_pending_glyph():
    out = _plain(tasks=[{"label": "weird", "status": "bogus"}])
    assert "weird" in out
    assert PENDING in out


def test_non_mapping_tasks_ignored():
    # defensive: stray non-dict entries must not crash the render
    out = _plain(tasks=[{"label": "ok", "status": "success"}, "oops", 42])  # type: ignore[list-item]
    assert "ok" in out
