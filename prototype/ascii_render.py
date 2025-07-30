# global -----------------------------------------------------------------------

import os

def chunk(lst, size):
    ret = []
    walk = 0
    for i in range(len(lst) // size):
        ret.append(lst[walk:walk+size])
        walk += size
    return ret

# font -------------------------------------------------------------------------
#
# TODO: Rewrite using numpy arrays.

from PIL import Image, ImageFont, ImageDraw

ASCII_CHARSET = [chr(x) for x in range(ord(' '), ord('~'))]

FONT_DIR = '../fonts/'
FONT_NAME = 'DMMono-Regular.ttf'
FONT_PATH = os.path.join(FONT_DIR, FONT_NAME)

FONT_TTF_SIZE = 20
FONT_FG_COLOR = '#FFFFFF'
FONT_BG_COLOR = '#000000'

font = ImageFont.truetype(FONT_PATH, FONT_TTF_SIZE)

# Calculate the bounding box which is able to contain all rendered characters in
# the given charset.
def _font_bbox_wh(charset=ASCII_CHARSET, font=font):
    ltrb = [0, 0, 0, 0]
    for char in charset:
        l, t, r, b = font.getbbox(char)
        if l < ltrb[0]: ltrb[0] = l
        if t < ltrb[1]: ltrb[1] = t
        if r > ltrb[2]: ltrb[2] = r
        if b > ltrb[3]: ltrb[3] = b
    return (ltrb[2]-ltrb[0], ltrb[3]-ltrb[1])
font_bbox_wh = _font_bbox_wh()
font_width, font_height = font_bbox_wh

# Convert char to 2D array of integers, representing the character rendered in
# the given font.
def char_to_graymap(char, font=font,
        width=font_width, height=font_height,
        fg_color=FONT_FG_COLOR, bg_color=FONT_BG_COLOR):
    img = Image.new("L", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    draw.text((0,0), char, font=font, fill=fg_color)
    pixels = list(img.tobytes())
    return chunk(pixels, width)

def graymap_to_avgvalue(graymap, width=font_width, height=font_height):
    val_sum = 0
    for row in graymap:
        for pixel in row:
            val_sum += pixel
    return val_sum // (width * height)

def normalize_grayvals(grayvals, old_min, old_max, new_min=0, new_max=255):
    for k,v in grayvals.items():
        grayvals[k] =\
            (v - old_min) * (new_max - new_min)\
            // (old_max - old_min)\
            + new_min
    return grayvals

# Calculate the "gray value" of each character in `charset`.
# For each character:
#   1. Convert character to graymap.
#   2. Find average value of pixels in graymap.
# Finally normalize average values to fill display range.
def charset_grayvals(charset = ASCII_CHARSET, font=font):
    grayvals = {}
    for char in charset:
        graymap = char_to_graymap(char)
        grayvals[char] = graymap_to_avgvalue(graymap)
    _vals = grayvals.values()
    return normalize_grayvals(grayvals, min(_vals), max(_vals))

# image ------------------------------------------------------------------------

import numpy as np
from PIL import Image

def image_to_array(path):
    img = Image.open(path)
    return np.array(img)

def image_to_grayscale():
    pass

# main -------------------------------------------------------------------------

import curses

def main():
    screen = curses.initscr()
    curses.noecho()
    curses.cbreak()
    curses.curs_set(0)
    term_rows, term_cols = screen.getmaxyx()  # TODO: Update on screen resize.
    while True:
        key = screen.getch()
        if key == ord('q') or key == ord('Q'):
            break
        screen.refresh()
    curses.endwin()

if __name__ == '__main__':
    main()
