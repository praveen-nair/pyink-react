# pyink-react

React for interactive command-line apps, in Python. A port of [Ink](https://github.com/vadimdemedes/ink).

The same component model, hooks and Flexbox-style layout that Ink gives
JavaScript, mapped to Python: snake_case names, keyword arguments, and
positional children in place of JSX.

```python
import pyink_react as ink
from pyink_react import Box, Text, use_state, use_effect

def Counter():
    count, set_count = use_state(0)

    def tick():
        handle = ink.set_interval(lambda: set_count(lambda c: c + 1), 0.1)
        return lambda: ink.clear_interval(handle)

    use_effect(tick, [])

    return Box(
        Text(f"{count} tests passed", color="green"),
        border_style="round",
        padding=1,
    )

ink.render(Counter)
```

## Documentation

Full API docs (every component, hook, and widget) live in [`docs/`](docs/) as a
static site — no build step. Open `docs/index.html` locally, or publish it with
GitHub Pages (Settings → Pages → Deploy from a branch → `main` / `/docs`) to get:

    https://praveen-nair.github.io/pyink-react/

See [`docs/README.md`](docs/README.md) for the one-time Pages setup.


## Install

```
pip install pyink-react
```

Requires Python 3.11+. The only runtime dependency is
[rich](https://github.com/Textualize/rich).

## API at a glance

| Ink (JS)                         | pyink-react (Python)                          |
|----------------------------------|-----------------------------------------------|
| `<Box flexDirection="column">`   | `Box(..., flex_direction="column")`           |
| `<Text color="green">`           | `Text("...", color="green")`                  |
| `useState(0)`                    | `use_state(0)`                                |
| `useEffect(fn, [])`              | `use_effect(fn, [])`                          |
| `useInput((input, key) => {})`   | `use_input(lambda input, key: ...)`           |
| (xterm mouse reporting)          | `use_mouse(lambda event: ...)` + `enable_mouse()` |
| `render(<App/>)`                 | `render(App)`                                 |

There is no JSX, so children are positional arguments:

```python
Box(Text("hi"), Text("there"), flex_direction="row", gap=1)
```

### Screen mode

Inline by default (output stays in your scrollback, like `npm` or `cargo`).
Switch to the alternate screen (like `vim` or `htop`) before rendering:

```python
import pyink_react as ink
ink.set_alternate_screen()      # or set_alternate_screen(False) to turn off
ink.render(App)
```

### Mouse

Mouse is opt-in. Call `enable_mouse()` before `render`, then handle events with
the `use_mouse` hook or use the clickable `Button` widget. Events carry
zero-based cell coordinates from the top-left of the frame.

```python
import pyink_react as ink
from pyink_react import use_mouse, MOUSE_PRESS, MOUSE_LEFT

def App():
    def on_mouse(event):
        if event.action == MOUSE_PRESS and event.button == MOUSE_LEFT:
            ...   # event.x, event.y are the clicked cell
    use_mouse(on_mouse)
    ...

ink.enable_mouse()
ink.render(App)
```

`use_zone(zone_id)` returns where a Box tagged with `.with_props(_zone_id=...)`
was last drawn, for hit-testing a click against a specific widget — this is how
`Button` knows it was clicked. Clicks work on VT terminals (SGR reporting) and
on the Windows console (`MOUSE_EVENT_RECORD`s, decoded to the same path);
wheel and drag arrive as `scroll` and `move` events.

### Measuring a component's own size

A component can read the geometry it was actually laid out with — its position
and size in the rendered frame — mirroring Ink's `measureElement` /
`useBoxMetrics`. Ink identifies the box with a React ref; pyink-react has no
ref system, so you tag the Box with a stable id via `.with_props(_zone_id=...)`
(the same id mechanism `use_zone` uses) and read it back by that id.

```python
from pyink_react import Box, Text, use_box_metrics, use_state

def Panel():
    zid, _ = use_state(lambda: "panel")
    metrics, measured = use_box_metrics(zid)
    label = f"{metrics.width}x{metrics.height}" if measured else "measuring..."
    return Box(Text(label), border_style="round", width=40).with_props(_zone_id=zid)
```

`use_box_metrics(zone_id)` returns `(metrics, has_measured)`; `metrics` is a
`Metrics(x, y, width, height, client_width, client_height)` from the most recent
frame (or `None` before the first paint). Registering it also tells the engine
to compute geometry every render, even with no mouse handler mounted. For a
one-off read outside a component, call `measure_element(zone_id)` from
post-render code (an effect, an input/mouse handler, or a timer); it returns the
same `Metrics` or `None` before the first paint.

`client_width`/`client_height` are the content box — they exclude the border but
keep padding, matching Ink. Note sizing is content-box (like Yoga/Ink): a
`width=40` box with a border measures `client_width=40` and outer `width=42`.
See `examples/responsive_panel.py`.

### Widgets

Higher-level widgets live in `pyink_react.widgets` (also re-exported at the top
level). They are ordinary components built from the core primitives, so you can
read them as examples or write your own.

```python
from pyink_react import (
    TextInput, Select, Spinner, ProgressBar, Tabs, Button, use_state,
)

TextInput(value=v, on_change=set_v, placeholder="name", mask="*")  # controlled
Select(items=["red", "green", "blue"], on_select=lambda it: ...)    # arrows+Enter
Spinner(type="dots")                                                # animated
ProgressBar(value=0.42, width=30)                                   # 0..1
Tabs(items=[{"label": "Home", "content": Text("hi")}, ...])         # left/right
Button(label="Save", on_click=lambda: ...)                          # Tab/Enter/click
```

`TextInput` and `Select` are controlled and respond only while `focus=True`;
wire `focus` to `use_focus(...)["is_focused"]` so Tab moves between them. `Tabs`
owns its own left/right navigation and shows the active panel. See
`examples/signup_form.py` for a focus-driven form and `examples/widgets_gallery.py`
for every widget on one screen.

> Hooks are per component: each component invocation has its own hook slots
> (a per-component fiber tree), so you can mount, unmount, and reorder hooked
> components between renders freely. Position-keyed, React-without-keys: a
> component at a fixed position among its siblings keeps its state across
> renders; give a shifting list stable positions (e.g. placeholders) when you
> need identity to track position.

### Building and extending widgets

Like Ink, there is no widget base class and no inheritance. A widget is just a
function that calls hooks and returns elements — so you build and extend them by
composition, exactly as the `ink-*` packages do.

Build a custom widget from scratch — write a function, call the hooks you need:

```python
from pyink_react import Box, Text, use_state, use_input

def Counter(*, start=0):
    n, set_n = use_state(start)
    use_input(lambda s, k: set_n(n + 1) if k.return_ else None)
    return Box(Text(f"count: {n}"))
```

Make a widget clickable — the one reusable mouse behaviour is the
`use_clickable` hook in `pyink_react.widgets` (Ink has no mouse, so this is a
pyink-react extension). It hit-tests clicks against the widget's drawn zone and
tracks hover:

```python
from pyink_react import Box, Text, use_state
from pyink_react.widgets import use_clickable

def Tile(*, label, on_click):
    zone_id, _ = use_state(lambda: f"tile:{id(label)}")
    rect, hovered = use_clickable(zone_id, on_press=on_click)
    box = Box(Text(label, color="yellow" if hovered else None))
    return box.with_props(_zone_id=zone_id)   # tag the box so clicks are mapped
```

Extend an existing widget — pass in your own sub-components (Ink's
component-injection pattern, like `ink-select-input`). `Select` accepts
`item_component(item, is_selected)` and `indicator_component(item, is_selected)`:

```python
Select(
    items=[{"label": "A", "value": 1}, {"label": "B", "value": 2}],
    item_component=lambda it, sel: Text(("[x] " if sel else "[ ] ") + it["label"]),
)
```

`Button` is itself built on `use_clickable`, so it doubles as the reference
example for composing a clickable widget.

## License

MIT
