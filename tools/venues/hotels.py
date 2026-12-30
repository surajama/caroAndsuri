"""Draws the five recommended hotels as small fine-line pictures -> venues/hotels/*.svg

Usage (from the repo root):  python3 tools/venues/hotels.py

Drawn by hand from what each hotel looks like; no photograph is used or traced. They are shown small, so each keeps
only what makes the place recognisable.
"""
import random
from math import cos, pi, sin

from pen import Drawing, bow, box, curve, foliage, leaf, ring

VIEW = (0, 0, 240, 220)
GROUND = 208


def sheet(key, label):
    return Drawing(f'hotels/{key}', label, VIEW, tolerance=.08, grid=20, scraps=1.5), random.Random(7)


def arch(x0, x1, spring, base, rise=None):
    """An arched opening, from its left foot round to its right foot."""
    r = (x1 - x0) / 2
    return [(x0, base)] + ring((x0 + x1) / 2, spring, r, rise or r, pi, 2 * pi, 24) + [(x1, base)]


def bars(art, x0, x1, y0, y1, count):
    art.stroke('fine', *[[(x0 + (x1 - x0) * k / count, y0), (x0 + (x1 - x0) * k / count, y1)] for k in range(1, count)])


def shrub(art, rnd, x, base, wide, tall):
    """A leafy, upright bush."""
    w = wide / 2
    shape = curve([(x - w * .8, base), (x - w, base - tall * .35), (x - w * .7, base - tall * .72), (x, base - tall), (x + w * .7, base - tall * .72), (x + w, base - tall * .35), (x + w * .8, base)], steps=6)
    with art.coloured('olive'):
        art.solid('mid', foliage(shape, rnd, 4.6, .75))


def pot(art, x, base, wide, tall, taper=.72):
    w = wide / 2
    art.solid('mid', [(x - w, base - tall), (x + w, base - tall), (x + w * taper, base), (x - w * taper, base)])
    art.solid('mid', box(x - w - 2, base - tall - 4, x + w + 2, base - tall))


