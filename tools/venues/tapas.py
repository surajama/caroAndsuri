"""Draws the table of tapas on the Explore Sevilla page -> venues/tapas/*.svg, one picture for each thing on it so that a dish can rise when a
guest points at it, and table.json, which says where they all stand: once for a wide screen and once for a phone.

Usage (from the repo root):  python3 tools/venues/tapas.py

Everything is drawn by hand. Each dish is drawn round its own middle, on a plate 200 wide, and then set down on the table.
"""
import json
import random
import re
from contextlib import contextmanager
from math import cos, pi, sin

from pen import COLOURS, ROOT, Drawing, bow, curve, leaf, ring, thin

CHINA, FLAT = '#efe8da', .36        # the plates' colour; how much a circle on the table is flattened
SOUP, HAM, TOAST, CRUMB, FISH, POTATO, SAUCE, WINE, LEAF, GLASS = '#f0c99c', '#e3b3a6', '#f1d9ae', '#eecb95', '#ece0c4', '#f3dca6', '#cf7f6c', '#d59a93', '#cfcda0', '#c3c69a'   # soft tints
CHECK, WOOD, ALIOLI = '#bb6a63', '#c79f72', '#fffaf0'
LOGO = (ROOT / 'logo.svg').read_text()
rnd = random.Random(5)


class Placed:
    """Part of a drawing with its own middle and size. What is solid also gets a fill, so the checks don't show through it."""

    def __init__(self, art, x, y, k):
        self.art, self.x, self.y, self.k = art, x, y, k

    def put(self, pts):
        return [(self.x + a * self.k, self.y + b * self.k) for a, b in pts]

    def within(self, x, y, k):
        return Placed(self.art, self.x + x * self.k, self.y + y * self.k, self.k * k)

    def solid(self, weight, *shapes, fill=CHINA):
        for shape in shapes:
            self.art.solid(weight, self.put(shape))
            self.art.fills.append((fill, self.put(shape)))

    def stroke(self, weight, *lines):
        self.art.stroke(weight, *map(self.put, lines))

    def dot(self, *spots):
        self.art.dot(*[(self.x + a * self.k, self.y + b * self.k, round(r * self.k, 2)) for a, b, r in spots])

    @contextmanager
    def coloured(self, colour):
        with self.art.coloured(colour):
            yield


def oval(x, y, rx, ry=None, a=0.0, steps=40):
    ry = rx * FLAT if ry is None else ry
    return [(x + rx * cos(t) * cos(a) - ry * sin(t) * sin(a), y + rx * cos(t) * sin(a) + ry * sin(t) * cos(a)) for t in (2 * pi * k / steps for k in range(steps))]


def closed(pts):
    return pts + pts[:1]


def plate(p, rim=None):
    p.solid('bold', oval(0, 6, 98, steps=70))
    p.solid('bold', oval(0, 0, 100, steps=70))
    if rim:
        with p.coloured(rim):
            p.stroke('mid', closed(oval(0, 0, 90, steps=60)))
    p.stroke('fine', closed(oval(0, 2, 70, steps=60)))


