"""Image: render a generated RGB pixel grid as terminal half-blocks.

Image does no file decoding (the "rich only" rule) -- the caller brings a 2D
grid of (r, g, b) pixels. This example builds two grids procedurally so it runs
anywhere with no image files:

  1. a smooth color gradient, and
  2. a checkerboard, resized down with nearest-neighbor.

To render a real photo, decode it to the same grid shape, e.g. with Pillow:

    from PIL import Image as PILImage
    im = PILImage.open("photo.png").convert("RGB")
    rows = [[im.getpixel((x, y)) for x in range(im.width)]
            for y in range(im.height)]
    Image(rows, width=48)

Run:
    PYTHONPATH=src python examples/image_render.py
"""

from __future__ import annotations

import pyink_react as ink
from pyink_react import Box, Image, Text


def gradient(w: int, h: int):
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            r = int(255 * x / max(1, w - 1))
            g = int(255 * y / max(1, h - 1))
            b = 180
            row.append((r, g, b))
        rows.append(row)
    return rows


def checkerboard(w: int, h: int, cell: int = 4):
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            on = ((x // cell) + (y // cell)) % 2 == 0
            row.append((230, 230, 230) if on else (40, 40, 60))
        rows.append(row)
    return rows


def App():
    return Box(
        Text("Image: a color gradient (40 x 24 pixels)", bold=True),
        Image(gradient(40, 24)),
        Text(""),
        Text("A checkerboard, resized 64x64 -> 32x16", bold=True),
        Image(checkerboard(64, 64, cell=8), width=32, height=16),
        flex_direction="column",
    )


if __name__ == "__main__":
    print(ink.render_to_string(App, styled=True))
