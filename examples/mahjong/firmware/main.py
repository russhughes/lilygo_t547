"""Frozen startup for the dedicated Mahjong image only."""
import errno
import os
import sys

# Prefer the matching frozen modules even after an older mpremote install.
sys.path.insert(0, ".frozen")
import play
from mahjong_ui import UI

# Only the alternating save files need a writable filesystem.
try:
    os.mkdir(play.ROOT)
except OSError as exc:
    if exc.args[0] != errno.EEXIST:
        raise

play.run(ui=UI)