# ---------- Murillo Reinoso: the pool in its courtyard, with a row of old columns ----------
def murillo():
    art, rnd = sheet('murillo', 'Line drawing of the courtyard pool at Hotel Murillo Reinoso')

    def at(x, y, z):
        """Metres across, up and away -> the page."""
        return 104 + 132 * x / z, 116 - 132 * (y - 1.6) / z
    FAR = 12
    # the white house at the back and on the right
    art.solid('mid', [at(-2.9, 0, FAR), at(-2.9, 8.6, FAR), at(3.3, 8.6, FAR), at(3.3, 0, FAR)])
    for y in (3.6, 6.1):
        with art.coloured('brick'):
            art.solid('mid', [at(-.7, y, FAR), at(1.6, y, FAR), at(1.6, y + 1.5, FAR), at(-.7, y + 1.5, FAR)])
    art.solid('mid', [at(3.3, 0, FAR), at(3.3, 8.6, FAR), at(3.3, 4.45, 3.5), at(3.3, 0, 3.5)])
    for z in (4.5, 7.0):
        with art.coloured('brick'):
            art.solid('mid', [at(3.3, 3.5, z), at(3.3, 4.4, z), at(3.3, 4.4, z * 1.2), at(3.3, 3.5, z * 1.2)])
    with art.coloured('brick'):
        for out in (0, .22):
            art.solid('mid' if not out else 'fine', [at(3.3, 0, 4.0 + out)] + [at(3.3, 1.75 + (.72 - out) * sin(a), 4.72 - (.72 - out) * cos(a)) for a in (pi * k / 20 for k in range(21))] + [at(3.3, 0, 5.44 - out)])
    # the glass canopy on its columns
    for z in (10.6, 8.4, 6.6):
        x, base = at(2.35, 0, z)
        w = 20 / z
        art.solid('mid', box(x - w, at(0, 2.95, z)[1], x + w, base))
    art.solid('mid', [at(2.2, 2.95, 5.9), at(2.2, 2.95, 11.2), at(3.3, 2.95, 11.2), at(3.3, 2.95, 5.9)])
    art.stroke('fine', *[[at(2.2, 2.95, z), at(3.3, 2.95, z)] for z in (6.7, 7.8, 9.3)])
    art.solid('mid', [at(2.2, 2.95, 5.9), at(3.3, 2.95, 5.9), at(3.3, 3.2, 5.9), at(2.2, 3.2, 5.9)])
    art.solid('mid', [at(2.2, 2.95, 5.9), at(2.2, 3.2, 5.9), at(2.2, 3.2, 11.2), at(2.2, 2.95, 11.2)])
    # the red wall, with its curved shoulder
    with art.coloured('brick'):
        art.solid('mid', [at(-2.9, 0, 4.0), at(-2.9, 4.3, 4.0), at(-2.9, 4.3, FAR)]
                  + bow(at(-2.9, 4.3, FAR), at(-1.7, 4.2, FAR), at(-1.45, 2.9, FAR)) + [at(-1.2, 2.7, FAR), at(-1.2, 0, FAR), at(-2.9, 0, FAR)])
        art.stroke('fine', [at(-2.9, 0, FAR), at(-2.9, 4.3, FAR)])
    for z in (9.8, 7.6, 5.9, 4.55):
        x, base = at(-2.35, 0, z)
        top, w = at(0, 3.25, z)[1], 25 / z
        u = (base - top) / 100
        art.solid('mid', [(x - w, base - 6 * u), (x - w * .86, top + 14 * u), (x + w * .86, top + 14 * u), (x + w, base - 6 * u)])
        art.solid('mid', box(x - w * 1.45, base - 6 * u, x + w * 1.45, base))
        art.solid('mid', [(x - w * .9, top + 14 * u), (x - w * 1.5, top + 5 * u), (x + w * 1.5, top + 5 * u), (x + w * .9, top + 14 * u)])
        art.solid('mid', box(x - w * 1.75, top, x + w * 1.75, top + 5 * u))
    # the pool
    near, far = 2.95, 10.6
    art.solid('mid', [at(-2.05, 0, near), at(1.75, 0, near), at(1.75, -.18, near), at(-2.05, -.18, near)])
    art.solid('mid', [at(-2.05, 0, far), at(1.75, 0, far), at(1.75, 0, near), at(-2.05, 0, near)])
    art.solid('mid', [at(-1.85, -.1, far * .97), at(1.55, -.1, far * .97), at(1.55, -.1, near * 1.07), at(-1.85, -.1, near * 1.07)])
    for x, z, w in ((-.8, 3.55, .5), (.6, 3.75, .5), (-.2, 4.25, .6), (.75, 5.0, .5), (-.95, 5.3, .6), (.1, 6.2, .8)):
        a, b = at(x - w, -.1, z), at(x + w, -.1, z)
        m, h = (a[0] + b[0]) / 2, 7 / z
        art.stroke('fine', curve([a, ((a[0] + m) / 2, a[1] - h), (m, a[1]), ((b[0] + m) / 2, a[1] + h), b], steps=5))
    x, y = at(2.62, 0, 3.25)
    for a in (-2.7, -2.25, -1.85, -1.45, -1.05, -.6):
        with art.coloured('olive'):
            art.solid('mid', leaf(x, y - 14, a, 20, 2.8, bend=6 * cos(a)))
    pot(art, x, y + 2, 16, 14)
    art.save()


