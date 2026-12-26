"""Link: a clickable terminal hyperlink (like ink-link).

Emits an OSC 8 hyperlink so terminals that support it (iTerm2, modern Windows
Terminal, GNOME Terminal, kitty, WezTerm, ...) render the label as a clickable
link to ``url``. Terminals without OSC 8 support simply show the label text,
so this degrades gracefully.

    Link(url="https://example.com", children="example.com")
    Link(url="https://example.com")  # label defaults to the url

The hyperlink escape carries zero visible width, so layout/measurement is
unaffected. Styling (color, underline, ...) passes straight through to Text.
"""

from __future__ import annotations

from typing import Any

from ..components import Text


def Link(
    *children: Any,
    url: str,
    color: Any = None,
    underline: bool = True,
    **text_props: Any,
):
    """A hyperlinked label. Returns a Text carrying an OSC 8 link.

    ``children`` is the visible label; when omitted, the ``url`` itself is
    shown. ``underline`` defaults to True (the common convention for links);
    pass ``underline=False`` for a bare link. Any other Text kwarg (``bold``,
    ``dim_color``, ...) is forwarded.
    """
    label_children = children if children else (url,)
    return Text(
        *label_children,
        link=url,
        color=color,
        underline=underline,
        **text_props,
    )
