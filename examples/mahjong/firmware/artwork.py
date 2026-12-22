"""Rebuild the artwork in ui.bin with Python 3 and Pillow."""
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Russ Hughes

from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
FONTS = HERE.parent / "truetype_fonts"
sys.path.insert(0, str(HERE))

from game import NAMES
from screen import (BUTTONS, TOGGLE, NAME, WIN, PROMPT, MESSAGES, BUTTON_W,
                    BUTTON_H, CONFIRM_ACTIONS, HINT_MESSAGE, button_center)
from tiles import GROUND, INK, MID, PAPER, rounded


class Surface:
    """Implement the T547 drawing calls used by Screen with a Pillow image."""
    def __init__(self, size):
        self.image = Image.new("L", size, GROUND)
        self.pen = ImageDraw.Draw(self.image)

    def fill_rect(self, x, y, w, h, color):
        # Pillow includes both endpoints. The display takes width and height.
        self.pen.rectangle((x,y,x+w-1,y+h-1), color)

    def fill_circle(self, x, y, r, color):
        self.pen.ellipse((x-r,y-r,x+r,y+r), color)

    def fill_triangle(self, x1, y1, x2, y2, x3, y3, color):
        self.pen.polygon([(x1,y1),(x2,y2),(x3,y3)], color)

    def label(self, x, y, text, size, serif=False):
        family = "NotoSerif" if serif else "NotoSans"
        font = ImageFont.truetype(str(FONTS / (family+"-Regular.ttf")), size)
        self.pen.text((x,y), text, font=font, anchor="mm", fill=INK)

    def packed(self, box):
        """Pack an even-width crop in T547 order, left pixel in the low nibble."""
        pixels = self.image.crop(box).tobytes()
        return bytes((a >> 4) | (b & 240) for a,b in zip(pixels[::2],pixels[1::2]))


def controls(d):
    """Draw the button strip using the same order and centers as Screen.tap."""
    for i, name in enumerate(BUTTONS):
        x, y = button_center(name)
        left, top = x - BUTTON_W//2, y - BUTTON_H//2
        rounded(d, left, top, BUTTON_W, BUTTON_H, 10, INK)
        rounded(d, left+2, top+2, BUTTON_W-4, BUTTON_H-4, 8, PAPER)
        d.label(x, y+17, name, 23)
        y -= 17
        if i == 0:
            d.pen.line([(x-10,y-5),(x+3,y-5),(x+10,y),(x+10,y+6),(x+6,y+10),(x-2,y+10)],INK,3)
            d.fill_triangle(x-14,y-5,x-4,y-13,x-4,y+3,INK)
        elif i == 1:
            d.fill_circle(x,y-4,10,INK)
            d.fill_circle(x,y-4,7,PAPER)
            d.fill_rect(x-5,y+5,11,3,INK)
            d.fill_rect(x-4,y+10,9,3,INK)
        elif i == 2:
            d.pen.arc((x-12,y-12,x+12,y+12), 170, 470, INK, 3)
            d.fill_triangle(x-13,y+1,x-16,y-9,x-6,y-5,INK)
        else:
            for j in (-5,4):
                rounded(d,x+j-9,y+j-11,18,23,3,INK)
                rounded(d,x+j-6,y+j-8,12,17,1,PAPER)
            d.fill_circle(x+4,y+4,3,INK)


