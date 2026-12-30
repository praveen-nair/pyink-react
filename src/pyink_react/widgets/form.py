"""Form: a sequential prompt wizard built from the input widgets.

A controlled multi-step flow — the ``prompts`` / ``inquirer`` / ``clack``
pattern that scaffolding and ``init`` CLIs are built on. Ink ships the input
primitives but leaves the flow to you; ``Form`` composes them: it asks one field
at a time, validates the answer, shows answered steps as a compact summary, and
fires ``on_submit(answers)`` with a ``{name: value}`` dict when the last field is
accepted.

Each field is a mapping::

    {"name": "email", "type": "text", "label": "Email",
     "placeholder": "you@example.com", "validate": is_email}

Supported ``type`` values and their extra keys:

- ``text``     — free text. Extra: ``placeholder``, ``default``.
- ``password`` — masked text. Extra: ``placeholder``, ``mask`` (default ``*``).
- ``select``   — single choice. Extra: ``items`` (list of ``{"label","value"}``
                 or plain strings). The chosen ``value`` is stored.
- ``confirm``  — yes/no. Extra: ``default`` (bool). A bool is stored.

``validate(value) -> str | None`` (optional, text/password only) returns an
error message to reject the answer, or ``None`` to accept it.

    from pyink_react import Form

    def App():
        return Form(
            fields=[
                {"name": "project", "type": "text", "label": "Project name"},
                {"name": "license", "type": "select", "label": "License",
                 "items": ["MIT", "Apache-2.0", "GPL-3.0"]},
                {"name": "private", "type": "confirm", "label": "Private?",
                 "default": False},
            ],
            on_submit=lambda answers: print(answers),
        )

``Form`` owns its own progression (which step is active and the answers so far),
so it is self-contained: drop it in and read the result from ``on_submit``.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping

from ..components import Box, Text
from ..hooks import use_input, use_state
from .confirm_input import ConfirmInput
from .select import Select
from .text_input import TextInput

_TEXT_TYPES = ("text", "password")


def _field_name(field: Mapping[str, Any], i: int) -> str:
    return str(field.get("name", f"field{i}"))


def _summary_value(field: Mapping[str, Any], value: Any) -> str:
    """How an answered field's value is shown in the summary line."""
    ftype = field.get("type", "text")
    if ftype == "password":
        return "*" * len(str(value)) if value else ""
    if ftype == "confirm":
        return "yes" if value else "no"
    if ftype == "select":
        # map the stored value back to its label if possible
        for it in field.get("items", []):
            if isinstance(it, Mapping) and it.get("value") == value:
                return str(it.get("label", value))
        return str(value)
    return str(value)