# ---------- The dishes ----------
def salmorejo(p):
    plate(p)
    p = p.within(0, 4, .7)                                  # a bowl: its foot stands at 0, 0
    y, rx, ry, deep, foot = -86, 92, 33, 86, 36
    p.solid('bold', ring(0, y, rx, ry, pi, 0, 30) + curve([(rx, y), (rx * .93, y + deep * .45), (rx * .68, y + deep * .84), (foot, y + deep)], steps=6)
            + ring(0, y + deep, foot, foot * .2, 0, pi, 16) + curve([(-foot, y + deep), (-rx * .68, y + deep * .84), (-rx * .93, y + deep * .45), (-rx, y)], steps=6))
    p.solid('bold', oval(0, y, rx, ry, steps=60))
    with p.coloured('blue'):
        for a in range(32, 149, 13):
            t = a * pi / 180
            p.stroke('mid', leaf(88 * cos(t), y + 24 + 27 * sin(t), pi / 2 + (pi / 2 - t) * .35, 15, 3))
        p.stroke('fine', [(91 * cos(t), y + 11 + 32 * sin(t)) for t in (pi * (.02 + .96 * k / 40) for k in range(41))])
    with p.coloured('orange'):
        p.solid('mid', oval(0, y + 4, 80, 25, steps=60), fill=SOUP)
    with p.coloured('olive'):
        p.stroke('mid', curve([(-56, y + 6), (-46, y - 4), (-26, y - 10), (8, y - 13), (40, y - 8), (56, y + 3), (44, y + 13), (18, y + 20), (-16, y + 21)], steps=8))
    for x, dy, turn in ((-20, 6, -.2), (17, 8, .25)):
        p.solid('mid', oval(x, y + dy, 18, 9.5, turn))
        with p.coloured('orange'):
            p.solid('mid', oval(x + 1, y + dy, 8, 5), fill='#f3bd62')
    with p.coloured('brick'):
        for x, dy, a in ((-3, -3, .3), (10, -5, -.4), (0, 11, .1), (40, 1, .5), (-44, 2, -.3)):
            p.solid('mid', [(x + u * cos(a) - v * sin(a), y + dy + u * sin(a) + v * cos(a)) for u, v in ((-6, -3.2), (6, -3.2), (6, 3.2), (-6, 3.2))], fill=HAM)


def espinacas(p):
    plate(p)
    p = p.within(0, 2, .74)
    y = -44
    with p.coloured('brick'):
        for s in (-1, 1):
            p.solid('mid', curve([(s * 92, y - 8), (s * 113, y - 9), (s * 116, y + 5), (s * 95, y + 13)], steps=6))
        p.solid(None, ring(0, y, 98, 38, pi, 0, 30) + curve([(98, y), (92, y + 24), (70, y + 44)], steps=6) + ring(0, y + 44, 70, 20, 0, pi, 24) + curve([(-70, y + 44), (-92, y + 24), (-98, y)], steps=6))
        p.stroke('bold', curve([(98, y), (92, y + 24), (70, y + 44)], steps=6) + ring(0, y + 44, 70, 20, 0, pi, 24) + curve([(-70, y + 44), (-92, y + 24), (-98, y)], steps=6))
        p.solid('bold', oval(0, y, 98, 38, steps=60))
        p.stroke('mid', closed(oval(0, y + 1, 87, 31, steps=60)))
    for pts in ([(-54, y - 4), (-46, y - 66), (-2, y - 14)], [(-12, y - 10), (18, y - 72), (42, y - 12)]):       # fried bread
        edge = []
        for k in range(3):
            a, b, d = pts[k - 1], pts[k], pts[(k + 1) % 3]
            edge += bow(*[(b[0] + (q[0] - b[0]) * .15, b[1] + (q[1] - b[1]) * .15) if q is not b else b for q in (a, b, d)], 5)
        m = [sum(q[i] for q in pts) / 3 for i in (0, 1)]
        with p.coloured('orange'):
            p.solid('mid', edge, fill=TOAST)
            p.stroke('fine', closed([(m[0] + (u - m[0]) * .74, m[1] + (v - m[1]) * .74) for u, v in edge]))
    with p.coloured('olive'):
        for x, dy, a, n in ((-58, 2, -2.7, 24), (-44, -8, -2.3, 24), (-28, -8, -2.7, 28), (0, -8, -.4, 30), (28, -8, -.8, 24), (48, -6, -.3, 28), (60, 4, .1, 22), (-50, 12, 2.8, 24), (-28, 18, 2.6, 26),
                            (-2, 20, 2.0, 11), (24, 18, .5, 26), (48, 12, .3, 26), (-20, 6, 3.0, 32), (12, 4, -.2, 34), (-8, 12, .4, 30), (30, 6, .5, 26)):
            p.solid('mid', [(u, min(y + 29, max(y - 28, v))) for u, v in leaf(x, y + dy, a, n, 7, 4)], fill=LEAF)
    for x, dy, a in ((-46, 1, .3), (-16, -4, 2.2), (18, -6, .9), (50, 2, 2.6), (-32, 14, 1.4), (0, 8, .2), (32, 14, 1.9), (-2, 22, 2.8), (62, 12, .7), (-64, 10, 2)):
        r = 8.6
        p.solid('mid', [(x + (r + (2.6 if k == 0 else 0)) * cos(a + 2 * pi * k / 22), y + dy + (r * .9 + (2.6 if k == 0 else 0)) * sin(a + 2 * pi * k / 22)) for k in range(22)], fill=TOAST)


