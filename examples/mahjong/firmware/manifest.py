"""MicroPython manifest for the original ESP32 T5 4.7 Mahjong image."""
from pathlib import Path

include("$(PORT_DIR)/boards/manifest.py")
freeze(".", "main.py")
freeze("..", ("game.py", "play.py", "saves.py", "screen.py", "tiles.py", "l58_touch.py"))

# The freezer accepts Python modules. Wrap the exact desktop-generated
# bitmap stream in a bytes constant so a blank board needs no file upload.
generated = Path("../../../.notes/mahjong-frozen")
generated.mkdir(parents=True, exist_ok=True)
source = generated / "mahjong_ui.py"
content = "UI = " + repr(Path("../ui.bin").read_bytes()) + "\n"
if not source.exists() or source.read_text() != content:
    source.write_text(content)
freeze(str(generated), source.name)
