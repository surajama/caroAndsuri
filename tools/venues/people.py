"""Caroline and Suraj as small line drawings, to stand in the venue drawings.

Each figure is drawn with its feet at (0, 0) and about 200 units tall, then scaled into place. The heads are separate
from the clothes, so they can be dressed differently for each day.
"""
import random
from math import cos, pi, sin

from pen import box, bow, curve, leaf, ring


class Placed:
    """Draws in a figure's own measurements: feet at (x, y), `size` of the drawing's units to one of the figure's."""
    def __init__(self, art, x, y, size):
        self.art, self.x, self.y, self.size = art, x, y, size

    def head(self, chin, reach, bigger):
        """A place for a head centred on (0, 0), enlarged but keeping its chin at the same height."""
        return Placed(self.art, self.x, self.y + (chin - reach * bigger) * self.size, self.size * bigger)

    def to(self, pts):
        return [(self.x + a * self.size, self.y + b * self.size) for a, b in pts]

    def solid(self, weight, *shapes):
        self.art.solid(weight, *[self.to(s) for s in shapes])

    def stroke(self, weight, *lines):
        self.art.stroke(weight, *[self.to(s) for s in lines])

    def dot(self, *spots):
        self.art.dot(*[(*self.to([(a, b)])[0], round(r * self.size, 2)) for a, b, r in spots])


def mirror(pts):
    return pts + [(-x, y) for x, y in pts[::-1]]


