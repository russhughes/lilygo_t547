# Lilygo T5 4.7 E-Paper display driver for MicroPython

![Mini Mahjong opening screen on the LilyGO T5 4.7](examples/mahjong/board.png)

*Now with 100% more Mahjong!*

This driver targets the original LilyGO T5 4.7 with an ESP32, 16 MB flash,
PSRAM and a 960 × 540 e-paper panel.

**Driver credit and license.** Both firmware images use [epdiy](https://github.com/vroland/epdiy)
by Valentin Roland and contributors, modified by Russ Hughes for the T547
and MicroPython. The library and its use are covered by the
[GNU LGPL v3](src/epd_driver/LICENSE), which incorporates [GNU GPL v3](LICENSES/GPL-3.0.txt).
See the [dated changes](src/epd_driver/README.md) and
[firmware sources and relinking instructions](firmware/README.md).

The original Mini Mahjong code and artwork are [MIT licensed](examples/mahjong/LICENSE).
See [component licenses](LICENSE.md) for the scope and third-party credits.

## Hardware and firmware requirements

- To save IRAM space Bluetooth is not supported.
- The panel uses I2S, so this firmware disables `machine.I2S`.
- The driver uses several large framebuffers (front, back, difference) and requires SPIRAM.

## Firmware

The standard [firmware.bin](firmware/firmware.bin) boots into MicroPython
with the [L58Touch driver](examples/mahjong/l58_touch.py) built in.
The dedicated [mahjong.bin](firmware/mahjong.bin) starts Mini Mahjong on
power-up with the game, artwork and touch driver built in. See the
[Mahjong installation and upgrade instructions](examples/mahjong/README.md#dedicated-mahjong-firmware).

To rebuild either packaged image, follow the [release instructions](firmware/README.md).
The commands below build the development driver, including experimental
region updates, from MicroPython **v1.29.0** with ESP-IDF **v5.5.2**.
[MicroPython ESP32 build prerequisites](https://github.com/micropython/micropython/blob/v1.29.0/ports/esp32/README.md#building-the-firmware)

With ESP-IDF activated, set `T547_DIR` to the absolute path to this repository.
Run the following from the root of the MicroPython source tree.

```sh
make -C mpy-cross
make -C ports/esp32 BOARD_DIR="$T547_DIR/boards/LILYGO_T5_47" submodules
cd ports/esp32
idf.py -D MICROPY_BOARD=LILYGO_T5_47 \
    -D MICROPY_BOARD_DIR="$T547_DIR/boards/LILYGO_T5_47" \
    -D USER_C_MODULES="$T547_DIR/src/micropython.cmake" -B build-t547 build
```

### Flashing

For an upgrade that keeps the original 16 MB partition layout, flash the
bootloader, partition table, and application separately. This preserves the
filesystem and NVS partitions. From the ESP32 port directory, run the following
with the board’s serial port in place of `/dev/ttyACM0`.

```sh
cd build-t547
python -m esptool --chip esp32 --port /dev/ttyACM0 --baud 460800 write_flash @flash_args
```

For a fresh installation, the combined [firmware image](firmware/firmware.bin)
can be flashed at `0x1000`. Its padding covers the NVS region.
[esptool flash-writing reference](https://docs.espressif.com/projects/esptool/en/release-v4/esp32/esptool/basic-commands.html#write-binary-data-to-flash-write-flash)

### Upgrading Python files

If an existing `.mpy` file fails to import, rebuild it from its Python source
with the `mpy-cross` built from MicroPython v1.29.0. For example, use
[logo.py](examples/logo.py) to rebuild `logo.mpy` for the bitmap demo.

## Quick start

```python
import t547

display = t547.T547()
display.init()
try:
    display.power(True)
    display.fill_rect(40, 40, 200, 100, 0)
    result = display.show()
    if result:
        raise RuntimeError("display update failed", result)
finally:
    display.deinit()
```

Drawing calls write to the front framebuffer. Call `show()` to refresh the panel.
For drawing colors, use integers from 0 (black) through 255 (white). The panel
uses the upper four bits for 16 shades of gray.

### Touch input

On the original ESP32 T5 4.7, import `L58Touch` directly from the firmware.
This example prints single-finger releases in landscape coordinates.

```python
from machine import Pin, SoftI2C
from l58_touch import L58Touch
from time import sleep_ms

touch = L58Touch(SoftI2C(scl=Pin(14), sda=Pin(15)), 0x5A)
while True:
    count = touch.scan_point()
    for _ in range(count):
        finger, x, y, weight, status = touch.get_point()
        if count == 1 and status == 0:
            print(x, 539 - y)
    sleep_ms(15)
```

Press Ctrl-C to stop. If you previously copied `l58_touch.py` onto the
device, that file may take precedence over the built-in module.

## Examples

The firmware includes the [Hershey fonts](examples/hershey_fonts) and the
[converted TrueType fonts](examples/truetype_fonts). The
[Hello demo](examples/hello/hello.py) comes with 20 font modules compiled for
MicroPython 1.29.0. From the driver repository, copy the package to the board
and run the demo.

```sh
cd examples/hello
mpremote connect /dev/ttyACM0 fs cp -r hellofontlib :
mpremote connect /dev/ttyACM0 run hello.py
```

The demo runs continuously until interrupted.

To regenerate the bundled modules, install `freetype-py` for the host Python
used by `utils/font2bitmap.py` and put the MicroPython v1.29.0 `mpy-cross` on
your `PATH`. Run `bash make_hellofontlib` from
`examples/hello/truetype-fonts` to rebuild `hellofontlib`.
[Hello font notices](examples/hello/truetype-fonts/FONT-NOTICES.txt)

## API

### `t547.T547(temp=22)`

Allocate the framebuffers. `temp` is the temperature in °C used to select the
refresh waveform. Call `init()` before using the panel.

### init()

Initialize the display hardware in landscape orientation, with panel power off.
Only one instance can own the hardware at a time. The first powered `show()`
flashes the panel to establish a white baseline unless `clear()` has already
done so.

### deinit()

Power down the panel and release its hardware resources. A MicroPython soft
reset also releases those resources. The panel retains its last image until
the next clear or refresh.

### power(state)

Pass `True` to turn on panel power or `False` to turn it off.

### rotation(rotation)

Set the orientation using `display.ROT_LANDSCAPE`, `display.ROT_PORTRAIT`,
`display.INVERTED_LANDSCAPE`, or `display.INVERTED_PORTRAIT`.

### width()

Return the current logical width in pixels, 960 in landscape or 540 in portrait.

### height()

Return the current logical height in pixels, 540 in landscape or 960 in portrait.

### push(time, color)

Send a pulse directly to the powered display. The next `show()` reestablishes
the white baseline.

Use a pulse duration from 1 to 3276 microseconds and a drive code of
`0` to darken, `1` to lighten, or `2` for no drive. Code `3` sends the
raw two-bit pattern `11` to every pixel.

### clear()

Flash the entire screen to white and reset the framebuffer. If the panel was off,
`clear()` powers it for the duration of the clear.

### show(), show(mode), show(mode, x, y, width, height)

Refresh the whole panel or a rectangle in the current orientation. Call
`power(True)` before `show()`. The rectangle starts at `(x, y)` and its
dimensions are in pixels.

- `display.MODE_GL16` is the default and uses a non-flashing update waveform.
- `display.MODE_GC16` uses a flashing update waveform.

A refresh returns `0` on success or a bitmask of
[draw errors](src/epd_driver/epd_driver.h). The startup clear can still flash
when using `MODE_GL16`.

### show_regions(regions)

The standard image uses the earlier driver because missing pixels were
reported on an experimental build. The dedicated Mahjong image includes
this method and uses separate updates by default. Check
`hasattr(display, "show_regions")` before use.

Refresh several areas in **one GL16 waveform sequence**. This is useful when
a single action changes distant parts of the screen, such as a game tile
and a score. Call `power(True)` first, as for `show()`.

```python
# Start from a known white screen.
display.fill_rect(0, 0, display.width(), display.height(), 255)
display.show()

# Draw three bars in memory. Show only the outer two together.
left = (100, 220, 80, 100)
middle = (440, 220, 80, 100)
right = (780, 220, 80, 100)
for x, y, w, h in (left, middle, right):
    display.fill_rect(x, y, w, h, 0)
result = display.show_regions([left, right])
# The middle bar is still pending until explicitly refreshed.
if result == 0:
    display.show(display.MODE_GL16, *middle)
```

Pass a list or tuple of `(x, y, width, height)` lists or tuples, using
integer pixel coordinates in the current orientation. Rectangles may
overlap. Each must have positive dimensions and fit entirely on the
display. Invalid bounds raise `ValueError` before any refresh starts.
The return value follows `show()`. An empty list returns zero immediately.
The first nonempty update can still clear the panel to establish a baseline.

E-paper moves pigment over a series of phases. Even a transition from a
gray shade to itself can apply pulses. The driver marks gaps and unchanged
pixels in its existing difference buffer and sends a no-drive command for
them in every phase. Only the requested pixels are committed to the back
buffer after a successful update. Use `show()` for a flashing GC16 refresh.

The [Mahjong example](examples/mahjong/README.md) uses separate calls by
default. Use `play.run(batched=True)` to try this experimental method on
supported firmware.

### pixel(x, y, color)

Draw a pixel in the framebuffer.

- x: Horizontal position in pixels.
- y: Vertical position in pixels.
- color: Pixel color (0–255).

### hline(x, y, length, color)

Draw a horizontal line to the framebuffer.

- x(int): Horizontal start position in pixels.
- y(int): Vertical start position in pixels.
- length(int): Length of the line in pixels.
- color(int): Grayscale color (0–255).

### vline(x, y, length, color)

Draw a vertical line to the framebuffer.

- x(int): Horizontal start position in pixels.
- y(int): Vertical start position in pixels.
- length(int): Length of the line in pixels.
- color(int): Grayscale color (0–255).

### circle(x, y, radius, color)

Draw a circle outline in the framebuffer.

- x(int): Center-point x coordinate
- y(int): Center-point y coordinate
- radius(int): Radius of the circle in pixels
- color(int): Grayscale color (0–255).

### fill_circle(x, y, radius, color)

Draw a filled circle in the framebuffer.

- x: Center-point x coordinate
- y: Center-point y coordinate
- radius: Radius of the circle in pixels
- color: Grayscale color (0–255).

### rect(x, y, width, height, color)

Draw a rectangle outline in the framebuffer.

- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels
- color(int): Grayscale color (0–255).

### fill_rect(x, y, width, height, color)

Draw a filled rectangle in the framebuffer.

- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels
- color(int): Grayscale color (0–255).

### line(x0, y0, x1, y1, color)

Draw a line from x0, y0 to x1, y1 with given color

- x0(int): Start point x coordinate
- y0(int): Start point y coordinate
- x1(int): End point x coordinate
- y1(int): End point y coordinate
- color(int): Grayscale color (0–255).

### triangle(x0, y0, x1, y1, x2, y2, color)

Draw a triangle outline in the framebuffer.

- x0(int): Vertex #0 x coordinate
- y0(int): Vertex #0 y coordinate
- x1(int): Vertex #1 x coordinate
- y1(int): Vertex #1 y coordinate
- x2(int): Vertex #2 x coordinate
- y2(int): Vertex #2 y coordinate
- color: Grayscale color (0–255).

### fill_triangle(x0, y0, x1, y1, x2, y2, color)

Draw a filled triangle in the framebuffer.

- x0(int): Vertex #0 x coordinate
- y0(int): Vertex #0 y coordinate
- x1(int): Vertex #1 x coordinate
- y1(int): Vertex #1 y coordinate
- x2(int): Vertex #2 x coordinate
- y2(int): Vertex #2 y coordinate
- color(int): Grayscale color (0–255).

### copy_bitmap(bitmap, x, y, width, height)

Copy a packed grayscale bitmap to physical framebuffer coordinates `(x, y)` in
the native landscape orientation. Each byte stores two 4-bit pixels, with the
left pixel in the low nibble. Each row occupies `(width + 1) // 2` bytes.

- x(int): Top left corner x coordinate
- y(int): Top left corner y coordinate
- width(int): Width in pixels
- height(int): Height in pixels

### write_len(font, text)

Return the advance width in pixels for a string in a converted TrueType font.

### write(font, text, x, y[, fg[, bg]])

Draw text using a converted TrueType font module. `(x, y)` is the upper-left
starting position. The default foreground is black and the default background
is white. Use `display.TRANSPARENT` for either color to preserve the pixels it
would otherwise cover.

### draw_len(font, text[, scale])

Return the advance width in pixels for a Hershey vector font. Pass a string or
an integer character code. The default scale is `1.0`.

### draw(font, text, x, y[, fg[, scale]])

Draw text using a Hershey vector font module. Pass a string or an integer
character code. `x` sets the horizontal start and `y` sets the vertical origin
for the font’s strokes. The default foreground is black and the default scale
is `1.0`.

### jpg(filename, x, y[, mode])

Decode a JPEG file to grayscale in the framebuffer at the upper-left
position `(x, y)`. Call `show()` to display it. Both `display.FAST` (the
default) and `display.SLOW` decode block by block using a 3,800-byte working
buffer. [TJpgDec decoder](https://elm-chan.org/fsw/tjpgd/00index.html)
