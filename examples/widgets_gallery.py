"""Widgets gallery: every pyink-react widget on one screen.

A living showcase — add a new section here whenever a widget lands. The top is
a Tabs strip; each tab shows one widget family with live interaction.

    python examples/widgets_gallery.py

Controls:
    Left / Right    switch tabs
    Up / Down       move the highlight in the Select tab
    (typing)        edit the field in the TextInput tab
    Backspace       delete in the TextInput tab
    q / Ctrl+C      quit

Tabs:
    Text      TextInput (masked and plain), live echo of what you type
    List      Select — arrow through options, Enter to pick
    Progress  ProgressBar + Spinner, animated
    Button    focusable + clickable Buttons (Tab/Enter/Space or mouse)
    Overlays  Toast, Dialog, and a slash-command palette (all click/key driven)
    Data      Table, ScrollView, FilteredSelect, TextArea
    Style     Badge, StatusMessage, Alert, Divider, BigText, Gradient
    Markdown  Markdown — headings, inline styles, syntax-highlighted code
    About     static Text / Box styling
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import (
    Alert,
    Badge,
    BigText,
    Box,
    Button,
    Clickable,
    ConfirmInput,
    Divider,
    FilteredSelect,
    Gradient,
    Link,
    Markdown,
    MultiSelect,
    PasswordInput,
    ProgressBar,
    ScrollView,
    Select,
    Spinner,
    StatusMessage,
    Table,
    Tabs,
    Text,
    TextArea,
    TextInput,
    enable_mouse,
    use_app,
    use_command_palette,
    use_dialog,
    use_effect,
    use_state,
    use_toast,
)


# --- individual widget panels (each its own component => own hook state) -----

def TextPanel():
    name, set_name = use_state("")
    secret, set_secret = use_state("")
    return Box(
        Text("TextInput", bold=True, color="cyan"),
        Box(Text("name    "), TextInput(value=name, on_change=set_name,
                                        placeholder="type your name"),
            flex_direction="row"),
        Box(Text("secret  "), PasswordInput(value=secret, on_change=set_secret,
                                            placeholder="hidden"),
            flex_direction="row"),
        Text(f"you typed: {name!r}  (secret has {len(secret)} chars)",
             dim_color=True),
        flex_direction="column",
        gap=0,
    )


def ListPanel():
    picked, set_picked = use_state(None)
    return Box(
        Text("Select", bold=True, color="cyan"),
        Select(
            items=[
                {"label": "Red", "value": "red"},
                {"label": "Green", "value": "green"},
                {"label": "Blue", "value": "blue"},
            ],
            on_select=lambda it: set_picked(it["value"]),
        ),
        Text(f"picked: {picked}" if picked else "Up/Down to move, Enter to pick",
             dim_color=True),
        flex_direction="column",
        gap=0,
    )


def ProgressPanel():
    pct, set_pct = use_state(0.0)

    def tick():
        handle = ink.set_interval(
            lambda: set_pct(lambda p: 0.0 if p >= 1.0 else round(p + 0.05, 2)), 0.2
        )
        return lambda: ink.clear_interval(handle)

    use_effect(tick, [])
    return Box(
        Text("ProgressBar + Spinner", bold=True, color="cyan"),
        Box(ProgressBar(value=pct, width=30, color="green"),
            Text(f" {int(pct * 100):3d}%"),
            flex_direction="row"),
        Box(Spinner(type="dots", color="magenta"), Text(" working..."),
            flex_direction="row"),
        Box(Spinner(type="line"), Text(" line style"), flex_direction="row"),
        flex_direction="column",
        gap=0,
    )


def AboutPanel():
    return Box(
        Text("pyink-react widgets", bold=True, color="cyan"),
        Text("TextInput · PasswordInput · Select · MultiSelect · ConfirmInput"),
        Text("Link · Spinner · ProgressBar · Tabs · Button · Markdown"),
        Text("React-for-CLIs in Python — rich only, no Yoga, no curses.",
             dim_color=True),
        flex_direction="column",
        gap=0,
    )


def ButtonPanel():
    count, set_count = use_state(0)
    last, set_last = use_state("none")

    def make(name, fn):
        def handler():
            set_last(name)
            fn()
        return handler

    return Box(
        Text("Button", bold=True, color="cyan"),
        Box(
            Button(label="+1", on_click=make("+1", lambda: set_count(lambda c: c + 1)),
                   auto_focus=True),
            Button(label="-1", on_click=make("-1", lambda: set_count(lambda c: c - 1))),
            Button(label="Reset", on_click=make("Reset", lambda: set_count(0))),
            gap=2,
        ),
        Text(f"count: {count}   last: {last}", dim_color=True),
        Text("Tab to move focus · Enter/Space or click to activate",
             dim_color=True),
        Text(""),
        Text("Clickable — wrap anything, give it on_click:", dim_color=True),
        Clickable(
            render=lambda hovered: Text(
                "  ✦ click this plain row  ",
                color="black" if hovered else "magenta",
                background_color="magenta" if hovered else None,
            ),
            on_click=make("Clickable", lambda: None),
        ),
        flex_direction="column",
        gap=0,
    )


# --- the gallery shell -------------------------------------------------------

def ChoicePanel():
    chosen, set_chosen = use_state([])
    confirmed, set_confirmed = use_state(None)
    return Box(
        Text("MultiSelect + ConfirmInput", bold=True, color="cyan"),
        Text("MultiSelect (Space toggles, Enter submits):", dim_color=True),
        MultiSelect(
            items=[
                {"label": "Python", "value": "py"},
                {"label": "Rust", "value": "rs"},
                {"label": "Go", "value": "go"},
                {"label": "TypeScript", "value": "ts"},
            ],
            defaults=["py"],
            on_submit=lambda items: set_chosen([it["value"] for it in items]),
        ),
        Text(f"submitted: {chosen}" if chosen else "pick some, then Enter",
             dim_color=True),
        Text(""),
        Text("ConfirmInput (press y or n):", dim_color=True),
        ConfirmInput(label="Ship it?", default=True, on_submit=set_confirmed),
        Text(f"answer: {confirmed}" if confirmed is not None else "awaiting y/n",
             dim_color=True),
        flex_direction="column",
        gap=0,
    )


def LinkPanel():
    return Box(
        Text("Link (OSC 8 hyperlink)", bold=True, color="cyan"),
        Box(
            Text("docs: "),
            Link("hermes-agent.nousresearch.com",
                 url="https://hermes-agent.nousresearch.com/docs",
                 color="blue"),
            flex_direction="row",
        ),
        Box(
            Text("repo: "),
            Link(url="https://github.com", color="blue"),
            flex_direction="row",
        ),
        Text("Ctrl/Cmd-click the link if your terminal supports OSC 8.",
             dim_color=True),
        Text("(In terminals without support it shows as plain underlined text.)",
             dim_color=True),
        flex_direction="column",
        gap=0,
    )


def OverlaysPanel():
    toast = use_toast(position="bottom-right")
    dialog = use_dialog()
    log, set_log = use_state("ready")
    tick, set_tick = use_state(0)
    variants = ["info", "success", "warning", "error"]

    palette = use_command_palette(
        [
            {"title": "Toast: success", "action": lambda: toast.show("Done", variant="success")},
            {"title": "Toast: error", "action": lambda: toast.show("Boom", variant="error")},
            {"title": "Confirm delete", "action": lambda: ask()},
            {"title": "Clear log", "action": lambda: set_log("")},
        ],
        title="Commands",
    )

    def ask():
        dialog.confirm(
            "Delete config.yaml?\nThis cannot be undone.",
            title="Confirm", ok_label="Delete", color="red",
            on_result=lambda ok: set_log("deleted" if ok else "cancelled"),
        )

    def toast_click():
        v = variants[tick % len(variants)]
        set_tick(tick + 1)
        toast.show(f"{v} toast #{tick + 1}", variant=v, title=v.title())

    def clk(label, color, fn):
        return Clickable(
            render=lambda hovered, label=label, color=color: Text(
                f"  {label}  ",
                color="black" if hovered else color,
                background_color=color if hovered else None,
            ),
            on_click=fn,
        )

    return Box(
        Text("Overlays — Toast · Dialog · Command palette", bold=True, color="cyan"),
        Box(
            clk("Toast", "cyan", toast_click),
            clk("Confirm", "red", ask),
            clk("Alert", "green",
                lambda: dialog.alert("Saved successfully.", title="Info",
                                     on_result=lambda _: set_log("ack"))),
            clk("Palette /", "magenta", lambda: palette.open()),
            flex_direction="row", gap=2,
        ),
        Text(f"log: {log}", dim_color=True),
        Text("Click a button above (or press / for the palette). Overlays float "
             "over the whole gallery.", dim_color=True),
        flex_direction="column",
        gap=0,
    )


def DataPanel():
    rows = [
        {"name": "Ada", "role": "Engineer", "commits": 128},
        {"name": "Linus", "role": "Maintainer", "commits": 9999},
        {"name": "Bo", "role": "Intern", "commits": 3},
    ]
    note, set_note = use_state("")
    cities = [
        {"label": "New York", "value": "ny"},
        {"label": "Newark", "value": "nk"},
        {"label": "Boston", "value": "bo"},
        {"label": "Chicago", "value": "ch"},
        {"label": "Charlotte", "value": "cl"},
    ]
    picked, set_picked = use_state(None)
    return Box(
        Text("Table · ScrollView · FilteredSelect · TextArea",
             bold=True, color="cyan"),
        Table(
            data=rows,
            columns=[
                {"key": "name", "header": "Name"},
                {"key": "role", "header": "Role"},
                {"key": "commits", "header": "Commits", "align": "right"},
            ],
        ),
        Text(""),
        Box(
            Box(
                Text("ScrollView (wheel or drag the scrollbar):", dim_color=True),
                ScrollView(lines=[f"log line {i:03d}" for i in range(60)],
                           height=5, focus=False),
                flex_direction="column",
            ),
            Box(
                Text("FilteredSelect (type to filter):", dim_color=True),
                FilteredSelect(items=cities, max_visible=4,
                               on_select=lambda it: set_picked(it["label"])),
                Text(f"picked: {picked}" if picked else "", dim_color=True),
                flex_direction="column",
            ),
            flex_direction="row", gap=4,
        ),
        Text(""),
        Text("TextArea (Enter = newline, Ctrl+D = submit):", dim_color=True),
        TextArea(value=note, on_change=set_note, rows=3,
                 placeholder="multi\\nline\\ntext", focus=False),
        flex_direction="column",
        gap=0,
    )


def StylePanel():
    return Box(
        Text("Badge · StatusMessage · Alert · Divider · BigText · Gradient",
             bold=True, color="cyan"),
        Box(
            Badge("NEW", color="green"),
            Text(" "),
            Badge("3", color="red"),
            Text(" "),
            Badge("beta", variant="warning"),
            flex_direction="row",
        ),
        StatusMessage("Build passed", variant="success"),
        StatusMessage("2 warnings", variant="warning"),
        Divider(title="Alert", width=46),
        Alert("Changes saved to disk.", variant="success", title="Success"),
        Divider(title="Banner", width=46),
        Gradient("pyink", colors=["#ff0080", "#7928ca", "#2afadf"]),
        BigText("CLI", color="cyan"),
        flex_direction="column",
        gap=0,
    )


def MarkdownPanel():
    doc = (
        "# Markdown widget\n"
        "\n"
        "Renders **bold**, *italic*, and `inline code`, plus lists,\n"
        "blockquotes, rules, and syntax-highlighted code blocks.\n"
        "\n"
        "- Pure function component\n"
        "- Degrades to plain text when highlighting is off\n"
        "\n"
        "```python\n"
        "def App():\n"
        "    return ink.Markdown(SOURCE, width=50)\n"
        "\n"
        "ink.render(App)\n"
        "```\n"
        "\n"
        "```json\n"
        '{ "name": "pyink-react", "version": "0.0.2" }\n'
        "```\n"
        "\n"
        "> Code blocks tagged with a language are highlighted.\n"
    )
    return Box(
        Text("Markdown — headings, inline styles, highlighted code",
             bold=True, color="cyan"),
        Markdown(doc, width=50),
        flex_direction="column",
        gap=0,
    )


def App():
    app = use_app()

    return Box(
        Text("Widgets gallery", bold=True),
        Tabs(
            items=[
                {"label": "Text", "content": TextPanel},
                {"label": "List", "content": ListPanel},
                {"label": "Choice", "content": ChoicePanel},
                {"label": "Progress", "content": ProgressPanel},
                {"label": "Button", "content": ButtonPanel},
                {"label": "Overlays", "content": OverlaysPanel},
                {"label": "Data", "content": DataPanel},
                {"label": "Style", "content": StylePanel},
                {"label": "Markdown", "content": MarkdownPanel},
                {"label": "Link", "content": LinkPanel},
                {"label": "About", "content": AboutPanel},
            ],
        ),
        QuitHint(app),
        flex_direction="column",
        gap=1,
        border_style="round",
        padding=1,
    )


def QuitHint(app):
    from pyink_react import use_input

    def handle(inp, key):
        if inp in ("q", "Q"):
            app.exit()

    use_input(handle)
    return Text("Left/Right or click to switch tabs · q to quit", dim_color=True)


if __name__ == "__main__":
    enable_mouse()           # the Button tab reacts to clicks
    instance = ink.render(App)
    instance.wait_until_exit()
    print("Bye.")
