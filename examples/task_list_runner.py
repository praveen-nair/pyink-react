"""TaskList: a live multi-step progress view.

Runs a sequence of fake "install" steps, advancing each from pending to running
to done on a timer, with a spinner on whichever step is currently running. This
is the npm/CI-runner pattern: a controlled TaskList re-rendered as the caller
updates each task's status.

Run:

    python examples/task_list_runner.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Text, TaskList, use_app, use_effect, use_state

_STEPS = [
    ("Resolve dependencies", None),
    ("Download packages", "8 packages"),
    ("Compile sources", None),
    ("Run tests", "128 passed"),
    ("Publish artifact", None),
]


def App():
    app = use_app()
    # ``current`` is the index of the step currently running; steps before it
    # are done, steps after are pending. When it passes the last step we are
    # finished and the app exits.
    current, set_current = use_state(0)
    done, set_done = use_state(False)

    def start():
        def step():
            set_current(lambda c: c + 1)
        handle = ink.set_interval(step, 0.6)
        return lambda: ink.clear_interval(handle)

    use_effect(start, [])

    # finish + exit once we have advanced past the final step
    def maybe_finish():
        if current >= len(_STEPS) and not done:
            set_done(True)
            ink.set_timeout(app.exit, 0.8)
        return None

    use_effect(maybe_finish, [current])

    def status_for(i: int) -> str:
        if done or i < current:
            return "success"
        if i == current:
            return "running"
        return "pending"

    tasks = [
        {"label": label, "status": status_for(i), "note": note}
        for i, (label, note) in enumerate(_STEPS)
    ]

    footer = (
        Text("All steps complete.", color="green", bold=True)
        if done
        else Text("Working...", dim_color=True)
    )

    return Box(
        TaskList(title="Building project", tasks=tasks, show_summary=True),
        footer,
        flex_direction="column",
        gap=1,
        padding=1,
        border_style="round",
        border_color="cyan",
    )


if __name__ == "__main__":
    ink.render(App).wait_until_exit()
