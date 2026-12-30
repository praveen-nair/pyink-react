"""Form: an interactive project-setup wizard.

Chains a text field, a select, a validated email, a password, and a confirm
into one flow. On completion it prints the collected answers and exits. Run it
and answer each prompt (type, Up/Down + Enter for the list, y/n for confirm):

    python examples/signup_wizard.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Form, Text, use_app, use_state


def _looks_like_email(v: str) -> str | None:
    return None if ("@" in v and "." in v.split("@")[-1]) else "enter a valid email"


def App():
    app = use_app()
    result, set_result = use_state(None)

    def finish(answers):
        set_result(dict(answers))
        ink.set_timeout(app.exit, 1.2)

    if result is not None:
        rows = [Text("Done. Collected:", color="green", bold=True)]
        # Mask the secret in the summary — never echo a collected password.
        shown = {k: ("•" * 6 if k == "token" else v) for k, v in result.items()}
        rows += [Text(f"  {k} = {v!r}", dim_color=True) for k, v in shown.items()]
        return Box(*rows, flex_direction="column", padding=1,
                   border_style="round", border_color="green")

    return Box(
        Text("Create a new project", bold=True, color="cyan"),
        Form(
            fields=[
                {"name": "name", "type": "text", "label": "Project name",
                 "placeholder": "my-app"},
                {"name": "license", "type": "select", "label": "License",
                 "items": [
                     {"label": "MIT", "value": "MIT"},
                     {"label": "Apache-2.0", "value": "Apache-2.0"},
                     {"label": "GPL-3.0", "value": "GPL-3.0"},
                 ]},
                {"name": "email", "type": "text", "label": "Contact email",
                 "placeholder": "you@example.com", "validate": _looks_like_email},
                {"name": "token", "type": "password", "label": "Access token"},
                {"name": "private", "type": "confirm", "label": "Private repo?",
                 "default": False},
            ],
            on_submit=finish,
        ),
        flex_direction="column",
        gap=1,
        padding=1,
        border_style="round",
        border_color="cyan",
    )


if __name__ == "__main__":
    ink.render(App).wait_until_exit()
