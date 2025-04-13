import t547
import logo
from time import sleep
import random

display = t547.T547()
display.init()
display.power(True)
display.clear()

width = display.width()
height = display.height()

while True:
    x = random.randint(0, width - 200)
    y = random.randint(0, height - 200)
    display.copy_bitmap(logo.logo_data, x, y, logo.logo_width, logo.logo_height)
    display.show(display.MODE_GL16, x, y, logo.logo_width, logo.logo_height)
