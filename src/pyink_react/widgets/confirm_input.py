"""ConfirmInput: a yes/no prompt (like ink-confirm-input).

Shows a label followed by a ``(Y/n)`` hint and waits for a single keystroke.
``y``/``Y`` (and Enter, when ``default`` is True) confirm; ``n``/``N`` (and
Enter, when ``default`` is False) decline. The chosen answer is reported once
via ``on_submit(True|False)``; the parent decides what to do next.

    answer, set_answer = use_state(None)
    ConfirmInput(
        label="Delete everything?",
        default=False,
        on_submit=set_answer,
    )

It only responds while ``focus`` is True, so it composes with use_focus and
other focusable widgets on the same screen.
"""

from __future__ import annotations

from typing import Callable

from ..components import Text
from ..hooks import use_input


def ConfirmInput(
    *,
    label: str = "Confirm?",
    on_submit: Callable[[bool], None] | None = None,
    default: bool = True,
    focus: bool = True,
    color: str | None = None,
):
    """A single-keystroke yes/no prompt. Returns a Text (label + hint).

    ``default`` selects which answer Enter (an empty choice) picks, and is
    shown capitalised in the hint: ``(Y/n)`` when True, ``(y/N)`` when False.
    """

    def handle(inp: str, key) -> None:  # noqa: ANN001
        if on_submit is None:
            return
        if key.return_:
            on_submit(default)
            return
        low = (inp or "").lower()
        if low == "y":
            on_submit(True)
        elif low == "n":
            on_submit(False)
        # any other key is ignored (wait for a valid answer)

    use_input(handle, is_active=focus)

    hint = "(Y/n)" if default else "(y/N)"
    return Text(f"{label} ", Text(hint, dim_color=True), color=color)
