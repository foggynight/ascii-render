# global -----------------------------------------------------------------------
#
# TODO: Describe terms used like grayval, region, etc.

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

def error(msg, code=1):
    print('error: ' + msg)
    exit(code)

def chunk(lst, size):
    ret = []
    walk = 0
    for i in range(len(lst) // size):
        ret.append(lst[walk:walk+size])
        walk += size
    return ret

def graymap_mean(graymap):
    return np.mean(graymap).astype(np.int16)

# font -------------------------------------------------------------------------
#
# TODO: Rewrite using numpy arrays.

ASCII_CHARSET = [chr(x) for x in range(ord(' '), ord('~'))]

FONT_DIR = '../fonts/'
FONT_NAME = 'DMMono-Regular.ttf'
FONT_PATH = os.path.join(FONT_DIR, FONT_NAME)

FONT_TTF_SIZE = 10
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

# Convert char to 2D array of integers which represent the character rendered in
# the given font in grayscale.
def char_to_graymap(char, font=font,
        width=font_width, height=font_height,
        fg_color=FONT_FG_COLOR, bg_color=FONT_BG_COLOR):
    img = Image.new('L', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    draw.text((0,0), char, font=font, fill=fg_color)
    pixels = list(img.tobytes())
    return chunk(pixels, width)

def normalize_grayvals(grayvals, old_min, old_max, new_min=0, new_max=255):
    for k,v in grayvals.items():
        grayvals[k] = np.int16(
                (np.int16(v) - old_min) * (new_max - new_min)\
                        / (np.int16(old_max) - old_min)\
                        + new_min)
    return grayvals

# For each character:
#   1. Convert character to graymap.
#   2. Find average value of pixels in graymap.
# Finally normalize average values to fill display range.
def calc_charset_grayvals(charset=ASCII_CHARSET, font=font):
    grayvals = {}
    for char in charset:
        graymap = char_to_graymap(char)
        grayvals[char] = graymap_mean(graymap)
    _vals = grayvals.values()
    return normalize_grayvals(grayvals, min(_vals), max(_vals))

ASCII_GRAYVALS = calc_charset_grayvals(ASCII_CHARSET, font)

# image ------------------------------------------------------------------------
#
# TODO: Describe strategy in comments.
# IDEA: Use edge detection on image before converting to ASCII.

def region_grayval(img_arr, x, y, w, h):
    region = img_arr[y:y+h, x:x+w]
    return graymap_mean(region)

# TODO: Rewrite using ordered type for charset_grayvals to find min faster.
def grayval_to_char(val, charset_grayvals=ASCII_GRAYVALS):
    d_key, d_min = None, None
    for k,v in charset_grayvals.items():
        if d_min == None or abs(val - v) < d_min:
            d_key = k
            d_min = abs(val - v)
    return d_key

def image_to_chars(img, cols=80, rows=24, charset=ASCII_CHARSET):
    if img.mode != 'L': img = img.convert('L')  # Convert image to grayscale.
    region_width, region_height = img.width // cols, img.height // rows
    img_arr = np.array(img)
    img_chars = np.zeros((rows, cols), np.str_)
    charset_grayvals = calc_charset_grayvals(charset)
    for y in range(rows):
        for x in range(cols):
            grayval = region_grayval(
                    img_arr,
                    x * region_width, y * region_height,
                    region_width, region_height)
            img_chars[y][x] = grayval_to_char(grayval, charset_grayvals)
    return img_chars

def print_image_chars(img_chars):
    for row in img_chars:
        print(''.join(row))

# main -------------------------------------------------------------------------

from sys import argv

import curses

def main():
    if len(argv) < 2:
        error('missing IMAGE argument')
    img_path = argv[1]
    img = Image.open(img_path)
    inv = ImageOps.invert(img)
    img_chars = image_to_chars(img)
    inv_chars = image_to_chars(inv)
    print_image_chars(img_chars)
    print('\n')
    print_image_chars(inv_chars)
    return
    screen = curses.initscr()
    term_rows, term_cols = screen.getmaxyx()  # TODO: Update on screen resize.
    curses.endwin()
    #curses.noecho()
    #curses.cbreak()
    #curses.curs_set(0)
    #while True:
    #    key = screen.getch()
    #    if key == ord('q') or key == ord('Q'):
    #        break
    #    screen.refresh()
    #curses.endwin()

if __name__ == '__main__':
    main()