# ---------- Petit Palace Santa Cruz: the balconies on the square ----------
def petit_palace():
    art, rnd = sheet('petit-palace', 'Line drawing of the front of Petit Palace Santa Cruz')
    x0, x1 = 16, 224
    bays = [x0 + 25 + 39.5 * k for k in range(5)]
    art.solid('mid', box(x0, 26, x1, GROUND))
    art.solid('mid', box(x0 - 4, 20, x1 + 4, 26))
    art.solid('mid', box(x0 + 3, 10, x1 - 3, 20))
    art.stroke('fine', [(x0, 32), (x1, 32)])
    art.stroke('mid', [(x0, 146), (x1, 146)])
    art.stroke('fine', [(x0, 150), (x1, 150)], [(x0, 86), (x1, 86)])

    def window(x, top, sill):
        art.solid('mid', [(x - 11, top), (x, top - 6), (x + 11, top), (x + 11, sill), (x - 11, sill)])
        art.stroke('fine', [(x - 11, top + 2), (x + 11, top + 2)])
        art.solid('fine', box(x - 7, top + 7, x + 7, sill))
        art.stroke('fine', [(x, top + 7), (x, sill)])

    def balcony(x, floor):
        art.solid('mid', box(x - 15, floor - 14, x + 15, floor))
        bars(art, x - 15, x + 15, floor - 14, floor, 7)
        art.solid('mid', box(x - 16, floor, x + 16, floor + 3.5))
    for k, x in enumerate(bays):
        window(x, 45, 82)
        balcony(x, 82)
        if k != 2:
            window(x, 102, 142)
            balcony(x, 142)
            art.solid('mid', box(x - 11, 160, x + 11, 198))
            art.solid('fine', box(x - 7, 165, x + 7, 198))
            bars(art, x - 7, x + 7, 165, 198, 4)
    # the enclosed glass balcony, over the door
    x = bays[2]
    art.solid('bold', box(x - 16, 100, x + 16, 142))
    art.solid('mid', box(x - 18, 95, x + 18, 100))
    art.stroke('fine', [(x - 16, 108), (x + 16, 108)], [(x - 16, 128), (x + 16, 128)])
    bars(art, x - 16, x + 16, 100, 128, 4)
    bars(art, x - 16, x + 16, 128, 142, 8)
    art.solid('mid', box(x - 18, 142, x + 18, 146))
    art.solid('mid', box(x - 15, 156, x + 15, GROUND))
    art.solid('mid', box(x - 10, 162, x + 10, GROUND))
    art.stroke('fine', [(x, 162), (x, GROUND)])
    art.stroke('fine', [(x0, 198), (x - 15, 198)], [(x + 15, 198), (x1, 198)])
    for s in (-1, 1):
        tx = x + s * 20
        art.stroke('mid', [(tx, 184), (tx, 197)])
        with art.coloured('olive'):
            art.solid('mid', ring(tx, 178, 7)[:-1])
        pot(art, tx, GROUND, 8, 8)
    art.stroke('mid', [(4, GROUND), (236, GROUND)])
    art.save()


