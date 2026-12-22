# Licenses and credits

This repository contains components with different licenses. Keep the
notices for the components you copy. The Mini Mahjong MIT license covers
the original game and artwork only.

## Display driver

Both [firmware images](firmware/README.md) use a modified version of
[epdiy](https://github.com/vroland/epdiy) by Valentin Roland and contributors.
Copyright in the original driver remains with its respective authors.
Russ Hughes adapted it to MicroPython on the LilyGO T5 4.7.

The library and its use are covered by the [GNU Lesser General Public
License version 3](src/epd_driver/LICENSE), incorporating the
[GNU General Public License version 3](LICENSES/GPL-3.0.txt).
The [driver notice](src/epd_driver/README.md) identifies the affected
files and dates of changes. See [firmware distribution and rebuilding](firmware/README.md)
for the corresponding source, build variants and installation steps.

## Mini Mahjong

Copyright © 2026 Russ Hughes. The [MIT License](examples/mahjong/LICENSE)
applies to the original code in `examples/mahjong/` and its `firmware/`
subdirectory, including the game rules, rendering, persistence, boot
script, build manifest and artwork generator. It also covers the original
tile designs, interface, victory illustration and original artwork in
`ui.bin` and `board.png`. Retain the copyright and permission notice.

The [L58Touch driver](examples/mahjong/l58_touch.py) is separately
copyright © 2022 Russ Hughes and carries its [own MIT license](examples/mahjong/firmware/L58Touch-LICENSE.txt).
The bundled fonts and other firmware components retain their own terms.

## Other components

| Component | Credit and license information |
| --- | --- |
| MicroPython | Copyright © 2013–2026 Damien P. George. [MIT license and component notices](LICENSES/MicroPython.txt). |
| ESP-IDF | Espressif Systems and contributors. [Apache License 2.0](LICENSES/ESP-IDF.txt). See the [SDK source](https://github.com/espressif/esp-idf/tree/v5.5.2) for individual component licenses. |
| MicroPython file helpers | Copyright © 2016 Dave Hylands. MIT notices in [mpfile.c](src/mpfile.c) and [mpfile.h](src/mpfile.h). |
| TJpgDec | Copyright © 2021 ChaN. Retain the [original notice and redistribution terms](src/tjpgd.c). |
| Noto Sans, Noto Sans Mono and Noto Serif | Copyright 2015 Google Inc. All Rights Reserved. [SIL Open Font License 1.1](examples/truetype_fonts/LICENSE_OFL.txt). |
| Inconsolata | Copyright 2006 The Inconsolata Project Authors. [SIL Open Font License 1.1](examples/truetype_fonts/LICENSE_OFL.txt). |
| Hershey vector fonts | Dr. A. V. Hershey created the fonts at the U.S. National Bureau of Standards. James Hurt of Cognition, Inc. created the original distribution format. See the [font collection](examples/hershey_fonts/README.md) and [distribution notice](https://github.com/kamalmostafa/hershey-fonts/blob/master/hershey-fonts/hershey.txt). |

The included license texts apply to their respective components. No
project-wide MIT license is granted for the firmware binaries.
