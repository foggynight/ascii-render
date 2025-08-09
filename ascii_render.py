# global -----------------------------------------------------------------------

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

def scale_to_fit(src_w, src_h, dst_w, dst_h):
    scale_x, scale_y = dst_w / src_w, dst_h / src_h
    scale = min(scale_x, scale_y)
    return int(src_w * scale), int(src_h * scale)

def graymap_mean(graymap):
    return np.mean(graymap).astype(np.int16)

# font -------------------------------------------------------------------------

ASCII_CHARSET = [chr(x) for x in range(ord(' '), ord('~'))]
MINIMAL_CHARSET = [' ', '.', ':', '-', '+', '=', 'x', 'w', '&', 'X', 'W']
DEFAULT_CHARSET = ASCII_CHARSET
DEFAULT_CHARSET = MINIMAL_CHARSET

FONT_DIR = '../fonts/'
FONT_NAME = 'DMMono-Regular.ttf'
FONT_PATH = os.path.join(FONT_DIR, FONT_NAME)

FONT_TTF_SIZE = 10
FONT_FG_COLOR = '#FFFFFF'
FONT_BG_COLOR = '#000000'

font = ImageFont.truetype(FONT_PATH, FONT_TTF_SIZE)

# Calculate the minimum bounding box which is able to contain any of the
# rendered characters in the character set.
def _font_bbox_wh(charset=DEFAULT_CHARSET, font=font):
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
    chunks = chunk(pixels, width)
    return np.array(chunks)

def normalize_grayvals(grayvals, old_min, old_max, new_min, new_max):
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
def calc_charset_grayvals(charset=DEFAULT_CHARSET, font=font):
    grayvals = {}
    for char in charset:
        graymap = char_to_graymap(char)
        grayvals[char] = graymap_mean(graymap)
    _vals = grayvals.values()
    return normalize_grayvals(grayvals, min(_vals), max(_vals), 0, 255)

ASCII_GRAYVALS = calc_charset_grayvals(DEFAULT_CHARSET, font)
DEFAULT_GRAYVALS = ASCII_GRAYVALS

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

def imgarr_to_chars(img_arr, out_cols, out_rows, charset=None, grayvals=None):
    region_width = img_arr.shape[1] // out_cols
    region_height = img_arr.shape[0] // out_rows
    img_chars = np.zeros((out_rows, out_cols), np.str_)
    if grayvals is None:
        grayvals = calc_charset_grayvals(charset)  # TODO: call <=once video
    for y in range(out_rows):
        for x in range(out_cols):
            grayval = region_grayval(
                    img_arr,
                    x * region_width, y * region_height,
                    region_width, region_height)
            img_chars[y][x] = grayval_to_char(grayval, grayvals)
    return img_chars

def render_image(img, win_w, win_h, term_cols, term_rows,
                 charset=DEFAULT_CHARSET, grayvals=DEFAULT_GRAYVALS):
    img_nw, img_nh = scale_to_fit(img.width, img.height, win_w, win_h)
    out_cols = int(term_cols * img_nw / win_w)
    out_rows = int(term_rows * img_nh / win_h)
    if img.mode != 'L': img = img.convert('L')  # Convert image to grayscale.
    img = img.resize((img_nw, img_nh), Image.BICUBIC)
    return imgarr_to_chars(
            np.array(img), out_cols, out_rows, charset, grayvals)

def print_image_chars(img_chars):
    for row in img_chars[:-1]:
        print(''.join(row))
    print(''.join(img_chars[-1]), end='\r')

# video ------------------------------------------------------------------------

from time import sleep

import av

def video_to_frames(path, out_cols, out_rows, charset=DEFAULT_CHARSET):
    container = av.open(path)
    frame_count = container.streams.video[0].frames
    char_frames = np.empty(frame_count, dtype=np.ndarray)
    frame_index = 0
    for packet in container.demux(video=0):
        for frame in packet.decode():
            img = frame.to_image().convert('L')
            chars = imgarr_to_chars(
                    np.array(img), out_cols, out_rows, charset)
            #print_image_chars(chars)
            char_frames[frame_index] = chars
            frame_index += 1
    return char_frames

def display_frames(char_frames, frames_per_second=0):
    for frame in char_frames:
        print_image_chars(frame)
        if frames_per_second != 0:
            sleep(1 / frames_per_second)

def loop_frames(char_frames, loop_count, frames_per_second):
    i = 0
    while loop_count is None or i < loop_count:
        display_frames(char_frames, frames_per_second)
        i += 1

# main -------------------------------------------------------------------------

from sys import argv

import curses
import Xlib, Xlib.display

display = Xlib.display.Display()
window = display.get_input_focus().focus

def test_image(path, win_w, win_h, term_cols, term_rows):
    img = Image.open(path)
    chars = render_image(img, win_w, win_h, term_cols, term_rows)
    print_image_chars(chars)

def test_video(path, win_w, win_h, term_cols, term_rows):
    frames = video_to_frames(path, term_cols, term_rows)
    print(f'{path}: render complete!')
    input('Press <ENTER> to continue.')
    loop_frames(frames, None, 60)

def main():
    term_cols, term_rows = None, None
    if len(argv) < 3:
        error('missing arguments')
    elif len(argv) == 5:
        term_cols, term_rows = int(argv[3]), int(argv[4])
    elif len(argv) == 4 or len(argv) > 5:
        error('invalid arguments')

    win_w, win_h = window.get_geometry().width, window.get_geometry().height
    if term_cols is None or term_rows is None:
        screen = curses.initscr()
        term_rows, term_cols = screen.getmaxyx()
        curses.endwin()

    source = argv[2]
    if argv[1] == 'i':
        test_image(source, win_w, win_h, term_cols, term_rows)
    elif argv[1] == 'v':
        test_video(source, win_w, win_h, term_cols, term_rows)
    else:
        error(f'invalid MODE argument: {argv[1]}')

if __name__ == '__main__':
    main()