# ---------- Aguilas5 SevillaSuites: the rooftop, with its palm and small pool ----------
def aguilas():
    art, rnd = sheet('aguilas5', 'Line drawing of the rooftop terrace and pool at Aguilas5 SevillaSuites')
    # the neighbours' tiled roof beyond the terrace wall
    art.solid('mid', box(104, 60, 222, 100))
    with art.coloured('brick'):
        art.solid('mid', box(98, 30, 228, 66))
        for row, y in enumerate((36, 46, 56, 66)):   # rounded tiles, row below row
            step = 130 / 13
            half = step / 2 if row % 2 else 0
            for k in range(13 + (row % 2)):
                u, v = max(98, 98 - half + step * k), min(228, 98 - half + step * (k + 1))
                art.stroke('fine' if row < 3 else 'mid', bow((u, y), ((u + v) / 2, y + 8), (v, y)))
    art.solid('mid', box(95, 25, 231, 30))
    art.solid('mid', box(10, 92, 230, 172))
    art.solid('mid', box(6, 87, 234, 92))
    # a sun lounger
    art.stroke('mid', *[[(x, 164), (x, 184)] for x in (168, 218)], [(150, 144), (150, 184)])
    art.solid('mid', [(160, 164), (137, 126), (143, 122.5), (166, 158)])
    art.solid('mid', box(160, 158, 228, 164.5))
    art.solid('mid', [(146, 129), (150, 126.6), (163.5, 148), (159.5, 150.5)])
    art.stroke('fine', *[[(160 + 11.3 * k, 158), (160 + 11.3 * k, 164.5)] for k in range(1, 6)])
    # the raised pool
    art.solid('mid', [(10, 140), (28, 124), (130, 124), (130, 140)])
    art.solid('mid', [(22, 137), (34, 127.5), (122, 127.5), (122, 137)])
    for a, b, y in ((44, 66, 131), (94, 114, 131), (62, 88, 134.5)):
        art.stroke('fine', curve([(a, y), (a + (b - a) * .25, y - 1.4), ((a + b) / 2, y), (a + (b - a) * .75, y + 1.4), (b, y)], steps=4))
    art.solid('mid', box(10, 140, 130, 162))
    with art.coloured('brick'):
        art.solid('mid', box(10, 162, 130, 188))
        art.stroke('fine', [(10, 175), (130, 175)])
        art.stroke('fine', *[[(10 + 120 * k / 8, 162), (10 + 120 * k / 8, 188)] for k in range(1, 8)])
    # terrace floor
    art.stroke('mid', [(130, 188), (230, 188)])
    art.stroke('fine', [(10, 188), (2, GROUND)], [(2, GROUND), (238, GROUND)], [(230, 188), (238, GROUND)], [(6, 197), (234, 197)])
    art.stroke('fine', *[[(120 + (k - 4) * 27.5, 188), (120 + (k - 4) * 29.5, GROUND)] for k in range(1, 8)])
    # a lower ledge in front of the pool
    art.solid('mid', [(6, 156), (18, 147), (92, 147), (84, 156)])
    art.solid('mid', [(84, 156), (92, 147), (92, 188), (84, 197)])
    with art.coloured('brick'):
        art.solid('mid', box(6, 156, 84, 197))
        art.stroke('fine', [(6, 176), (84, 176)], *[[(6 + 78 * k / 5, 156), (6 + 78 * k / 5, 197)] for k in range(1, 5)])
    # the palm in its round pot
    px, py = 52, 101
    fronds = [(-pi - .42 + (pi + .84) * k / 14, k) for k in range(15)]
    with art.coloured('olive'):
        for a, k in sorted(fronds, key=lambda f: (f[1] % 2, -abs(f[1] - 7))):
            size = 50 if k % 2 == 0 else 40
            tip = (px + size * cos(a), py + size * sin(a) + 12 * abs(cos(a)))
            mid = (px + size * .6 * cos(a), py + size * .72 * sin(a) - 5)
            spine = bow((px, py), mid, tip, steps=9)
            art.stroke('mid', spine)
            for i in range(3, 10):
                (x, y), (u, v) = spine[i], spine[i - 1]
                way = (x - u, y - v)
                d = (way[0] ** 2 + way[1] ** 2) ** .5
                for s in (-1, 1):
                    r = 9.5 - .75 * i
                    art.stroke('fine', [(x, y), (x + r * (way[0] * .75 - s * way[1] * .75) / d, y + r * (way[1] * .75 + s * way[0] * .75) / d)])
    art.solid('mid', [(px - 6, py - 2), (px + 6, py - 2), (px + 8, 124), (px - 8, 124)])
    art.stroke('fine', *[bow((px - 6 - k * .4, py + 3 + 5 * k), (px, py + 6 + 5 * k), (px + 6 + k * .4, py + 3 + 5 * k)) for k in range(3)])
    art.solid('mid', curve([(px - 20, 123), (px - 19, 137), (px - 11, 152)]) + curve([(px + 11, 152), (px + 19, 137), (px + 20, 123)]))
    art.solid('mid', box(px - 22, 119, px + 22, 124))
    art.save()


# ---------- Casa Teva: the planted passage to the front door ----------
def casa_teva():
    art, rnd = sheet('casa-teva', 'Line drawing of the planted entrance passage at Casa Teva Rooms')
    cx = 120
    # the arched front at the end
    art.solid('mid', box(86, 14, 154, 150))
    art.solid('mid', arch(99, 141, 44, 62))
    bars(art, 99, 141, 30, 62, 6)
    art.stroke('mid', [(86, 66), (154, 66)], [(86, 82), (154, 82)])
    for k in range(8):   # a band of patterned tiles
        x = 86 + 8.5 * k
        art.stroke('fine', [(x, 74), (x + 4.25, 67.5), (x + 8.5, 74), (x + 4.25, 80.5), (x, 74)])
    art.solid('bold', arch(100, 140, 108, 150))
    art.stroke('mid', [(100, 108), (140, 108)])
    art.stroke('fine', *[[(cx, 108), (cx + 20 * cos(a), 108 - 20 * sin(a))] for a in (pi * k / 6 for k in range(1, 6))], ring(cx, 108, 8, 8, pi, 2 * pi, 12))
    bars(art, 100, 140, 108, 150, 8)
    art.stroke('mid', [(cx, 108), (cx, 150)])
    # the walls and the paving
    art.stroke('mid', [(86, 150), (22, GROUND)], [(154, 150), (218, GROUND)], [(86, 14), (62, 4)], [(154, 14), (178, 4)])
    art.stroke('mid', [(86, 150), (154, 150)])
    for k in range(1, 6):
        t = (k / 6) ** 1.5
        y, w = 150 + 58 * t, 34 + 64 * t
        art.stroke('fine', [(cx - w, y), (cx + w, y)])
        below = (min(k + 1, 6) / 6) ** 1.5
        y2, w2 = 150 + 58 * below, 34 + 64 * below
        shift = .5 if k % 2 else 0
        art.stroke('fine', *[[(cx + w * u, y), (cx + w2 * u, y2)] for u in ((j + shift) / 3 - 1 for j in range(1, 6)) if abs(u) < .95])
    # an iron hoop across the passage
    for half, top, foot, gap in ((74, 22, 108, 6),):
        outer = ring(cx, foot, half, foot - top, pi, 2 * pi, 40)
        inner = ring(cx, foot, half - gap, foot - top - gap, pi, 2 * pi, 40)
        art.stroke('mid', outer, inner)
        n = 12 if half > 50 else 9
        for k in range(1, n):
            a = pi + pi * k / n
            art.stroke('fine', ring(cx + (half - gap / 2) * cos(a), foot + (foot - top - gap / 2) * sin(a), gap * .42, steps=10))
    # shrubs in long planters, smaller towards the door
    for x, base, wide, tall in ((84, 156, 17, 52), (156, 156, 17, 48), (64, 172, 25, 74), (177, 172, 25, 68), (36, 194, 36, 104), (205, 194, 36, 92)):
        shrub(art, rnd, x, base - wide * .3, wide, tall)
        art.solid('mid', [(x - wide * .5, base - wide * .36), (x + wide * .5, base - wide * .36), (x + wide * .42, base + wide * .12), (x - wide * .42, base + wide * .12)])
        art.stroke('fine', [(x - wide * .48, base - wide * .24), (x + wide * .48, base - wide * .24)])
    art.save()


