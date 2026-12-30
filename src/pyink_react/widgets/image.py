"""Image: render a pixel grid in the terminal with half-block cells (pyink-react).

A presentational widget (no hooks) that turns a 2D grid of RGB pixels into
colored half-block (▀) rows. Each terminal cell stacks two image pixels -- the
upper pixel becomes the glyph's foreground and the lower pixel its background --
so one text row shows two image rows and the picture keeps a roughly square
aspect ratio.

Staying true to the "rich only" rule, ``Image`` does no file decoding: the
caller brings pixels. ``pixels`` is a 2D sequence of rows, each row a sequence
of ``(r, g, b)`` triples (0-255). Load them however you like -- Pillow, a raw
decoder, a generated pattern:

    from PIL import Image as PILImage
    im = PILImage.open("logo.png").convert("RGB")
    rows = [[im.getpixel((x, y)) for x in range(im.width)]
            for y in range(im.height)]
    Image(rows, width=40)

Pass ``width`` and/or ``height`` (in grid pixels) to nearest-neighbor resize
before drawing; omit both to render at native size. A fully transparent or
missing pixel can be given as ``None`` and is skipped (drawn as a blank).
"""

from __future__ import annotations

from typing import Any, Sequence

from ..components import Box, Text

__all__ = ["Image"]

_UPPER_HALF = "\u2580"  # ▀ : foreground paints the top half, background the bottom


def _hex(rgb: Any) -> str | None:
    if rgb is None:
        return None
    r, g, b = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
    clamp = lambda v: 0 if v < 0 else (255 if v > 255 else v)
    return f"#{clamp(r):02x}{clamp(g):02x}{clamp(b):02x}"


def _resize(pixels: Sequence[Sequence[Any]], new_w: int, new_h: int):
    """Nearest-neighbor resample ``pixels`` to new_w x new_h."""
    src_h = len(pixels)
    out = []
    for y in range(new_h):
        sy = min(src_h - 1, (y * src_h) // new_h) if src_h else 0
        src_row = pixels[sy] if src_h else []
        src_w = len(src_row)
        row = []
        for x in range(new_w):
            sx = min(src_w - 1, (x * src_w) // new_w) if src_w else 0
            row.append(src_row[sx] if src_w else None)
        out.append(row)
    return out


def Image(
    pixels: Sequence[Sequence[Any]],
    *,
    width: int | None = None,
    height: int | None = None,
) -> Any:
    """Return a Box of half-block rows rendering the RGB grid ``pixels``.

    ``pixels`` is a sequence of rows, each a sequence of ``(r, g, b)`` triples
    (0-255); a pixel may be ``None`` to leave that half blank. ``width`` /
    ``height`` (in grid pixels) nearest-neighbor resize the grid first; omit
    both for native size. An empty grid renders nothing.
    """
    grid = [list(row) for row in (pixels or [])]
    if not grid or not any(grid):
        return Text("")

    if width is not None or height is not None:
        src_h = len(grid)
        src_w = max((len(r) for r in grid), default=0)
        new_w = int(width) if width is not None else src_w
        new_h = int(height) if height is not None else src_h
        new_w = max(1, new_w)
        new_h = max(1, new_h)
        # Normalize ragged rows to src_w before resampling.
        grid = [r + [None] * (src_w - len(r)) for r in grid]
        grid = _resize(grid, new_w, new_h)

    # Pair up rows: top pixel -> fg, bottom pixel -> bg of a '▀' cell.
    # An odd final row pairs against a blank (no background).
    row_w = max((len(r) for r in grid), default=0)
    text_rows: list[Any] = []
    for i in range(0, len(grid), 2):
        top = grid[i]
        bottom = grid[i + 1] if i + 1 < len(grid) else []
        cells: list[Any] = []
        for x in range(row_w):
            t = top[x] if x < len(top) else None
            b = bottom[x] if x < len(bottom) else None
            fg = _hex(t)
            bg = _hex(b)
            if fg is None and bg is None:
                cells.append(Text(" "))
            else:
                # If only the bottom pixel exists, paint it as foreground on a
                # lower-half block so it still shows.
                if fg is None:
                    cells.append(Text("\u2584", color=bg))  # ▄
                else:
                    cells.append(Text(_UPPER_HALF, color=fg, background_color=bg))
        text_rows.append(Box(*cells, flex_direction="row"))

    return Box(*text_rows, flex_direction="column")