def lemon(p, x, y, r=24):
    with p.coloured('orange'):
        p.solid('mid', ring(x, y, r, r * .72, 0, pi, 26), fill='#f6dc8c')
        p.stroke('fine', ring(x, y, r * .8, r * .55, 0, pi, 26), *[[(x + 3 * cos(t), y + 2 + 2 * sin(t)), (x + r * .7 * cos(t), y + r * .46 * sin(t))] for t in (pi * k / 5 for k in range(1, 5))])


def pescaito(p):
    plate(p, 'blue')

    def fish(x, y, a, n):
        """A little fried fish: its middle at (x, y), nose pointing along a."""
        at = lambda t, w: (x + n * (t - .5) * cos(a) - n * w * sin(a), y + n * (t - .5) * sin(a) + n * w * cos(a))
        p.solid('mid', curve([at(.17, .03), at(.36, .11), at(.62, .145), at(.86, .095), at(1, 0), at(.86, -.085), at(.62, -.125), at(.36, -.095), at(.17, -.03)], steps=6) + [at(0, -.13), at(.05, 0), at(0, .13)], fill=FISH)
        p.stroke('fine', bow(at(.78, .11), at(.7, 0), at(.78, -.1), 6))
        p.dot((*at(.88, -.02), 1.7))
        with p.coloured('orange'):
            for t, w in ((.34, .03), (.45, -.05), (.52, .07), (.6, -.01), (.66, .08), (.64, -.08)):
                p.stroke('fine', closed(oval(*at(t, w), 1.4, 1.2, steps=8)))
    lemon(p, 58, -8, 25)
    fish(-14, -24, .16, 104)
    fish(20, -16, pi - .22, 98)
    fish(-26, -8, -.12, 104)
    fish(18, 0, pi + .1, 100)
    fish(-8, 14, .06, 102)
    with p.coloured('olive'):
        for a in (-2.4, -1.6, -.8):
            p.solid('mid', leaf(-66, 6, a, 17, 5), fill=LEAF)


def jamon(p):
    """Paper-thin, long and narrow slices, fanned across the plate so that each overlaps the one before, with its edge of fat showing."""
    plate(p, 'brick')

    def strip(x, y, a, n, w=17):
        """x, y, a: its middle and its direction on the plate, seen from above; n, w: half its length and half its width."""
        ripple = [rnd.uniform(-2.2, 2.2) for _ in range(5)]

        def at(u, v):
            v = v * w + ripple[round((u + 1) * 2)] if abs(v) > .5 else v * w
            return x + u * n * cos(a) - v * sin(a), (y + u * n * sin(a) + v * cos(a)) * .44 - 2 - 3 * cos(u * 6)
        along = (-1, -.5, 0, .5, 1)
        far, near = [at(u * .93, 1) for u in along], [at(u * .93, -1) for u in along[::-1]]
        shape = curve(far + [at(1, .6), at(1, -.6)] + near + [at(-1, -.6), at(-1, .6)], close=True, steps=6)[:-1]
        fat = [at(u * .95, .62) for u in along]
        with p.coloured('brick'):
            p.solid('mid', shape, fill='#d98f86')
        p.art.fills.append(('#f7e6d3', p.put(curve(far, steps=6) + curve(fat, steps=6)[::-1])))
        with p.coloured('brick'):
            p.stroke('fine', curve(fat, steps=6), curve([at(-.6, .3), at(-.1, .12), at(.3, .3)], steps=5), curve([at(-.05, -.12), at(.35, -.3), at(.7, -.08)], steps=5))
    for x, y, a, n in ((-58, -2, 1.18, 48), (-41, 3, 1.02, 58), (-22, -4, 1.12, 64), (-3, 3, .98, 68), (17, -3, 1.08, 66), (37, 2, .96, 58), (56, 0, 1.06, 46)):
        strip(x, y, a, n)


