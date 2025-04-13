import t547
from time import sleep
import random

from hellofontlib import AbrilFatface
from hellofontlib import AmaticSC
from hellofontlib import Anton
from hellofontlib import BarlowCondensed
from hellofontlib import BebasNeue
from hellofontlib import BhuTukaExpandedOne
from hellofontlib import ComforterBrush
from hellofontlib import Hubballi
from hellofontlib import IndieFlower
from hellofontlib import Lato
from hellofontlib import LibreBaskerville
from hellofontlib import Lobster
from hellofontlib import Oxygen
from hellofontlib import Pacifico
from hellofontlib import PermanentMarker
from hellofontlib import Praise
from hellofontlib import Prompt
from hellofontlib import Roboto
from hellofontlib import ShadowsIntoLight
from hellofontlib import SyneMono

def cycle(p):
    """return the next item in a list"""
    try:
        len(p)
    except TypeError:
        cache = []
        for i in p:
            yield i
            cache.append(i)

        p = cache
    while p:
        yield from p

FONTS = cycle([
    AbrilFatface, AmaticSC, Anton, BarlowCondensed, BebasNeue, BhuTukaExpandedOne, ComforterBrush,
    Hubballi, IndieFlower, Lato, LibreBaskerville, Lobster, Oxygen, Pacifico, PermanentMarker,
    Praise, Prompt, Roboto, ShadowsIntoLight, SyneMono])


def collide(a_col, a_row, a_width, a_height, b_col, b_row, b_width, b_height):
    '''return true if two rectangles overlap'''
    return (a_col + a_width >= b_col and a_col <= b_col + b_width
            and a_row + a_height >= b_row and a_row <= b_row + b_height)


display = t547.T547()
display.init()
display.clear()
display.rotation(display.ROT_PORTRAIT)
display.power(True)

width = display.width()
height = display.height()
hellos = []
attemps = 250

while True:
    font = next(FONTS)
    pixels = display.write_len(font, "Hello!")

    atempt = 0
    while atempt < attemps:

        col = random.randint(0, width-pixels )
        row = random.randint(0, height-font.HEIGHT)
        if any(
                collide(
                    col,
                    row,
                    pixels,
                    font.HEIGHT,
                    hello[0],
                    hello[1],
                    hello[2],
                    hello[3],
                ) for hello in hellos):
            atempt += 1
        else:
            break

    if atempt == attemps:
        sleep(5)
        display.clear()
        hellos = []

    hellos.append((col, row, pixels, font.HEIGHT ))

    display.write(font, "Hello!", col, row, 0, display.TRANSPARENT)
    display.show(display.MODE_GL16, col, row, pixels, font.HEIGHT)
