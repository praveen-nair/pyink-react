"""error_boundary.py -- catch render-time errors with ErrorBoundary.

A component wrapped in ErrorBoundary that raises during render shows the
boundary's fallback instead of crashing the whole app. Here, pressing "b"
makes the inner component throw; the boundary catches it and shows a recovery
message. Press "f" to clear the error and render normally again; "q" quits.

The two lines outside the boundary keep rendering the whole time, which is the
point: a bug in one subtree does not take down the rest of your UI.

Run:
    PYTHONPATH=src python examples/error_boundary.py
"""

import pyink_react as ink
from pyink_react import (
    Box,
    ErrorBoundary,
    Text,
    use_app,
    use_input,
    use_state,
    use_stderr,
)


def App():
    app = use_app()
    broken, set_broken = use_state(False)
    stderr = use_stderr()

    def on_key(inp, key):
        if inp == "b":
            set_broken(True)
        elif inp == "f":
            set_broken(False)
        elif inp == "q":
            app.exit()

    use_input(on_key)

    # This component lives inside the boundary and may raise.
    def Risky():
        if broken:
            raise RuntimeError("the risky component exploded")
        return Text("Risky component is healthy.", color="green")

    # fallback(error) returns what to show when Risky raises.
    def fallback(err):
        return Box(
            Text(f"\u26a0 Caught: {err}", color="red", bold=True),
            Text("The rest of the app kept running. Press 'f' to recover.",
                 color="yellow"),
            flex_direction="column",
        )

    # on_error runs DURING the failing render, so keep it a pure side effect
    # (logging). Do NOT call a state setter here -- that is an update during
    # render. For a counter, derive it from state your event handlers own.
    def log_error(err):
        stderr.write(f"[error-boundary] {type(err).__name__}: {err}\n")

    return Box(
        Text("ErrorBoundary demo", bold=True),
        Text("Press  b break   f fix   q quit", color="bright_black"),
        Text(""),
        ErrorBoundary(Risky, fallback=fallback, on_error=log_error),
        Text(""),
        Text("This footer is OUTSIDE the boundary and always renders.",
             color="magenta"),
        flex_direction="column",
        border_style="round",
        padding=1,
    )


if __name__ == "__main__":
    ink.render(App).wait_until_exit()