def croqueta(p, x, y, a, n=30, w=13):
    """A small, crumbed barrel with round ends."""
    shape = [(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in (
        (n * (abs(cos(t)) ** .62) * (1 if cos(t) > 0 else -1), w * (abs(sin(t)) ** .8) * (1 if sin(t) > 0 else -1)) for t in (2 * pi * k / 44 for k in range(44)))]
    with p.coloured('orange'):
        p.solid('mid', shape, fill=CRUMB)
        for _ in range(15):
            t, r = rnd.uniform(0, 2 * pi), rnd.uniform(.1, .78) ** .7
            u, v = n * r * cos(t), w * r * sin(t)
            q = (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a))
            p.stroke('fine', closed(oval(*q, 1.3, 1, steps=7)))


def croquetas(p):
    plate(p)
    croqueta(p, -31, -15, -.12)
    croqueta(p, 33, -16, .14)
    croqueta(p, 1, -30, -.05)
    croqueta(p, 47, 5, -.1)
    croqueta(p, -44, 8, .1)
    croqueta(p, 4, 13, 0)
    # the last is cut open, to show how creamy it is inside
    with p.coloured('orange'):
        p.solid('mid', oval(28, 13, 8.5, 13.500, 0, 30))
        p.solid('fine', oval(28.500, 13, 5.8, 10.300, 0, 26), fill='#fbf5e6')
    with p.coloured('brick'):
        p.stroke('fine', [(27, 8), (30, 9)], [(28, 14), (31, 13)], [(27, 18.500), (30, 19)])
    with p.coloured('olive'):
        for a in (-2.6, -1.9):
            p.solid('mid', leaf(-72, -4, a, 15, 4.6), fill=LEAF)


def montadito(p):
    plate(p, 'blue')

    def roll(x, y, w):
        frill = [(x - w + 2 * w * k / 16, y - 13 + (4.6 if k % 2 else -1.5) + rnd.uniform(-1.2, 1.2)) for k in range(17)]
        with p.coloured('orange'):                          # below: the bottom half; above it the filling; on top, the toasted lid
            p.solid('mid', curve([(x - w * .94, y - 14), (x - w * .98, y - 4), (x - w * .8, y + 5), (x, y + 8), (x + w * .8, y + 5), (x + w * .98, y - 4), (x + w * .94, y - 14)], steps=6), fill=TOAST)
        with p.coloured('brick'):
            p.solid('mid', curve(frill, steps=4) + curve([(x + w * .97, y - 22), (x, y - 26), (x - w * .97, y - 22)], steps=4), fill=SAUCE)
            for k in range(7):
                u = x - w * .78 + w * .26 * k
                p.stroke('fine', bow((u, y - 18), (u + 5, y - 14 + rnd.uniform(-2, 1)), (u + 9, y - 18), 5))
        with p.coloured('orange'):
            p.solid('mid', curve([(x - w, y - 19), (x - w * .97, y - 33), (x - w * .72, y - 45), (x, y - 50), (x + w * .72, y - 45), (x + w * .97, y - 33), (x + w, y - 19), (x, y - 16)], close=True, steps=7)[:-1], fill=TOAST)
            for u in (-.5, -.16, .18, .52):
                p.stroke('mid', bow((x + w * (u - .1), y - 42 + abs(u) * 4), (x + w * u, y - 35), (x + w * (u + .02), y - 26), 7))
    roll(-32, -8, 42)
    roll(32, 8, 46)


