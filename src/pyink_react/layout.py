"""The M0 layout engine: turn an Element tree into a grid of character cells.

This is a deliberately small, pure-Python Flexbox subset, enough for the M0
milestone (static Text and Box laid out to a string). It is not Yoga. It
handles row/column direction, gap, padding, margin, fixed and auto sizing,
borders, and the common justify_content / align_items values. flex_grow,
wrapping and percentage sizes are approximated or deferred to later milestones.

The engine returns a :class:`Surface`: a rectangular block of lines, with its
own measured width and height. ``render_to_string`` stringifies the root
surface; the live renderer will diff successive surfaces.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .borders import get_border
from .element import Child, Element
from .spacing import Edges, margin_edges, padding_edges
from .style import strip_ansi, style_segment, visible_width
from .text_layout import wrap_text


@dataclass
class Surface:
    """A rectangular block of already-styled text lines."""

    lines: list[str] = field(default_factory=list)
    width: int = 0
    height: int = 0

    @classmethod
    def empty(cls) -> "Surface":
        return cls([], 0, 0)

    def to_string(self) -> str:
        return "\n".join(self.lines)


def _flatten_children(children: tuple[Child, ...]) -> list[Element | str]:
    """Drop None, coerce numbers to strings, invoke bare component callables."""
    out: list[Element | str] = []
    for child in children:
        if child is None or child is False:
            continue
        if isinstance(child, Element):
            out.append(child)
        elif isinstance(child, (str, int, float)):
            out.append(str(child))
        elif callable(child):
            result = child()
            if isinstance(result, Element):
                out.append(result)
            elif result is not None:
                out.append(str(result))
        else:  # pragma: no cover - defensive
            out.append(str(child))
    return out


# --------------------------------------------------------------------------
# Text
# --------------------------------------------------------------------------

# A styled run of text: the literal characters plus the style props that apply.
@dataclass
class _Segment:
    text: str
    props: dict


def _merge_props(parent: dict, child: dict) -> dict:
    """Inherit the parent's style, letting the child override set keys.

    Mirrors Ink: a nested <Text bold> inside a <Text color="green"> is both
    green and bold, and an explicit child value wins over the parent's.
    """
    merged = dict(parent)
    for k, v in child.items():
        # Treat falsy style values as "not set" so they do not clobber an
        # inherited truthy value; an explicit color/background always applies.
        if k in ("color", "background_color"):
            if v is not None:
                merged[k] = v
        elif v:
            merged[k] = v
    return merged


def _collect_segments(el: Element, parent_props: dict) -> list[_Segment]:
    """Flatten a Text tree into styled segments, preserving per-child styles."""
    props = _merge_props(parent_props, el.props)
    segments: list[_Segment] = []
    for child in _flatten_children(el.children):
        if isinstance(child, str):
            segments.append(_Segment(child, props))
        elif isinstance(child, Element) and child.kind == "text":
            segments.extend(_collect_segments(child, props))
        elif isinstance(child, Element) and child.kind == "newline":
            segments.append(_Segment("\n" * int(child.props.get("count", 1)), props))
        elif isinstance(child, Element):
            segments.append(_Segment(layout(child).to_string(), props))
    return segments


def _layout_text(el: Element, available_width: int | None) -> Surface:
    segments = _collect_segments(el, {})

    # Fast path: a single style (0 or 1 effective segment / all same props) can
    # wrap and pad as one string, which also preserves multi-line wrapping.
    single_style = len(segments) <= 1 or _segments_share_style(segments)
    has_newline = any("\n" in s.text for s in segments)

    if single_style or has_newline:
        raw = "".join(s.text for s in segments)
        wrap_mode = el.props.get("wrap", "wrap")
        lines = wrap_text(raw, available_width, wrap_mode)
        # Measure by VISIBLE width: a line may carry pre-styled ANSI (e.g. a
        # syntax-highlighted code row passed through verbatim), and the escape
        # bytes must not count as columns. For plain text visible_width == len,
        # so this is byte-identical to the old behaviour for the common case.
        width = max((visible_width(line) for line in lines), default=0)
        base_props = segments[0].props if segments else el.props
        styled = [
            style_segment(_pad_line(line, visible_width(line), width, "flex-start"), base_props)
            for line in lines
        ]
        return Surface(styled, width, len(styled))

    # Multiple styles on a single line: style each segment independently, then
    # pad the whole line to its visible width so the parent layout aligns it.
    plain = "".join(s.text for s in segments)
    width = visible_width(plain)
    styled_line = "".join(style_segment(s.text, s.props) for s in segments)
    return Surface([styled_line], width, 1)


def _segments_share_style(segments: list[_Segment]) -> bool:
    """True when every segment carries the same effective style dict."""
    if not segments:
        return True
    first = segments[0].props
    keys = ("color", "background_color", "bold", "italic", "underline",
            "strikethrough", "inverse", "dim_color")
    for s in segments[1:]:
        if any(s.props.get(k) != first.get(k) for k in keys):
            return False
    return True


# --------------------------------------------------------------------------
# Box
# --------------------------------------------------------------------------

def _pad_line(content: str, visible_len: int, target: int, align: str) -> str:
    """Pad a styled line to ``target`` visible columns, honouring alignment."""
    deficit = max(0, target - visible_len)
    if align == "flex-end":
        return " " * deficit + content
    if align == "center":
        left = deficit // 2
        return " " * left + content + " " * (deficit - left)
    return content + " " * deficit  # flex-start / stretch


def _stack(
    surfaces: list[Surface],
    direction: str,
    gap: int,
    align: str,
    cross_target: int | None = None,
) -> Surface:
    """Combine child surfaces along the main axis.

    ``cross_target`` is the box's fixed content extent on the CROSS axis (the
    column width for a column, unused for a row), if the box declared one. When
    ``align`` is "stretch" it is the width children are padded to, so children
    fill the box (Ink's default cross-axis behaviour). Without it, stretch falls
    back to the widest sibling.
    """
    surfaces = [s for s in surfaces if s.width or s.height or s.lines]
    if not surfaces:
        return Surface.empty()

    if direction.startswith("column"):
        if direction == "column-reverse":
            surfaces = list(reversed(surfaces))
        inner_w = max((s.width for s in surfaces), default=0)
        # Stretch children to the box's content width when it is fixed and
        # wider than the natural content; otherwise to the widest sibling.
        if align == "stretch" and cross_target is not None:
            inner_w = max(inner_w, cross_target)
        lines: list[str] = []
        for i, surf in enumerate(surfaces):
            if i and gap:
                # Gap rows must span the full content width, or a following
                # border/padding would wrap a short blank line (│  │).
                lines.extend([" " * inner_w] * gap)
            for ln, raw in zip(surf.lines, _visible_lengths(surf)):
                lines.append(_pad_line(ln, raw, inner_w, align))
            # pad short surfaces to their own height only; cross-align below
        height = len(lines)
        return Surface(lines, inner_w, height)

    # row / row-reverse
    if direction == "row-reverse":
        surfaces = list(reversed(surfaces))
    height = max((s.height for s in surfaces), default=0)
    # cross-axis align each child to the row height
    padded: list[Surface] = []
    for surf in surfaces:
        padded.append(_pad_vertical(surf, height, align))
    gap_cols = " " * gap
    lines = []
    for r in range(height):
        row_parts = []
        for i, surf in enumerate(padded):
            if i and gap:
                row_parts.append(gap_cols)
            row_parts.append(surf.lines[r] if r < len(surf.lines) else " " * surf.width)
        lines.append("".join(row_parts))
    total_w = sum(s.width for s in padded) + gap * (len(padded) - 1 if padded else 0)
    return Surface(lines, total_w, height)


def _visible_lengths(surf: Surface) -> list[int]:
    """Visible (ANSI-excluded) width of each line in the surface."""
    return [visible_width(ln) for ln in surf.lines]


def _pad_vertical(surf: Surface, height: int, align: str) -> Surface:
    if surf.height >= height:
        return surf
    deficit = height - surf.height
    blank = " " * surf.width
    if align == "flex-end":
        lines = [blank] * deficit + surf.lines
    elif align == "center":
        top = deficit // 2
        lines = [blank] * top + surf.lines + [blank] * (deficit - top)
    else:  # flex-start / stretch
        lines = surf.lines + [blank] * deficit
    return Surface(lines, surf.width, height)


def _apply_padding(surf: Surface, pad: Edges) -> Surface:
    if pad == Edges(0, 0, 0, 0):
        return surf
    inner_w = surf.width
    new_w = inner_w + pad.left + pad.right
    blank = " " * new_w
    lines: list[str] = []
    lines.extend([blank] * pad.top)
    for ln in surf.lines:
        lines.append(" " * pad.left + ln + " " * pad.right)
    if not surf.lines:
        lines.extend([blank] * 0)
    lines.extend([blank] * pad.bottom)
    return Surface(lines, new_w, len(lines))


def _apply_border(surf: Surface, el: Element) -> Surface:
    style = el.props.get("border_style")
    if not style:
        return surf
    b = get_border(style)
    color = el.props.get("border_color")
    top = el.props.get("border_top", True)
    bottom = el.props.get("border_bottom", True)
    left = el.props.get("border_left", True)
    right = el.props.get("border_right", True)

    def col(s: str) -> str:
        return style_segment(s, {"color": color}) if color else s

    inner_w = surf.width
    lines: list[str] = []
    if top:
        lines.append(
            col((b.top_left if left else "") + b.top * inner_w + (b.top_right if right else ""))
        )
    for ln in surf.lines:
        lines.append((col(b.left) if left else "") + ln + (col(b.right) if right else ""))
    if bottom:
        lines.append(
            col(
                (b.bottom_left if left else "")
                + b.bottom * inner_w
                + (b.bottom_right if right else "")
            )
        )
    new_w = inner_w + (1 if left else 0) + (1 if right else 0)
    return Surface(lines, new_w, len(lines))


def _apply_margin(surf: Surface, mar: Edges) -> Surface:
    if mar == Edges(0, 0, 0, 0):
        return surf
    new_w = surf.width + mar.left + mar.right
    blank = " " * new_w
    lines: list[str] = [blank] * mar.top
    for ln in surf.lines:
        lines.append(" " * mar.left + ln + " " * mar.right)
    lines.extend([blank] * mar.bottom)
    return Surface(lines, new_w, len(lines))


def _fit_dimensions(surf: Surface, el: Element) -> Surface:
    """Apply fixed width/height props by padding or clipping the content box.

    Width padding uses *visible* width (ANSI escapes excluded), so a styled
    line is padded to the right number of columns. Clipping a styled line to a
    narrower fixed width is approximate (it may cut inside an escape); fixed
    widths are normally >= content, which is the common and safe case.
    """
    width = el.props.get("width")
    height = el.props.get("height")
    lines = list(surf.lines)
    w = surf.width
    if isinstance(width, int):
        w = width
        new_lines: list[str] = []
        for ln in lines:
            vis = visible_width(ln)
            if vis < w:
                new_lines.append(ln + " " * (w - vis))
            elif vis > w:
                # Over-wide: clip by visible columns. Falls back to a plain
                # strip+slice when the line carries ANSI, to avoid cutting a
                # sequence in half.
                plain = strip_ansi(ln)
                new_lines.append(plain[:w] if plain != ln else ln[:w])
            else:
                new_lines.append(ln)
        lines = new_lines
    if isinstance(height, int):
        if len(lines) > height:
            lines = lines[:height]
        else:
            lines.extend([" " * w] * (height - len(lines)))
    return Surface(lines, w, len(lines))


def _is_flex_grow(child: Element | str) -> bool:
    """A Spacer, or any box with flex_grow > 0, grows along the main axis."""
    if isinstance(child, str):
        return False
    if child.kind == "spacer":
        return True
    return bool(child.props.get("flex_grow"))


def _grow_surface(surf: Surface, direction: str, extra: int) -> Surface:
    """Enlarge a flex-grow surface by ``extra`` cells along the main axis."""
    if extra <= 0:
        return surf if (surf.width or surf.height) else Surface([""], 0, 1)
    if direction.startswith("column"):
        # Grow vertically: add blank lines.
        lines = list(surf.lines) + [" " * surf.width] * extra
        return Surface(lines, surf.width, len(lines))
    # Grow horizontally: widen each line (a spacer has no lines of its own).
    if not surf.lines:
        return Surface([" " * extra], extra, 1)
    lines = [ln + " " * extra for ln in surf.lines]
    return Surface(lines, surf.width + extra, len(lines))


def _distribute_flex_grow(
    children: list[Element | str],
    surfaces: list[Surface],
    direction: str,
    gap: int,
    target_main: int | None,
) -> list[Surface]:
    """Expand flex-grow children to consume free space along the main axis.

    ``target_main`` is the inner main-axis extent the box must fill (content
    width for a row, content height for a column). With no target, flex-grow
    children collapse (nothing to fill), matching M0 behaviour.
    """
    grow_idx = [i for i, c in enumerate(children) if _is_flex_grow(c)]
    if not grow_idx or target_main is None:
        return surfaces

    def main_size(s: Surface) -> int:
        return s.width if direction.startswith("row") else s.height

    used = sum(main_size(s) for s in surfaces)
    used += gap * (len(surfaces) - 1 if surfaces else 0)
    free = max(0, target_main - used)
    if free <= 0:
        return surfaces

    out = list(surfaces)
    per = free // len(grow_idx)
    rem = free % len(grow_idx)
    for n, i in enumerate(grow_idx):
        extra = per + (1 if n < rem else 0)
        out[i] = _grow_surface(surfaces[i], direction, extra)
    return out


def _layout_box(el: Element, available_width: int | None) -> Surface:
    if el.props.get("display") == "none":
        return Surface.empty()

    pad = padding_edges(el.props)
    mar = margin_edges(el.props)
    direction = el.props.get("flex_direction", "row")
    gap = el.props.get("gap", 0)
    align = el.props.get("align_items", "flex-start")

    children = _flatten_children(el.children)

    # Cross-axis stretch (Ink default): in a COLUMN box with a fixed content
    # width, a child with align "stretch" that did not declare its own width is
    # laid out AT the box's content width, so its border/background/padding fill
    # the box (not just trailing blanks). A child may opt out with
    # align_self != "stretch". This passes the width DOWN before the child draws
    # its own border, which surface-padding alone cannot do.
    stretch_width = None
    if direction.startswith("column") and align == "stretch":
        w = el.props.get("width")
        if isinstance(w, int):
            # `width` is the box's CONTENT box (padding/border are added outside
            # it), so children stretch to the full content width.
            stretch_width = max(0, w)

    def _maybe_stretch(child: Any) -> Any:
        if stretch_width is None or isinstance(child, str):
            return child
        props = getattr(child, "props", {})
        if "width" in props and props["width"] is not None:
            return child
        if props.get("align_self") not in (None, "stretch", "auto"):
            return child
        # Assign a CONTENT width so the child's OUTER width (content + its own
        # padding + border + margin) equals the box's content width — otherwise
        # a bordered/padded child would be too wide and its right edge clipped.
        bl, br, _bt, _bb = _border_edges(child)
        cm = margin_edges(props)
        cp = padding_edges(props)
        content_w = (
            stretch_width - bl - br - cm.left - cm.right - cp.left - cp.right
        )
        if content_w < 0:
            return child
        return child.with_props(width=content_w)

    children = [_maybe_stretch(c) for c in children]

    child_surfaces: list[Surface] = []
    for child in children:
        if isinstance(child, str):
            child_surfaces.append(_layout_text(Element("text", {}, (child,)), available_width))
        else:
            child_surfaces.append(layout(child, available_width))

    # Flex-grow / Spacer: fill the box's inner main-axis extent when known.
    target_main = _inner_main_axis(el, direction, available_width)
    child_surfaces = _distribute_flex_grow(
        children, child_surfaces, direction, gap, target_main
    )

    # Cross-axis stretch target: for a column box with a fixed width, children
    # with align "stretch" fill that content width (Ink's default cross-axis
    # behaviour). For a row the cross axis is height, handled by _pad_vertical.
    cross_target = None
    if direction.startswith("column"):
        w = el.props.get("width")
        if isinstance(w, int):
            cross_target = w

    inner = _stack(child_surfaces, direction, gap, align, cross_target)
    inner = _fit_dimensions(inner, el)
    inner = _apply_padding(inner, pad)
    inner = _apply_border(inner, el)
    inner = _apply_margin(inner, mar)
    return inner


def _inner_main_axis(el: Element, direction: str, available_width: int | None) -> int | None:
    """The content-box main-axis extent the box must fill, if determinable.

    For a row, that is the fixed ``width`` (if any); for a column, the fixed
    ``height``. Padding and border live outside the content box, so they do
    not reduce it. Returns None when the box auto-sizes (no space to fill).
    """
    if direction.startswith("row"):
        w = el.props.get("width")
        return w if isinstance(w, int) else None
    h = el.props.get("height")
    return h if isinstance(h, int) else None


# --------------------------------------------------------------------------
# Dispatch
# --------------------------------------------------------------------------

def layout(el: Element, available_width: int | None = None) -> Surface:
    """Lay out a single element into a Surface."""
    if el.kind == "text":
        return _layout_text(el, available_width)
    if el.kind == "box":
        return _layout_box(el, available_width)
    if el.kind == "newline":
        count = int(el.props.get("count", 1))
        return Surface([""] * count, 0, count)
    if el.kind == "spacer":
        # Standalone spacer with no flex context collapses to nothing in M0.
        return Surface.empty()
    if el.kind == "static":
        items = el.props.get("items", [])
        render_item = el.props["render_item"]
        rendered = [render_item(item, i) for i, item in enumerate(items)]
        box = Element("box", {"flex_direction": "column"}, tuple(rendered))
        return _layout_box(box, available_width)
    if el.kind == "transform":
        base = _layout_box(Element("box", {"flex_direction": "column"}, el.children), available_width)
        fn = el.props["transform"]
        lines = [fn(line, i) for i, line in enumerate(base.lines)]
        width = max((len(ln) for ln in lines), default=0)
        return Surface(lines, width, len(lines))
    if el.kind == "errorboundary":
        # A boundary is normally resolved away by the reconciler (into its
        # children or its fallback). If a raw one reaches layout (e.g. the
        # shallow render_to_string path), treat it as a transparent column box.
        return _layout_box(
            Element("box", {"flex_direction": "column"}, el.children),
            available_width,
        )
    raise ValueError(f"Unknown element kind: {el.kind!r}")


# --------------------------------------------------------------------------
# Geometry (hit-testing support)
# --------------------------------------------------------------------------
#
# ``measure_zones`` returns, for every element carrying a ``_zone_id`` prop,
# the rectangle it occupies in the final rendered frame as a 6-tuple
# ``(x, y, width, height, client_width, client_height)`` (zero-based, top-left
# origin). ``client_width``/``client_height`` exclude the element's border (the
# content box; padding is still included, matching Ink). It mirrors the
# composition in ``_layout_box`` exactly — same child flatten, flex-grow
# distribution, stack order (including row/column-reverse and the empty-surface
# filter), fixed dimensions, padding, border and margin offsets — so a zone's
# rectangle lines up with where ``layout`` actually drew it. Mouse hit-testing
# reads the first four fields; measure_element reads all six.


def _border_edges(el: Element) -> tuple[int, int, int, int]:
    """Border thickness (left, right, top, bottom) in cells for ``el``.

    Each side is 1 when ``border_style`` is set and that side is not disabled
    via ``border_left/right/top/bottom`` (default True), else 0.
    """
    border = el.props.get("border_style")
    if not border:
        return (0, 0, 0, 0)
    left = 1 if el.props.get("border_left", True) else 0
    right = 1 if el.props.get("border_right", True) else 0
    top = 1 if el.props.get("border_top", True) else 0
    bottom = 1 if el.props.get("border_bottom", True) else 0
    return (left, right, top, bottom)


def measure_zones(
    el: Element, available_width: int | None = None
) -> dict[Any, tuple[int, int, int, int, int, int]]:
    """Map each ``_zone_id`` to ``(x, y, w, h, client_w, client_h)`` in the frame."""
    zones: dict[Any, tuple[int, int, int, int, int, int]] = {}
    _measure(el, 0, 0, available_width, zones)
    return zones


def _measure(
    el: Element | str,
    x: int,
    y: int,
    available_width: int | None,
    zones: dict[Any, tuple[int, int, int, int, int, int]],
) -> None:
    """Record zones for ``el`` (whose own surface's top-left is at ``x,y``)."""
    if isinstance(el, str) or not isinstance(el, Element):
        return
    if el.kind != "box":
        # Only boxes compose child geometry; text/other leaves may still carry
        # a zone id (their whole surface is the rectangle).
        zid = el.props.get("_zone_id")
        if zid is not None:
            surf = layout(el, available_width)
            bl, br, bt, bb = _border_edges(el)
            cw = max(0, surf.width - bl - br)
            ch = max(0, surf.height - bt - bb)
            zones[zid] = (x, y, surf.width, surf.height, cw, ch)
        return

    if el.props.get("display") == "none":
        return

    pad = padding_edges(el.props)
    mar = margin_edges(el.props)
    direction = el.props.get("flex_direction", "row")
    gap = el.props.get("gap", 0)

    # This box's own surface (the full thing, margin included).
    surf = layout(el, available_width)

    # Register this box's own zone first (outer rectangle, margin excluded —
    # the margin is transparent space, like CSS).
    zid = el.props.get("_zone_id")
    if zid is not None:
        box_w = surf.width - mar.left - mar.right
        box_h = surf.height - mar.top - mar.bottom
        bl, br, bt, bb = _border_edges(el)
        cw = max(0, box_w - bl - br)
        ch = max(0, box_h - bt - bb)
        zones[zid] = (x + mar.left, y + mar.top, box_w, box_h, cw, ch)

    children = _flatten_children(el.children)
    if not children:
        return

    # Re-create each child's surface exactly as _layout_box does, including the
    # flex-grow pass, so offsets match the composed frame.
    child_surfaces: list[Surface] = []
    for child in children:
        if isinstance(child, str):
            child_surfaces.append(
                _layout_text(Element("text", {}, (child,)), available_width)
            )
        else:
            child_surfaces.append(layout(child, available_width))
    target_main = _inner_main_axis(el, direction, available_width)
    child_surfaces = _distribute_flex_grow(
        children, child_surfaces, direction, gap, target_main
    )

    # The content box's top-left, after margin + border + padding shift it in.
    border = el.props.get("border_style")
    b_left = 1 if (border and el.props.get("border_left", True)) else 0
    b_top = 1 if (border and el.props.get("border_top", True)) else 0
    base_x = x + mar.left + b_left + pad.left
    base_y = y + mar.top + b_top + pad.top

    # _stack filters out empty surfaces and reverses for *-reverse. Mirror that
    # to pair each surviving child element with its drawn position.
    pairs = [
        (c, s)
        for c, s in zip(children, child_surfaces)
        if (s.width or s.height or s.lines)
    ]
    if direction in ("column-reverse", "row-reverse"):
        pairs = list(reversed(pairs))

    if direction.startswith("column"):
        inner_w = max((s.width for s in (p[1] for p in pairs)), default=0)
        cursor_y = base_y
        for i, (child, csurf) in enumerate(pairs):
            if i and gap:
                cursor_y += gap
            # align_items only shifts along the cross axis (x) here; the common
            # flex-start keeps children left-aligned, which is what we assume
            # for hit-testing (center/flex-end are rare on clickables).
            _measure(child, base_x, cursor_y, available_width, zones)
            cursor_y += csurf.height
    else:  # row / row-reverse
        cursor_x = base_x
        for i, (child, csurf) in enumerate(pairs):
            if i and gap:
                cursor_x += gap
            _measure(child, cursor_x, base_y, available_width, zones)
            cursor_x += csurf.width
