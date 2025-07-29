# ascii-render - NOTES

## Features

Display an image or play a video in a Linux terminal rendered using ASCII
characters in grayscale.

Extra: Add coloured images.

## Strategy

- Convert characters in local font to map of grayscale values.
- Map image regions corresponding to characters in display.
- Convert given image from RGB to grayscale. (Should this be separate step?)
- Find the average grayscale value in each image region.
- Find the character with nearest value to each image region.
- Display image using characters.

## Limitations

- Characters are monospace, as the image is displayed in a terminal.

## Goals

[x] Load font and convert each char to grid of pixels.
[x] Map font characters to grayscale values.
[ ] Read images and produce usable data format.
[ ] Calculate image regions based on window and font size.
[ ] Produce ASCII image using image regions and character map.
