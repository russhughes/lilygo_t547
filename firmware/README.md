# T547 firmware releases

**Both images use epdiy by Valentin Roland and contributors.** Russ Hughes
modified the driver for the original ESP32 LilyGO T5 4.7. The library and
its use are covered by the [GNU LGPL v3](../src/epd_driver/LICENSE),
which incorporates the [GNU GPL v3](../LICENSES/GPL-3.0.txt).
See [dated driver changes](../src/epd_driver/README.md) and the
[component notices](../LICENSE.md). These images are supplied without warranty.

| Image | Startup | Driver source |
| --- | --- | --- |
| [firmware.bin](firmware.bin) | MicroPython REPL with L58Touch and fonts | [src](../src/) with [standard-driver.patch](standard-driver.patch) applied to a separate copy |
| [mahjong.bin](mahjong.bin) | [Mini Mahjong](../examples/mahjong/) with L58Touch and artwork | [src](../src/) including experimental region support, disabled in normal play |

The patch removes the experimental multi-region implementation from the
standard build. Both use the [same board and partition layout](../boards/LILYGO_T5_47/).
Use the source tree from the **same release** as the binary. The two images
are identified in [SHA256SUMS](SHA256SUMS).

## Source and redistribution

You may modify the LGPL-covered driver, rebuild and relink either application
with your modified driver, and reverse engineer the combined work to debug
those modifications. Keep the applicable copyright notices and license terms.

When sharing these binaries, provide this notice, [LGPL v3](../src/epd_driver/LICENSE) and
[GPL v3](../LICENSES/GPL-3.0.txt), and the [other component notices](../LICENSE.md)
with each copy. Offer the matching source, patch, application code, artwork
and build instructions alongside the download at no extra charge. Include
the dependency versions below or provide equivalent source access and keep
it available. A standalone binary omits those materials.

## Build and relink

Use a Linux shell with [ESP-IDF v5.5.2](https://github.com/espressif/esp-idf/tree/v5.5.2)
installed and activated. Follow the [MicroPython ESP32 prerequisites](https://github.com/micropython/micropython/blob/v1.29.0/ports/esp32/README.md).
The builds used [MicroPython v1.29.0](https://github.com/micropython/micropython/tree/v1.29.0)
with its pinned [micropython-lib](https://github.com/micropython/micropython-lib/tree/ee4bb8ff139e24c42b739935fbd8ec7c4d061e02)
and the ESP-IDF component manager with
[lan867x 1.0.3](https://components.espressif.com/components/espressif/lan867x/versions/1.0.3)
and [mdns 1.3.2](https://components.espressif.com/components/espressif/mdns/versions/1.3.2).

Start at the root of this repository. Use a new working directory for each
build so the standard and game manifests cannot share cached settings.

```sh
T547_DIR="$PWD"
mkdir -p "$T547_DIR/.notes"
WORK=$(mktemp -d "$T547_DIR/.notes/relink.XXXXXX")
B="$WORK/build"
git clone --branch v1.29.0 --depth 1 https://github.com/micropython/micropython.git "$WORK/micropython"
cd "$WORK/micropython"
make -C mpy-cross
make -C ports/esp32 BOARD_DIR="$T547_DIR/boards/LILYGO_T5_47" submodules
cd ports/esp32
cp -R "$T547_DIR/src" "$WORK/driver"
```

Choose **one** of these two steps in the same shell.

**Standard** — apply the patch once, before making your own driver edits.

```sh
patch -d "$WORK/driver" -p1 < "$T547_DIR/firmware/standard-driver.patch"
MANIFEST="$T547_DIR/boards/LILYGO_T5_47/manifest.py"
```

**Mahjong** — use the unpatched driver and the game manifest.

```sh
MANIFEST="$T547_DIR/examples/mahjong/firmware/manifest.py"
```

The game manifest freezes the Python modules and converts the supplied
`ui.bin` to a bytes constant. To change the graphics, edit
[artwork.py](../examples/mahjong/firmware/artwork.py) and run
`python3 -B "$T547_DIR/examples/mahjong/firmware/artwork.py"` with Pillow
installed. The original artwork used Pillow 10.2.0. The generator uses the
[included fonts](../examples/truetype_fonts/) and replaces `ui.bin`.

**For either image**, edit the library in `$WORK/driver` as desired and
run the following from `ports/esp32`. This compiles the C module, freezes
the selected Python files and links them into a new application.

```sh
idf.py -D MICROPY_BOARD=LILYGO_T5_47 \
    -D MICROPY_BOARD_DIR="$T547_DIR/boards/LILYGO_T5_47" \
    -D USER_C_MODULES="$WORK/driver/micropython.cmake" \
    -D MICROPY_FROZEN_MANIFEST="$MANIFEST" -B "$B" build
python makeimg.py "$B/sdkconfig" "$B/bootloader/bootloader.bin" \
    "$B/partition_table/partition-table.bin" "$B/micropython.bin" \
    "$B/firmware.bin" "$B/firmware.uf2"
```

## Install the rebuilt image

Use the original **16 MB ESP32 T547** and replace the port if needed.
For an existing installation with the matching partition table, write the
application only. This preserves NVS and the filesystem.

```sh
python -m esptool --chip esp32 --port /dev/ttyACM0 --baud 460800 write_flash 0x10000 "$B/micropython.bin"
```

For a **blank board**, write the combined image instead. Its padding
overwrites NVS. The output is named `firmware.bin` for either build.

```sh
python -m esptool --chip esp32 --port /dev/ttyACM0 --baud 460800 write_flash 0x1000 "$B/firmware.bin"
```

Press Reset to run the new image. The standard build starts the MicroPython
REPL on a clean filesystem. The dedicated build starts the game. Ctrl-C
in a serial terminal interrupts the game and returns to the REPL.
