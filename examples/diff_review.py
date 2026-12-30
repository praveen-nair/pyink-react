"""CodeDiff: colored unified diffs.

Shows CodeDiff two ways: diffing a before/after pair (with line numbers and a
border), and rendering a ready-made unified-diff string the way `git diff`
output looks. Added lines are green, removed lines red, context dim, hunk
headers cyan.

Run:
    PYTHONPATH=src python examples/diff_review.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, CodeDiff, Text


BEFORE = """def greet(name):
    print("hello " + name)
    return None
"""

AFTER = """def greet(name, loud=False):
    msg = f"hello {name}"
    if loud:
        msg = msg.upper()
    print(msg)
    return msg
"""

RAW_PATCH = """--- a/config.toml
+++ b/config.toml
@@ -1,4 +1,4 @@
 [server]
-host = "localhost"
-port = 8080
+host = "0.0.0.0"
+port = 9090
 workers = 4
"""


def App():
    return Box(
        Text("Refactor greet()", color="cyan", bold=True),
        CodeDiff(
            before=BEFORE,
            after=AFTER,
            from_file="greet.py",
            to_file="greet.py",
            line_numbers=True,
            border=True,
        ),
        Text(""),
        Text("Applied patch (config.toml)", color="cyan", bold=True),
        CodeDiff(diff=RAW_PATCH),
        flex_direction="column",
    )


if __name__ == "__main__":
    print(ink.render_to_string(App, styled=True))
