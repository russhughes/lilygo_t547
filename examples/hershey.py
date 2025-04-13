"""
hershey.py

    Demo program that draws greetings on display cycling thru hershey fonts and colors.

"""

import random
import utime
import t547

# Load several frozen fonts from flash

import greeks
import italicc
import italiccs
import meteo
import romanc
import romancs
import romand
import romanp
import romans
import scriptc
import scripts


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


FONTS = cycle(
    [greeks, italicc, italiccs, meteo, romanc, romancs, romand, romanp, romans, scriptc, scripts]
)


GREETINGS = cycle([
    "Ahoy", "Bonjour", "Bonsoir", "Buenos Dias", "Buenas tardes", "Buenas Noches", "Ciao", "Dude",
    "Good Morning", "Good Day", "Good Evening", "Hello", "Hey", "Hi", "Hiya", "Hola", "How Are You",
    "How Goes It", "Howdy", "How you doing", "Konnichiwa","Salut", "Shalom", "Welcome", "What's Up",
    'Yo!'])


def main():
    """Draw greetings on the display cycling thru Hershey fonts and colors"""

    display = t547.T547()
    display.init()
    display.power(True)

    width = display.width()
    height = display.height()

    while True:

        font = next(FONTS)
        greeting = next(GREETINGS)
        scale = 12
        while scale > 1 and (len := display.draw_len(font, greeting, scale)) > width:
            scale -= 1

        display.clear()

        display.draw(
            font,
            greeting,
            width // 2 - len // 2,
            height // 2 - font.HEIGHT // 2,
            0xf,
            scale)

        display.show(display.MODE_GL16)
        utime.sleep(5)


main()
