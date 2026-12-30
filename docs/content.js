/* pyink-react documentation data — generated; consumed by app.js as window.PYINK_DOCS. */
window.PYINK_DOCS = {
  "version": "0.0.2",
  "overview": {
    "title": "pyink-react",
    "tagline": "React for interactive command-line apps, in Python.",
    "blocks": [
      {
        "type": "p",
        "html": "<b>pyink-react</b> starts as a Python port of <b>Ink</b>, the React-for-CLIs library, and already adds more widgets than Ink ships and takes it beyond Ink. You build terminal UIs out of function components and hooks, lay them out with a Flexbox model, and render to the terminal using the <code>rich</code> library — no Yoga, no curses, no figlet. It is heavily inspired by <a href=\"https://github.com/vadimdemedes/ink\">vadimdemedes/ink</a>, but the API is Pythonic: <code>snake_case</code> names, keyword arguments, and positional children instead of JSX."
      },
      {
        "type": "p",
        "html": "Everything is <b>synchronous and callback-driven</b> — there is nothing to <code>await</code>. State lives in <code>use_state</code>, side effects in <code>use_effect</code>, and input/mouse in <code>use_input</code>/<code>use_mouse</code>. Components return <code>ink.Box(...)</code>/<code>ink.Text(...)</code> elements."
      },
      {
        "type": "h2",
        "text": "Install"
      },
      {
        "type": "code",
        "src": "pip install pyink-react"
      },
      {
        "type": "p",
        "html": "Requires Python <b>3.11+</b>. The import name is <code>pyink_react</code> (conventionally aliased as <code>ink</code>); the PyPI package is <code>pyink-react</code>."
      },
      {
        "type": "h2",
        "text": "Hello world"
      },
      {
        "type": "p",
        "html": "A tiny counter driven by <code>use_state</code> and <code>use_input</code>, rendered in a bordered box:"
      },
      {
        "type": "code",
        "src": "import pyink_react as ink\n\ndef Counter():\n    count, set_count = ink.use_state(0)\n    app = ink.use_app()\n\n    def on_key(ch, key):\n        if key.up_arrow:   set_count(lambda c: c + 1)\n        elif key.down_arrow: set_count(lambda c: c - 1)\n        elif ch == 'q':    app.exit()\n\n    ink.use_input(on_key)\n    return ink.Box(\n        ink.Text('count = ', ink.Text(str(count), color='cyan', bold=True)),\n        border_style='round', padding_x=1,\n    )\n\nink.render(Counter)  # up/down to change, q to quit"
      },
      {
        "type": "h2",
        "text": "Design principles"
      },
      {
        "type": "p",
        "html": "pyink-react keeps the dependency surface small and the mental model predictable. Rendering goes through <code>rich</code> and nothing else; layout is a pure-Python Flexbox implementation; and the whole render loop is synchronous. The screen is <b>inline</b> by default — call <code>set_alternate_screen()</code> before <code>render</code> for a full-screen app — and mouse support is strictly opt-in."
      },
      {
        "type": "pills",
        "items": [
          "rich only",
          "no Yoga",
          "no curses",
          "no figlet",
          "synchronous",
          "snake_case API",
          "inline or alt-screen",
          "opt-in mouse"
        ]
      },
      {
        "type": "callout",
        "html": "<b>Keybindings &amp; mouse:</b> <code>Ctrl+C</code> quits the app (reserved by the render loop), and <code>Ctrl+Y</code> copies the selection inside text widgets. Mouse events are off by default — call <code>ink.enable_mouse()</code> before <code>render</code> to receive clicks, hovers and scrolls."
      },
      {
        "type": "h2",
        "text": "Start here"
      },
      {
        "type": "cards",
        "items": [
          {
            "id": "box",
            "t": "Box",
            "d": "Flexbox layout container."
          },
          {
            "id": "text",
            "t": "Text",
            "d": "Styled, colored terminal text."
          },
          {
            "id": "use_state",
            "t": "use_state",
            "d": "Reactive component state."
          },
          {
            "id": "textinput",
            "t": "TextInput",
            "d": "Single-line editable field."
          },
          {
            "id": "select",
            "t": "Select",
            "d": "Single-choice list widget."
          },
          {
            "id": "render",
            "t": "render",
            "d": "Mount and run your app."
          }
        ]
      }
    ]
  },
  "groups": [
    {
      "title": "Components",
      "items": [
        "box",
        "text",
        "static",
        "transform",
        "newline",
        "spacer",
        "grid",
        "error_boundary"
      ]
    },
    {
      "title": "Hooks",
      "items": [
        "use_state",
        "use_effect",
        "use_input",
        "use_mouse",
        "use_zone",
        "use_box_metrics",
        "use_focus",
        "use_focus_manager",
        "use_app",
        "use_stdin",
        "use_stdout",
        "use_stderr",
        "use_terminal_size",
        "use_overlay",
        "use_theme"
      ]
    },
    {
      "title": "Input widgets",
      "items": [
        "textinput",
        "textarea",
        "passwordinput",
        "confirminput",
        "select",
        "filteredselect",
        "groupedselect",
        "multiselect",
        "form",
        "tree"
      ]
    },
    {
      "title": "Display widgets",
      "items": [
        "spinner",
        "progressbar",
        "badge",
        "statusmessage",
        "alert",
        "divider",
        "line",
        "bigtext",
        "gradient",
        "table",
        "scrollview",
        "markdown",
        "codeblock",
        "codediff",
        "sparkline",
        "barchart",
        "image",
        "collapsible",
        "keyhint",
        "tasklist"
      ]
    },
    {
      "title": "Interaction",
      "items": [
        "button",
        "clickable",
        "link",
        "tabs"
      ]
    },
    {
      "title": "Overlays",
      "items": [
        "use_toast",
        "use_dialog",
        "use_command_palette"
      ]
    },
    {
      "title": "Entry points",
      "items": [
        "render",
        "render_to_string",
        "enable_mouse",
        "set_alternate_screen",
        "get_screen_size",
        "theme"
      ]
    }
  ],
  "order": [
    "box",
    "text",
    "static",
    "transform",
    "error_boundary",
    "newline",
    "spacer",
    "grid",
    "use_state",
    "use_effect",
    "use_input",
    "use_mouse",
    "use_zone",
    "use_box_metrics",
    "use_focus",
    "use_focus_manager",
    "use_app",
    "use_stdin",
    "use_stdout",
    "use_stderr",
    "use_terminal_size",
    "use_overlay",
    "use_theme",
    "textinput",
    "textarea",
    "passwordinput",
    "confirminput",
    "select",
    "filteredselect",
    "groupedselect",
    "multiselect",
    "form",
    "tree",
    "spinner",
    "progressbar",
    "badge",
    "statusmessage",
    "alert",
    "divider",
    "line",
    "bigtext",
    "gradient",
    "table",
    "scrollview",
    "markdown",
    "codeblock",
    "codediff",
    "sparkline",
    "barchart",
    "image",
    "collapsible",
    "keyhint",
    "tasklist",
    "button",
    "clickable",
    "link",
    "tabs",
    "use_toast",
    "use_dialog",
    "use_command_palette",
    "theme",
    "render",
    "render_to_string",
    "enable_mouse",
    "set_alternate_screen",
    "get_screen_size"
  ],
  "entries": [
    {
      "id": "box",
      "name": "Box",
      "kind": "component",
      "summary": "Flexbox layout container that arranges and borders its children.",
      "sig": "Box(*children, flex_direction='row', flex_grow=0, flex_shrink=1, justify_content='flex-start', align_items='flex-start', gap=0, width=None, height=None, padding=0, margin=0, border_style=None, border_color=None, ...) -> Element",
      "desc": "<p><code>Box</code> is the core layout primitive, the pyink-react equivalent of a <code>&lt;div&gt;</code> with a Flexbox model. It lays out its positional <b>children</b> either in a <code>row</code> or a <code>column</code> and distributes space via the familiar flex properties.</p><p>Spacing is controlled with <code>padding</code>, <code>margin</code> and <code>gap</code> (each with per-side/axis variants such as <code>padding_x</code> or <code>margin_top</code>). Borders are opt-in through <code>border_style</code> and can be tinted with <code>border_color</code>; individual edges toggle with <code>border_top</code>/<code>border_bottom</code>/<code>border_left</code>/<code>border_right</code>.</p><p>Layout is computed purely in Python and painted with <code>rich</code> — there is no Yoga dependency.</p>",
      "props": [
        {
          "name": "*children",
          "type": "Element",
          "def": null,
          "desc": "Positional child elements laid out along the main axis."
        },
        {
          "name": "flex_direction",
          "type": "'row'|'column'|'row-reverse'|'column-reverse'",
          "def": "'row'",
          "desc": "Main-axis direction for children."
        },
        {
          "name": "flex_grow",
          "type": "int",
          "def": "0",
          "desc": "Growth factor for leftover space."
        },
        {
          "name": "flex_shrink",
          "type": "int",
          "def": "1",
          "desc": "Shrink factor when space is tight."
        },
        {
          "name": "flex_basis",
          "type": "int|str|None",
          "def": "None",
          "desc": "Initial main-axis size before grow/shrink."
        },
        {
          "name": "flex_wrap",
          "type": "'nowrap'|'wrap'|'wrap-reverse'",
          "def": "'nowrap'",
          "desc": "Whether children wrap onto new lines."
        },
        {
          "name": "justify_content",
          "type": "str",
          "def": "'flex-start'",
          "desc": "Main-axis distribution: <code>flex-start</code>, <code>center</code>, <code>flex-end</code>, <code>space-between</code>, <code>space-around</code>."
        },
        {
          "name": "align_items",
          "type": "str",
          "def": "'flex-start'",
          "desc": "Cross-axis alignment of children."
        },
        {
          "name": "align_self",
          "type": "str",
          "def": "'auto'",
          "desc": "Overrides the parent's <code>align_items</code> for this box."
        },
        {
          "name": "gap / column_gap / row_gap",
          "type": "int",
          "def": "0",
          "desc": "Spacing between children; <code>column_gap</code>/<code>row_gap</code> override per axis."
        },
        {
          "name": "width / height",
          "type": "int|str|None",
          "def": "None",
          "desc": "Fixed size; a percent string sizes relative to the parent."
        },
        {
          "name": "min_width / min_height",
          "type": "int|None",
          "def": "None",
          "desc": "Lower bounds on the computed size."
        },
        {
          "name": "padding / padding_x/y/top/bottom/left/right",
          "type": "int",
          "def": "0",
          "desc": "Inner spacing; axis and per-side variants override the shorthand."
        },
        {
          "name": "margin / margin_x/y/top/bottom/left/right",
          "type": "int",
          "def": "0",
          "desc": "Outer spacing around the box."
        },
        {
          "name": "border_style",
          "type": "str|None",
          "def": "None",
          "desc": "Border preset such as <code>round</code>, <code>single</code>, <code>double</code>, <code>bold</code>; <code>None</code> draws no border."
        },
        {
          "name": "border_color",
          "type": "str|None",
          "def": "None",
          "desc": "Border color (rich color name or hex)."
        },
        {
          "name": "border_top/bottom/left/right",
          "type": "bool",
          "def": "True",
          "desc": "Toggle individual border edges."
        },
        {
          "name": "display",
          "type": "'flex'|'none'",
          "def": "'flex'",
          "desc": "Set to <code>none</code> to hide the box and its children."
        },
        {
          "name": "overflow",
          "type": "'visible'|'hidden'",
          "def": "'visible'",
          "desc": "Clip children that exceed the box bounds when <code>hidden</code>."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A layout element to return from a component or nest inside another box."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Text('left', color='green'),\n        ink.Spacer(),\n        ink.Text('right', color='cyan'),\n        border_style='round',\n        border_color='blue',\n        padding_x=1,\n        width=40,\n    )\n\nink.render(App)"
    },
    {
      "id": "text",
      "name": "Text",
      "kind": "component",
      "summary": "Styled inline text — colors, weight, decoration and wrapping.",
      "sig": "Text(*children, color=None, background_color=None, dim_color=False, bold=False, italic=False, underline=False, strikethrough=False, inverse=False, wrap='wrap', link=None) -> Element",
      "desc": "<p><code>Text</code> renders styled terminal text. Children may be plain strings or nested <code>Text</code> elements, letting you compose runs with different styles inline.</p><p>All the common styles are keyword props: <code>color</code>, <code>background_color</code>, <code>bold</code>, <code>italic</code>, <code>underline</code>, <code>strikethrough</code>, <code>inverse</code> and <code>dim_color</code>. Colors accept rich color names (<code>red</code>, <code>cyan</code>) or hex strings.</p><p>Use <code>wrap</code> to control how long lines behave and <code>link</code> to attach an OSC-8 hyperlink.</p>",
      "props": [
        {
          "name": "*children",
          "type": "str|Element",
          "def": null,
          "desc": "Text runs; nested <code>Text</code> elements inherit then override styling."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Foreground color."
        },
        {
          "name": "background_color",
          "type": "str|None",
          "def": "None",
          "desc": "Background color."
        },
        {
          "name": "dim_color",
          "type": "bool",
          "def": "False",
          "desc": "Render dimmed/faint."
        },
        {
          "name": "bold",
          "type": "bool",
          "def": "False",
          "desc": "Bold weight."
        },
        {
          "name": "italic",
          "type": "bool",
          "def": "False",
          "desc": "Italic style."
        },
        {
          "name": "underline",
          "type": "bool",
          "def": "False",
          "desc": "Underline."
        },
        {
          "name": "strikethrough",
          "type": "bool",
          "def": "False",
          "desc": "Strike-through."
        },
        {
          "name": "inverse",
          "type": "bool",
          "def": "False",
          "desc": "Swap foreground and background."
        },
        {
          "name": "wrap",
          "type": "'wrap'|'truncate'|'truncate-end'|'truncate-middle'|'truncate-start'",
          "def": "'wrap'",
          "desc": "Overflow behavior for long lines."
        },
        {
          "name": "link",
          "type": "str|None",
          "def": "None",
          "desc": "URL for an OSC-8 terminal hyperlink."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A text element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Text(\n        'Status: ',\n        ink.Text('OK', color='green', bold=True),\n        ink.Text(' (3 warnings)', color='yellow', dim_color=True),\n    )\n\nink.render(App)"
    },
    {
      "id": "static",
      "name": "Static",
      "kind": "component",
      "summary": "Permanently render a growing list of items above the live UI.",
      "sig": "Static(items: list, render_item: Callable[[Any, int], Child], *, style=None) -> Element",
      "desc": "<p><code>Static</code> renders a list of items <b>once</b> and then never redraws them — each item is committed to the scrollback as it appears. It is ideal for logs, completed tasks or streamed output that should scroll away above the interactive portion of the app.</p><p>Provide the current <code>items</code> list and a <code>render_item(item, index)</code> callback that returns an element. When the list grows, only the newly appended items are painted; existing output stays put.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "items",
          "type": "list",
          "def": null,
          "desc": "The full list of items to render; only newly appended items are drawn."
        },
        {
          "name": "render_item",
          "type": "Callable[[Any, int], Child]",
          "def": null,
          "desc": "Called with <code>(item, index)</code>; returns an element for each item."
        },
        {
          "name": "style",
          "type": "dict|None",
          "def": "None",
          "desc": "Optional style applied to the wrapping container."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "An element that commits its items to scrollback above the live view."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    done, set_done = ink.use_state(['built', 'linted'])\n    return ink.Box(\n        ink.Static(\n            done,\n            lambda item, i: ink.Text(f'[{i}] {item}', color='green'),\n        ),\n        ink.Text('working...', color='cyan'),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "transform",
      "name": "Transform",
      "kind": "component",
      "summary": "Post-process the rendered string output of its children.",
      "sig": "Transform(transform: Callable[[str, int], str], *children) -> Element",
      "desc": "<p><code>Transform</code> applies a function to the final rendered text of its <b>children</b>, line by line. The <code>transform(line, index)</code> callback receives each output line and its index and returns a replacement string.</p><p>Use it for effects that are easier to express on the finished string than on the element tree — uppercasing, gradient coloring, zebra striping, or injecting ANSI escapes.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "transform",
          "type": "Callable[[str, int], str]",
          "def": null,
          "desc": "Called per rendered line with <code>(line, index)</code>; returns the replacement line."
        },
        {
          "name": "*children",
          "type": "Element",
          "def": null,
          "desc": "Children whose rendered output is transformed."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "An element wrapping the transformed children."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Transform(\n        lambda line, i: line.upper(),\n        ink.Text('shout me'),\n    )\n\nink.render(App)"
    },
    {
      "id": "newline",
      "name": "Newline",
      "kind": "component",
      "summary": "Emit one or more blank line breaks.",
      "sig": "Newline(count=1) -> Element",
      "desc": "<p><code>Newline</code> inserts <code>count</code> line breaks into the output. It is most useful inside a <code>Text</code> flow or between inline runs where you want vertical spacing without wrapping everything in column boxes.</p>",
      "props": [
        {
          "name": "count",
          "type": "int",
          "def": "1",
          "desc": "Number of line breaks to emit."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "An element producing the requested line breaks."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Text('line one'),\n        ink.Newline(count=2),\n        ink.Text('line two'),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "spacer",
      "name": "Spacer",
      "kind": "component",
      "summary": "Flexible gap that pushes siblings apart.",
      "sig": "Spacer() -> Element",
      "desc": "<p><code>Spacer</code> is a convenience element that expands to fill all available space along the parent's main axis (equivalent to a child with <code>flex_grow=1</code>). Place one between two siblings to push them to opposite ends, or several to distribute items evenly.</p>",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A growing, empty element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Text('app', bold=True),\n        ink.Spacer(),\n        ink.Text('v0.0.2', dim_color=True),\n        width=30,\n    )\n\nink.render(App)"
    },
    {
      "id": "grid",
      "name": "Grid",
      "kind": "component",
      "summary": "Flow children into a fixed number of columns.",
      "sig": "Grid(*children, columns=2, gap=0, column_gap=None, row_gap=None, cell_width=None, align_items='flex-start')",
      "desc": "<p><code>Grid</code> flows its children left-to-right, top-to-bottom into <code>columns</code> columns, wrapping to a new row every <code>columns</code> items. The final row is padded with empty cells so the columns stay aligned. It is presentational (no hooks) and built on <code>Box</code>, so it composes with any children.</p><p><code>column_gap</code> / <code>row_gap</code> (each defaulting to <code>gap</code>) space the cells. By default every cell sizes to its own content; pass <code>cell_width=N</code> to fix each cell to <code>N</code> columns wide, which is what makes the columns line up across rows (the terminal lays each row out independently otherwise). <code>align_items</code> sets each row's cross-axis alignment.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "*children",
          "type": "Element",
          "def": null,
          "desc": "The grid items, flowed in order into the columns."
        },
        {
          "name": "columns",
          "type": "int",
          "def": "2",
          "desc": "Number of columns (clamped to at least 1)."
        },
        {
          "name": "gap",
          "type": "int",
          "def": "0",
          "desc": "Default spacing used for both axes when column_gap/row_gap are unset."
        },
        {
          "name": "column_gap",
          "type": "int|None",
          "def": "None",
          "desc": "Horizontal space between cells; defaults to gap."
        },
        {
          "name": "row_gap",
          "type": "int|None",
          "def": "None",
          "desc": "Vertical space between rows; defaults to gap."
        },
        {
          "name": "cell_width",
          "type": "int|None",
          "def": "None",
          "desc": "Fix every cell to this width so columns align across rows; omit for content width."
        },
        {
          "name": "align_items",
          "type": "str",
          "def": "'flex-start'",
          "desc": "Each row's cross-axis alignment."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of row Boxes (the grid)."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Grid, Badge\n\ndef App():\n    return Grid(\n        Badge(\"one\"), Badge(\"two\"), Badge(\"three\"),\n        Badge(\"four\"), Badge(\"five\"),\n        columns=3, column_gap=2, row_gap=1, cell_width=10,\n    )\n\nink.render(App)"
    },
    {
      "id": "use_state",
      "name": "use_state",
      "kind": "hook",
      "summary": "Declare reactive component state as a (value, setter) pair.",
      "sig": "use_state(initial: T | Callable[[], T]) -> (value, set_value)",
      "desc": "<p><code>use_state</code> adds a piece of reactive state to a function component. It returns the current <code>value</code> and a <code>set_value</code> setter; calling the setter schedules a re-render with the new value.</p><p>Pass a value or a zero-arg factory for lazy initialization. The setter also accepts an updater function <code>set_value(lambda prev: prev + 1)</code> for updates that depend on the previous value.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "initial",
          "type": "T | Callable[[], T]",
          "def": null,
          "desc": "Initial value, or a factory called once on first render."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "(value, set_value)",
          "def": null,
          "desc": "A 2-tuple of the current value and its setter."
        },
        {
          "name": "set_value(next)",
          "type": "callback",
          "def": null,
          "desc": "Replaces state with <code>next</code>, or with <code>next(prev)</code> if given a function; triggers a re-render."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    count, set_count = ink.use_state(0)\n\n    def on_key(ch, key):\n        if ch == '+':\n            set_count(lambda c: c + 1)\n\n    ink.use_input(on_key)\n    return ink.Text(f'count = {count}', color='cyan')\n\nink.render(App)"
    },
    {
      "id": "use_effect",
      "name": "use_effect",
      "kind": "hook",
      "summary": "Run side effects after render, with optional cleanup and deps.",
      "sig": "use_effect(effect: Callable[[], Callable[[], None] | None], deps: Sequence | None = None) -> None",
      "desc": "<p><code>use_effect</code> runs an <code>effect</code> function after the component renders. The effect may return a cleanup callable, which runs before the effect re-runs and on unmount.</p><p>The <code>deps</code> sequence controls when the effect re-runs: <code>None</code> runs it after every render, <code>[]</code> runs it only once on mount, and a list of values re-runs it whenever any of them change. Effects are synchronous — use <code>set_*</code> setters or timers rather than awaiting.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "effect",
          "type": "Callable[[], Callable|None]",
          "def": null,
          "desc": "Side-effect function; may return a cleanup callable."
        },
        {
          "name": "deps",
          "type": "Sequence|None",
          "def": "None",
          "desc": "<code>None</code> = every render; <code>[]</code> = once on mount; a list re-runs when any entry changes."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "None",
          "def": null,
          "desc": "Nothing; the effect is registered as a side effect."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    secs, set_secs = ink.use_state(0)\n\n    def start():\n        timer = ink.set_interval(lambda: set_secs(lambda s: s + 1), 1.0)\n        return lambda: timer.cancel()\n\n    ink.use_effect(start, [])\n    return ink.Text(f'{secs}s elapsed')\n\nink.render(App)"
    },
    {
      "id": "use_input",
      "name": "use_input",
      "kind": "hook",
      "summary": "Subscribe to keyboard input while a component is mounted.",
      "sig": "use_input(handler: Callable[[str, Key], None], *, is_active=True) -> None",
      "desc": "<p><code>use_input</code> registers a keyboard handler that fires for each key press. The <code>handler(input, key)</code> receives the typed character(s) as a string plus a <code>Key</code> object describing special keys.</p><p>The <code>Key</code> object exposes booleans like <code>up_arrow</code>, <code>down_arrow</code>, <code>left_arrow</code>, <code>right_arrow</code>, <code>return_</code>, <code>escape</code>, <code>tab</code>, <code>backspace</code>, <code>delete</code>, <code>ctrl</code>, <code>shift</code>, <code>meta</code>, <code>home</code>, <code>end</code>, <code>page_up</code> and <code>page_down</code>. Set <code>is_active=False</code> to temporarily suspend the subscription.</p>",
      "notes": "<p><code>Ctrl+C</code> is reserved by the render loop to quit and is not delivered here (unless <code>exit_on_ctrl_c=False</code> was passed to <code>render</code>).</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "handler",
          "type": "Callable[[str, Key], None]",
          "def": null,
          "desc": "Called on each key press with <code>(input, key)</code>."
        },
        {
          "name": "is_active",
          "type": "bool",
          "def": "True",
          "desc": "When <code>False</code>, the handler is not invoked."
        }
      ],
      "outputs": [
        {
          "name": "handler(input, key)",
          "type": "callback",
          "def": null,
          "desc": "<code>input</code> is the typed string; <code>key</code> is a <code>Key</code> with flags like <code>up_arrow</code>, <code>return_</code>, <code>ctrl</code>, <code>escape</code>."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    app = ink.use_app()\n    pos, set_pos = ink.use_state(0)\n\n    def on_key(ch, key):\n        if key.left_arrow:\n            set_pos(lambda p: p - 1)\n        elif key.right_arrow:\n            set_pos(lambda p: p + 1)\n        elif key.escape:\n            app.exit()\n\n    ink.use_input(on_key)\n    return ink.Text(f'x = {pos}')\n\nink.render(App)"
    },
    {
      "id": "use_mouse",
      "name": "use_mouse",
      "kind": "hook",
      "summary": "Subscribe to mouse events (requires enable_mouse).",
      "sig": "use_mouse(handler: Callable[[MouseEvent], None], *, is_active=True) -> None",
      "desc": "<p><code>use_mouse</code> registers a handler that receives a <code>MouseEvent</code> for clicks, movement and scrolling. Mouse support is <b>opt-in</b>: call <code>ink.enable_mouse()</code> before <code>render</code> or no events are produced.</p><p>Each <code>MouseEvent</code> exposes <code>.x</code>, <code>.y</code>, <code>.button</code> (<code>MOUSE_LEFT</code>/<code>MOUSE_MIDDLE</code>/<code>MOUSE_RIGHT</code>/<code>MOUSE_NONE</code>), <code>.action</code> (<code>MOUSE_PRESS</code>/<code>MOUSE_RELEASE</code>/<code>MOUSE_MOVE</code>/<code>MOUSE_SCROLL</code>) and a <code>.hits(x, y, w, h)</code> helper for hit-testing a rectangle.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "handler",
          "type": "Callable[[MouseEvent], None]",
          "def": null,
          "desc": "Called with each <code>MouseEvent</code>."
        },
        {
          "name": "is_active",
          "type": "bool",
          "def": "True",
          "desc": "When <code>False</code>, events are ignored."
        }
      ],
      "outputs": [
        {
          "name": "handler(event)",
          "type": "callback",
          "def": null,
          "desc": "<code>event</code> has <code>.x</code>, <code>.y</code>, <code>.button</code>, <code>.action</code> and <code>.hits(x, y, w, h)</code>."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import MOUSE_LEFT, MOUSE_PRESS\n\nink.enable_mouse()\n\ndef App():\n    last, set_last = ink.use_state('(none)')\n\n    def on_mouse(ev):\n        if ev.action == MOUSE_PRESS and ev.button == MOUSE_LEFT:\n            set_last(f'{ev.x},{ev.y}')\n\n    ink.use_mouse(on_mouse)\n    return ink.Text(f'clicked at {last}')\n\nink.render(App)"
    },
    {
      "id": "use_zone",
      "name": "use_zone",
      "kind": "hook",
      "summary": "Read the rendered rectangle of a named layout zone.",
      "sig": "use_zone(zone_id) -> tuple[int, int, int, int] | None",
      "desc": "<p><code>use_zone</code> returns the on-screen rectangle <code>(x, y, w, h)</code> of a previously named zone, or <code>None</code> before it has been laid out. Tag a <code>Box</code> with a zone id, then read its geometry here to drive mouse hit-testing, overlays or scroll math.</p><p>The value updates across renders as layout changes, so reading it inside a component keeps you in sync with the current frame.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "zone_id",
          "type": "str",
          "def": null,
          "desc": "Identifier of the zone whose rectangle you want."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "tuple[int,int,int,int] | None",
          "def": null,
          "desc": "The zone's <code>(x, y, w, h)</code>, or <code>None</code> if it has not been measured yet."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import MOUSE_PRESS\n\nink.enable_mouse()\n\ndef App():\n    rect = ink.use_zone('target')\n    hit, set_hit = ink.use_state(False)\n\n    def on_mouse(ev):\n        if rect and ev.action == MOUSE_PRESS:\n            set_hit(ev.hits(*rect))\n\n    ink.use_mouse(on_mouse)\n    return ink.Box(ink.Text('inside' if hit else 'click me'),\n                   zone='target', border_style='round')\n\nink.render(App)"
    },
    {
      "id": "use_box_metrics",
      "name": "use_box_metrics",
      "kind": "hook",
      "summary": "Read measured layout metrics for a named box.",
      "sig": "use_box_metrics(zone_id) -> metrics | None",
      "desc": "<p><code>use_box_metrics</code> returns the measured layout metrics for a named box (such as its content width/height and inner/outer dimensions), or <code>None</code> before the first measurement. It is the richer companion to <code>use_zone</code> when you need more than the bounding rectangle — for example to size a <code>ScrollView</code> to its container or wrap text to the available width.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "zone_id",
          "type": "str",
          "def": null,
          "desc": "Identifier of the box to measure."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "metrics | None",
          "def": null,
          "desc": "Measured metrics (dimensions/offsets) for the box, or <code>None</code> before layout."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    m = ink.use_box_metrics('panel')\n    width = m.width if m else 0\n    return ink.Box(\n        ink.Text(f'inner width = {width}'),\n        zone='panel', border_style='round', width='50%',\n    )\n\nink.render(App)"
    },
    {
      "id": "use_focus",
      "name": "use_focus",
      "kind": "hook",
      "summary": "Make a component participate in Tab focus navigation.",
      "sig": "use_focus(*, auto_focus=False, id=None) -> dict",
      "desc": "<p><code>use_focus</code> registers the calling component as a focusable node and returns a dict whose <code>is_focused</code> key reflects whether it currently holds focus. Users move focus with <code>Tab</code>/<code>Shift+Tab</code>.</p><p>Set <code>auto_focus=True</code> to grab focus on mount, and pass a stable <code>id</code> so a focus manager can target the node directly.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "auto_focus",
          "type": "bool",
          "def": "False",
          "desc": "Request focus when the component first mounts."
        },
        {
          "name": "id",
          "type": "str|None",
          "def": "None",
          "desc": "Stable identifier used by <code>use_focus_manager</code> to target this node."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "dict",
          "def": null,
          "desc": "A dict with <code>is_focused</code> (bool) describing the current focus state."
        }
      ],
      "example": "import pyink_react as ink\n\ndef Item(label):\n    focus = ink.use_focus()\n    color = 'cyan' if focus['is_focused'] else None\n    return ink.Text(('> ' if focus['is_focused'] else '  ') + label, color=color)\n\ndef App():\n    return ink.Box(Item('one'), Item('two'), flex_direction='column')\n\nink.render(App)"
    },
    {
      "id": "use_focus_manager",
      "name": "use_focus_manager",
      "kind": "hook",
      "summary": "Programmatically move focus between focusable nodes.",
      "sig": "use_focus_manager() -> manager",
      "desc": "<p><code>use_focus_manager</code> returns a manager object for driving focus from code rather than relying solely on <code>Tab</code>. It exposes methods like <code>focus_next()</code>, <code>focus_previous()</code>, <code>focus(id)</code>, and enabling/disabling focus globally.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "manager",
          "def": null,
          "desc": "Manager with <code>focus_next()</code>, <code>focus_previous()</code>, <code>focus(id)</code> and enable/disable helpers."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    fm = ink.use_focus_manager()\n\n    def on_key(ch, key):\n        if key.down_arrow:\n            fm.focus_next()\n        elif key.up_arrow:\n            fm.focus_previous()\n\n    ink.use_input(on_key)\n    return ink.Text('Use arrows to move focus')\n\nink.render(App)"
    },
    {
      "id": "use_app",
      "name": "use_app",
      "kind": "hook",
      "summary": "Access the running app instance (e.g. to exit).",
      "sig": "use_app() -> AppHandle",
      "desc": "<p><code>use_app</code> returns the <code>AppHandle</code> for the running instance. Its most common use is <code>app.exit()</code>, which unmounts the UI and lets <code>render(...).wait_until_exit()</code> return.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "AppHandle",
          "def": null,
          "desc": "Handle with <code>.exit()</code> to stop the app."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    app = ink.use_app()\n\n    def on_key(ch, key):\n        if ch == 'q':\n            app.exit()\n\n    ink.use_input(on_key)\n    return ink.Text('press q to quit')\n\nink.render(App)"
    },
    {
      "id": "use_stdin",
      "name": "use_stdin",
      "kind": "hook",
      "summary": "Access the raw stdin stream used by the app.",
      "sig": "use_stdin() -> stdin stream",
      "desc": "<p><code>use_stdin</code> returns the stdin stream the render loop is reading from. Most apps use <code>use_input</code> instead, but direct access is useful for detecting raw-mode support or for lower-level input handling.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "stream",
          "def": null,
          "desc": "The stdin stream backing the app."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    stdin = ink.use_stdin()\n    return ink.Text(f'stdin is a tty: {stdin.isatty()}')\n\nink.render(App)"
    },
    {
      "id": "use_stdout",
      "name": "use_stdout",
      "kind": "hook",
      "summary": "Access the stdout stream for direct writes.",
      "sig": "use_stdout() -> stdout stream",
      "desc": "<p><code>use_stdout</code> returns the stdout stream the app renders to. Use it to write output that bypasses the component tree — for example appending durable lines outside the live view via its <code>write</code> method.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "stream",
          "def": null,
          "desc": "The stdout stream the app renders to (has a <code>write</code> method)."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    stdout = ink.use_stdout()\n\n    def on_key(ch, key):\n        if key.return_:\n            stdout.write('logged a line\\n')\n\n    ink.use_input(on_key)\n    return ink.Text('press enter to log')\n\nink.render(App)"
    },
    {
      "id": "use_stderr",
      "name": "use_stderr",
      "kind": "hook",
      "summary": "Access the stderr stream for direct writes.",
      "sig": "use_stderr() -> stderr stream",
      "desc": "<p><code>use_stderr</code> returns the stderr stream for the app, mirroring <code>use_stdout</code>. Write diagnostic or error output here so it is kept separate from the normal rendered UI.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "stream",
          "def": null,
          "desc": "The stderr stream (has a <code>write</code> method)."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    stderr = ink.use_stderr()\n\n    def on_key(ch, key):\n        if ch == 'e':\n            stderr.write('something went wrong\\n')\n\n    ink.use_input(on_key)\n    return ink.Text('press e to emit an error')\n\nink.render(App)"
    },
    {
      "id": "use_terminal_size",
      "name": "use_terminal_size",
      "kind": "hook",
      "summary": "Track the terminal dimensions, updating on resize.",
      "sig": "use_terminal_size() -> (columns, rows)",
      "desc": "<p><code>use_terminal_size</code> returns the current terminal size as a <code>(columns, rows)</code> tuple and re-renders the component whenever the terminal is resized. Use it to build responsive layouts that adapt to the available space.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "(columns, rows)",
          "def": null,
          "desc": "Current terminal width and height in cells; updates on resize."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    cols, rows = ink.use_terminal_size()\n    return ink.Box(\n        ink.Text(f'{cols} x {rows}'),\n        width=cols, border_style='round',\n    )\n\nink.render(App)"
    },
    {
      "id": "use_overlay",
      "name": "use_overlay",
      "kind": "hook",
      "summary": "Low-level handle to mount floating overlay content.",
      "sig": "use_overlay() -> OverlayHandle",
      "desc": "<p><code>use_overlay</code> returns a low-level <code>OverlayHandle</code> for mounting floating content above the main UI at an absolute position. It is the primitive that <code>use_toast</code>, <code>use_dialog</code> and <code>use_command_palette</code> are built on; reach for those higher-level hooks first and use this directly only for custom overlays.</p><p><code>handle.open(render, *, position, offset, anchor, modal, inert_parent, max_width, on_dismiss)</code> mounts an overlay and returns its id. <code>modal=True</code> makes the parent (base) tree inactive while the overlay is open: the base tree's keyboard AND mouse handlers are suppressed and focus is trapped in the overlay, so background widgets can be neither typed into nor clicked (<code>inert_parent=True</code> is an accepted synonym).</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "OverlayHandle",
          "def": null,
          "desc": "Handle to mount/unmount custom overlay elements."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    overlay = ink.use_overlay()\n\n    def show():\n        overlay.mount(ink.Box(ink.Text('floating!'), border_style='round'))\n        return overlay.unmount\n\n    ink.use_effect(show, [])\n    return ink.Text('main view')\n\nink.render(App)"
    },
    {
      "id": "textinput",
      "name": "TextInput",
      "kind": "widget",
      "summary": "Single-line editable text field with placeholder and submit.",
      "sig": "TextInput(*, value='', on_change=None, on_submit=None, on_copy=None, placeholder='', focus=True, mask=None, show_cursor=True)",
      "desc": "<p><code>TextInput</code> is a controlled single-line field. You hold the text in state and pass it as <code>value</code>; the widget calls <code>on_change(value)</code> on every edit and <code>on_submit(value)</code> when the user presses Enter.</p><p>Use <code>placeholder</code> for empty-state hint text, <code>mask</code> to obscure characters, and <code>focus=False</code> to disable editing. Selected text can be copied with <code>Ctrl+Y</code>, which fires <code>on_copy</code>.</p>",
      "notes": "<p>Copy is bound to <code>Ctrl+Y</code> (<code>Ctrl+C</code> is reserved by the render loop to quit).</p>",
      "props": [
        {
          "name": "value",
          "type": "str",
          "def": "''",
          "desc": "Current controlled text value."
        },
        {
          "name": "placeholder",
          "type": "str",
          "def": "''",
          "desc": "Hint shown when the value is empty."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the field accepts keystrokes."
        },
        {
          "name": "mask",
          "type": "str|None",
          "def": "None",
          "desc": "If set, each character is displayed as this mask glyph."
        },
        {
          "name": "show_cursor",
          "type": "bool",
          "def": "True",
          "desc": "Show the text cursor while focused."
        }
      ],
      "outputs": [
        {
          "name": "on_change(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on every edit with the new string."
        },
        {
          "name": "on_submit(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when the user presses Enter."
        },
        {
          "name": "on_copy(selected_text: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on <code>Ctrl+Y</code> with the copied selection."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    name, set_name = ink.use_state('')\n    return ink.Box(\n        ink.Text('Name: '),\n        ink.TextInput(\n            value=name,\n            placeholder='type here',\n            on_change=set_name,\n            on_submit=lambda v: ink.use_app().exit(),\n        ),\n    )\n\nink.render(App)"
    },
    {
      "id": "textarea",
      "name": "TextArea",
      "kind": "widget",
      "summary": "Multi-line editable text region.",
      "sig": "TextArea(*, value='', on_change=None, on_submit=None, on_copy=None, placeholder='', focus=True, rows=None, show_cursor=True)",
      "desc": "<p><code>TextArea</code> is the multi-line counterpart to <code>TextInput</code>. It is controlled the same way — <code>value</code> in, <code>on_change(value)</code> out — but supports line breaks and an optional fixed <code>rows</code> height.</p><p><code>on_submit(value)</code> fires on the submit keystroke, and <code>Ctrl+Y</code> copies the selection via <code>on_copy</code>.</p>",
      "notes": "<p>Copy is bound to <code>Ctrl+Y</code>.</p>",
      "props": [
        {
          "name": "value",
          "type": "str",
          "def": "''",
          "desc": "Current controlled multi-line value."
        },
        {
          "name": "placeholder",
          "type": "str",
          "def": "''",
          "desc": "Hint shown when empty."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the area accepts keystrokes."
        },
        {
          "name": "rows",
          "type": "int|None",
          "def": "None",
          "desc": "Fixed visible height in rows; auto-sizes when <code>None</code>."
        },
        {
          "name": "show_cursor",
          "type": "bool",
          "def": "True",
          "desc": "Show the text cursor while focused."
        }
      ],
      "outputs": [
        {
          "name": "on_change(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on every edit with the new text."
        },
        {
          "name": "on_submit(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on the submit keystroke."
        },
        {
          "name": "on_copy(selected_text: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on <code>Ctrl+Y</code> with the copied selection."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    body, set_body = ink.use_state('')\n    return ink.Box(\n        ink.TextArea(\n            value=body,\n            placeholder='Write a message...',\n            rows=4,\n            on_change=set_body,\n        ),\n        border_style='round', width=40,\n    )\n\nink.render(App)"
    },
    {
      "id": "passwordinput",
      "name": "PasswordInput",
      "kind": "widget",
      "summary": "Masked single-line field for secrets.",
      "sig": "PasswordInput(*, value='', on_change=None, on_submit=None, placeholder='', focus=True, mask='*', show_cursor=True)",
      "desc": "<p><code>PasswordInput</code> is a <code>TextInput</code> preconfigured to obscure its contents. Each character is shown as the <code>mask</code> glyph (default <code>*</code>) while the real value flows through <code>on_change</code> and <code>on_submit</code>.</p>",
      "props": [
        {
          "name": "value",
          "type": "str",
          "def": "''",
          "desc": "Current controlled secret value."
        },
        {
          "name": "placeholder",
          "type": "str",
          "def": "''",
          "desc": "Hint shown when empty."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the field accepts keystrokes."
        },
        {
          "name": "mask",
          "type": "str",
          "def": "'*'",
          "desc": "Glyph displayed in place of each character."
        },
        {
          "name": "show_cursor",
          "type": "bool",
          "def": "True",
          "desc": "Show the text cursor while focused."
        }
      ],
      "outputs": [
        {
          "name": "on_change(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on every edit with the real (unmasked) string."
        },
        {
          "name": "on_submit(value: str)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when the user presses Enter."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    pw, set_pw = ink.use_state('')\n    return ink.Box(\n        ink.Text('Password: '),\n        ink.PasswordInput(value=pw, on_change=set_pw,\n                          on_submit=lambda v: None),\n    )\n\nink.render(App)"
    },
    {
      "id": "confirminput",
      "name": "ConfirmInput",
      "kind": "widget",
      "summary": "Yes/No prompt that returns a boolean on submit.",
      "sig": "ConfirmInput(*, label='Confirm?', on_submit=None, default=True, focus=True, color=None)",
      "desc": "<p><code>ConfirmInput</code> renders a <code>[Y/n]</code>-style prompt. The user presses <code>y</code>/<code>n</code> (or Enter to accept the <code>default</code>), and <code>on_submit(answer)</code> fires with a boolean.</p>",
      "props": [
        {
          "name": "label",
          "type": "str",
          "def": "'Confirm?'",
          "desc": "Prompt text shown before the Y/N indicator."
        },
        {
          "name": "default",
          "type": "bool",
          "def": "True",
          "desc": "Answer selected when the user just presses Enter."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the prompt accepts keystrokes."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Color for the prompt text."
        }
      ],
      "outputs": [
        {
          "name": "on_submit(answer: bool)",
          "type": "callback",
          "def": "None",
          "desc": "Fired with <code>True</code>/<code>False</code> when the user answers."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    app = ink.use_app()\n    return ink.ConfirmInput(\n        label='Delete everything?',\n        default=False,\n        on_submit=lambda ok: app.exit(),\n    )\n\nink.render(App)"
    },
    {
      "id": "select",
      "name": "Select",
      "kind": "widget",
      "summary": "Single-choice list; arrow keys to move, Enter to select.",
      "sig": "Select(*, items: list, on_select=None, on_highlight=None, focus=True, indicator='❯', highlight_color='cyan', indicator_component=None, item_component=None)",
      "desc": "<p><code>Select</code> presents a vertical list of <code>items</code> and lets the user move the highlight with the arrow keys and choose with Enter. Items are dicts shaped like <code>{'label': 'Red', 'value': 'red'}</code>.</p><p><code>on_select(item)</code> fires with the chosen dict; <code>on_highlight(item)</code> fires as the highlight moves. Customize the look with <code>indicator</code>, <code>highlight_color</code>, or full <code>indicator_component</code>/<code>item_component</code> renderers.</p>",
      "props": [
        {
          "name": "items",
          "type": "list[dict]",
          "def": null,
          "desc": "Choices, each <code>{'label': str, 'value': Any}</code>."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the list handles key input."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'❯'",
          "desc": "Glyph marking the highlighted row."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the highlighted row."
        },
        {
          "name": "indicator_component",
          "type": "Callable|None",
          "def": "None",
          "desc": "Custom renderer for the indicator."
        },
        {
          "name": "item_component",
          "type": "Callable|None",
          "def": "None",
          "desc": "Custom renderer for each row."
        }
      ],
      "outputs": [
        {
          "name": "on_select(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired with the chosen item dict on Enter."
        },
        {
          "name": "on_highlight(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired with the item under the highlight as it moves."
        }
      ],
      "example": "import pyink_react as ink\n\nITEMS = [\n    {'label': 'Red', 'value': 'red'},\n    {'label': 'Green', 'value': 'green'},\n    {'label': 'Blue', 'value': 'blue'},\n]\n\ndef App():\n    picked, set_picked = ink.use_state('(none)')\n    return ink.Box(\n        ink.Select(items=ITEMS, on_select=lambda it: set_picked(it['value'])),\n        ink.Text(f'picked: {picked}', color='green'),\n        flex_direction='column', gap=1,\n    )\n\nink.render(App)"
    },
    {
      "id": "filteredselect",
      "name": "FilteredSelect",
      "kind": "widget",
      "summary": "Select with a type-to-filter search box.",
      "sig": "FilteredSelect(*, items: list, on_select=None, on_highlight=None, focus=True, placeholder='Type to filter…', indicator='❯', highlight_color='cyan', max_visible=None)",
      "desc": "<p><code>FilteredSelect</code> is a <code>Select</code> with an attached search field: typing narrows the visible items by label. Navigation and selection work the same, firing <code>on_select(item)</code> and <code>on_highlight(item)</code>.</p><p>Use <code>max_visible</code> to cap how many rows are shown at once (the list scrolls) and <code>placeholder</code> to label the filter box.</p>",
      "props": [
        {
          "name": "items",
          "type": "list[dict]",
          "def": null,
          "desc": "Choices, each <code>{'label': str, 'value': Any}</code>."
        },
        {
          "name": "placeholder",
          "type": "str",
          "def": "'Type to filter…'",
          "desc": "Hint for the filter input."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the widget handles key input."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'❯'",
          "desc": "Glyph marking the highlighted row."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the highlighted row."
        },
        {
          "name": "max_visible",
          "type": "int|None",
          "def": "None",
          "desc": "Max rows shown at once; the list scrolls beyond this."
        }
      ],
      "outputs": [
        {
          "name": "on_select(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired with the chosen item dict on Enter."
        },
        {
          "name": "on_highlight(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired with the item under the highlight."
        }
      ],
      "example": "import pyink_react as ink\n\nITEMS = [{'label': c, 'value': c} for c in\n         ['apple', 'apricot', 'banana', 'cherry', 'date']]\n\ndef App():\n    return ink.FilteredSelect(\n        items=ITEMS,\n        placeholder='search fruit...',\n        max_visible=4,\n        on_select=lambda it: ink.use_app().exit(),\n    )\n\nink.render(App)"
    },
    {
      "id": "groupedselect",
      "name": "GroupedSelect",
      "kind": "widget",
      "summary": "Single-choice list with section headers.",
      "sig": "GroupedSelect(*, groups, on_select=None, on_highlight=None, focus=True, indicator='❱', highlight_color='cyan', indicator_component=None, item_component=None, header_component=None)",
      "desc": "<p><code>GroupedSelect</code> is like <code>Select</code>, but the options are organised into titled groups. Each group draws a dim, non-selectable header followed by its items, indented. Up/Down navigation moves only between the selectable items and skips the headers (wrapping across group boundaries), so the list behaves like one flat chooser with visual sections — the pattern you see in a command palette (Recent / Files / Commands) or a grouped settings menu.</p><p><code>groups</code> is a list of <code>{'title': str, 'items': [...]}</code> mappings, where each item is a <code>{'label', 'value'}</code> dict or a plain string. Enter fires <code>on_select(item)</code> with the highlighted item dict; <code>on_highlight(item)</code> fires as the highlight moves. Customise rendering with <code>indicator_component(item, selected)</code>, <code>item_component(item, selected)</code> and <code>header_component(title)</code>.</p><p>With mouse mode enabled (<code>pyink_react.enable_mouse()</code>) a left click on an item highlights and selects it; headers are not clickable; hovering an item highlights it. Outside a live render (<code>render_to_string</code>) it draws every group and item with no highlight.</p>",
      "props": [
        {
          "name": "groups",
          "type": "list[Mapping]",
          "def": null,
          "desc": "Sections, each <code>{'title': str, 'items': list}</code>. Items are <code>{'label','value'}</code> dicts or plain strings."
        },
        {
          "name": "on_select",
          "type": "Callable[[dict],None]|None",
          "def": "None",
          "desc": "Fires with the highlighted item dict on Enter (or a click)."
        },
        {
          "name": "on_highlight",
          "type": "Callable[[dict],None]|None",
          "def": "None",
          "desc": "Fires with the item dict when the highlight moves."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Gate keyboard input. When False the list is inert."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'❱'",
          "desc": "Glyph marking the highlighted item."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color (and bold) of the highlighted item."
        },
        {
          "name": "indicator_component",
          "type": "Callable[[dict,bool],Any]|None",
          "def": "None",
          "desc": "Render the left indicator yourself (item, is_selected)."
        },
        {
          "name": "item_component",
          "type": "Callable[[dict,bool],Any]|None",
          "def": "None",
          "desc": "Render an item's label yourself (item, is_selected)."
        },
        {
          "name": "header_component",
          "type": "Callable[[str],Any]|None",
          "def": "None",
          "desc": "Render a group header yourself (title)."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box: a header row per group followed by its item rows."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import GroupedSelect\n\ndef App():\n    return GroupedSelect(\n        groups=[\n            {\"title\": \"Recent\", \"items\": [\"app.py\", \"tree.py\"]},\n            {\"title\": \"Commands\", \"items\": [\n                {\"label\": \"Rebuild\", \"value\": \"cmd:build\"},\n                {\"label\": \"Run tests\", \"value\": \"cmd:test\"},\n            ]},\n        ],\n        on_select=lambda item: print(item[\"value\"]),\n    )\n\nink.render(App)"
    },
    {
      "id": "multiselect",
      "name": "MultiSelect",
      "kind": "widget",
      "summary": "Checkbox list; Space toggles, Enter submits the set.",
      "sig": "MultiSelect(*, items: list, on_submit=None, on_select=None, on_unselect=None, defaults=None, focus=True, indicator='❯', checked_glyph='◉', unchecked_glyph='○', highlight_color='cyan', checked_color='green', ...)",
      "desc": "<p><code>MultiSelect</code> lets the user toggle several items with Space and submit the whole set with Enter. Items are dicts like <code>{'label': 'Email', 'value': 'email'}</code>, and <code>defaults</code> pre-checks a subset by value.</p><p><code>on_submit(items)</code> fires with the list of checked item dicts; <code>on_select</code>/<code>on_unselect</code> fire as individual items are toggled. Glyphs and colors are fully customizable.</p>",
      "props": [
        {
          "name": "items",
          "type": "list[dict]",
          "def": null,
          "desc": "Choices, each <code>{'label': str, 'value': Any}</code>."
        },
        {
          "name": "defaults",
          "type": "list|None",
          "def": "None",
          "desc": "Values to pre-check on mount."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the widget handles key input."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'❯'",
          "desc": "Glyph marking the highlighted row."
        },
        {
          "name": "checked_glyph / unchecked_glyph",
          "type": "str",
          "def": "'◉' / '○'",
          "desc": "Glyphs for checked and unchecked rows."
        },
        {
          "name": "highlight_color / checked_color",
          "type": "str",
          "def": "'cyan' / 'green'",
          "desc": "Colors for the highlight and checked rows."
        }
      ],
      "outputs": [
        {
          "name": "on_submit(items: list[dict])",
          "type": "callback",
          "def": "None",
          "desc": "Fired with all checked item dicts on Enter."
        },
        {
          "name": "on_select(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when an item is checked."
        },
        {
          "name": "on_unselect(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when an item is unchecked."
        }
      ],
      "example": "import pyink_react as ink\n\nITEMS = [\n    {'label': 'Email', 'value': 'email'},\n    {'label': 'SMS', 'value': 'sms'},\n    {'label': 'Push', 'value': 'push'},\n]\n\ndef App():\n    chosen, set_chosen = ink.use_state([])\n    return ink.Box(\n        ink.MultiSelect(items=ITEMS, defaults=['email'],\n                        on_submit=lambda its: set_chosen([i['value'] for i in its])),\n        ink.Text(f'chosen: {chosen}'),\n        flex_direction='column', gap=1,\n    )\n\nink.render(App)"
    },
    {
      "id": "spinner",
      "name": "Spinner",
      "kind": "widget",
      "summary": "Animated loading spinner in several styles.",
      "sig": "Spinner(*, type='dots', color=None)",
      "desc": "<p><code>Spinner</code> renders an animated indicator that advances automatically each frame. Pick a style with <code>type</code> (for example <code>dots</code>, <code>line</code>, <code>arc</code>) and tint it with <code>color</code>.</p><p>Place it beside a <code>Text</code> label to show in-progress work.</p>",
      "props": [
        {
          "name": "type",
          "type": "str",
          "def": "'dots'",
          "desc": "Animation style, e.g. <code>dots</code>, <code>line</code>, <code>arc</code>."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Spinner color."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "An animating spinner element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Spinner(type='dots', color='cyan'),\n        ink.Text(' loading...'),\n    )\n\nink.render(App)"
    },
    {
      "id": "progressbar",
      "name": "ProgressBar",
      "kind": "widget",
      "summary": "Horizontal progress bar driven by a 0..1 value.",
      "sig": "ProgressBar(*, value=0.0, width=20, color='cyan', filled_char='█', empty_char='░')",
      "desc": "<p><code>ProgressBar</code> draws a fixed-<code>width</code> bar filled proportionally to <code>value</code>, a fraction between <code>0.0</code> and <code>1.0</code>. Customize the fill/empty glyphs and the fill <code>color</code>.</p><p>Drive <code>value</code> from state and update it as work completes.</p>",
      "props": [
        {
          "name": "value",
          "type": "float",
          "def": "0.0",
          "desc": "Fill fraction in the range <code>0.0</code>–<code>1.0</code>."
        },
        {
          "name": "width",
          "type": "int",
          "def": "20",
          "desc": "Total bar width in cells."
        },
        {
          "name": "color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the filled portion."
        },
        {
          "name": "filled_char",
          "type": "str",
          "def": "'█'",
          "desc": "Glyph for the filled portion."
        },
        {
          "name": "empty_char",
          "type": "str",
          "def": "'░'",
          "desc": "Glyph for the empty portion."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A progress bar element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    pct, set_pct = ink.use_state(0.0)\n\n    def tick():\n        t = ink.set_interval(lambda: set_pct(lambda p: min(1.0, p + 0.1)), 0.3)\n        return t.cancel\n\n    ink.use_effect(tick, [])\n    return ink.ProgressBar(value=pct, width=30, color='green')\n\nink.render(App)"
    },
    {
      "id": "badge",
      "name": "Badge",
      "kind": "widget",
      "summary": "Compact colored label pill.",
      "sig": "Badge(label, *, color=None, variant=None, text_color=None)",
      "desc": "<p><code>Badge</code> renders a small highlighted label, handy for statuses and tags. Use a semantic <code>variant</code> (<code>success</code>, <code>warning</code>, <code>error</code>, <code>info</code>) for preset colors, or set <code>color</code> and <code>text_color</code> directly.</p>",
      "props": [
        {
          "name": "label",
          "type": "str",
          "def": null,
          "desc": "Text shown inside the badge."
        },
        {
          "name": "variant",
          "type": "'success'|'warning'|'error'|'info'|None",
          "def": "None",
          "desc": "Semantic preset color scheme."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Background color override."
        },
        {
          "name": "text_color",
          "type": "str|None",
          "def": "None",
          "desc": "Label text color override."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A badge element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Badge('PASS', variant='success'),\n        ink.Text('  '),\n        ink.Badge('EXPERIMENTAL', variant='warning'),\n    )\n\nink.render(App)"
    },
    {
      "id": "statusmessage",
      "name": "StatusMessage",
      "kind": "widget",
      "summary": "Icon + message line with a semantic variant.",
      "sig": "StatusMessage(message, *, variant='info', icon=None, bold=False)",
      "desc": "<p><code>StatusMessage</code> renders a single line combining a status icon and a message, colored by <code>variant</code> (<code>info</code>, <code>success</code>, <code>warning</code>, <code>error</code>). Override the glyph with <code>icon</code> or emphasize the text with <code>bold</code>.</p>",
      "props": [
        {
          "name": "message",
          "type": "str",
          "def": null,
          "desc": "The message text."
        },
        {
          "name": "variant",
          "type": "'info'|'success'|'warning'|'error'",
          "def": "'info'",
          "desc": "Semantic color and default icon."
        },
        {
          "name": "icon",
          "type": "str|None",
          "def": "None",
          "desc": "Override the leading icon glyph."
        },
        {
          "name": "bold",
          "type": "bool",
          "def": "False",
          "desc": "Render the message bold."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A status line element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.StatusMessage('Build finished', variant='success'),\n        ink.StatusMessage('Low disk space', variant='warning'),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "alert",
      "name": "Alert",
      "kind": "widget",
      "summary": "Bordered callout box with a title and variant.",
      "sig": "Alert(message, *, variant='info', title=None, icon=None, border_style='round', width=None)",
      "desc": "<p><code>Alert</code> renders a bordered callout for important messages. The <code>variant</code> (<code>info</code>, <code>success</code>, <code>warning</code>, <code>error</code>) sets the color and default icon; add an optional <code>title</code> and control the frame with <code>border_style</code> and <code>width</code>.</p>",
      "props": [
        {
          "name": "message",
          "type": "str",
          "def": null,
          "desc": "Body text of the alert."
        },
        {
          "name": "variant",
          "type": "'info'|'success'|'warning'|'error'",
          "def": "'info'",
          "desc": "Semantic color and default icon."
        },
        {
          "name": "title",
          "type": "str|None",
          "def": "None",
          "desc": "Optional heading shown in the border."
        },
        {
          "name": "icon",
          "type": "str|None",
          "def": "None",
          "desc": "Override the leading icon glyph."
        },
        {
          "name": "border_style",
          "type": "str",
          "def": "'round'",
          "desc": "Border preset for the frame."
        },
        {
          "name": "width",
          "type": "int|None",
          "def": "None",
          "desc": "Fixed width; auto-sizes when <code>None</code>."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A bordered alert element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Alert(\n        'Your session will expire in 5 minutes.',\n        title='Heads up',\n        variant='warning',\n        width=48,\n    )\n\nink.render(App)"
    },
    {
      "id": "divider",
      "name": "Divider",
      "kind": "widget",
      "summary": "Horizontal rule with an optional centered title.",
      "sig": "Divider(*, title=None, width=40, char='─', color='bright_black', title_color=None, padding=1)",
      "desc": "<p><code>Divider</code> draws a horizontal rule to separate sections. Add a centered <code>title</code>, change the line <code>char</code>, set the total <code>width</code>, and tint the line and title independently.</p>",
      "props": [
        {
          "name": "title",
          "type": "str|None",
          "def": "None",
          "desc": "Optional centered label."
        },
        {
          "name": "width",
          "type": "int",
          "def": "40",
          "desc": "Total width of the rule."
        },
        {
          "name": "char",
          "type": "str",
          "def": "'─'",
          "desc": "Glyph used to draw the line."
        },
        {
          "name": "color",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Color of the line."
        },
        {
          "name": "title_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of the title text."
        },
        {
          "name": "padding",
          "type": "int",
          "def": "1",
          "desc": "Blank padding around the title."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A divider element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(\n        ink.Text('section one'),\n        ink.Divider(title='settings', width=30),\n        ink.Text('section two'),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "line",
      "name": "Line",
      "kind": "widget",
      "summary": "Horizontal rule with text placed left, center, or right.",
      "sig": "Line(text=None, *, align='center', width=40, char='─', color='bright_black', text_color=None, bold=False, italic=False, dim_color=False, padding=1, padding_left=0, padding_right=0)",
      "desc": "<p><code>Line</code> draws a single-row rule and lays a label on top of it. Unlike <code>Divider</code> (which only centers its title), <code>Line</code> places the text <code>left</code> / <code>center</code> / <code>right</code>, styles the fill and the label independently (<code>color</code>, <code>text_color</code>, <code>bold</code>, <code>italic</code>, <code>dim_color</code>), and pads around the label with <code>padding</code>. <code>width</code> is the total visible width; an overlong label is truncated with an ellipsis.</p>",
      "props": [
        {
          "name": "text",
          "type": "any|None",
          "def": "None",
          "desc": "Label drawn on the rule. Omit for a plain rule."
        },
        {
          "name": "align",
          "type": "'left'|'center'|'right'",
          "def": "'center'",
          "desc": "Where the label sits within the rule."
        },
        {
          "name": "width",
          "type": "int",
          "def": "40",
          "desc": "Total visible width of the rule in cells."
        },
        {
          "name": "char",
          "type": "str",
          "def": "'─'",
          "desc": "Glyph used to draw the fill."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "'bright_black'",
          "desc": "Color of the fill (and label, unless text_color is set)."
        },
        {
          "name": "text_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of the label text; falls back to color."
        },
        {
          "name": "bold",
          "type": "bool",
          "def": "False",
          "desc": "Bold label."
        },
        {
          "name": "italic",
          "type": "bool",
          "def": "False",
          "desc": "Italic label."
        },
        {
          "name": "dim_color",
          "type": "bool",
          "def": "False",
          "desc": "Dim the label."
        },
        {
          "name": "padding",
          "type": "int",
          "def": "1",
          "desc": "Spaces between the label and the fill it touches."
        },
        {
          "name": "padding_left",
          "type": "int",
          "def": "0",
          "desc": "Blank cells indented before the whole rule."
        },
        {
          "name": "padding_right",
          "type": "int",
          "def": "0",
          "desc": "Blank cells after the whole rule."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A one-row rule element."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Line\n\ndef App():\n    return ink.Box(\n        Line('Section', align='left', width=30),\n        Line('Status', align='center', width=30),\n        Line('v1.0', align='right', width=30, char='='),\n        Line(width=30),\n        Line('Build', color='cyan', text_color='yellow', bold=True, padding=2, width=30),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "bigtext",
      "name": "BigText",
      "kind": "widget",
      "summary": "Large block-letter banner text (no figlet dependency).",
      "sig": "BigText(text, *, color=None, bold=False, gap=1)",
      "desc": "<p><code>BigText</code> renders oversized block-letter banner text for headers and splash screens — implemented without any figlet dependency. Tint it with <code>color</code>, make it <code>bold</code>, and control inter-character spacing with <code>gap</code>.</p>",
      "props": [
        {
          "name": "text",
          "type": "str",
          "def": null,
          "desc": "The string to render as big letters."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Text color."
        },
        {
          "name": "bold",
          "type": "bool",
          "def": "False",
          "desc": "Render strokes bold."
        },
        {
          "name": "gap",
          "type": "int",
          "def": "1",
          "desc": "Spacing between characters."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A big-text banner element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.BigText('PYINK', color='magenta', gap=1)\n\nink.render(App)"
    },
    {
      "id": "gradient",
      "name": "Gradient",
      "kind": "widget",
      "summary": "Text with a smooth multi-stop color gradient.",
      "sig": "Gradient(text, *, colors: list[str], bold=False)",
      "desc": "<p><code>Gradient</code> paints <code>text</code> with a smooth gradient interpolated across the supplied <code>colors</code> stops (hex or rich color names). Combine it with <code>BigText</code>-style content or use it for eye-catching headings.</p>",
      "props": [
        {
          "name": "text",
          "type": "str",
          "def": null,
          "desc": "The text to colorize."
        },
        {
          "name": "colors",
          "type": "list[str]",
          "def": null,
          "desc": "Ordered color stops to interpolate across."
        },
        {
          "name": "bold",
          "type": "bool",
          "def": "False",
          "desc": "Render the text bold."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A gradient-colored text element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Gradient(\n        'rainbow road',\n        colors=['#ff0000', '#ffff00', '#00ff00', '#0000ff'],\n        bold=True,\n    )\n\nink.render(App)"
    },
    {
      "id": "table",
      "name": "Table",
      "kind": "widget",
      "summary": "Data table with columns, cell renderers and click handlers.",
      "sig": "Table(*, data: list[dict], columns: list[dict]|None=None, border_style='round', border_color=None, header_color='cyan', cell_renderer=None, on_row_click=None, hover_color='yellow', sortable=False, selectable=False, focus=True, on_select=None, on_highlight=None, highlight_color='cyan', page_size=None)",
      "desc": "<p><code>Table</code> renders a list of row dicts. When <code>columns</code> is omitted the keys of the first row are used; otherwise each column dict controls one column, e.g. <code>{'key': 'name', 'header': 'Name', 'align': 'right', 'on_click': fn, 'sortable': True}</code>.</p><p>Provide a <code>cell_renderer</code> to customize cell content, and wire <code>on_row_click(row, index)</code> plus per-column <code>on_click(value, row, column, row_index)</code> for interactivity (mouse must be enabled). <code>hover_color</code> highlights the row under the cursor.</p><p>Three opt-in upgrades (each inert unless its prop is set): <code>sortable=True</code> (or a column's <code>sortable</code>) makes headers clickable to cycle ascending/descending/off with a &#9650;/&#9660; glyph; <code>selectable=True</code> adds a keyboard-navigable highlighted row (Up/Down, Home/End, PageUp/PageDown) that fires <code>on_select(row, row_index)</code> on Enter or Space; <code>page_size=N</code> windows the rows with a <code>Page i/j</code> footer. In every callback <code>row_index</code> is the index into the original <code>data</code>, not the on-screen (sorted/paged) position.</p>",
      "props": [
        {
          "name": "data",
          "type": "list[dict]",
          "def": null,
          "desc": "Row objects; keys map to columns."
        },
        {
          "name": "columns",
          "type": "list[dict]|None",
          "def": "None",
          "desc": "Column specs <code>{'key','header','on_click'}</code>; inferred from the first row when omitted."
        },
        {
          "name": "border_style",
          "type": "str",
          "def": "'round'",
          "desc": "Border preset for the table frame."
        },
        {
          "name": "border_color",
          "type": "str|None",
          "def": "None",
          "desc": "Border color."
        },
        {
          "name": "header_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the header row."
        },
        {
          "name": "cell_renderer",
          "type": "Callable|None",
          "def": "None",
          "desc": "Custom renderer for cell content."
        },
        {
          "name": "hover_color",
          "type": "str",
          "def": "'yellow'",
          "desc": "Highlight color for the hovered row."
        },
        {
          "name": "sortable",
          "type": "bool",
          "def": "False",
          "desc": "Make all headers clickable to sort (or set <code>sortable</code> on a single column). Click cycles ascending, descending, off."
        },
        {
          "name": "selectable",
          "type": "bool",
          "def": "False",
          "desc": "Add a keyboard-navigable highlighted row (Up/Down, Home/End, PageUp/PageDown)."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether selection keys are active for this table."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Tint applied to the selected row when <code>selectable</code>."
        },
        {
          "name": "page_size",
          "type": "int|None",
          "def": "None",
          "desc": "Show this many rows per page with a <code>Page i/j</code> footer; selection walks across pages."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A table element."
        },
        {
          "name": "on_row_click(row: dict, index: int)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when a row is clicked (requires mouse)."
        },
        {
          "name": "column on_click(value, row, column, row_index)",
          "type": "callback",
          "def": "None",
          "desc": "Per-column click handler set on a column dict."
        },
        {
          "name": "on_select(row: dict, row_index: int)",
          "type": "callback",
          "def": "None",
          "desc": "Fired on Enter/Space (or click) when selectable; row_index is the original data index."
        },
        {
          "name": "on_highlight(row: dict, row_index: int)",
          "type": "callback",
          "def": "None",
          "desc": "Fired as the highlight moves when selectable."
        }
      ],
      "example": "import pyink_react as ink\n\nDATA = [\n    {'name': 'alice', 'role': 'admin', 'score': 92},\n    {'name': 'bob', 'role': 'user', 'score': 70},\n    {'name': 'cleo', 'role': 'user', 'score': 85},\n]\nCOLS = [\n    {'key': 'name', 'header': 'Name', 'sortable': True},\n    {'key': 'role', 'header': 'Role'},\n    {'key': 'score', 'header': 'Score', 'align': 'right', 'sortable': True},\n]\n\ndef App():\n    return ink.Table(\n        data=DATA, columns=COLS,\n        selectable=True, page_size=2,\n        on_select=lambda row, i: None,\n    )\n\nink.enable_mouse()\nink.render(App)"
    },
    {
      "id": "scrollview",
      "name": "ScrollView",
      "kind": "widget",
      "summary": "Scrollable viewport over a list of lines, with scrollbar.",
      "sig": "ScrollView(*, lines: list, height=10, focus=True, follow=False, scrollbar=True, scrollbar_color='bright_black')",
      "desc": "<p><code>ScrollView</code> shows a fixed-<code>height</code> window over a potentially long list of <code>lines</code> (strings or elements). The user scrolls with the arrow keys / PageUp / PageDown when it is focused.</p><p>Set <code>follow=True</code> to pin the view to the newest line (useful for logs), toggle the <code>scrollbar</code>, and tint it with <code>scrollbar_color</code>.</p>",
      "props": [
        {
          "name": "lines",
          "type": "list",
          "def": null,
          "desc": "The full list of lines (strings or elements) to scroll through."
        },
        {
          "name": "height",
          "type": "int",
          "def": "10",
          "desc": "Visible height of the viewport in rows."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the view responds to scroll keys."
        },
        {
          "name": "follow",
          "type": "bool",
          "def": "False",
          "desc": "Auto-scroll to the newest line as lines are added."
        },
        {
          "name": "scrollbar",
          "type": "bool",
          "def": "True",
          "desc": "Show the scrollbar."
        },
        {
          "name": "scrollbar_color",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Color of the scrollbar."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A scrollable viewport element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    lines = [f'line {i}' for i in range(100)]\n    return ink.ScrollView(lines=lines, height=8, follow=True)\n\nink.render(App)"
    },
    {
      "id": "markdown",
      "name": "Markdown",
      "kind": "widget",
      "summary": "Render a Markdown string as styled terminal elements.",
      "sig": "Markdown(source, *, width=60, highlight=True, rule_char='─', code_border_color='bright_black', quote_bar_color='yellow', bullet_color='cyan')",
      "desc": "<p><code>Markdown</code> parses a Markdown <code>source</code> string and returns a column of styled elements — it is a first-class widget, so it flex-lays-out alongside everything else (no opaque pre-rendered block). It handles ATX headings (h1/h2/h3, colored magenta/cyan/green), paragraphs with inline <code>**bold**</code>, <code>*italic*</code> and <code>`code`</code>, bulleted and ordered lists, blockquotes, horizontal rules, and fenced code blocks.</p><p>Fenced code blocks that carry a language tag (<code>```python</code>, <code>```json</code>, anything Pygments supports) are <b>syntax-highlighted</b>: rich/Pygments highlights the code to an ANSI string, which is wrapped in ordinary <code>Text</code> rows so the code block stays part of the layout. Highlighting is a styled-terminal feature — it degrades gracefully to plain dim text when the language is unknown, highlighting is unavailable, <code>highlight=False</code>, or the renderer is in plain/snapshot mode. The only dependency is <code>rich</code> (Pygments ships with it).</p>",
      "props": [
        {
          "name": "source",
          "type": "str",
          "def": null,
          "desc": "The Markdown text to render."
        },
        {
          "name": "width",
          "type": "int",
          "def": "60",
          "desc": "Visible width used for horizontal rules."
        },
        {
          "name": "highlight",
          "type": "bool",
          "def": "True",
          "desc": "Syntax-highlight language-tagged fenced code blocks; falls back to plain text when off or unavailable."
        },
        {
          "name": "rule_char",
          "type": "str",
          "def": "'─'",
          "desc": "Glyph used to draw horizontal rules (---)."
        },
        {
          "name": "code_border_color",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Border color of fenced code blocks."
        },
        {
          "name": "quote_bar_color",
          "type": "str",
          "def": "'yellow'",
          "desc": "Color of the blockquote bar."
        },
        {
          "name": "bullet_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of list bullets and numbers."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of styled Markdown rows."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Markdown\n\nDOC = '''# pyink-react\n\nA port of **Ink** with `snake_case` and *no JSX*.\n\n- Pure function components\n- Flexbox layout via `Box`\n\n```python\ndef App():\n    return ink.Box(ink.Text(\"hello\", bold=True))\n\nink.render(App)\n```\n\n> It renders real terminal UIs.\n'''\n\ndef App():\n    return Markdown(DOC, width=50)\n\nink.render(App)"
    },
    {
      "id": "codeblock",
      "name": "CodeBlock",
      "kind": "widget",
      "summary": "A standalone syntax-highlighted code block.",
      "sig": "CodeBlock(code, *, language=None, line_numbers=False, highlight=True, border=True, border_style='round', border_color='bright_black', number_color='bright_black')",
      "desc": "<p><code>CodeBlock</code> renders a chunk of source code with syntax highlighting, optionally boxed and with line numbers. It is presentational (no hooks) and shares its highlighter with <code>Markdown</code>: rich/Pygments colors the code to an ANSI string that is wrapped in ordinary <code>Text</code> rows, so the block stays a first-class part of the layout rather than an opaque pre-rendered chunk.</p><p><code>language</code> is a Pygments lexer name (<code>python</code>, <code>json</code>, <code>bash</code>, <code>rust</code>, …); when set (and <code>highlight</code> is True) the code is colorized, otherwise it falls back to plain dim text — the same graceful degrade applies for an unknown language, when highlighting is unavailable, or in plain/snapshot mode. Pass <code>border=False</code> for a bare block, <code>line_numbers=True</code> to prefix each row with a dim right-aligned line number, and <code>highlight=False</code> to force plain text. The only dependency is <code>rich</code> (Pygments ships with it).</p>",
      "props": [
        {
          "name": "code",
          "type": "str",
          "def": null,
          "desc": "The source code to render. A single trailing newline is dropped; interior blanks are kept."
        },
        {
          "name": "language",
          "type": "str|None",
          "def": "None",
          "desc": "Pygments lexer name. None (or an unknown name) renders plain dim text."
        },
        {
          "name": "line_numbers",
          "type": "bool",
          "def": "False",
          "desc": "Prefix each row with a dim, right-aligned line number."
        },
        {
          "name": "highlight",
          "type": "bool",
          "def": "True",
          "desc": "Syntax-highlight when a language is set; False forces plain text."
        },
        {
          "name": "border",
          "type": "bool",
          "def": "True",
          "desc": "Wrap the block in a frame; False for a bare block."
        },
        {
          "name": "border_style",
          "type": "str",
          "def": "'round'",
          "desc": "Border style when bordered."
        },
        {
          "name": "border_color",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Border color when bordered."
        },
        {
          "name": "number_color",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Color of the line-number gutter."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of code rows (optionally bordered / numbered)."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import CodeBlock\n\nCODE = '''def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a'''\n\ndef App():\n    return CodeBlock(CODE, language=\"python\", line_numbers=True)\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "codediff",
      "name": "CodeDiff",
      "kind": "widget",
      "summary": "A colored unified-diff view.",
      "sig": "CodeDiff(*, before=None, after=None, diff=None, from_file='a', to_file='b', context=3, line_numbers=False, border=False, border_style='round', border_color='bright_black', add_color='green', remove_color='red', context_color=None, header_color='cyan', number_color='bright_black')",
      "desc": "<p><code>CodeDiff</code> renders a diff the way <code>git diff</code> does in a terminal: added lines green with a <code>+</code> gutter, removed lines red with a <code>-</code> gutter, context lines dim, and <code>@@</code> hunk headers in cyan. It is presentational (no hooks, no new dependencies, diffing with the standard library's <code>difflib</code>) so it renders the same in a live app or under <code>render_to_string</code>.</p><p>Feed it either way: pass <code>before</code> and <code>after</code> to have it compute a unified diff (with <code>context</code> lines of surrounding context and <code>from_file</code>/<code>to_file</code> labels), or pass a ready-made <code>diff</code> string (for example the output of <code>git diff</code>) to render verbatim. Set <code>line_numbers=True</code> to add an old/new line-number gutter (blank on the side a line does not exist in), and <code>border=True</code> to frame the view. The colors are all overridable; identical inputs (or an empty diff) render a dim <code>(no changes)</code> row.</p>",
      "props": [
        {
          "name": "before",
          "type": "str|None",
          "def": "None",
          "desc": "Original text; diffed against 'after' when 'diff' is not given."
        },
        {
          "name": "after",
          "type": "str|None",
          "def": "None",
          "desc": "New text; diffed against 'before'."
        },
        {
          "name": "diff",
          "type": "str|None",
          "def": "None",
          "desc": "A ready-made unified-diff string to render verbatim (overrides before/after)."
        },
        {
          "name": "from_file",
          "type": "str",
          "def": "'a'",
          "desc": "Label for the --- header when diffing before/after."
        },
        {
          "name": "to_file",
          "type": "str",
          "def": "'b'",
          "desc": "Label for the +++ header when diffing before/after."
        },
        {
          "name": "context",
          "type": "int",
          "def": "3",
          "desc": "Unified-diff context size when diffing before/after."
        },
        {
          "name": "line_numbers",
          "type": "bool",
          "def": "False",
          "desc": "Prefix each row with an old/new line-number gutter."
        },
        {
          "name": "border",
          "type": "bool",
          "def": "False",
          "desc": "Wrap the diff in a frame."
        },
        {
          "name": "add_color",
          "type": "str|None",
          "def": "'green'",
          "desc": "Color of added (+) lines."
        },
        {
          "name": "remove_color",
          "type": "str|None",
          "def": "'red'",
          "desc": "Color of removed (-) lines."
        },
        {
          "name": "context_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of context lines; dim when None."
        },
        {
          "name": "header_color",
          "type": "str|None",
          "def": "'cyan'",
          "desc": "Color of @@ hunk and file (---/+++) headers."
        },
        {
          "name": "number_color",
          "type": "str|None",
          "def": "'bright_black'",
          "desc": "Color of the line-number gutter."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of colored diff rows (optionally bordered / numbered)."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import CodeDiff\n\nBEFORE = 'host = \"localhost\"\\nport = 8080\\n'\nAFTER = 'host = \"0.0.0.0\"\\nport = 9090\\n'\n\ndef App():\n    return CodeDiff(\n        before=BEFORE, after=AFTER,\n        from_file=\"config\", to_file=\"config\",\n        line_numbers=True,\n    )\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "sparkline",
      "name": "Sparkline",
      "kind": "widget",
      "summary": "A compact single-line trend chart.",
      "sig": "Sparkline(data, *, color='cyan', min_value=None, max_value=None)",
      "desc": "<p><code>Sparkline</code> draws a one-line trend from a list of numbers using the eight Unicode block ticks (▁▂▃▄▅▆▇█), one glyph per value. It is presentational (no hooks, no dependencies), so it renders the same in a live app or under <code>render_to_string</code> and drops inline anywhere a <code>Text</code> fits.</p><p>By default the ticks map the data's own min..max onto the eight heights; pass <code>min_value</code> / <code>max_value</code> to pin the scale (so several sparklines stay comparable). A flat series renders a uniform mid tick, an empty list renders nothing, and non-numeric entries are treated as zero.</p>",
      "props": [
        {
          "name": "data",
          "type": "list[number]",
          "def": null,
          "desc": "The series. One tick glyph is drawn per value."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "'cyan'",
          "desc": "Color of the sparkline."
        },
        {
          "name": "min_value",
          "type": "float|None",
          "def": "None",
          "desc": "Pin the low end of the scale; defaults to the data minimum."
        },
        {
          "name": "max_value",
          "type": "float|None",
          "def": "None",
          "desc": "Pin the high end of the scale; defaults to the data maximum."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A single-line Text of block-tick glyphs."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Sparkline\n\ndef App():\n    return Sparkline([3, 7, 2, 8, 5, 9, 4, 6], color=\"yellow\")\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "barchart",
      "name": "BarChart",
      "kind": "widget",
      "summary": "Horizontal labeled bars scaled to the data.",
      "sig": "BarChart(data, *, width=20, color='cyan', label_color=None, value_color='bright_black', show_values=True, max_value=None, value_format=None)",
      "desc": "<p><code>BarChart</code> draws one horizontal bar per value, scaled to the largest so magnitudes compare at a glance. Bars use full block cells plus a fractional end-block for sub-cell precision. It is presentational (no hooks, no dependencies) and renders the same live or under <code>render_to_string</code>.</p><p><code>data</code> is a list of <code>{\"label\", \"value\"}</code> mappings (an item may carry its own <code>color</code>); a <code>(label, value)</code> tuple or a bare number is also accepted. Bars span <code>width</code> cells, scaled to the max value (or an explicit <code>max_value</code>). Labels are right-padded to a common width so the bars line up; set <code>show_values=False</code> to hide the trailing numbers, or pass <code>value_format(value) -&gt; str</code> to format them (for example as percentages).</p>",
      "props": [
        {
          "name": "data",
          "type": "list",
          "def": null,
          "desc": "Items: {'label','value'} dicts (optional per-item 'color'), (label, value) tuples, or bare numbers."
        },
        {
          "name": "width",
          "type": "int",
          "def": "20",
          "desc": "Bar length in cells for the maximum value."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "'cyan'",
          "desc": "Default bar color (an item's own 'color' overrides it)."
        },
        {
          "name": "label_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of the labels."
        },
        {
          "name": "value_color",
          "type": "str|None",
          "def": "'bright_black'",
          "desc": "Color of the trailing value text."
        },
        {
          "name": "show_values",
          "type": "bool",
          "def": "True",
          "desc": "Append each value after its bar."
        },
        {
          "name": "max_value",
          "type": "float|None",
          "def": "None",
          "desc": "Pin the scale's maximum; defaults to the largest value."
        },
        {
          "name": "value_format",
          "type": "Callable|None",
          "def": "None",
          "desc": "Format a value to a string; defaults to a clean integer/number form."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box: one labeled bar row per item."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import BarChart\n\ndef App():\n    return BarChart([\n        {\"label\": \"api\",  \"value\": 1280, \"color\": \"cyan\"},\n        {\"label\": \"web\",  \"value\": 640,  \"color\": \"green\"},\n        {\"label\": \"jobs\", \"value\": 2010, \"color\": \"magenta\"},\n    ], width=24)\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "image",
      "name": "Image",
      "kind": "widget",
      "summary": "Render an RGB pixel grid as half-block cells.",
      "sig": "Image(pixels, *, width=None, height=None)",
      "desc": "<p><code>Image</code> turns a 2D grid of RGB pixels into colored half-block (▀) rows. Each terminal cell stacks two image pixels — the upper pixel becomes the glyph's truecolor foreground and the lower pixel its background — so one text row shows two image rows and the picture keeps a roughly square aspect ratio. It is presentational (no hooks) and renders the same live or under <code>render_to_string</code>.</p><p>Staying true to the <em>rich only</em> dependency rule, <code>Image</code> does no file decoding: the caller brings pixels. <code>pixels</code> is a sequence of rows, each a sequence of <code>(r, g, b)</code> triples (0–255); a pixel may be <code>None</code> to leave that half blank. Decode however you like (for example with Pillow: <code>im = PILImage.open(path).convert(\"RGB\")</code>, then build rows from <code>im.getpixel((x, y))</code>). Pass <code>width</code> and/or <code>height</code> (in grid pixels) to nearest-neighbor resize before drawing; omit both for native size. An empty grid renders nothing.</p>",
      "props": [
        {
          "name": "pixels",
          "type": "list[list[tuple]]",
          "def": null,
          "desc": "Rows of (r, g, b) triples (0–255); a pixel may be None for a blank half."
        },
        {
          "name": "width",
          "type": "int|None",
          "def": "None",
          "desc": "Resize to this many grid pixels wide (nearest-neighbor); None keeps native width."
        },
        {
          "name": "height",
          "type": "int|None",
          "def": "None",
          "desc": "Resize to this many grid pixels tall (nearest-neighbor); None keeps native height."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of half-block rows (two image rows per text row)."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Image\n\n# Build a grid any way you like; here, a small gradient.\ndef grid(w, h):\n    return [[(int(255 * x / (w - 1)), int(255 * y / (h - 1)), 180)\n             for x in range(w)] for y in range(h)]\n\ndef App():\n    return Image(grid(40, 24))\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "collapsible",
      "name": "Collapsible",
      "kind": "widget",
      "summary": "An accordion of expand/collapse sections.",
      "sig": "Collapsible(*, sections, accordion=False, focus=True, title_color=None, highlight_color='cyan', caret_color='bright_black', indent=2, on_toggle=None)",
      "desc": "<p><code>Collapsible</code> draws a flat list of sections, each with a clickable title row (an open/closed caret ▾/▸) and a body that shows only while the section is open. It owns its open and highlight state and is built from <code>Box</code>, <code>Text</code> and the existing hooks — no new dependencies.</p><p>Each section is a mapping <code>{\"title\", \"body\", \"expanded\"}</code> (a <code>(title, body)</code> tuple is also accepted). <code>body</code> is a pyink-react element or a zero-argument callable returning one — a callable body is invoked only while the section is open, so an expensive body is not built until needed. <code>expanded</code> sets the INITIAL open state (default closed). Set <code>accordion=True</code> to keep at most one section open at a time.</p><p>Keys (while <code>focus</code> is True): Up/Down move the highlight (wrapping), Enter or Space toggle the highlighted section. With mouse mode enabled, a left click on a title toggles and highlights it, and hovering a title highlights it. Outside a live render it degrades to a static view (no highlight/input) honouring each section's initial <code>expanded</code>.</p>",
      "props": [
        {
          "name": "sections",
          "type": "list",
          "def": null,
          "desc": "{'title','body','expanded'} mappings or (title, body) tuples. body is an element or a zero-arg callable returning one (called only while open)."
        },
        {
          "name": "accordion",
          "type": "bool",
          "def": "False",
          "desc": "Keep at most one section open at a time."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Gate keyboard input."
        },
        {
          "name": "title_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of section titles when not highlighted."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the highlighted title."
        },
        {
          "name": "caret_color",
          "type": "str|None",
          "def": "'bright_black'",
          "desc": "Color of the open/closed caret."
        },
        {
          "name": "indent",
          "type": "int",
          "def": "2",
          "desc": "Left padding applied to an open section's body."
        }
      ],
      "outputs": [
        {
          "name": "on_toggle(title, is_open)",
          "type": "Callable|None",
          "def": "None",
          "desc": "Fires when a section opens or closes."
        },
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of section rows (titles plus any open bodies)."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Collapsible, Text\n\nSECTIONS = [\n    {\"title\": \"Overview\", \"body\": Text(\"A short summary.\"), \"expanded\": True},\n    {\"title\": \"Logs\", \"body\": lambda: Text(\"...built lazily...\")},\n]\n\ndef App():\n    return Collapsible(sections=SECTIONS, accordion=True)\n\nink.render(App).wait_until_exit()"
    },
    {
      "id": "keyhint",
      "name": "KeyHint",
      "kind": "widget",
      "summary": "A compact keyboard-shortcut hint bar.",
      "sig": "KeyHint(hints, *, key_color='black', key_background='cyan', key_bold=True, label_color=None, label_dim=True, separator='   ', separator_color='bright_black', direction='row')",
      "desc": "<p><code>KeyHint</code> renders the shortcut help bar many TUIs pin at the bottom of the screen: a row of key caps, each followed by a dim label. It is purely presentational (no hooks), so it renders the same under <code>render</code> and <code>render_to_string</code>; wire it to a live app by re-rendering it with the hints for the current mode.</p><p>Each hint is a <code>(keys, label)</code> tuple, a <code>{\"keys\", \"label\"}</code> mapping, or a bare key string (no label). <code>keys</code> is drawn verbatim, so pass any glyphs you like (<code>\\u2191/\\u2193</code>, <code>^C</code>, <code>PgUp</code>). Caps are drawn with <code>key_color</code> on <code>key_background</code>; set <code>key_background=None</code> for a plain, un-filled cap. Labels use <code>label_color</code> and are dimmed when <code>label_dim</code>. In the default <code>row</code> layout the hints are joined by <code>separator</code>; set <code>direction=\"column\"</code> to stack one hint per line (no separator). Blank hints are skipped, and an empty list renders nothing.</p>",
      "props": [
        {
          "name": "hints",
          "type": "list",
          "def": null,
          "desc": "The hints. Each is a (keys, label) tuple, a {'keys','label'} dict, or a bare key string."
        },
        {
          "name": "key_color",
          "type": "str|None",
          "def": "'black'",
          "desc": "Text color of the key cap."
        },
        {
          "name": "key_background",
          "type": "str|None",
          "def": "'cyan'",
          "desc": "Cap background color; None draws a plain cap with no padding."
        },
        {
          "name": "key_bold",
          "type": "bool",
          "def": "True",
          "desc": "Bold the key cap text."
        },
        {
          "name": "label_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of the label after each cap."
        },
        {
          "name": "label_dim",
          "type": "bool",
          "def": "True",
          "desc": "Dim the labels."
        },
        {
          "name": "separator",
          "type": "str",
          "def": "'   '",
          "desc": "Text placed between hints in row layout."
        },
        {
          "name": "separator_color",
          "type": "str|None",
          "def": "'bright_black'",
          "desc": "Color of the separator."
        },
        {
          "name": "direction",
          "type": "str",
          "def": "'row'",
          "desc": "'row' lays hints out horizontally; 'column' stacks one per line."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A row (or column) Box of styled key/label hints."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import KeyHint\n\ndef App():\n    return KeyHint([\n        (\"\\u2191/\\u2193\", \"Move\"),\n        (\"enter\", \"Select\"),\n        (\"q\", \"Quit\"),\n    ])\n\nprint(ink.render_to_string(App, styled=True))"
    },
    {
      "id": "tasklist",
      "name": "TaskList",
      "kind": "widget",
      "summary": "A vertical list of steps with live run status.",
      "sig": "TaskList(*, tasks, title=None, spinner_type='dots', show_summary=False, bold_running=True)",
      "desc": "<p><code>TaskList</code> renders a sequence of steps, one per row, each with a status marker and label — the npm/CI-runner progress view (a step resolving, downloading, building, and so on). It is a <b>controlled</b> widget: the caller owns the task data and re-renders as each step changes status, so the widget adds no task-running logic and stays a pure part of the layout. Ink leaves this pattern to community packages; here it is built from <code>Box</code>, <code>Text</code>, and the existing <code>Spinner</code>.</p><p>Each task is a mapping with a <code>label</code> and a <code>status</code> (<code>pending</code> ○, <code>running</code>, <code>success</code> ✔, <code>error</code> ✖, <code>skipped</code> ⊘), an optional dim <code>note</code> shown after the label, and an optional nested <code>tasks</code> list drawn indented beneath it. A <b>running</b> step shows a live animated <code>Spinner</code> under <code>render</code>; under <code>render_to_string</code> (no live fiber) it degrades to a static marker. Pass <code>show_summary=True</code> for a trailing count line (<code>N done · M failed · …</code>).</p>",
      "props": [
        {
          "name": "tasks",
          "type": "Iterable[Mapping]",
          "def": null,
          "desc": "The steps. Each mapping: label (str), status (pending/running/success/error/skipped), optional note (str), optional nested tasks (list)."
        },
        {
          "name": "title",
          "type": "Any|None",
          "def": "None",
          "desc": "Optional bold header row above the tasks."
        },
        {
          "name": "spinner_type",
          "type": "str",
          "def": "'dots'",
          "desc": "Spinner frame set used for running tasks under live render."
        },
        {
          "name": "show_summary",
          "type": "bool",
          "def": "False",
          "desc": "Append a trailing line counting tasks by status."
        },
        {
          "name": "bold_running",
          "type": "bool",
          "def": "True",
          "desc": "Bold the label of the currently running task."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box of task rows."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import TaskList\n\ndef App():\n    return TaskList(\n        title=\"Installing\",\n        show_summary=True,\n        tasks=[\n            {\"label\": \"Resolve\", \"status\": \"success\"},\n            {\"label\": \"Download\", \"status\": \"running\", \"note\": \"3 of 8\"},\n            {\"label\": \"Build\", \"status\": \"pending\"},\n            {\"label\": \"Lint\", \"status\": \"skipped\"},\n        ],\n    )\n\nink.render(App)"
    },
    {
      "id": "form",
      "name": "Form",
      "kind": "widget",
      "summary": "A one-field-at-a-time prompt wizard.",
      "sig": "Form(*, fields, on_submit=None, on_change=None, answered_color='green', label_color='cyan', error_color='red', indicator='›')",
      "desc": "<p><code>Form</code> composes the existing input widgets into a sequential wizard: it shows one field at a time, collects the answer, and advances. Answered fields collapse to a dim <code>✔ label: value</code> summary, the active field shows a live input, and later fields show a dim label. When the last field is accepted it fires <code>on_submit(answers)</code> once, with a <code>{name: value}</code> dict. This is a beyond-Ink convenience built from <code>TextInput</code>, <code>PasswordInput</code>, <code>Select</code> and <code>ConfirmInput</code>.</p><p>Each field is a mapping with a <code>name</code>, a <code>type</code> (<code>text</code>, <code>password</code>, <code>select</code>, or <code>confirm</code>), and a <code>label</code>, plus type extras: <code>placeholder</code>/<code>validate(value)-&gt;str|None</code> for text, <code>items</code> for select, <code>default</code> for confirm. A <code>validate</code> callback that returns a message blocks advancement and shows the error inline. Every field's input widget stays mounted at a fixed position with focus gated on the active step, so only the active field consumes keystrokes.</p>",
      "props": [
        {
          "name": "fields",
          "type": "list[Mapping]",
          "def": null,
          "desc": "Ordered field mappings. Each: name (str), type (text/password/select/confirm), label (str), plus type extras (placeholder, validate, items, mask, default)."
        },
        {
          "name": "on_submit",
          "type": "Callable[[dict],None]|None",
          "def": "None",
          "desc": "Fires once with the {name: value} answers dict when the final field is accepted."
        },
        {
          "name": "on_change",
          "type": "Callable[[str,Any],None]|None",
          "def": "None",
          "desc": "Fires with (name, value) each time a field is answered."
        },
        {
          "name": "answered_color",
          "type": "str",
          "def": "'green'",
          "desc": "Color of the ✔ summary rows for answered fields."
        },
        {
          "name": "label_color",
          "type": "str|None",
          "def": "'cyan'",
          "desc": "Color of the active field's prompt and label."
        },
        {
          "name": "error_color",
          "type": "str",
          "def": "'red'",
          "desc": "Color of a validation error message."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'›'",
          "desc": "Marker drawn before the active field."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box: one row per field, rendered as answered / active / pending."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Form\n\ndef App():\n    return Form(\n        fields=[\n            {\"name\": \"name\", \"type\": \"text\", \"label\": \"Project\",\n             \"placeholder\": \"my-app\"},\n            {\"name\": \"license\", \"type\": \"select\", \"label\": \"License\",\n             \"items\": [\"MIT\", \"Apache-2.0\", \"GPL-3.0\"]},\n            {\"name\": \"private\", \"type\": \"confirm\", \"label\": \"Private?\",\n             \"default\": False},\n        ],\n        on_submit=lambda answers: print(answers),\n    )\n\nink.render(App)"
    },
    {
      "id": "tree",
      "name": "Tree",
      "kind": "widget",
      "summary": "A navigable, collapsible hierarchy view.",
      "sig": "Tree(*, nodes, on_select=None, on_highlight=None, on_toggle=None, focus=True, indicator='❱', highlight_color='cyan', guide_color=None, label_component=None)",
      "desc": "<p><code>Tree</code> fills a gap Ink leaves to the caller: rendering a hierarchy (a file tree, a JSON outline, a nested menu). It draws an indented tree of nodes with expand/collapse markers (<code>▾</code> open, <code>▸</code> closed), tracks a highlighted row, and navigates with the arrow keys — all built from <code>Box</code>, <code>Text</code> and the core hooks, no new dependencies. The widget owns its expand/collapse and highlight state.</p><p>A node is a mapping with a <code>label</code> (what is drawn), an optional <code>value</code> (what callbacks receive; defaults to the label), an optional <code>children</code> list (a node with non-empty children is a branch), and an optional initial <code>expanded</code> flag (default open). Plain strings are accepted and treated as leaves.</p><p>While <code>focus</code> is True: Up/Down move the highlight (wrapping over the visible rows), Right expands a collapsed branch or steps onto its first child, Left collapses an open branch or steps to the parent, Enter toggles a branch and fires <code>on_select(value)</code>. With mouse mode enabled (<code>pyink_react.enable_mouse()</code>) a left click on a row highlights it and runs its Enter action — clicking a branch toggles it, clicking a leaf selects it; hovering highlights. Outside a live render (<code>render_to_string</code>) the tree draws statically with no highlight, honouring each branch's initial <code>expanded</code> state.</p>",
      "props": [
        {
          "name": "nodes",
          "type": "list[Mapping|str]",
          "def": null,
          "desc": "The tree. Each node: label (str), optional value (Any), optional children (list), optional expanded (bool, initial open state). Strings are leaves."
        },
        {
          "name": "on_select",
          "type": "Callable[[Any],None]|None",
          "def": "None",
          "desc": "Fires with the node's value on Enter (also when a branch is toggled)."
        },
        {
          "name": "on_highlight",
          "type": "Callable[[Any],None]|None",
          "def": "None",
          "desc": "Fires with the node's value when the highlighted row changes."
        },
        {
          "name": "on_toggle",
          "type": "Callable[[Any,bool],None]|None",
          "def": "None",
          "desc": "Fires with (value, is_open) when a branch expands or collapses."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Gate keyboard input. When False the tree is inert."
        },
        {
          "name": "indicator",
          "type": "str",
          "def": "'❱'",
          "desc": "Marker drawn before the highlighted row."
        },
        {
          "name": "highlight_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color (and bold) of the highlighted row."
        },
        {
          "name": "guide_color",
          "type": "str|None",
          "def": "None",
          "desc": "Color of the indentation guide; dim when None."
        },
        {
          "name": "label_component",
          "type": "Callable[[dict,bool],Any]|None",
          "def": "None",
          "desc": "Render a row's label yourself. Receives the flattened row dict and whether it is highlighted."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A column Box: one row per currently-visible node."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import Tree\n\ndef App():\n    return Tree(\n        nodes=[\n            {\"label\": \"src\", \"children\": [\n                {\"label\": \"app.py\"},\n                {\"label\": \"widgets\", \"expanded\": False,\n                 \"children\": [\"tree.py\", \"form.py\"]},\n            ]},\n            {\"label\": \"README.md\"},\n        ],\n        on_select=lambda value: print(value),\n    )\n\nink.render(App)"
    },
    {
      "id": "button",
      "name": "Button",
      "kind": "widget",
      "summary": "Focusable, clickable button with state colors.",
      "sig": "Button(*, label='Button', on_click=None, id=None, auto_focus=False, focus=None, color=None, focus_color='cyan', hover_color='yellow', pressed_color='green', disabled=False, border_style='round')",
      "desc": "<p><code>Button</code> renders a bordered, focusable control. It fires <code>on_click()</code> when activated by Enter/Space while focused, or by a mouse click when mouse support is enabled.</p><p>It participates in Tab focus (<code>auto_focus</code>, <code>id</code>) and shows distinct colors for the focused, hovered, pressed and disabled states.</p>",
      "props": [
        {
          "name": "label",
          "type": "str",
          "def": "'Button'",
          "desc": "Button caption."
        },
        {
          "name": "id",
          "type": "str|None",
          "def": "None",
          "desc": "Focus id for targeting via the focus manager."
        },
        {
          "name": "auto_focus",
          "type": "bool",
          "def": "False",
          "desc": "Grab focus on mount."
        },
        {
          "name": "focus",
          "type": "bool|None",
          "def": "None",
          "desc": "Force focus on/off; <code>None</code> uses the focus manager."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Base color."
        },
        {
          "name": "focus_color / hover_color / pressed_color",
          "type": "str",
          "def": "'cyan' / 'yellow' / 'green'",
          "desc": "State colors for focused, hovered and pressed."
        },
        {
          "name": "disabled",
          "type": "bool",
          "def": "False",
          "desc": "Disable interaction and dim the button."
        },
        {
          "name": "border_style",
          "type": "str",
          "def": "'round'",
          "desc": "Border preset for the frame."
        }
      ],
      "outputs": [
        {
          "name": "on_click()",
          "type": "callback",
          "def": "None",
          "desc": "Fired when the button is activated by key or mouse."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    n, set_n = ink.use_state(0)\n    return ink.Box(\n        ink.Button(label='Add one', auto_focus=True,\n                   on_click=lambda: set_n(lambda x: x + 1)),\n        ink.Text(f'  count = {n}'),\n    )\n\nink.render(App)"
    },
    {
      "id": "clickable",
      "name": "Clickable",
      "kind": "widget",
      "summary": "Wrap any children to make an arbitrary clickable region.",
      "sig": "Clickable(*children, on_click=None, on_release=None, on_hover=None, render=None, disabled=False, **box_props)",
      "desc": "<p><code>Clickable</code> turns any group of <b>children</b> into a mouse-interactive region (mouse must be enabled). It fires <code>on_click</code>, <code>on_release</code> and <code>on_hover</code>, and accepts any <code>Box</code> layout props via <code>**box_props</code>.</p><p>Pass a <code>render(state)</code> callback to draw different content based on the current hover/pressed state instead of static children.</p>",
      "props": [
        {
          "name": "*children",
          "type": "Element",
          "def": null,
          "desc": "Content of the clickable region."
        },
        {
          "name": "render",
          "type": "Callable|None",
          "def": "None",
          "desc": "Optional state-aware renderer replacing the children."
        },
        {
          "name": "disabled",
          "type": "bool",
          "def": "False",
          "desc": "Disable interaction."
        },
        {
          "name": "**box_props",
          "type": "any",
          "def": null,
          "desc": "Any <code>Box</code> layout/border props applied to the region."
        }
      ],
      "outputs": [
        {
          "name": "on_click()",
          "type": "callback",
          "def": "None",
          "desc": "Fired on mouse press within the region."
        },
        {
          "name": "on_release()",
          "type": "callback",
          "def": "None",
          "desc": "Fired on mouse release."
        },
        {
          "name": "on_hover(hovering: bool)",
          "type": "callback",
          "def": "None",
          "desc": "Fired as the cursor enters/leaves the region."
        }
      ],
      "example": "import pyink_react as ink\n\nink.enable_mouse()\n\ndef App():\n    hot, set_hot = ink.use_state(False)\n    return ink.Clickable(\n        ink.Text('hover or click me', color='yellow' if hot else None),\n        on_hover=set_hot,\n        on_click=lambda: ink.use_app().exit(),\n        border_style='round', padding_x=1,\n    )\n\nink.render(App)"
    },
    {
      "id": "link",
      "name": "Link",
      "kind": "widget",
      "summary": "Hyperlinked text (OSC-8) for terminals that support it.",
      "sig": "Link(*children, url: str, color=None, underline=True, **text_props)",
      "desc": "<p><code>Link</code> renders its <b>children</b> as an OSC-8 terminal hyperlink pointing at <code>url</code>. In terminals that support hyperlinks the text becomes clickable; elsewhere it degrades to styled text. It accepts the usual <code>Text</code> styling via <code>**text_props</code>.</p>",
      "props": [
        {
          "name": "*children",
          "type": "str|Element",
          "def": null,
          "desc": "Link label content."
        },
        {
          "name": "url",
          "type": "str",
          "def": null,
          "desc": "Target URL for the hyperlink."
        },
        {
          "name": "color",
          "type": "str|None",
          "def": "None",
          "desc": "Link text color."
        },
        {
          "name": "underline",
          "type": "bool",
          "def": "True",
          "desc": "Underline the link text."
        },
        {
          "name": "**text_props",
          "type": "any",
          "def": null,
          "desc": "Any additional <code>Text</code> styling props."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "A hyperlinked text element."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Link(\n        'pyink-react on GitHub',\n        url='https://github.com/vadimdemedes/ink',\n        color='cyan',\n    )\n\nink.render(App)"
    },
    {
      "id": "tabs",
      "name": "Tabs",
      "kind": "widget",
      "summary": "Horizontal tab bar with optional content panels.",
      "sig": "Tabs(*, items: list, on_change=None, on_click=None, focus=True, use_tab_key=False, active_color='cyan', hover_color='yellow', separator='  ', show_content=True)",
      "desc": "<p><code>Tabs</code> renders a horizontal set of tabs from <code>items</code> (dicts with a label and optional content). Arrow keys switch tabs; set <code>use_tab_key=True</code> to also cycle with the Tab key.</p><p><code>on_change(item)</code> fires when the active tab changes and <code>on_click(item)</code> on a mouse click. When <code>show_content=True</code> the active tab's content is rendered below the bar.</p>",
      "props": [
        {
          "name": "items",
          "type": "list[dict]",
          "def": null,
          "desc": "Tab definitions, each with a label and optional content."
        },
        {
          "name": "focus",
          "type": "bool",
          "def": "True",
          "desc": "Whether the tab bar handles key input."
        },
        {
          "name": "use_tab_key",
          "type": "bool",
          "def": "False",
          "desc": "Also cycle tabs with the Tab key."
        },
        {
          "name": "active_color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Color of the active tab."
        },
        {
          "name": "hover_color",
          "type": "str",
          "def": "'yellow'",
          "desc": "Color of the hovered tab."
        },
        {
          "name": "separator",
          "type": "str",
          "def": "'  '",
          "desc": "String drawn between tabs."
        },
        {
          "name": "show_content",
          "type": "bool",
          "def": "True",
          "desc": "Render the active tab's content panel."
        }
      ],
      "outputs": [
        {
          "name": "on_change(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when the active tab changes."
        },
        {
          "name": "on_click(item: dict)",
          "type": "callback",
          "def": "None",
          "desc": "Fired when a tab is clicked."
        }
      ],
      "example": "import pyink_react as ink\n\nTABS = [\n    {'label': 'Home', 'content': ink.Text('welcome')},\n    {'label': 'About', 'content': ink.Text('v0.0.2')},\n]\n\ndef App():\n    return ink.Tabs(items=TABS, on_change=lambda it: None)\n\nink.render(App)"
    },
    {
      "id": "use_toast",
      "name": "use_toast",
      "kind": "overlay",
      "summary": "Show transient toast notifications over the UI.",
      "sig": "use_toast(*, position='bottom-right', gap=0) -> ToastHandle",
      "desc": "<p><code>use_toast</code> returns a handle for showing transient toast notifications that float over the UI and disappear after a delay. Call <code>handle.show(message, variant=..., duration=...)</code> to pop a toast.</p><p>Configure where toasts stack with <code>position</code> and the spacing between stacked toasts with <code>gap</code>.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "position",
          "type": "str",
          "def": "'bottom-right'",
          "desc": "Corner/edge where toasts appear, e.g. <code>bottom-right</code>, <code>top-left</code>."
        },
        {
          "name": "gap",
          "type": "int",
          "def": "0",
          "desc": "Vertical spacing between stacked toasts."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "ToastHandle",
          "def": null,
          "desc": "Handle for emitting toasts."
        },
        {
          "name": "handle.show(message, variant=, duration=)",
          "type": "method",
          "def": null,
          "desc": "Show a toast; <code>variant</code> is <code>info</code>/<code>success</code>/<code>warning</code>/<code>error</code>, <code>duration</code> is seconds."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    toast = ink.use_toast(position='top-right')\n\n    def on_key(ch, key):\n        if key.return_:\n            toast.show('Saved!', variant='success', duration=2.0)\n\n    ink.use_input(on_key)\n    return ink.Text('press enter to save')\n\nink.render(App)"
    },
    {
      "id": "use_dialog",
      "name": "use_dialog",
      "kind": "overlay",
      "summary": "Modal alert/confirm/prompt dialogs with callbacks.",
      "sig": "use_dialog() -> DialogHandle",
      "desc": "<p><code>use_dialog</code> returns a handle for modal dialogs. It offers <code>handle.alert(message, on_result=...)</code>, <code>handle.confirm(message, on_result=lambda ok: ...)</code> and <code>handle.prompt(message, on_result=lambda text: ...)</code>.</p><p>Dialogs are synchronous and callback-driven — there is nothing to await. The result is delivered to the <code>on_result</code> callback when the user responds.</p>",
      "propsTitle": "Arguments",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "DialogHandle",
          "def": null,
          "desc": "Handle for opening modal dialogs."
        },
        {
          "name": "handle.confirm(message, on_result)",
          "type": "method",
          "def": null,
          "desc": "Opens a yes/no dialog; calls <code>on_result(ok: bool)</code>."
        },
        {
          "name": "handle.prompt(message, on_result)",
          "type": "method",
          "def": null,
          "desc": "Opens a text prompt; calls <code>on_result(text: str)</code>."
        },
        {
          "name": "handle.alert(message, on_result=None)",
          "type": "method",
          "def": null,
          "desc": "Opens an acknowledge-only dialog."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    dialog = ink.use_dialog()\n    msg, set_msg = ink.use_state('')\n\n    def on_key(ch, key):\n        if ch == 'd':\n            dialog.confirm('Delete file?',\n                           on_result=lambda ok: set_msg('deleted' if ok else 'kept'))\n\n    ink.use_input(on_key)\n    return ink.Text(f'press d — {msg}')\n\nink.render(App)"
    },
    {
      "id": "use_command_palette",
      "name": "use_command_palette",
      "kind": "overlay",
      "summary": "Fuzzy command palette overlay (Ctrl+K style).",
      "sig": "use_command_palette(commands: list[dict], *, placeholder='Type a command...', title=None, color='cyan', width=48, max_rows=8, position='top', offset=(0, 2)) -> CommandPaletteHandle",
      "desc": "<p><code>use_command_palette</code> returns a handle for a fuzzy-searchable command overlay. Supply <code>commands</code> as dicts (label plus an action callback); call <code>handle.open()</code> to show the palette, type to filter, and press Enter to run the highlighted command.</p><p>Tune the appearance with <code>placeholder</code>, <code>title</code>, <code>color</code>, <code>width</code>, <code>max_rows</code>, <code>position</code> and <code>offset</code>.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "commands",
          "type": "list[dict]",
          "def": null,
          "desc": "Command definitions, each with a label and an action callback."
        },
        {
          "name": "placeholder",
          "type": "str",
          "def": "'Type a command...'",
          "desc": "Filter input hint."
        },
        {
          "name": "title",
          "type": "str|None",
          "def": "None",
          "desc": "Optional palette title."
        },
        {
          "name": "color",
          "type": "str",
          "def": "'cyan'",
          "desc": "Accent color."
        },
        {
          "name": "width",
          "type": "int",
          "def": "48",
          "desc": "Palette width."
        },
        {
          "name": "max_rows",
          "type": "int",
          "def": "8",
          "desc": "Max visible command rows."
        },
        {
          "name": "position",
          "type": "str",
          "def": "'top'",
          "desc": "Where the palette anchors."
        },
        {
          "name": "offset",
          "type": "tuple[int,int]",
          "def": "(0, 2)",
          "desc": "<code>(x, y)</code> offset from the anchor."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "CommandPaletteHandle",
          "def": null,
          "desc": "Handle for the palette overlay."
        },
        {
          "name": "handle.open()",
          "type": "method",
          "def": null,
          "desc": "Opens the palette for the user to search and run a command."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    app = ink.use_app()\n    commands = [\n        {'label': 'Quit', 'action': app.exit},\n        {'label': 'Say hi', 'action': lambda: None},\n    ]\n    palette = ink.use_command_palette(commands, title='Commands')\n\n    def on_key(ch, key):\n        if ch == 'k' and key.ctrl:\n            palette.open()\n\n    ink.use_input(on_key)\n    return ink.Text('press ctrl+k')\n\nink.render(App)"
    },
    {
      "id": "render",
      "name": "render",
      "kind": "entry",
      "summary": "Mount a component and run the interactive render loop.",
      "sig": "render(app, *, output=None, input=None, exit_on_ctrl_c=True, patch_console=True, **props) -> Instance",
      "desc": "<p><code>render</code> mounts a function component and starts the synchronous render loop, returning an <code>Instance</code>. The component receives any extra <code>**props</code> you pass.</p><p>The returned <code>Instance</code> has <code>.wait_until_exit()</code> to block until the app exits and <code>.unmount()</code> to tear it down. By default <code>Ctrl+C</code> quits (<code>exit_on_ctrl_c=True</code>) and console output is patched so stray <code>print</code> calls don't corrupt the live view.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "app",
          "type": "Callable",
          "def": null,
          "desc": "The root function component to mount."
        },
        {
          "name": "output",
          "type": "stream|None",
          "def": "None",
          "desc": "Output stream; defaults to stdout."
        },
        {
          "name": "input",
          "type": "stream|None",
          "def": "None",
          "desc": "Input stream; defaults to stdin."
        },
        {
          "name": "exit_on_ctrl_c",
          "type": "bool",
          "def": "True",
          "desc": "Quit the app when <code>Ctrl+C</code> is pressed."
        },
        {
          "name": "patch_console",
          "type": "bool",
          "def": "True",
          "desc": "Redirect <code>print</code>/console output so it does not corrupt the live view."
        },
        {
          "name": "**props",
          "type": "any",
          "def": null,
          "desc": "Extra props forwarded to the root component."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Instance",
          "def": null,
          "desc": "Running instance with <code>.wait_until_exit()</code> and <code>.unmount()</code>."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App(greeting='hi'):\n    return ink.Text(greeting, color='green')\n\ninstance = ink.render(App, greeting='hello world')\ninstance.wait_until_exit()"
    },
    {
      "id": "render_to_string",
      "name": "render_to_string",
      "kind": "entry",
      "summary": "Render a component once to a plain string (no loop).",
      "sig": "render_to_string(app, *, width=None, styled=False, **props) -> str",
      "desc": "<p><code>render_to_string</code> renders a component a single time and returns the result as a string, without starting the interactive loop. It is ideal for tests, snapshots, or emitting a one-shot frame to a log.</p><p>Set a fixed <code>width</code> to control wrapping and <code>styled=True</code> to include ANSI color codes (otherwise the output is plain text).</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "app",
          "type": "Callable",
          "def": null,
          "desc": "The component to render once."
        },
        {
          "name": "width",
          "type": "int|None",
          "def": "None",
          "desc": "Fixed render width in columns."
        },
        {
          "name": "styled",
          "type": "bool",
          "def": "False",
          "desc": "Include ANSI style codes when <code>True</code>."
        },
        {
          "name": "**props",
          "type": "any",
          "def": null,
          "desc": "Extra props forwarded to the component."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "str",
          "def": null,
          "desc": "The rendered frame as a string."
        }
      ],
      "example": "import pyink_react as ink\n\ndef App():\n    return ink.Box(ink.Text('snapshot', bold=True),\n                   border_style='round')\n\nout = ink.render_to_string(App, width=30)\nprint(out)"
    },
    {
      "id": "enable_mouse",
      "name": "enable_mouse",
      "kind": "entry",
      "summary": "Opt in to mouse event reporting before render.",
      "sig": "enable_mouse(enabled=True) -> None",
      "desc": "<p><code>enable_mouse</code> turns on terminal mouse reporting. Mouse support is <b>off by default</b>; call this before <code>render</code> to receive events in <code>use_mouse</code>, <code>Clickable</code>, <code>Button</code>, <code>Tabs</code> and <code>Table</code>. Pass <code>False</code> to disable it again.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "enabled",
          "type": "bool",
          "def": "True",
          "desc": "Enable (<code>True</code>) or disable (<code>False</code>) mouse reporting."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "None",
          "def": null,
          "desc": "Nothing; configures the next render."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import MOUSE_PRESS\n\nink.enable_mouse()\n\ndef App():\n    at, set_at = ink.use_state('')\n    ink.use_mouse(lambda ev: set_at(f'{ev.x},{ev.y}') if ev.action == MOUSE_PRESS else None)\n    return ink.Text(f'last click: {at}')\n\nink.render(App)"
    },
    {
      "id": "set_alternate_screen",
      "name": "set_alternate_screen",
      "kind": "entry",
      "summary": "Switch to the full-screen alternate buffer before render.",
      "sig": "set_alternate_screen(enabled=True) -> None",
      "desc": "<p><code>set_alternate_screen</code> switches rendering to the terminal's alternate screen buffer, giving your app the full screen and restoring the prior terminal contents on exit. By default pyink-react renders <b>inline</b>; call this before <code>render</code> to opt into full-screen mode. Pass <code>False</code> to return to inline rendering.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "enabled",
          "type": "bool",
          "def": "True",
          "desc": "Use the alternate (full-screen) buffer when <code>True</code>; inline when <code>False</code>."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "None",
          "def": null,
          "desc": "Nothing; configures the next render."
        }
      ],
      "example": "import pyink_react as ink\n\nink.set_alternate_screen()\n\ndef App():\n    cols, rows = ink.use_terminal_size()\n    return ink.Box(\n        ink.Text('full screen app'),\n        width=cols, height=rows, border_style='double',\n    )\n\nink.render(App)"
    },
    {
      "id": "get_screen_size",
      "name": "get_screen_size",
      "kind": "entry",
      "summary": "Terminal size, or the measured size of a tagged element.",
      "sig": "get_screen_size(element=None) -> Size | None",
      "desc": "<p><code>get_screen_size()</code> returns the live terminal size as a <code>Size(width, height)</code> namedtuple (columns x rows). It reads the size fresh, so a component that calls it reacts to a window resize.</p><p><code>get_screen_size(element)</code> returns the laid-out <code>Size(width, height)</code> of a tagged element (its full outer box, including border). Tag the element first with a stable zone id via <code>Box(...).with_props(_zone_id='my-box')</code>, then pass either that id string or the element object. Returns <code>None</code> before the first paint, or when the element has no zone id / is not found. The element form measures on demand, so no <code>use_box_metrics</code> hook is required.</p><p>The no-argument form also works outside a running render (a plain script), returning the terminal size directly.</p>",
      "propsTitle": "Arguments",
      "props": [
        {
          "name": "element",
          "type": "Element|str|None",
          "def": "None",
          "desc": "Omit for the terminal size; pass a tagged element or its <code>_zone_id</code> to measure that element."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Size|None",
          "def": null,
          "desc": "<code>Size(width, height)</code> in cells. <code>None</code> only in the element form when nothing with that id is drawn yet."
        }
      ],
      "example": "import pyink_react as ink\nfrom pyink_react import get_screen_size\n\ndef App():\n    cols, rows = ink.use_terminal_size()  # re-renders on resize\n    screen = get_screen_size()            # Size(cols, rows)\n    panel = get_screen_size('panel')      # Size of the tagged box, or None\n    label = f'{panel.width}x{panel.height}' if panel else '...'\n    return ink.Box(\n        ink.Box(ink.Text('measured'), border_style='round')\n           .with_props(_zone_id='panel'),\n        ink.Text(f'screen {screen.width}x{screen.height}  panel {label}'),\n        flex_direction='column',\n    )\n\nink.render(App)"
    },
    {
      "id": "use_theme",
      "name": "use_theme",
      "kind": "hook",
      "summary": "Read the active Theme inside a component.",
      "sig": "use_theme() -> Theme",
      "desc": "<p><code>use_theme()</code> returns the <code>Theme</code> in effect right now: whatever was passed to <code>render(App, theme=...)</code> for the running app, or the global fallback (<code>ink.DEFAULT</code>, unless changed with <code>ink.set_theme(...)</code>) when no theme was given.</p><p>Unlike most hooks it is also safe to call outside a live render, so themed widgets keep working under <code>render_to_string</code>.</p><p>Built-in widgets (Button, Tabs, Collapsible, Dialog, Badge, Alert, StatusMessage, Toast and Spinner) already resolve their colors from the active theme; use this hook to colour your own components the same way.</p>",
      "props": [],
      "outputs": [
        {
          "name": "return",
          "type": "Theme",
          "def": null,
          "desc": "The active theme (its <code>primary/success/warning/danger/info/muted</code> colors and <code>border_style</code>)."
        }
      ],
      "example": "import pyink_react as ink\n\ndef Banner():\n    theme = ink.use_theme()\n    return ink.Text('Hello', color=theme.primary, bold=True)\n\nink.render(Banner, theme=ink.HIGH_CONTRAST)"
    },
    {
      "id": "theme",
      "name": "Theme",
      "kind": "concept",
      "summary": "A small global palette that re-skins every themed widget at once.",
      "sig": "Theme(name='default', primary='cyan', success='green', warning='yellow', danger='red', info='magenta', muted='bright_black', border_style='round')",
      "desc": "<p>A <code>Theme</code> is an immutable set of <b>semantic</b> colors plus a default <code>border_style</code>. Built-in widgets resolve their colors from the active theme at render time, so one setting re-skins the whole app without touching any widget. Button, Tabs, Collapsible and Dialog follow the theme's <code>primary</code>/<code>muted</code> accents; the status-variant widgets (Badge, Alert, StatusMessage, Toast) map their <code>variant=</code> (<code>info</code>/<code>success</code>/<code>warning</code>/<code>error</code>) onto the theme's semantic roles; and Spinner defaults to the theme's <code>primary</code> color.</p><p>Apply a theme globally by passing it to <code>render</code>: <code>ink.render(App, theme=ink.MONO)</code>. Read it inside a component with <code>ink.use_theme()</code>. Three themes ship built in: <code>ink.DEFAULT</code> (the original colors), <code>ink.MONO</code> (grayscale) and <code>ink.HIGH_CONTRAST</code> (bold, saturated with a double border).</p><p>Make your own by copying one with overrides: <code>ink.DEFAULT.with_(primary='blue', border_style='double')</code>. Themes are fully backward compatible — any color you pass explicitly on a widget still wins over the theme. <code>ink.set_theme(t)</code> sets a process-wide fallback used when no <code>theme=</code> is given (handy for <code>render_to_string</code> or live theme switching).</p>",
      "props": [
        {
          "name": "name",
          "type": "str",
          "def": "'default'",
          "desc": "Label for the theme (shown by tooling; not rendered)."
        },
        {
          "name": "primary",
          "type": "str",
          "def": "'cyan'",
          "desc": "Focus rings, highlights, active tabs, dialog accents."
        },
        {
          "name": "success",
          "type": "str",
          "def": "'green'",
          "desc": "Confirmed/pressed states, success badges."
        },
        {
          "name": "warning",
          "type": "str",
          "def": "'yellow'",
          "desc": "Hover states and warnings."
        },
        {
          "name": "danger",
          "type": "str",
          "def": "'red'",
          "desc": "Errors and destructive actions."
        },
        {
          "name": "info",
          "type": "str",
          "def": "'magenta'",
          "desc": "Informational accents."
        },
        {
          "name": "muted",
          "type": "str",
          "def": "'bright_black'",
          "desc": "Dim text, inactive tab labels, carets, separators."
        },
        {
          "name": "border_style",
          "type": "str",
          "def": "'round'",
          "desc": "Default box border for themed widgets."
        }
      ],
      "outputs": [
        {
          "name": "with_",
          "type": "Theme",
          "def": null,
          "desc": "<code>theme.with_(**overrides)</code> returns a copy with some fields replaced."
        }
      ],
      "example": "import pyink_react as ink\n\n# Built-ins:\nink.render(App, theme=ink.MONO)\n\n# Custom theme by copy:\nMY = ink.DEFAULT.with_(primary='blue', border_style='double')\nink.render(App, theme=MY)\n\n# Process-wide fallback (no theme= needed):\nink.set_theme(ink.HIGH_CONTRAST)"
    },
    {
      "id": "error_boundary",
      "name": "ErrorBoundary",
      "kind": "component",
      "summary": "Render children, but show a fallback if they raise during render.",
      "sig": "ErrorBoundary(*children, fallback=None, on_error=None) -> Element",
      "desc": "<p><code>ErrorBoundary</code> wraps a subtree and catches any exception raised while <b>rendering</b> it, showing <code>fallback</code> instead of letting the whole app crash. Siblings outside the boundary keep rendering, so a bug in one component does not take down the rest of your UI.</p><p><code>fallback</code> may be an element or component, a plain string, or a callable <code>fallback(error)</code> that returns what to render; if omitted, a default one-line red error message is shown. <code>on_error(error)</code> is called once on each failing render (useful for logging) and runs <i>during</i> that render, so keep it a pure side effect and do not call a state setter from it.</p><p>The boundary re-evaluates every render: once a later render no longer raises (e.g. after you fix the underlying state), it recovers automatically and shows the real children again. It catches render-time errors only; exceptions thrown later from event handlers, effects or timers are not caught here.</p>",
      "props": [
        {
          "name": "*children",
          "type": "Child",
          "def": null,
          "desc": "The protected subtree (components/elements) to render."
        },
        {
          "name": "fallback",
          "type": "Element | Callable | str | None",
          "def": "None",
          "desc": "What to show on error: an element/component, a string, or <code>fallback(error)</code>. Defaults to a red error line."
        },
        {
          "name": "on_error",
          "type": "Callable[[BaseException], None] | None",
          "def": "None",
          "desc": "Called once per failing render with the exception. Runs during render; must not raise or set state."
        }
      ],
      "outputs": [
        {
          "name": "return",
          "type": "Element",
          "def": null,
          "desc": "An element that renders the children, or the fallback on error."
        }
      ],
      "example": "import pyink_react as ink\n\ndef Risky():\n    raise RuntimeError('boom')\n\ndef App():\n    return ink.Box(\n        ink.Text('header'),\n        ink.ErrorBoundary(Risky, fallback=lambda e: ink.Text(f'caught: {e}', color='red')),\n        ink.Text('footer'),\n        flex_direction='column',\n    )\n\nink.render(App).wait_until_exit()"
    }
  ]
};