def bravas(p):
    plate(p)

    def chunk(x, y, r, a):
        pts = [(x + r * rnd.uniform(.88, 1.12) * cos(a + 2 * pi * k / 5), y + r * .8 * rnd.uniform(.9, 1.1) * sin(a + 2 * pi * k / 5)) for k in range(5)]
        near = []
        for k in range(5):
            m, q, n = pts[k - 1], pts[k], pts[(k + 1) % 5]
            near += bow(*[(q[0] + (o[0] - q[0]) * .2, q[1] + (o[1] - q[1]) * .2) if o is not q else q for o in (m, q, n)], 4)
        with p.coloured('orange'):
            p.solid('mid', near, fill=POTATO)
            mid = (x + r * .12, y - r * .02)
            p.stroke('fine', *[[mid, (mid[0] + (q[0] - mid[0]) * .86, mid[1] + (q[1] - mid[1]) * .86)] for q in (pts[0], pts[2], pts[3])])
    def spooned(x, y, w, h, drips):
        """Brava sauce over a few of the potatoes, with drips down the front: (how far along, how long)."""
        low = []
        for t, n in drips:
            low += [(x + w * (t + .13), y + h * .5), (x + w * (t + .07), y + h * .5 + n), (x + w * (t - .07), y + h * .5 + n), (x + w * (t - .13), y + h * .5)]
        with p.coloured('brick'):
            p.solid('mid', curve([(x - w, y + h * .1), (x - w * .72, y - h * .7), (x, y - h), (x + w * .74, y - h * .62), (x + w, y + h * .15), *low], close=True, steps=6)[:-1], fill=SAUCE)
    for x, y, r, a in ((-22, -24, 16, .3), (12, -27, 16, 1.0), (42, -15, 16, .1), (-53, -8, 16, .8), (-8, -40, 15, .9), (22, -41, 14, .3)):
        chunk(x, y, r, a)
    spooned(6, -45, 25, 9, ((.45, 9), (-.35, 6)))
    for x, y, r, a in ((58, 3, 16, .5), (-38, 7, 17, 0), (-10, -13, 17, .2), (24, -10, 17, .5)):
        chunk(x, y, r, a)
    spooned(-12, -20, 19, 8, ((-.3, 10),))
    for x, y, r, a in ((34, 13, 17, .7), (-2, 14, 17, .2)):
        chunk(x, y, r, a)
    spooned(30, 0, 21, 8, ((.35, 9), (-.4, 6)))
    spooned(-40, -1, 16, 6.500, ((.2, 7),))

    def drizzle(*points):
        """Alioli from the bottle: a cream ribbon, laid over everything beneath it."""
        way = p.art._path(p.put(curve(list(points), steps=9)), 20)
        p.art.over(f'<g fill="none"><path stroke="{COLOURS["orange"]}" stroke-width="{5.1 * p.k}" d="{way}"/><path stroke="{ALIOLI}" stroke-width="{3.3 * p.k}" d="{way}"/></g>')
    drizzle((-26, -36), (-17, -48), (-6, -52), (-4, -43), (-9, -36), (3, -40), (13, -50), (21, -49), (18, -40), (22, -33))
    drizzle((-66, -4), (-54, -14), (-43, -13), (-42, -4), (-48, 3), (-36, 4), (-24, -8), (-15, -23), (-6, -22), (-5, -13), (-9, -6), (2, -8), (12, -17), (22, -17))
    drizzle((-15, 18), (-6, 7), (4, 5), (6, 13), (3, 20), (14, 15), (23, 2), (33, -3), (37, 4), (32, 12), (43, 9), (54, -2), (63, -2), (64, 7), (60, 13))
    p.solid('fine', [(26, -40), (45, -80), (47, -79), (29, -38)])      # a cocktail stick


