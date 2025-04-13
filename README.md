# Lilygo T5 4.7 E-Paper display driver for MicroPython based on the epdiy ESP32 driver (https://github.com/vroland/epdiy)

This a not ready for production use and I do not plan to continue development.

##  Caveats

- Mostly it works sometimes... mostly... mostly sometimes.
- Crashes occasionally on startup or creates a "fuzzy" display.
- To save IRAM space Bluetooth is not supported.
- I2S  is used to communicate with the display so, I2S is not availabe from MicroPython.
- The driver uses several large framebuffers (front, back, difference) and requires SPIRAM.

## Features
- Graphics primitives
- Selective updating of the display
- Writing text converted from True Type fonts
- Drawing text using Hershey vector fonts
- Drawing JPG's using the TJpgDec - Tiny JPEG Decompressor from http://elm-chan.org/fsw/tjpgd/00index.html


## Examples

See the examples folder for example programs and fonts.

## Methods

### init()

Initialize the ePaper display. This method must be called before any other method.


### deinit()

deinitialize the ePaper display

### power(state)

Enable or disable display power supply.

 - state(bool): True to enable power, False to disable.

### rotation(state)

Set display rotation.

- rotation(int): ROT_LANDSCAPE, ROT_PORTRAIT, INVERTED_LANDSCAPE, INVERTED_PORTRAIT

### width()

Return logical display width.

- Returns (int): logical display width

### height()

Return logical display height.

- Returns (int): logical display height

### push(color, time)

Push pixel of given color directly to the display

- color: Color to push to the display
- time: pulse time in microseconds

### clear()

Clear the entire screen.

### show({x, y, w, h})

Display framebuffer or area of the framebuffer on the screen.

- draw_mode: The draw mode to use. (default: MODE_GC16)
     - MODE_GC16: Go from any grayscale value to another with a flashing update.
     - MODE_GL16: Go from any grayscale value to another with a non-flashing update.

- x: X coordinate of the top left corner of the display area to show.
- y: Y coordinate of the top left corner of the display area to show.
- w: Width of the display area to show.
- h: Height of the display area to show.

- Returns (int): EpdDrawError Code

### pixel(x, y, color)

Draw a pixel in the framebuffer.

- x: Horizontal position in pixels.
- y: Vertical position in pixels.
- color: The gray value of the line (0-255);

### hline(x, y, length, color)

Draw a horizontal line to the framebuffer.

- x(int): Horizontal start position in pixels.
- y(int): Vertical start position in pixels.
- length(int): Length of the line in pixels.
- color(int): The gray value of the line (0-255);

### vline(x, y, length, color)

Draw a vertical line to the framebuffer.

- x(int): Horizontal start position in pixels.
- y(int): Vertical start position in pixels.
- length(int): Length of the line in pixels.
- color(int): The gray value of the line (0-255);

### circle(x, y, radius, color)

Draw a circle with given center and radius

- x(int): Center-point x coordinate
- y(int): Center-point y coordinate
- radius(int): Radius of the circle in pixels
- color(int): The gray value of the line (0-255);

### fill_circle(x, y, radius, color )

Draw a circle with fill with given center and radius

- x: Center-point x coordinate
- y: Center-point y coordinate
- radius: Radius of the circle in pixels
- color: The gray value of the line (0-255);

### rect(x, y, width, height, color)

Draw a rectanle with no fill color

- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels
- color(int): The gray value of the line (0-255);

### fill_rect(x, y, width, height, color)

Draw a rectangle with fill color

- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels
- color(int): The gray value of the line (0-255);

### line(x0, y0, x1, y1, color)

Draw a line from x0, y0 to x1, y1 with given color

- x0(int): Start point x coordinate
- y0(int): Start point y coordinate
- x1(int): End point x coordinate
- y1(int): End point y coordinate
- color(int): The gray value of the line (0-255);

### triangle(x0, y0, x1, y1, x2, y3, color)

Draw a triangle with no fill color

- x0(int): Vertex #0 x coordinate
- y0(int): Vertex #0 y coordinate
- x1(int): Vertex #1 x coordinate
- y1(int): Vertex #1 y coordinate
- x2(int): Vertex #2 x coordinate
- y2(int): Vertex #2 y coordinate
- color: The grey value of the line (0-255);

### fill_triangle(x0, y0, x1, y1, x2, y3, color)

Draw a triangle with color fill

- x0(int): Vertex #0 x coordinate
- y0(int): Vertex #0 y coordinate
- x1(int): Vertex #1 x coordinate
- y1(int): Vertex #1 y coordinate
- x2(int): Vertex #2 x coordinate
- y2(int): Vertex #2 y coordinate
- color(int): The gray value of the line (0-255);

### copy_bitmap(bitmnap, x, y, width, height)

Copy bitmap to the framebuffer at location x, y

- bitmap: bitmap data (4 bits per pixel, 2 pixels per byte)
- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels

### write_len(font, s)

Returns the pixel width of the string if written using the specified font.

- font(font_module): Font module to use
- s(string): String to use

- Returns  (int): pixel width

### write(font, string, x, y[, fg, bg])

Write string to framebuffer using a converted true-type font module starting at x, y, optionally
  using fg as foreground color and bg as background color. Transparancy for fg or bg can be specified
  by using TRANSPARENT.

- font(font_module): Font module to use
- string(string): String to write to framebuffer
- x(int): Column to start writing left edge of character.
- y(int): Row to start writing top edge of character.
- fg(optinal int): color to use as forground color, or TRANSPARENT
- bg(optinal int): color to use as background color, or TRANSPARENT

### draw_len(font, s)

Returns the pixel width of the string if written using the specified hershey font.

- font(hershey_module): Hershey font module to use
- s(string): String to draw

- Returns  (int): pixel width

### draw(font, string, x, y[, fg])

Draw string to framebuffer using a Hershey font module starting at x, y, optionally using fg as foreground color.

- font(hershey_module): Hershey Font module to use
- string(string): String to draw to framebuffer
- x(int): Column to start writing left edge of character.
- y(int): Row to start writing bottom edge of character.
- fg(optinal int): color to use as forground color.

### jpg(filename, x ,y [, mode])

Draw jpg from a file at x, y using FAST mode or SLOW mode

- filename(ste): Filename of the jpg file
- x(int): Beginning column for the left edge of the jpg
- y(int): Beginning Row for the top eddge of the jpg
- mode(int): FAST or SLOW mode,

  FAST mode is the default and requires memory to be allocated equal
  to the uncompressed size of the jpg bitmap + 3800 bytes.

  SLOW mode will draw the image a piece at a time using the Minimum Coded Unit (MCU, typically a
  multiple of 8x8) of the image and requires memory to be allocated for the uncompressed bitmap size of the Minimum Coded Unit + 3800 bytes.
