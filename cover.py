# !/usr/bin/env python3

#
# Copyright 2014 Jose Fonseca
# All Rights Reserved.
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#


import os

from PIL import Image, ImageDraw, ImageFont

BACKGROUND = 191  # light gray
FOREGROUND = 0  # black


def wrap(draw, text, font, max_width):
    """Split text into lines no wider than max_width, at spaces."""
    lines = []
    for word in text.split():
        if lines and draw.textlength(f"{lines[-1]} {word}", font=font) <= max_width:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def draw_centered(draw, text, size, y, width):
    """Draw text centered on the vertical position y, wrapped to the width."""
    # The font that comes with Pillow, so that the cover is the same on every
    # machine.
    font = ImageFont.load_default(size)
    lines = wrap(draw, text, font, 0.9 * width)
    draw.multiline_text(
        (width / 2, y),
        "\n".join(lines),
        fill=FOREGROUND,
        font=font,
        anchor="mm",
        align="center",
        spacing=size // 3,
    )


def createCover(name, title, file_name, width, height, output_dir="."):
    """Write <file_name>-cover.jpg: the name in large type, and the title
    below it.

    The cover is a grayscale JPEG, because Kindle doesn't show thumbnails
    for PNG covers.
    """
    image = Image.new("L", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw_centered(draw, name, height * 9 // 100, height / 2, width)
    draw_centered(draw, title, height * 4 // 100, height * 3 / 4, width)
    image.save(os.path.join(output_dir, f"{file_name}-cover.jpg"))