def Form(
    *,
    fields: list[Mapping[str, Any]],
    on_submit: Callable[[dict], None] | None = None,
    on_change: Callable[[str, Any], None] | None = None,
    answered_color: str = "green",
    label_color: str | None = "cyan",
    error_color: str = "red",
    indicator: str = "›",
) -> Any:
    """Return a column ``Box`` that runs a one-field-at-a-time wizard.

    ``fields`` is the ordered list of field mappings (see the module docstring).
    ``on_submit(answers)`` fires once, with a ``{name: value}`` dict, when the
    final field is accepted. ``on_change(name, value)`` (optional) fires each
    time a field is answered. Answered fields collapse to a dim summary line;
    the active field shows a live input; later fields show a dim label.
    """
    fields = [f for f in fields if isinstance(f, Mapping)]

    # step = index of the active field; answers accumulates accepted values;
    # draft is the in-progress text for the active text/password field; error
    # holds a validation message for the active field (cleared on edit).
    step, set_step = use_state(0)
    answers, set_answers = use_state(dict)
    draft, set_draft = use_state("")
    error, set_error = use_state(None)

    done = step >= len(fields)

    def accept(field: Mapping[str, Any], i: int, value: Any) -> None:
        name = _field_name(field, i)
        new_answers = {**answers, name: value}
        set_answers(new_answers)
        set_error(None)
        set_draft("")  # TextInput clamps its cursor to len("") == 0 on re-render
        if on_change is not None:
            on_change(name, value)
        if i + 1 >= len(fields):
            if on_submit is not None:
                on_submit(new_answers)
            set_step(len(fields))  # mark done
        else:
            set_step(i + 1)

    def submit_text(field: Mapping[str, Any], i: int, raw: str) -> None:
        # ``raw`` is the value TextInput submits on Enter — the single source of
        # truth. Reading the closed-over ``draft`` here is unreliable: Enter can
        # arrive on a render whose ``draft`` is stale relative to the last
        # keystroke, which dropped submitted text. TextInput always submits its
        # own live value, so trust that.
        value = raw if raw != "" else str(field.get("default", ""))
        validate = field.get("validate")
        if callable(validate):
            msg = validate(value)
            if msg:
                set_error(str(msg))
                return
        accept(field, i, value)

    def _FormField(field, i, step_now):
        """One field, rendered with a STRUCTURALLY STABLE tree in every state.

        The shape never changes between renders: it is always
        ``Box[ marker_text, label_text, <input widget of this field's type> ]``.
        Only props (focus, value, colors) change. This matters because the
        reconciler keys children by position and reuses fibers positionally: if
        the input slot morphed into a plain Text for answered fields (as an
        earlier version did), the live input's fiber would be handed to a Text,
        duplicating the input fiber elsewhere and making Enter fire on a stale
        empty copy. Keeping one fixed input widget per field avoids that.

        Focus is granted only to the active field, so answered and pending
        fields are inert; answered fields display their stored answer, pending
        fields are blank.
        """
        ftype = field.get("type", "text")
        label = str(field.get("label", _field_name(field, i)))
        active = (i == step_now)
        answered = i < step_now

        if answered:
            marker = Text("✔ ", color=answered_color, bold=True)
        elif active:
            marker = Text(f"{indicator} ", color=label_color, bold=True)
        else:
            marker = Text("  ")

        label_text = Text(
            f"{label}{': ' if answered else ' '}",
            color=label_color if active else None,
            bold=active,
            dim_color=not active,
        )

        if ftype in _TEXT_TYPES:
            is_pw = ftype == "password"
            mask = str(field.get("mask", "*")) if is_pw else None
            if active:
                shown_value = draft
            elif answered:
                shown_value = str(answers.get(_field_name(field, i), ""))
            else:
                shown_value = ""
            inp = TextInput(
                value=shown_value,
                on_change=lambda v: (set_draft(v), set_error(None)),
                on_submit=lambda _v, field=field, i=i: submit_text(field, i, _v),
                placeholder=str(field.get("placeholder", "")) if active else "",
                focus=active,
                show_cursor=active,
                mask=mask,
            )
            body = Box(marker, label_text, inp, flex_direction="row")
        elif ftype == "select":
            def _on_select(item, field=field, i=i) -> None:
                accept(field, i, item.get("value"))
            # IDENTICAL structure in every state: a column of [labelRow, Select].
            # The Select stays mounted at the same position with focus gated on
            # ``active``; only its item list changes (full list while editing, a
            # single collapsed row otherwise). Keeping one Select here — never
            # swapping it for a Text or dropping it to None — is the crux of the
            # fix: a morphed/unmounted input slot left a stale, still-active
            # handler that stole the next field's Enter.
            if active:
                items = list(field.get("items", []))
            else:
                chosen = answers.get(_field_name(field, i)) if answered else None
                items = [{"label": _summary_value(field, chosen) if answered else "",
                          "value": chosen}]
            body = Box(
                Box(marker, label_text, flex_direction="row"),
                Select(items=items, on_select=_on_select, focus=active),
                flex_direction="column",
            )
        elif ftype == "confirm":
            def _on_confirm(val, field=field, i=i) -> None:
                accept(field, i, bool(val))
            # Always mount the ConfirmInput, focus-gated, so its input slot is
            # refreshed inactive each render rather than left stale when the step
            # moves on. When not active it simply shows the (y/N) hint inertly.
            default = bool(field.get("default", True))
            value = bool(answers.get(_field_name(field, i), default)) if answered else default
            tail = ConfirmInput(
                label="",
                default=value,
                on_submit=_on_confirm,
                focus=active,
                color=label_color if active else None,
            )
            body = Box(marker, label_text, tail, flex_direction="row")
        else:
            body = Text(f"{label}: (unsupported field type {ftype!r})", color=error_color)

        if active and error:
            return Box(body, Text(f"  {error}", color=error_color), flex_direction="column")
        return body

    # One fixed positional slot per field, each a _FormField component (its own
    # fiber), so a shape change in one field cannot scramble another's fibers.
    rows: list[Any] = []
    for i, field in enumerate(fields):
        rows.append(lambda field=field, i=i: _FormField(field, i, step))

    return Box(*rows, flex_direction="column")


__all__ = ["Form"]