def suraj_head(p, y):
    """Short dark curls, round glasses and a full beard. y: the middle of the face."""
    def at(*pts):
        return [(a, y + b) for a, b in pts]
    rnd = random.Random(4)
    p.solid('figure', at((-5.5, 10), (5.5, 10), (6.5, 24), (-6.5, 24)))
    for s in (-1, 1):
        p.solid('figure', curve(at((s * 11, -4), (s * 14.4, -5), (s * 14.2, 1), (s * 11.5, 4)), steps=4))
    p.solid('figure', curve(at((-12, -8), (-12.2, 2), (-10.6, 11), (-5.5, 17.5), (0, 19), (5.5, 17.5), (10.6, 11), (12.2, 2), (12, -8), (8, -16), (-8, -16)), close=True, steps=5)[:-1])
    # beard: from the sideburns, round under the cheeks and over the lip
    p.stroke('figure', curve(at((-12, -3), (-10.2, 3), (-7.4, 6.6), (-3.6, 5.4), (0, 6.2), (3.6, 5.4), (7.4, 6.6), (10.2, 3), (12, -3)), steps=5))
    p.stroke('figure', curve(at((-4, 9.2), (0, 11.4), (4, 9.2)), steps=4))
    for a, b in ((-11, 1.5), (-10, 5.6), (-9, 9.4), (-7.4, 12.8), (-7, 9), (-5, 12), (-4.6, 15.6), (-2.2, 13.8), (-1.6, 17), (0, 14.4),
                 (1.6, 17), (2.2, 13.8), (4.6, 15.6), (5, 12), (7, 9), (7.4, 12.8), (9, 9.4), (10, 5.6), (11, 1.5), (-2.4, 7.4), (2.4, 7.4), (-5, 7.6), (5, 7.6)):
        p.stroke('hair', bow((a * .95, y + b - 1.2), (a * 1.08, y + b - .2), (a * .98, y + b + 1.2), steps=3))
    # glasses, eyes, brows and nose
    for s in (-1, 1):
        p.stroke('figure', at(*ring(s * 5.4, -2.6, 4.5, 4.4, steps=18)))
        p.stroke('hair', at((s * 9.9, -3.4), (s * 12, -4)), curve(at((s * 2.4, -8.6), (s * 5.4, -9.6), (s * 8.8, -8.2)), steps=4))
        p.dot((s * 5.2, y - 2.5, 1.05))
    p.stroke('hair', bow((-1, y - 3.2), (0, y - 4.2), (1, y - 3.2)), curve(at((.6, -1), (1.9, 2.6), (-.4, 3.4)), steps=4))
    # curls: a bumpy cap, then loose rings inside it
    outer = [(13 * cos(a) * 1.06, y - 9 + 15.5 * sin(a)) for a in (-pi * 1.1 + pi * 1.2 * k / 11 for k in range(12))]
    bumps = []
    for a, b in zip(outer, outer[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        bumps += bow(a, (mx + mx * .32, my + (my - (y - 9)) * .3), b, steps=5)[:-1]
    bumps.append(outer[-1])
    p.solid('figure', bumps + curve(at((11.6, -8), (9, -12.8), (4.6, -14.2), (.6, -13), (-3.8, -14.6), (-8.4, -13.2), (-11.6, -8)), steps=4))
    for a, b in ((-9, -16.5), (-4.4, -18.6), (.4, -16.6), (5, -18.8), (9.2, -16.2), (-6, -22), (0, -22.2), (6, -21.8)):
        turn = rnd.uniform(0, 2 * pi)
        p.stroke('hair', [(a + r * cos(turn + r * 2.5), y + b + r * sin(turn + r * 2.5)) for r in (.5 + 1.7 * k / 9 for k in range(10))])


def suraj(art, x, y, size):
    """In black tie, with one hand in his pocket and a glass raised."""
    p = Placed(art, x, y, size)
    for s in (-1, 1):
        p.solid('figure', curve([(s * 2.5, -6), (s * 2, 0), (s * 12, 0), (s * 18, -1), (s * 14, -7)], steps=4))
    p.solid('figure', [(-17, -100), (17, -100), (17.5, -60), (14.5, -5), (3, -5), (1, -84), (-1, -84), (-3, -5), (-14.5, -5), (-17.5, -60)])
    p.stroke('hair', [(9.5, -86), (8.8, -6)], [(-9.5, -86), (-8.8, -6)])
    # the jacket
    side = [(8, -157), (20, -152), (25.5, -146), (23, -128), (18, -114), (20, -98), (21.5, -87)]
    p.solid('figure', curve(side, steps=4) + [(3, -85), (0, -104), (-3, -85)] + [(-a, b) for a, b in curve(side, steps=4)[::-1]])
    p.solid('figure', [(-6.5, -159), (0, -114), (6.5, -159)])
    for s in (-1, 1):
        p.solid('figure', curve([(s * 6.4, -160), (s * 13, -148), (s * 11.6, -134), (s * 1, -113)], steps=5) + [(s * 5, -146)])
    p.stroke('figure', [(0, -113), (0, -104)])
    p.dot((0, -108, 1.2), (0, -139, .9), (0, -130, .9))
    p.stroke('hair', [(11.5, -99), (18.5, -100)], [(-11.5, -99), (-18.5, -100)])
    p.solid('hair', [(13.6, -137), (15, -141.5), (17, -138.6), (19, -141), (20, -136.4)])
    # one arm to the pocket, the other holding up the glass
    p.solid('figure', curve([(-21, -151), (-27, -145), (-32, -130), (-35.5, -117), (-30, -106), (-19.5, -97), (-15.5, -102), (-24, -114), (-24.5, -119), (-21, -135)], steps=4))
    p.stroke('hair', [(-22.6, -99.4), (-18.6, -104.6)])
    p.stroke('figure', [(39.5, -147), (39.5, -157)])
    p.solid('figure', curve([(34.4, -174), (33.8, -166), (36, -159.5), (39.5, -157.5), (43, -159.5), (45.2, -166), (44.6, -174)], steps=4))
    p.stroke('hair', [(34, -167.5), (45, -167.5)])
    p.solid('figure', curve([(21, -151), (27, -146), (31, -132), (32, -126), (35, -132), (36.5, -139), (42, -137), (41, -124), (37, -113), (30, -110), (24.5, -117), (21, -134)], steps=4))
    p.stroke('hair', [(35.6, -136), (42.4, -134)])
    p.solid('figure', curve([(36.4, -138.6), (35.8, -144), (37.4, -148.5), (41.4, -149), (43.4, -145), (42, -137.6)], steps=4))
    p.stroke('hair', [(39, -145.6), (43, -145.4)], [(39, -142.6), (42.8, -142.2)])
    suraj_head(p.head(-160, 19, 1.22), 0)
    for s in (-1, 1):
        p.solid('figure', [(s * 1, -153.5), (s * 8.4, -157.5), (s * 8.4, -149.5)])
    p.solid('figure', box(-1.6, -155.5, 1.6, -151.5))


def caroline_head(p):
    """Long fair waves gathered into a loose braid over one shoulder. (0, 0) is the middle of the face."""
    p.solid('figure', curve([(-12, -6), (-15.4, 6), (-13, 15), (0, 19), (13, 17), (16.4, 6), (13, -6)], steps=5))
    p.solid('figure', [(-4.2, 10), (4.2, 10), (4.6, 20), (-4.6, 20)])
    p.solid('figure', curve([(-10.4, -7), (-10.6, 0), (-8.8, 7.6), (-4.6, 13.6), (0, 15.4), (4.6, 13.6), (8.8, 7.6), (10.6, 0), (10.4, -7), (6, -14), (-6, -14)], close=True, steps=7)[:-1])
    for s in (-1, 1):
        p.stroke('figure', bow((s * 2.7, .2), (s * 5, -3.6), (s * 8.3, -.6)))
        p.dot((s * 5.3, .1, 1.15))
        p.stroke('hair', bow((s * 2.8, -5), (s * 5.6, -7.2), (s * 8.6, -4.8)))
    p.stroke('hair', bow((-1.1, 4.4), (.2, 5.4), (1.3, 4.4)))
    p.stroke('figure', bow((-4.4, 7.8), (0, 11.8), (4.4, 7.8), steps=8))
    # hair swept from the parting to either side, one loose wave falling in front
    p.solid('figure', curve([(-1, -14), (-6, -11), (-9.2, -5), (-10.4, 2), (-10.2, 9), (-12.6, 16), (-10.8, 24), (-13.4, 33), (-17, 25), (-15.6, 16), (-17.4, 7), (-16.4, -4), (-13.6, -13), (-8, -19), (-1, -20)], close=True, steps=6)[:-1])
    p.solid('figure', curve([(-1, -14), (4.6, -11.6), (8.8, -5.6), (10.6, 2), (10.8, 9), (14, 13), (17, 8), (17.2, -2), (14.6, -12), (8.4, -18.8), (-1, -20)], close=True, steps=6)[:-1])
    p.stroke('hair', curve([(-2.4, -17.4), (-9.4, -12.4), (-12.8, -4), (-13.6, 6), (-13.2, 15), (-14, 24), (-13.8, 30)], steps=6), curve([(-1.8, -15.6), (-7.6, -10.6), (-11, -2)], steps=6),
             curve([(.4, -17.6), (8.2, -13.6), (12.8, -5), (13.8, 6)], steps=6), curve([(1.2, -15.4), (7.4, -10.6), (11.4, -2)], steps=6))


def braid(p, x, y):
    """Falls forward over the shoulder from (x, y)."""
    path = curve([(x, y), (x + 2.4, y + 14), (x + 1.4, y + 28), (x - .6, y + 44)], steps=3)
    for k, (a, b) in enumerate(path[:-1]):
        s, w = 1 if k % 2 else -1, 5.6 - 1.7 * k / len(path)
        # each plait crosses over the one before
        p.solid('figure', curve([(a - s * w * .9, b - 3), (a + s * w * .5, b - 4.6), (a + s * w * 1.15, b - .6), (a + s * w * .4, b + 3.4), (a - s * w * .6, b + 3.4)], close=True, steps=5)[:-1])
    a, b = path[-1]
    p.solid('figure', curve([(a - 2.6, b - 1), (a - 4.6, b + 7), (a - 2, b + 13), (a - 2.4, b + 19), (a + 2.6, b + 13), (a + 4, b + 6), (a + 2.6, b - 1)], steps=5))
    p.stroke('hair', curve([(a - .4, b), (a - 1.2, b + 7), (a + .4, b + 14)], steps=5))
    p.solid('hair', box(a - 3, b - 2.4, a + 3, b + .4))


def jhumka(p, x, y):
    p.solid('hair', ring(x, y, 1.3, steps=10)[:-1])
    p.solid('figure', ring(x, y + 5, 2.7, 3, start=-pi, end=0, steps=8))
    p.dot(*[(x + d, y + 6.3, .55) for d in (-2, 0, 2)])


def caroline(art, x, y, size):
    """In a plain long gown, holding a bouquet."""
    p = Placed(art, x, y, size)
    rnd = random.Random(12)
    p.solid('figure', curve([(-11.5, -112), (-15, -92), (-20, -60), (-25, -28), (-31, -3)], steps=4) + curve([(-31, -3), (-16, 0), (0, 1), (16, 0), (31, -3)], steps=4)[1:]
            + curve([(31, -3), (25, -28), (20, -60), (15, -92), (11.5, -112)], steps=4)[1:])
    p.stroke('hair', *[curve([(a, -96), (a * 1.7, -56), (a * 2.7, -4)], steps=5) for a in (-8, -4.4, 4.4, 8)], [(0, -88), (0, -2)])
    p.solid('figure', curve(mirror([(4.6, -152), (12, -148.6), (18.6, -146), (20, -138), (14.6, -130)]), close=True, steps=4)[:-1])     # shoulders
    p.solid('figure', curve([(-13, -147.4), (-14.4, -136), (-13.4, -126), (-11.5, -112)], steps=4) + curve([(11.5, -112), (13.4, -126), (14.4, -136), (13, -147.4)], steps=4)
            + curve([(13, -147.4), (7, -141.4), (0, -139.4), (-7, -141.4), (-13, -147.4)], steps=4)[1:-1])
    p.stroke('figure', curve([(-11.6, -113), (0, -111.4), (11.6, -113)], steps=4))
    for s in (-1, 1):                               # arms meeting at the bouquet
        p.solid('figure', curve([(s * 14.6, -147), (s * 20, -145), (s * 23, -134), (s * 25.4, -121), (s * 23, -111), (s * 9, -102), (s * 6, -107), (s * 17, -117), (s * 17.6, -123), (s * 15.4, -134)], steps=4))
    p.solid('figure', [(-3, -106), (3, -106), (4.6, -86), (0, -89), (-4.6, -86)])
    for k in range(13):
        a = pi * 2 * k / 13
        p.solid('figure', leaf(9 * cos(a), -112 + 7.6 * sin(a), a + rnd.uniform(-.2, .2), 9, 2))
    for a, b, r in ((-7.4, -115, 5), (7.4, -115, 5), (0, -119, 5), (-4, -107.6, 5), (4.4, -107.6, 5), (0, -113, 5.4)):
        p.solid('figure', [(a + r * (1 + .08 * (k % 2)) * cos(k * pi / 6), b + r * (1 + .08 * (k % 2)) * sin(k * pi / 6)) for k in range(12)])
        p.stroke('hair', [(a + r * .75 * t * cos(1 + 9 * t), b + r * .75 * t * sin(1 + 9 * t)) for t in (k / 13 for k in range(1, 14))])
    face = p.head(-154.5, 15.4, 1.25)
    caroline_head(face)
    braid(p, 18.4, -150)
    jhumka(face, 11.4, 6.4)