# ---------- Catalonia Giralda: the white front and its steps ----------
def catalonia():
    art, rnd = sheet('catalonia', 'Line drawing of the front of Hotel Catalonia Giralda')
    x0, x1 = 22, 218
    art.solid('mid', box(x0 + 6, 12, x1 - 6, 24))
    bars(art, x0 + 6, x1 - 6, 12, 24, 22)
    art.solid('mid', box(x0, 24, x1, GROUND))
    art.stroke('fine', [(x0, 28), (x1, 28)])
    for row, (y, middles) in enumerate(((36, (64, 120, 176)), (64, (46, 102, 158)), (92, (64, 120, 176)))):
        for x in middles:
            for s in (-1, 1):
                if x + s * 10 + 7 < x1:
                    art.solid('mid', box(x + s * 9.5 - 6.5, y, x + s * 9.5 + 6.5, y + 18))
                    art.stroke('fine', [(x + s * 9.5, y), (x + s * 9.5, y + 18)])
            with art.coloured('orange'):
                art.solid('mid', box(x - 2, y - 3, x + 2, y + 21))
    # the deep band over the entrance
    art.solid('bold', box(x0 - 8, 122, x1 + 8, 142))
    # the arched window between its stout columns
    art.solid('mid', box(34, 182, 96, GROUND))
    art.solid('mid', box(31, 175, 99, 182))
    with art.coloured('brick'):
        art.solid(None, arch(46, 84, 164, 175, 17))
        art.stroke('mid', arch(46, 84, 164, 175, 17))
    art.solid('mid', arch(51, 79, 164, 175, 12.5))
    for x in (42, 88):
        art.solid('mid', box(x - 5, 164, x + 5, 175))
        art.solid('mid', box(x - 7, 159, x + 7, 164))
    # the doors at the top of the steps
    art.solid('mid', box(116, 152, 182, 178))
    bars(art, 116, 182, 152, 178, 4)
    for k in range(5):
        art.solid('mid', box(113 - 2.4 * k, 178 + 6 * k, 185 + 2.4 * k, 184 + 6 * k))
    art.solid('mid', box(197, 142, 208, GROUND))
    art.stroke('fine', *[curve([(197, y), (201, y - 5), (204, y - 3), (208, y - 9)], steps=4) for y in (160, 176, 192, 205)])
    for a in (-2.6, -2.1, -1.57, -1.05, -.55):
        with art.coloured('olive'):
            art.solid('fine', leaf(105, 170, a, 17, 2.6, bend=4 * cos(a)))
    pot(art, 105, 182, 9, 9)
    art.stroke('mid', [(4, GROUND), (236, GROUND)])
    art.save()


if __name__ == '__main__':
    for draw in (murillo, petit_palace, aguilas, casa_teva, catalonia):
        draw()
