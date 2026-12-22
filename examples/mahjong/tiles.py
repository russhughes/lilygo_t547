"""Tile artwork for a T547-compatible drawing surface. No desktop imports."""

# W and H define the tappable face. DX and DY measure the distance
# between neighboring origins, including the gap between faces.
W, H = 84, 108
DX, DY = 90, 116
# Full painted bounds, including the solid edge and cast shadow.
WIDTH, HEIGHT = W + 5, H + 7
UPPER_WIDTH, UPPER_HEIGHT = W + 9, H + 12
# Multiples of 17 span all 16 gray levels from black to white.
INK, MID, EDGE, PAPER = 0, 102, 170, 255
GROUND = 221


def rounded(d, x, y, w, h, r, color):
    """Build a rounded rectangle from two strips and four corner disks."""
    d.fill_rect(x + r, y, w - 2*r, h, color)
    d.fill_rect(x, y + r, w, h - 2*r, color)
    for cx in (x + r, x + w - r - 1):
        for cy in (y + r, y + h - r - 1):
            d.fill_circle(cx, cy, r, color)


# Every symbol receives the face center and background gray. Use that
# gray for cutouts so a shaded tile never gets a bright white hole.
def tri(d, x, y, a, b, c, color=INK):
    """Translate three local vertices to absolute display coordinates."""
    d.fill_triangle(x+a[0], y+a[1], x+b[0], y+b[1], x+c[0], y+c[1], color)


def dots(d, x, y, face=PAPER):
    for i, j in ((-17,-22), (17,-22), (0,0), (-17,22), (17,22)):
        d.fill_circle(x+i, y+j, 11, INK)
        d.fill_circle(x+i, y+j, 7, face)
        d.fill_circle(x+i, y+j, 4, INK)


def bamboo(d, x, y, face=PAPER):
    for i, j in ((-12,-18), (5,-30)):
        for k in range(3):
            top = y+j+18*k
            d.fill_rect(x+i, top, 9, 16, INK)
            d.fill_rect(x+i-2, top, 13, 4, INK)
            d.fill_rect(x+i+2, top+5, 2, 10, EDGE)
    tri(d,x,y,(-10,-20),(-21,-22),(-28,-34))
    tri(d,x,y,(-8,-20),(-8,-29),(0,-37))
    tri(d,x,y,(13,-10),(18,-22),(30,-27))
    tri(d,x,y,(14,-9),(25,-9),(30,4))
    tri(d,x,y,(-12,14),(-24,8),(-29,-4))


def moon(d, x, y, face=PAPER):
    d.fill_circle(x-2, y+1, 28, INK)
    # An offset disk in the face color cuts a crescent out of the moon.
    d.fill_circle(x+10, y-8, 24, face)
    for i,j,r in ((14,-13,12), (3,1,6), (24,6,5)):
        tri(d,x+i,y+j,(0,-r),(-r//3,0),(r//3,0))
        tri(d,x+i,y+j,(0,r),(-r//3,0),(r//3,0))
        tri(d,x+i,y+j,(-r,0),(0,-r//3),(0,r//3))
        tri(d,x+i,y+j,(r,0),(0,-r//3),(0,r//3))


def peaks(d, x, y, face=PAPER):
    d.fill_circle(x+15, y-20, 9, MID)
    tri(d,x,y,(-31,19),(-7,-25),(18,19))
    tri(d,x,y,(5,19),(19,-7),(32,19))
    tri(d,x,y,(-17,2),(-7,-16),(3,2),face)
    tri(d,x,y,(-19,3),(-10,-4),(-5,3))
    tri(d,x,y,(-6,3),(-1,-2),(5,3))
    d.fill_rect(x-21,y+24,42,4,INK)


def lotus(d, x, y, face=PAPER):
    tri(d,x,y,(0,-31),(-10,-9),(10,-9))
    tri(d,x,y,(0,14),(-10,-9),(10,-9))
    # Reflect the petals across the center by changing the sign of x.
    for s in (-1,1):
        tri(d,x,y,(s*24,-17),(s*14,-10),(s*19,2))
        tri(d,x,y,(s*14,-10),(s*4,14),(s*19,2))
        tri(d,x,y,(s*32,-1),(s*24,2),(s*22,14))
        tri(d,x,y,(s*24,2),(s*6,17),(s*22,14))
        tri(d,x,y,(s*31,19),(s*10,21),(s*16,27),MID)
    d.fill_rect(x-8,y+21,16,5,INK)


def fish(d, x, y, face=PAPER):
    tri(d,x,y,(-20,0),(-8,-18),(11,-12))
    tri(d,x,y,(-20,0),(11,-12),(17,4))
    tri(d,x,y,(-20,0),(17,4),(4,17))
    tri(d,x,y,(10,0),(30,-16),(26,0))
    tri(d,x,y,(10,0),(30,16),(26,0))
    d.fill_circle(x-13,y-2,10,INK)
    d.fill_circle(x-14,y-3,4,face)
    tri(d,x,y,(-6,0),(7,-7),(5,4),face)
    d.fill_circle(x-26,y-21,4,INK)
    d.fill_circle(x-19,y-32,3,MID)
    d.fill_rect(x-22,y+23,29,4,MID)
    d.fill_rect(x-4,y+31,23,3,INK)


def pagoda(d, x, y, face=PAPER):
    d.fill_rect(x-2,y-36,5,13,INK)
    for j,r in ((-27,21),(-8,26),(11,31)):
        tri(d,x,y,(0,j),(-r,j+12),(r,j+12))
        d.fill_rect(x-r,y+j+11,2*r+1,4,INK)
        for i in (-12,7):
            d.fill_rect(x+i,y+j+14,6,8,INK)
    d.fill_rect(x-21,y+32,43,4,INK)


def crane(d, x, y, face=PAPER):
    tri(d,x,y,(-10,6),(-19,-30),(9,-1))
    tri(d,x,y,(-6,9),(29,-22),(11,10),MID)
    tri(d,x,y,(-16,11),(30,2),(-2,24))
    tri(d,x,y,(-20,-11),(-6,10),(-16,13))
    tri(d,x,y,(-29,-3),(-20,-11),(-17,-6))


SYMBOLS = (dots, bamboo, moon, peaks, lotus, fish, pagoda, crane)


def draw_tile(d, x, y, symbol, selected=False, layer=0, shaded=False):
    """Paint shadow, edge, border, face and symbol in that order.

    Layer 2 gets a double rim to distinguish the summit. The optional
    base shading stays constant when a higher tile is removed.
    The six-pixel selection border grows inward to keep hit targets fixed.
    """
    if layer:
        rounded(d, x+9, y+12, W, H, 8, 85)
        rounded(d, x+6, y+9, W, H, 8, 34)
    else:
        rounded(d, x+5, y+7, W, H, 8, 136 if shaded else MID)
    rounded(d, x+3, y+5, W, H, 8, 51 if shaded else INK)
    rounded(d, x+2, y+4, W-1, H-1, 7, EDGE)
    rounded(d, x, y, W, H, 8, 34 if shaded else INK)
    b = 6 if selected else (3 if layer else 2)
    face = 204 if shaded else PAPER
    rounded(d, x+b, y+b, W-2*b, H-2*b, 8-b, face)
    if layer == 2 and not selected:
        # A second thin line inside the white rim keeps the summit distinct
        # without increasing the painted area or changing the hit target.
        rounded(d, x+5, y+5, W-10, H-10, 3, INK)
        rounded(d, x+6, y+6, W-12, H-12, 2, PAPER)
    SYMBOLS[symbol](d, x+W//2, y+H//2, face)