# ---------- The rest of the table ----------
def glass(p, colour, slice_=False):
    """A stemless tumbler of tinto de verano, or (colour orange) of something colder."""
    p.solid('mid', ring(0, -58, 20, 6, pi, 2 * pi, 20) + [(16, -2)] + ring(0, -2, 16, 5, 0, pi, 16) + [(-20, -58)])
    p.art.fills.append((WINE, p.put(ring(0, -42, 18.500, 5.500, pi, 0, 20) + ring(0, -2, 15.500, 4.500, 0, pi, 16))))
    with p.coloured(colour):
        p.stroke('mid', closed(oval(0, -42, 18.500, 5.500)))
        p.stroke('fine', *[[(x, -30), (x * .95, -8)] for x in (-9, 10)])
    p.stroke('fine', *[closed([(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in ((-5, -5), (5, -5), (5, 5), (-5, 5))]) for x, y, a in ((-5, -27, .3), (6, -17, -.4))])
    p.stroke('mid', closed(oval(0, -58, 20, 6)))
    if slice_:
        with p.coloured('orange'):
            p.solid('mid', oval(19, -62, 11, 11, steps=30), fill='#f6dc8c')
            p.stroke('fine', closed(oval(19, -62, 8, 8, steps=24)), *[[(19, -62), (19 + 8 * cos(t), -62 + 8 * sin(t))] for t in (pi * k / 3 for k in range(6))])


def candle(p):
    """A candle in an old wine bottle, with years of wax down its sides. The flame is separate: it flickers (site.css)."""
    with p.coloured('olive'):
        half = curve([(8, -100), (8, -86), (11, -76), (21, -66), (24, -54), (24, -4)], steps=7)
        p.solid('bold', half + ring(0, -4, 24, 8, 0, pi, 24) + [(-x, y) for x, y in half[::-1]], fill=GLASS)
        p.stroke('fine', [(21, -48), (21, -14)])
    p.solid('mid', [(-18, -37), (18, -37), (18, -4)] + bow((18, -4), (0, 2), (-18, -4)))      # its label, with the wedding logo
    flower, ribbons = re.search(r'<g id="p">(.*?)</g></defs>(<path.*?/>)', LOGO).group(2, 1)
    lighter = lambda m: 'M' + 'L'.join('%.0f %.0f' % q for q in thin([tuple(map(float, q.split())) for q in m[1].split('L')], 2)) + 'Z'
    ribbons = re.sub(r'M([^MZ]*)Z', lighter, ribbons)      # it is tiny here, so it needs far fewer points
    flower = re.sub(r'fill="[^"]*" stroke="[^"]*" stroke-width="[^"]*"', 'fill="none" stroke="#491b12" stroke-width="24"', flower)     # only its outline
    x, y = p.put([(0, -18)])[0]
    p.art.over(f'<g transform="translate({x} {y}) scale({.0252 * p.k})">{flower}<g fill="#491b12" stroke="#491b12" stroke-width="10">'
               + ''.join(f'<g transform="rotate({a})">{ribbons}</g>' for a in range(0, 360, 72)) + '</g></g>')
    p.solid('mid', curve([(-7, -140), (-3, -138), (2, -139), (7, -142), (8, -126), (9, -112), (13, -102), (15, -88), (21, -74), (26, -62), (27.500, -46), (25, -40), (22, -47), (20.500, -58), (16, -63), (14, -52), (13, -34), (9.500, -29),
                              (7, -36), (6, -54), (2, -60), (-2, -54), (-3, -46), (-6.500, -43), (-9, -49), (-10, -60), (-14, -62), (-17, -50), (-18, -28), (-21.500, -23), (-24.500, -30), (-25, -52), (-23, -66), (-16, -78), (-13, -92), (-10, -106), (-8, -122)],
                             close=True, steps=6)[:-1])
    p.stroke('fine', curve([(-3, -130), (-4, -112), (-7, -96), (-8, -80)], steps=6), curve([(3, -122), (4, -104), (8, -88), (11, -72)], steps=6), curve([(-1, -92), (-1, -76), (1, -68)], steps=6))
    p.solid('fine', curve([(-7, -140), (-2, -143.500), (4, -144), (7, -142), (2, -139), (-3, -138)], close=True, steps=5)[:-1])
    p.stroke('mid', bow((0, -141), (1.500, -146), (0, -150), 5))


# The flame, with its glow, which the page lays over the candle. Its foot is at 0, 0, on the wick.
FLAME = ('<svg class="flame" viewBox="-100 -118 200 200" aria-hidden="true"><defs><radialGradient id="glow"><stop stop-color="#f3b04f" stop-opacity=".62"/><stop offset=".45" stop-color="#eda544" stop-opacity=".2"/>'
         '<stop offset="1" stop-color="#eda544" stop-opacity="0"/></radialGradient></defs><circle class="glow" cy="-18" r="98" fill="url(#glow)"/>'
         '<g class="burning"><path d="M0 0C-9 -2 -12.500 -11 -9 -20C-6.500 -26.500 -1 -31 .5 -42C6 -34 12 -24 11 -13C10.300 -5 6 -.5 0 0Z" fill="#f6c566" stroke="#dc7f2b" stroke-width="1.5" stroke-linejoin="round"/>'
         '<path class="heart" d="M0 -1.500C-4.500 -3 -5.500 -8 -3.500 -13C-2 -16.500 .5 -18.500 1 -24C4.500 -18 6.500 -12 5.500 -7C4.800 -3.500 3 -1.500 0 -1.500Z" fill="#fdf0c8"/></g></svg>\n')


def cloth(art, back, front, y0, y1, hem, across):
    """The table under its checked cloth, on legs that fade away. back, front: where its left and right corners are; y0, y1: how far down the page; hem: its lower edge."""
    (b0, b1), (f0, f1) = back, front
    wide = lambda y: (b1 - b0) + (f1 - f0 - b1 + b0) * (y - y0) / (y1 - y0)
    # squares get deeper towards the front, as they do in perspective
    down = max(2, round(across * (y1 - y0) / ((b1 - b0 + f1 - f0) / 2 * FLAT)))
    level = lambda r: y0 + (1 / ((1 - r / down) / (b1 - b0) + r / down / (f1 - f0)) - (b1 - b0)) * (y1 - y0) / (f1 - f0 - b1 + b0)
    spot = lambda c, y: (b0 + (f0 - b0) * (y - y0) / (y1 - y0) + wide(y) * c / across, y)
    squares = [[spot(c, level(r)), spot(c + 1, level(r)), spot(c + 1, level(r + 1)), spot(c, level(r + 1))] for r in range(down) for c in range(across) if (r + c) % 2]
    edge = [(f0 + (f1 - f0) * k / 60, hem + 7 * sin(k * pi / 6 + .8) + 3 * sin(k * pi / 11)) for k in range(61)]     # hangs in soft folds
    size, hang = (f1 - f0) / across, []
    for r in range(3):
        for c in range(across):
            if (r + down + c) % 2:
                hang.append([(f0 + size * (c + i), y1 + size * .8 * (r + j)) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))])
    top, fall = [(b0, y0), (b1, y0), (f1, y1), (f0, y1)], [(f0, y1), (f1, y1)] + edge[::-1]
    path = lambda shapes: ''.join('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in s) + 'z' for s in shapes)
    legs = ''
    for x, w, foot, lean in ((b0 + (f0 - b0) * .42, 11, hem + 66, 1), (b1 + (f1 - b1) * .42, 11, hem + 66, -1), (f0 + 34, 19, hem + 118, 1), (f1 - 34, 19, hem + 118, -1)):   # the far legs, then the near
        side = lambda s, y: x + lean * w * .7 + s * w * (1 - .3 * (y - hem) / 130)
        top_, x0, x1 = hem - 14, side(-1, hem - 14), side(1, hem - 14)
        legs += (f'<linearGradient id="fade-{x:.0f}" gradientUnits="userSpaceOnUse" x1="0" y1="{hem + 10}" x2="0" y2="{foot}"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                 f'<mask id="leg-{x:.0f}" maskUnits="userSpaceOnUse" x="{x - 60:.0f}" y="{top_}" width="120" height="150"><path fill="url(#fade-{x:.0f})" d="M{x - 60:.0f} {top_}h120v150h-120z"/></mask>'
                 f'<g mask="url(#leg-{x:.0f})"><path fill="{WOOD}" d="M{x0:.1f} {top_}H{x1:.1f}L{side(1, foot):.1f} {foot}H{side(-1, foot):.1f}z"/>'
                 f'<path fill="none" stroke="currentColor" stroke-width="{2.3 if w > 15 else 1.6}" d="M{x0:.1f} {top_}L{side(-1, foot):.1f} {foot}M{x1:.1f} {top_}L{side(1, foot):.1f} {foot}"/>'
                 f'<path fill="none" stroke="currentColor" stroke-width="1" d="M{side(-.3, hem):.1f} {hem}L{side(-.3, foot):.1f} {foot}M{side(.35, hem):.1f} {hem + 18}L{side(.35, foot):.1f} {foot}"/></g>')
    art.under = legs + (f'<clipPath id="fall"><path d="{path([fall])}"/></clipPath><path fill="{CHINA}" d="{path([top, fall])}"/><path fill="{CHECK}" d="{path(squares)}"/>'
                 f'<path fill="{CHECK}" clip-path="url(#fall)" d="{path(hang)}"/>')
    art.stroke('bold', closed(top), [(f0, y1), *edge, (f1, y1)])
    for k in (5, 17, 29, 41, 53):                                                              # the folds, rising from the hem
        x, y = edge[k]
        art.stroke('fine', bow((x, y - 5), (x + 2, y - 30), (x - 5, y - 52)), bow((x + 13, edge[k + 1][1] - 6), (x + 13, y - 22), (x + 9, y - 34)))


TALL = dict(salmorejo=(salmorejo, 88), espinacas=(espinacas, 90), pescaito=(pescaito, 48), jamon=(jamon, 40), croquetas=(croquetas, 48), montadito=(montadito, 66), bravas=(bravas, 86))   # how far each rises above the middle of its plate
THINGS = {name: (draw, (-104, -up, 208, up + 45)) for name, (draw, up) in TALL.items()}
THINGS |= dict(candle=(candle, (-32, -152, 64, 160)), glass=(lambda p: glass(p, 'brick', True), (-24, -76, 58, 82)))
FLAME_VIEW, WICK = (-100, -118, 200, 200), -143


def picture(name, view, draw):
    """One thing by itself: soft colours underneath, then its lines."""
    rnd.seed(5)
    art = Drawing(f'tapas/{name}', '', view, tolerance=.08, grid=20, scraps=1.5)
    art.fills, art.under = [], ''
    draw(art)
    art.save()
    out = ROOT / 'venues' / 'tapas' / f'{name}.svg'
    svg = out.read_text().replace(' class="venue-art"', ' color="#2d2011"').replace(' role="img" aria-label=""', '')
    for weight, width in (('bold', 2.3), ('mid', 1.6), ('fine', 1.05)):
        svg = re.sub(rf'class="{weight}( \w+)?"( stroke-width="[^"]*")?', f'stroke-width="{width}"', svg)
    start = svg.index('>') + 1
    fills = ''.join(f'<path fill="{c}" d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in s) + 'z"/>' for c, s in art.fills)
    out.write_text(f'{svg[:start]}<g stroke="none">{art.under}{fills}</g>{svg[start:]}')


def laid(key, view, linen, things):
    """Draws the cloth, and works out where everything on it goes, in hundredths of the picture. things: (name, x, y, size)."""
    picture(key, view, lambda art: cloth(art, *linen))
    X, Y, W, H = view
    where = {}
    for name, x, y, k in things:
        kind = name.split('-')[0]
        parts = [(name, THINGS[kind][1], y)] + ([('flame', FLAME_VIEW, y + WICK * k)] if kind == 'candle' else [])
        for part, (u, v, w, h), foot in parts:
            where[part] = [round(n, 2) for n in ((x + u * k - X) / W * 100, (foot + v * k - Y) / H * 100, w * k / W * 100)] + [round(y)]
    return where


if __name__ == '__main__':
    for name, (draw, view) in THINGS.items():
        picture(name, view, lambda art: draw(Placed(art, 0, 0, 1)))
    (ROOT / 'venues' / 'tapas' / 'flame.svg').write_text(FLAME)
    places = dict(
        wide=laid('cloth', (0, 50, 1000, 725), ((160, 840), (24, 976), 236, 566, 640, 13), [
            ('salmorejo', 262, 312, .86), ('glass-1', 398, 318, .98), ('candle', 500, 322, 1.18), ('glass-2', 602, 322, .98), ('espinacas', 738, 312, .86),
            ('jamon', 190, 414, .98), ('croquetas', 500, 412, .98), ('montadito', 810, 414, .98), ('pescaito', 336, 512, 1.08), ('bravas', 664, 512, 1.08)]),
        tall=laid('cloth-tall', (0, 40, 600, 935), ((74, 526), (10, 590), 214, 780, 852, 7), [
            ('salmorejo', 166, 318, .98), ('candle', 301, 300, 1.24), ('espinacas', 436, 318, .98), ('jamon', 158, 452, 1.14), ('croquetas', 442, 452, 1.14),
            ('glass-1', 118, 590, 1.15), ('pescaito', 300, 574, 1.18), ('glass-2', 484, 590, 1.15), ('montadito', 160, 706, 1.24), ('bravas', 440, 706, 1.24)]))
    (ROOT / 'venues' / 'tapas' / 'table.json').write_text(json.dumps(places, indent=1) + '\n')
