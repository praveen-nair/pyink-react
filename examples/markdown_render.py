"""Render Markdown to the terminal with the Markdown widget.

As of 0.0.2, Markdown is a built-in widget, so rendering a document is a
one-liner. It parses a common subset of Markdown and lays it out with the
pyink-react core (Box / Text):

    # / ## / ###      headings (colored, bold; h1 underlined)
    **bold**          inline bold
    *italic*          inline italic
    `code`            inline code (inverse)
    - item / * item   bullet lists
    1. item           numbered lists
    > quote           blockquote (dim italic, left bar)
    ```               fenced code block (boxed, dim)
    ---               horizontal rule

This uses render_to_string, so it works without a live terminal loop:

    python examples/markdown_render.py

Pass styled=False at the bottom for a plain (no-ANSI) snapshot, or edit DOC
to render your own Markdown.
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Markdown

DOC = """\
# pyink-react

React for interactive command-line apps, in **Python**. A port of *Ink*.

## Why

- Pure function components, no classes
- Hooks: `use_state`, `use_effect`, `use_input`
- Flexbox-style layout via `Box`

## Install

Requires Python `3.11+`. The only runtime dependency is `rich`.

> It renders real terminal UIs from a familiar, React-like model.

```
import pyink_react as ink
ink.render(App)
```

### Steps

1. Write a component
2. Call `ink.render`
3. Ship it

Fenced code blocks are syntax-highlighted when you tag the language (shown in
a real terminal; snapshot/plain mode renders them uncolored):

```python
def App():
    return ink.Box(ink.Text("hello", bold=True))

ink.render(App)
```

```json
{ "name": "pyink-react", "version": "0.0.2", "deps": ["rich"] }
```

---

That is it.
"""


def App():
    return Box(
        Markdown(DOC, width=50),
        padding=1,
        border_style="double",
        border_color="blue",
    )


if __name__ == "__main__":
    # styled=True emits ANSI color; pass styled=False for a plain snapshot.
    print(ink.render_to_string(App, styled=True))
