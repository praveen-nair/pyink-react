"""Line + get_screen_size demo.

Shows:
  - Line placed left / center / right, with custom fill chars, color, and padding.
  - get_screen_size() reporting the live terminal size (resize your window).
  - get_screen_size(element) reporting a tagged box's measured size.

Run:  set PYTHONPATH=src  &&  python examples\\line_and_size_demo.py
Press q or Ctrl+C to quit.
"""

import pyink_react as ink
from pyink_react import (
    Box,
    Line,
    Text,
    get_screen_size,
    use_app,
    use_effect,
    use_input,
    use_state,
    use_terminal_size,
)

BOX_ID = "measured-panel"


def App():
    app = use_app()
    cols, rows = use_terminal_size()  # re-renders on resize
    box_size, set_box_size = use_state(None)

    # Measure the tagged panel after each paint.
    def measure():
        set_box_size(get_screen_size(BOX_ID))

    use_effect(measure, [cols, rows])

    def on_key(ch, key):
        if ch == "q" or (key.ctrl and ch == "c"):
            app.exit()

    use_input(on_key)

    screen = get_screen_size()  # live Size(width, height)
    box_txt = f"{box_size.width} x {box_size.height}" if box_size else "measuring..."

    return Box(
        Line("pyink-react", align="left", width=cols or 40, color="green", text_color="green", bold=True),
        Box(
            Text("Line alignment", color="cyan", bold=True),
            Line("left label", align="left", width=36),
            Line("centered", align="center", width=36),
            Line("right label", align="right", width=36, char="="),
            Line(width=36),  # plain rule
            Line("padded", align="center", width=36, char="·", padding=3, color="magenta", text_color="yellow"),
            flex_direction="column",
            margin_top=1,
        ),
        Box(
            Text("Screen size:  ", color="cyan"),
            Text(f"{screen.width} cols x {screen.height} rows", color="yellow"),
            flex_direction="row",
            margin_top=1,
        ),
        Box(
            Box(
                Text("measured panel"),
                border_style="round",
                border_color="magenta",
                padding_x=2,
                padding_y=1,
            ).with_props(_zone_id=BOX_ID),
            flex_direction="column",
            margin_top=1,
        ),
        Box(
            Text("get_screen_size(panel) = ", color="cyan"),
            Text(box_txt, color="yellow"),
            flex_direction="row",
        ),
        Line("resize the window to see sizes update  ·  q to quit", align="center", width=cols or 40, color="bright_black"),
        flex_direction="column",
    )


if __name__ == "__main__":
    ink.render(App)
