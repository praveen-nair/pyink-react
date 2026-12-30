# History

Change history for `pyink-react`, a Python port of [Ink](https://github.com/vadimdemedes/ink)
(React for interactive command-line apps). The API mirrors Ink, so this log stays
brief and records what each release adds rather than restating Ink's model.

## 0.0.2

- ErrorBoundary: wrap a subtree in `ErrorBoundary(*children, fallback=...,
  on_error=...)` and an exception raised while rendering it shows the fallback
  instead of crashing the whole app. The fallback may be an element, a string,
  or a `fallback(error)` callable; `on_error(error)` runs once per failing
  render for logging. Siblings outside the boundary keep rendering, and the
  boundary recovers automatically once a later render no longer raises.
- Themes: a small global `Theme` (semantic palette — `primary`, `success`,
  `warning`, `danger`, `info`, `muted` plus a default `border_style`) that
  re-skins every themed widget at once. Apply it with
  `ink.render(App, theme=ink.MONO)` or read it in a component with the new
  `use_theme()` hook; three built-ins ship (`DEFAULT`, `MONO`,
  `HIGH_CONTRAST`), and `theme.with_(**overrides)` copies one. `set_theme()`
  sets a process-wide fallback (used by `render_to_string` and for live
  switching). Button, Tabs, Collapsible and Dialog now default their colors
  to the active theme; the status-variant widgets (Badge, Alert,
  StatusMessage, Toast) map their `variant=` onto the theme's semantic roles,
  and Spinner defaults to the theme's primary color. Any color passed
  explicitly on a widget still wins, so existing code is unaffected. A render loop now also releases its
  thread-local reference on unmount, so `use_theme()`/`current_loop()` no
  longer point at a dead loop after an app exits.
- Overlays: a `modal=True` overlay now makes the parent (base) tree fully
  inactive — the base tree's keyboard AND mouse handlers are suppressed while
  the overlay is open, so background widgets can be neither typed into nor
  clicked (previously a modal blocked only the keyboard, so background clicks
  still leaked through). `inert_parent=True` is accepted as a synonym.
- `Grid` widget: flow children into a fixed number of columns, wrapping to a
  new row every `columns` items (left-to-right, top-to-bottom) and padding the
  last row so columns stay aligned. `column_gap`/`row_gap` (or a single `gap`)
  space the cells; `cell_width=N` fixes each cell's width so columns line up
  across rows. Presentational, built on Box (no new dependencies).
- `Collapsible` widget: an accordion of expand/collapse sections. Each section
  has a clickable caret title (▾/▸) and a body shown only while open; Up/Down
  move a highlight between titles and Enter/Space toggle the highlighted one.
  A section body may be a zero-arg callable, built only while open (lazy).
  `accordion=True` keeps at most one section open at a time, and `on_toggle`
  fires on open/close. Built on Box/Text and the existing hooks (no new
  dependencies); degrades to a static view honouring each initial `expanded`.
- `Image` widget: render a 2D RGB pixel grid in the terminal with half-block
  (`▀`) cells, stacking two image rows per text row (upper pixel = truecolor
  foreground, lower pixel = background) for 2x vertical resolution. No file
  decoding and no new dependencies (the "rich only" rule) — the caller brings
  pixels as rows of `(r, g, b)` triples (a pixel may be `None` for a blank
  half), decoded however they like (e.g. Pillow). Optional `width`/`height`
  nearest-neighbor resize. Presentational (no hooks).
- `Sparkline` and `BarChart` widgets: tiny terminal charts with no new
  dependencies. `Sparkline(data)` draws a one-line trend from a list of numbers
  using the eight Unicode block ticks (one glyph per value), with an optional
  pinned `min_value`/`max_value` scale. `BarChart(data)` draws one horizontal
  labeled bar per value, scaled to the largest, using fractional end-blocks for
  sub-cell precision; items are `{"label","value"}` dicts (optional per-item
  `color`), `(label, value)` tuples, or bare numbers, with `width`, `max_value`,
  `show_values`, and a `value_format` callback. Both are presentational (no
  hooks), so they render identically live or under `render_to_string`.
- `CodeDiff` widget: a colored unified-diff view in the style of `git diff` —
  added lines green (`+`), removed red (`-`), context dim, `@@` hunk headers
  cyan. Pass `before`/`after` to compute the diff (via stdlib `difflib`, with a
  `context` size and file labels) or a ready-made `diff` string to render
  verbatim. `line_numbers=True` adds an old/new gutter, `border=True` frames it,
  and identical or empty input shows a dim `(no changes)` row. Presentational
  (no hooks), so it renders identically live or under `render_to_string`.
- `KeyHint` widget: a compact keyboard-shortcut hint bar, the help footer many
  TUIs pin to the bottom of the screen. Pass a list of hints, each a
  `(keys, label)` tuple, a `{"keys","label"}` dict, or a bare key string; keys
  are drawn verbatim as styled caps followed by dim labels. Row layout joins
  them with a separator, `direction="column"` stacks one per line, and
  `key_background=None` gives plain caps. Purely presentational (no hooks), so
  it renders identically live or under `render_to_string`.
- `Table` upgrades (all opt-in, so existing tables are unchanged): set
  `sortable=True` (or `sortable` on a column) to make headers clickable and
  cycle ascending/descending/off with a ▲/▼ glyph; `selectable=True` adds a
  keyboard-navigable highlighted row (Up/Down, Home/End, PageUp/PageDown) that
  fires `on_select(row, row_index)` on Enter or Space and `on_highlight` as it
  moves; `page_size=N` windows the rows with a `Page i/j` footer. Sorting is
  display-only (the `data` list is never mutated) and every callback's
  `row_index` is the original data index, not the on-screen position.
- `CodeBlock` widget: a standalone syntax-highlighted code block. Pass source
  plus a Pygments `language` tag to colorize it (`python`, `json`, `bash`, …),
  with optional `line_numbers` and an optional `border`. It shares its
  highlighter with `Markdown` (factored into `widgets/_highlight.py`) and
  degrades to plain dim text when the language is unknown, highlighting is off,
  or the renderer is in plain/snapshot mode.
- `GroupedSelect` widget: a single-choice list with section headers. `groups`
  is a list of `{"title", "items"}` mappings (items are `{"label","value"}`
  dicts or strings); each group draws a dim, non-selectable header followed by
  its indented items. Up/Down navigation moves only over the items and skips the
  headers, wrapping across group boundaries; Enter fires `on_select(item)`.
  Mouse clicks (opt-in) select an item (headers are inert), and it degrades to a
  static list under `render_to_string`.
- `Tree` widget: a navigable, collapsible hierarchy view (file trees, JSON
  outlines, nested menus). Nodes are mappings with a `label`, optional `value`,
  optional `children`, and an optional initial `expanded` flag (plain strings
  are leaves). Up/Down move the highlight, Right expands or descends, Left
  collapses or steps to the parent, Enter toggles a branch and fires
  `on_select(value)`; `on_highlight` and `on_toggle` cover the other
  transitions. The widget owns expand/collapse and highlight state, and degrades
  to a static tree (honouring initial `expanded`) under `render_to_string`.
- `Form` widget: a one-field-at-a-time prompt wizard that composes the existing
  input widgets. Each field is a mapping with a `name`, `type` (`text`,
  `password`, `select`, `confirm`) and `label`, plus type extras (`placeholder`,
  `validate`, `items`, `default`). Answered fields collapse to a dim `✔ label:
  value` summary, the active field shows a live input, and later fields show a
  dim label; `on_submit(answers)` fires once with a `{name: value}` dict when the
  last field is accepted. Every field's input stays mounted at a fixed position
  with focus gated on the active step, so only the active field consumes keys.
- `TaskList` widget: a vertical list of steps, each showing its run status
  (pending, running, success, error, skipped) with a status glyph and an
  optional dim note, plus optional nested sub-tasks and a trailing summary
  count. A running step shows a live spinner under `render` and a static marker
  under `render_to_string`. This is the npm/CI-runner progress pattern that Ink
  leaves to community packages; here it is built from `Box`, `Text`, and the
  existing `Spinner`.
- `Markdown` widget: parses a Markdown string into styled, flex-laid-out elements
  (headings, paragraphs with inline bold/italic/code, lists, blockquotes, rules,
  and fenced code blocks). Language-tagged code blocks (```` ```python ````,
  ```` ```json ````, anything Pygments supports) are syntax-highlighted via
  rich/Pygments and degrade gracefully to plain text when highlighting is
  unavailable or turned off.
- Layout fix: text is now measured and padded by its visible width, so elements
  carrying pre-styled ANSI (such as highlighted code rows) no longer inflate the
  surrounding box.

## 0.0.1

Base version. The full framework ported from Ink:

- Core model: synchronous, callback-driven function components; `Box` (Flexbox
  layout) and `Text`; `render` / `render_to_string` entry points.
- Hooks: `use_state`, `use_effect`, `use_input`, `use_mouse`, `use_focus`,
  `use_app`, terminal size/stdout, overlays, and more.
- Widgets: input (`TextInput`, `TextArea`, `PasswordInput`, `ConfirmInput`,
  `Select`, `FilteredSelect`, `MultiSelect`), display (`Spinner`, `ProgressBar`,
  `Badge`, `StatusMessage`, `Alert`, `Divider`, `Line`, `BigText`, `Gradient`,
  `Table`, `ScrollView`), interaction (`Button`, `Clickable`, `Link`, `Tabs`),
  and overlays (toast, dialog, command palette).
- Mouse support (opt-in via `enable_mouse`) and inline/alternate screen modes.
