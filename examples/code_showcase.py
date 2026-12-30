"""CodeBlock: standalone syntax-highlighted code.

Renders several code snippets with syntax highlighting: a bordered Python block
with line numbers, a bare (borderless) shell block, and a JSON block. Run it in
a real terminal to see the colors (snapshot mode strips styling). It draws once
and exits.

    python examples/code_showcase.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, CodeBlock, Text

PYTHON = '''\
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
'''

SHELL = '''\
uv build --out-dir build
uv tool run twine check build/*
'''

JSON = '''\
{
  "name": "pyink-react",
  "version": "0.0.2",
  "deps": ["rich"]
}
'''


def App():
    return Box(
        Text("CodeBlock", bold=True, color="cyan"),
        Text("python, with line numbers", dim_color=True),
        CodeBlock(PYTHON, language="python", line_numbers=True),
        Text("bash, borderless", dim_color=True),
        CodeBlock(SHELL, language="bash", border=False),
        Text("json", dim_color=True),
        CodeBlock(JSON, language="json"),
        flex_direction="column",
        gap=1,
        padding=1,
    )


if __name__ == "__main__":
    # styled=True emits ANSI color; pass styled=False for a plain snapshot.
    print(ink.render_to_string(App, styled=True))
