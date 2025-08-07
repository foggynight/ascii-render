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

# TODO

[x] Load font and convert each char to grid of pixels.
[x] Map font characters to grayscale values.
[x] Determine image regions based on window and font size.
[x] Calculate average gray value of image regions.
[x] Produce ASCII image using image regions and character map.
[x] Add ability to render and display video.
[x] Calculate output size (cols/rows) based on image and window sizes.
[x] Add option to use given cols/rows or scale output to window.
[ ] Fix output size and ratio.
[ ] Add progress bar to video render.
[ ] Add colour to image and video render.
[ ] Improve quality of visuals, change charset, image filters, etc.
