import t547
from time import sleep
import random

display = t547.T547()
display.init()
display.power(True)
display.clear()

display.rotation(display.ROT_PORTRAIT)
width = display.width()
height = display.height()

rect_size = random.randint(100, 250)

while True:
    x = random.randint(0, width - rect_size)
    y = random.randint(0, height - rect_size)
    display.fill_rect(x, y, rect_size, rect_size, random.randint(0, 0xf0))
    display.show(display.MODE_GL16, x, y, rect_size, rect_size)
