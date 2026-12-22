# epdiy driver attribution and changes

This directory contains a modified port of [epdiy](https://github.com/vroland/epdiy)
by **Valentin Roland and contributors**. Copyright in the upstream code
remains with the respective authors. Thank you to everyone who developed
and maintained the driver on which this port depends.

Russ Hughes modified the driver for the LilyGO T5 4.7 and MicroPython.
The epdiy driver and its use are covered by the [GNU LGPL version 3](LICENSE),
which incorporates the [GNU GPL version 3](../../LICENSES/GPL-3.0.txt).
The modified driver is distributed under those terms, without warranty.

This notice covers the driver in this directory, the high-level interface
in [epd_highlevel.c](../epd_highlevel.c) and [epd_highlevel.h](../epd_highlevel.h),
and the MicroPython binding in [t547.c](../t547.c) and [t547.h](../t547.h).
The [other component notices](../../LICENSE.md) cover the separate file
helpers, JPEG decoder, game and dependencies.

## Modification history

Dates identify the first local record of the port and subsequent changes.

- **2025-04-12** — Russ Hughes recorded the T547 port in commit
  `2353a1c`. It adapts the epdiy drawing and display code to MicroPython
  objects, the T547 hardware and the 960 × 540 panel.
- **2026-12-21** — Russ Hughes updated the port for MicroPython 1.29.0
  and ESP-IDF 5.5.2 in commit `ecd3aba`. Changes include panel power,
  framebuffer state, task cleanup, I2S and RMT handling across soft resets.
- **2026-12-21** — The port gained microsecond frame pacing with an ESP
  timer. An experimental variant also adds masked multi-region GL16 updates
  and the `show_regions()` binding. The [firmware guide](../../firmware/README.md)
  explains which variant each image uses and how to modify and relink it.

The [upstream package metadata](https://github.com/vroland/epdiy/blob/10d54c0548c86fb3f2ea71bb4d2a23554551487e/library.json)
identifies Valentin Roland as author. This historical revision is a
reference for attribution. The precise upstream import commit is unknown.