def celebration():
    """Draw a still mountain landscape for the cleared playfield."""
    w, h = WIN[2:]
    d = Surface((w, h))
    p = d.pen
    rounded(d, 0, 0, w, h, 14, INK)
    rounded(d, 3, 3, w-6, h-6, 11, PAPER)
    d.label(274, 46, "M I N I    M A H J O N G", 16)
    d.label(274, 98, "Well played!", 53, True)
    d.label(274, 149, "All 16 pairs matched", 21)
    # Build the scene from the distant sun to the near shore.
    p.ellipse((301, 187, 413, 299), fill=170)
    for x, y, length in ((284,211,48), (377,224,62), (290,251,76)):
        p.line((x, y, x+length, y), fill=PAPER, width=4)
    p.polygon([(4,331),(93,249),(122,270),(214,188),(311,278),
               (359,252),(441,319),(544,290),(544,360),(4,360)], 187)
    p.polygon([(173,227),(214,188),(257,228),(228,213),(218,222),
               (205,209)], PAPER)
    p.polygon([(4,282),(97,313),(171,266),(242,311),(291,290),
               (385,343),(544,254),(544,370),(4,370)], 119)
    p.rectangle((4,355,543,409), fill=221)
    for y, length in ((358,78),(365,55),(371,88),(377,38),(384,63),(392,32)):
        p.line((359-length//2,y,359+length//2,y),fill=PAPER,width=3)
    for x,y in ((264,215),(286,198),(252,191)):
        p.line([(x-10,y-4),(x-4,y-3),(x,y+1),(x+5,y-4),(x+11,y-5)],INK,2)
    # Three sweeping roofs echo the pagoda tile.
    for y, r in ((251,32),(278,42),(305,53)):
        p.rectangle((102,y+12,138,y+32),INK)
        for x in (109,119,129):
            p.rectangle((x,y+18,x+3,y+26),PAPER)
        p.polygon([(120,y-8),(120-r+10,y+9),(120-r,y+6),(120-r+7,y+16),
                   (120+r-7,y+16),(120+r,y+6),(120+r-10,y+9)], INK)
    p.line((120,222,120,248),INK,3)
    d.fill_circle(120,230,4,INK)
    p.polygon([(4,321),(63,337),(111,331),(162,332),(252,360),(4,360)],INK)
    p.polygon([(543,300),(475,331),(444,343),(385,367),(543,367)],51)
    for x,y,r in ((476,336,16),(500,328,22),(520,323,11),(44,335,14)):
        for j in range(3):
            t = y-4*r+j*r
            p.polygon([(x,t),(x-r-j*2,t+2*r),(x+r+j*2,t+2*r)],INK)
        p.line((x,y-r,x,y+5),INK,4)
    for x,y,l in ((32,368,123),(94,376,86),(396,375,117),(433,383,40)):
        p.line((x,y,x+l,y),MID,3)
    d.label(274, 435, "Tap New Deal to play again", 21)
    return d.packed((0, 0, w, h))


def assets():
    """Bake static labels and icons so the board needs no font renderer.

    ui.bin has no header. Keep the order and dimensions in sync with
    Screen._load_assets and copy the regenerated file with the Python modules.
    """
    d = Surface((960,540))
    d.label(105,126,"M I N I",18)
    d.label(105,166,"Mahjong",37,True)
    d.fill_rect(48,221,114,2,MID)
    d.fill_circle(105,222,10,GROUND)
    d.pen.polygon([(105,215),(112,222),(105,229),(98,222)], INK)
    controls(d)
    with (HERE / "ui.bin").open("wb") as out:
        out.write(d.packed((8,96,200,240)))
        out.write(d.packed((772,46,936,494)))
        for n in range(10):
            digit = Surface((44,94))
            digit.label(22,49,str(n),74,True)
            out.write(digit.packed((0,0,44,94)))
        for message in MESSAGES:
            label = Surface((192,44))
            label.label(96,19,message,22)
            out.write(label.packed((0,0,192,44)))

        _, _, w, h = TOGGLE
        for checked in (False, True):
            toggle = Surface((w, h))
            rounded(toggle, 0, 0, w, h, 9, INK)
            rounded(toggle, 2, 2, w-4, h-4, 7, PAPER)
            toggle.label(103, 30, "Shade base", 20)
            toggle.pen.rectangle((12, 20, 34, 42), fill=INK if checked else PAPER,
                                 outline=INK, width=2)
            if checked:
                toggle.pen.line([(16, 30), (21, 35), (30, 25)], PAPER, 3)
            out.write(toggle.packed((0, 0, w, h)))

        for name in NAMES:
            label = Surface(NAME[2:])
            label.label(96, 13, name, 18)
            out.write(label.packed((0, 0, *NAME[2:])))
        out.write(celebration())

        w, h = PROMPT[2:]
        for action in ("Cancel",) + CONFIRM_ACTIONS:
            label = Surface((w, h))
            label.fill_rect(0, 0, w, h, PAPER)
            if action == "Cancel":
                label.label(w//2, 33, action, 24)
            else:
                label.label(w//2, 14, "Confirm", 18)
                label.label(w//2, 45, action, 24)
            out.write(label.packed((0, 0, w, h)))

        w, h = HINT_MESSAGE[2:]
        label = Surface((w, h))
        label.fill_rect(0, 0, w, h, PAPER)
        label.label(w//2, 17, "No moves", 25)
        label.label(w//2, 47, "Try Undo", 18)
        out.write(label.packed((0, 0, w, h)))


if __name__ == "__main__":
    assets()
