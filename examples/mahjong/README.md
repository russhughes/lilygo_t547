# Mini Mahjong for the LilyGO T5 4.7

![Opening Diamond deal with 16 pairs and two raised pagodas at the top center](board.png)

## How to play

Clear all 16 pairs. Tap two matching **free** tiles to remove them. A tile
is free when nothing covers it and either its left or right side is open
on the same layer. Both tiles must be free before you remove either one.

Try the two raised pagodas at the top center of the screenshot. The left
one is open on the left and the right one is open on the right. Tap a
selected tile again to deselect it.

| Control | What it does |
| --- | --- |
| **Undo** | Restores the last pair. |
| **Hint** | Highlights a playable pair or shows **No moves – Try Undo**. |
| **Restart** | Restores the original deal. |
| **New Deal** | Shuffles the pictures and advances to the next of six layouts. |
| **Shade base** | Darkens the bottom layer to make raised tiles easier to see. |

Restart and New Deal require confirmation. Tap the other button to confirm
or anywhere else to cancel. The game saves your deal, moves and shading
preference automatically.

The battery bars estimate charge from voltage. A USB plug means likely USB
power, regardless of charging status. A dash means the reading is unavailable
or unusually low.

## Dedicated Mahjong firmware

For the **original ESP32 T5 4.7 with 16 MB flash**, [mahjong.bin](../../firmware/mahjong.bin)
includes MicroPython, the display driver, [L58Touch](firmware/L58Touch-LICENSE.txt),
the game and artwork. It starts on boot and resumes your saved deal.

Run commands from the repository root with esptool 4.x. Replace
`/dev/ttyACM0` with your serial port if needed.

**Upgrading a T547 with the [same partition layout](../../boards/LILYGO_T5_47/partitions.csv)?**
Write only the application to keep your settings and saves.

```sh
mkdir -p .notes
dd if=firmware/mahjong.bin of=.notes/mahjong-app.bin bs=4096 skip=15
python -m esptool --chip esp32 --port /dev/ttyACM0 --baud 460800 write_flash 0x10000 .notes/mahjong-app.bin
```

**Blank board only.** The complete image includes the bootloader and
partition table. Flashing it overwrites NVS settings.

```sh
python -m esptool --chip esp32 --port /dev/ttyACM0 --baud 460800 write_flash 0x1000 firmware/mahjong.bin
```

## Load the game with mpremote

Choose this option to run Mahjong manually on the [standard T547 firmware](../../README.md).
Run the commands from the repository root.

Install `mpremote` and check the serial port.

```sh
python3 -m pip install mpremote
mpremote devs
```

Create the game directory on the device. Skip this step when updating.

```sh
mpremote connect /dev/ttyACM0 fs mkdir :mahjong
```

Copy the game and artwork together, then start the game. The standard
firmware includes L58Touch. On older builds, also copy
[`l58_touch.py`](l58_touch.py) into `/mahjong` before starting.

```sh
mpremote connect /dev/ttyACM0 fs cp examples/mahjong/game.py examples/mahjong/play.py \
    examples/mahjong/saves.py examples/mahjong/screen.py examples/mahjong/tiles.py \
    examples/mahjong/ui.bin :mahjong/
mpremote connect /dev/ttyACM0 exec "import sys; sys.path.insert(0,'/mahjong'); import play; play.run()"
```

Press Ctrl-C to stop. After a reset, repeat just the last command to resume.

## License

Copyright © 2026 Russ Hughes. The original game code and artwork are
available under the [MIT License](LICENSE). Keep that notice with copies
or substantial portions. [L58Touch](firmware/L58Touch-LICENSE.txt) has
its own MIT notice. The [Noto fonts](../truetype_fonts/LICENSE_OFL.txt)
and [firmware components](../../LICENSE.md) retain their own licenses.

The dedicated image uses [epdiy](https://github.com/vroland/epdiy) by
Valentin Roland and contributors, modified for MicroPython by Russ Hughes.
The driver and its use are covered by [LGPL v3](../../src/epd_driver/LICENSE)
and the incorporated [GPL v3](../../LICENSES/GPL-3.0.txt).
See [source and rebuild instructions](../../firmware/README.md).
