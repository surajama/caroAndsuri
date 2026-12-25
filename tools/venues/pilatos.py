"""Draws the garden front of Casa de Pilatos as a fine-line elevation -> venues/pilatos.svg

Usage (from the repo root):  python3 tools/venues/pilatos.py

Proportions are traced from Caroline's own photograph taken along the garden path. The trees hide most of the ground
floor there, so its two outer arches are matched to the middle one, and details come from her other garden photographs.
The fountain and benches do stand in front of this side, but are drawn closer to it than they really are.
"""
import random
from math import atan2, cos, hypot, pi, sin, sqrt

from pen import Drawing, bow, box, curve, inside, leaf, ring
from people import Placed, caroline, suraj

rnd = random.Random(8)
MID, GROUND, FRONT = 600, 690, 816
art = Drawing('pilatos', 'Line drawing of the garden front of Casa de Pilatos', (0, 54, 1200, FRONT - 52), tolerance=.04, grid=100)
BAY, R_OUT, R_IN = 133, 66.5, 56
EAVES, FLOOR = 90, 409           # underside of the roof, and the floor of the upper gallery
SPRING_UP, SPRING_LOW = 224, 530  # where the arches begin
BAYS = [MID + k * BAY for k in (-1, 0, 1)]
WING = (202, 450)                 # the wings either side, measured from the middle


def outline(weight, *shapes):
    art.stroke(weight, *[list(s) + [s[0]] for s in shapes])


def level(weight, x0, x1, *heights):
    art.stroke(weight, *[[(x0, y), (x1, y)] for y in heights])


def both(x0, x1):
    """The same stretch on the left and on the right of the middle."""
    return [(-1, MID - x1, MID - x0), (1, MID + x0, MID + x1)]


def moulding(x0, x1, y0, y1, out, weight='mid'):
    art.solid(weight, box(x0 - out, y0, x1 + out, y1))


# ---------- little sculptures ----------
def bust(x, y, h, weight='fine'):
    """Head and shoulders, standing on (x, y)."""
    def p(*pts):
        return [(x + a * h, y - b * h) for a, b in pts]
    art.solid(weight, curve(p((-.12, 0), (-.2, .12), (-.4, .24), (-.42, .4), (-.3, .5), (-.12, .56), (-.11, .64), (.11, .64), (.12, .56), (.3, .5), (.42, .4), (.4, .24), (.2, .12), (.12, 0)), steps=4))
    art.solid(weight, ring(x, y - .8 * h, .17 * h, .21 * h, steps=14)[:-1])
    art.stroke('fine', curve(p((-.3, .48), (-.1, .3), (.14, .26), (.34, .3)), steps=4))


def statue(x, y, size):
    """A robed marble figure on a plinth, about 200 units tall before scaling."""
    p = Placed(art, x, y, size)
    p.solid('fine', box(-34, -12, 34, 0))
    p.solid('fine', curve([(-4, -178), (-14, -173), (-18, -163), (-13, -143), (-12, -125), (-18, -103), (-19, -70), (-21, -40), (-24, -12)], steps=5)
            + curve([(24, -12), (20, -48), (21, -88), (17, -107), (12, -125), (14, -145), (18, -163), (14, -173), (4, -178)], steps=5))
    p.stroke('hair', *[curve(f, steps=5) for f in (
        [(-12, -127), (0, -124), (12, -127)], [(-12, -123), (0, -120), (12, -123)], [(-9, -174), (-2, -156), (10, -146)], [(-3, -177), (4, -163), (13, -156)],
        [(-14, -160), (-8, -146), (-7, -129)], [(-5, -119), (-10, -108), (-17, -102)], [(-2, -92), (-7, -55), (-11, -14)], [(3, -96), (2, -55), (0, -14)],
        [(9, -90), (10, -55), (10, -14)], [(15, -84), (16, -50), (18, -14)], [(-11, -92), (-14, -60), (-18, -14)])])
    p.stroke('fine', curve([(-19, -98), (-12, -90), (-6, -96), (1, -100), (8, -92), (14, -94), (20, -84)], steps=5))
    p.solid('fine', curve([(-14, -173), (-21, -166), (-25, -146), (-26, -124), (-23, -104), (-20, -98), (-17, -104), (-19, -124), (-17, -144), (-13, -158)], steps=5))
    p.solid('fine', curve([(14, -173), (22, -165), (27, -149), (28, -136), (22, -131), (8, -139), (1, -146), (3, -151), (12, -146), (19, -142), (17, -152), (13, -160)], steps=5))
    p.solid('fine', [(-4, -186), (4, -186), (5, -175), (-5, -175)])
    p.solid('fine', ring(0, -194, 9, 11.5, steps=24)[:-1])
    p.solid('fine', curve([(-9.6, -190), (-11.4, -199), (-7, -208), (0, -210), (7, -208), (11.4, -199), (9.6, -190), (6.6, -199), (0, -203), (-6.6, -199)], close=True, steps=5)[:-1])
    p.stroke('hair', curve([(-9, -201), (0, -207), (9, -201)], steps=5), bow((-1, -190), (0, -189), (1, -190)), bow((-2.6, -186.6), (0, -185.6), (2.6, -186.6)), bow((-6, -194), (-3.8, -195.4), (-1.8, -194)),
             bow((6, -194), (3.8, -195.4), (1.8, -194)))


def roundel(x, y, r):
    outline('fine', ring(x, y, r, steps=28)[:-1], ring(x, y, r - 2.6, steps=28)[:-1])
    bust(x, y + r * .66, r * 1.3)
    art.solid('fine', [(x - 4, y + r), (x + 4, y + r), (x + 2, y + r + 7), (x - 2, y + r + 7)])


# ---------- terracotta terrace ----------
F0 = GROUND + 7


def on_floor(u, v):
    """u: across, -1 to 1; v: 0 at the building, 1 at the front edge."""
    return MID + u * (490 + 92 * v), F0 + (FRONT - 2 - F0) * v


HALF, ROWS, COLS = .52, 5, 26
du, dv = 2 * HALF / COLS, 1 / ROWS
for k in range(-ROWS, COLS):
    for s in (-1, 1):
        a, b = max(0, -k), min(ROWS, COLS - k)
        art.stroke('fine', [on_floor(s * (-HALF + (k + a) * du), a * dv), on_floor(s * (-HALF + (k + b) * du), b * dv)])
for i in range(1, COLS):
    for j in range(1, ROWS):
        if (i + j) % 2 == 0:                     # small painted tiles set between the terracotta ones
            u, v = -HALF + i * du, j * dv
            art.solid('fine', [on_floor(u - du * .3, v), on_floor(u, v - dv * .3), on_floor(u + du * .3, v), on_floor(u, v + dv * .3)])
art.stroke('mid', [on_floor(-1, 1), on_floor(1, 1)])

# ---------- walls, and what can be seen inside the two galleries ----------
art.solid('mid', box(MID - WING[1], EAVES, MID + WING[1], GROUND))
for k, x in enumerate(BAYS):
    # upstairs: a blind arch, a bust in a roundel, and a door
    level('fine', x - 62, x + 62, 206, 211)
    art.stroke('fine', [(x - 46, FLOOR)] + ring(x, 263, 46, start=-pi, end=0, steps=24) + [(x + 46, FLOOR)])
    roundel(x, 262, 16)
    wide, top = (33, 316) if k == 1 else (23, 316)
    outline('fine', box(x - wide, top + 5, x + wide, FLOOR), box(x - wide - 4, top, x + wide + 4, top + 5))
    if k == 1:
        outline('fine', box(x - 24, 332, x + 24, FLOOR))
        art.stroke('fine', [(x, 332), (x, FLOOR)], [(x - 24, 356), (x + 24, 356)])
    else:
        art.stroke('fine', [(x - 12, FLOOR)] + ring(x, 344, 12, start=-pi, end=0, steps=14) + [(x + 12, FLOOR)], [(x, 332), (x, FLOOR)])
    # downstairs: the same, with a statue in a niche
    level('fine', x - 62, x + 62, 492, 497)
    art.stroke('fine', [(x - 46, GROUND)] + ring(x, 550, 46, start=-pi, end=0, steps=24) + [(x + 46, GROUND)])
    roundel(x, 529, 14)
    level('fine', x - 62, x + 62, 676)
    outline('fine', box(x - 30, 558, x + 30, 684), box(x - 33, 553, x + 33, 558))
    art.stroke('fine', [(x - 25, 681)] + ring(x, 588, 25, start=-pi, end=0, steps=20) + [(x + 25, 681), (x - 25, 681)])
    if k == 1:
        statue(x, 681, .52)
    else:                                       # Suraj and Caroline stand where the other two statues would be
        art.solid('fine', box(x - 17, 675, x + 17, 681))
        suraj(art, x, 675, .49) if k == 0 else caroline(art, x, 675, .53)


def arcade(spring, top):
    """Three arches in the wall, open below."""
    for x in BAYS:
        art.solid(None, [(x - BAY / 2, top), (x + BAY / 2, top), (x + BAY / 2, spring)] + ring(x, spring, R_IN, start=0, end=-pi, steps=36) + [(x - BAY / 2, spring)])
        art.stroke('bold', ring(x, spring, R_IN, start=-pi, end=0))
        art.stroke('mid', ring(x, spring, R_OUT, start=-pi, end=0))
        art.stroke('fine', ring(x, spring, R_IN + 3.5, start=-pi, end=0))


arcade(SPRING_UP, 140)
arcade(SPRING_LOW, 464)


# ---------- columns ----------
def vein(x, y0, y1, w):
    """Marbling."""
    for k in range(3):
        y = y0 + (y1 - y0) * (k + .5) / 3 + rnd.uniform(-6, 6)
        s = rnd.choice((-1, 1))
        art.stroke('fine', curve([(x - s * w * .7, y - 9), (x - s * w * .1, y - 4), (x + s * w * .05, y + 3), (x + s * w * .7, y + 9)], steps=3))


def fine_column(x):
    """Upstairs: slender, with a leafy capital."""
    art.solid('mid', box(x - 9, 372, x + 9, FLOOR))
    outline('fine', box(x - 5.5, 378, x + 5.5, FLOOR - 6))
    art.solid('mid', box(x - 10.5, 368, x + 10.5, 372))
    art.solid('mid', box(x - 8, 362, x + 8, 368))
    art.solid('mid', [(x - 5.4, 249), (x + 5.4, 249), (x + 6.4, 362), (x - 6.4, 362)])
    vein(x, 252, 360, 5.6)
    art.solid('mid', [(x - 6, 249), (x + 6, 249), (x + 10, 230), (x - 10, 230)])
    for s in (-1, 1):
        art.stroke('fine', curve([(x, 248), (x + s * 3, 239), (x + s * 7, 235), (x + s * 9, 238), (x + s * 7, 240)], steps=4))
    art.solid('mid', box(x - 11.5, SPRING_UP, x + 11.5, 230))


def stout_column(x):
    """Downstairs: on a tall pedestal, with a plain capital."""
    art.solid('mid', box(x - 13, 652, x + 13, GROUND))
    outline('fine', box(x - 8.5, 658, x + 8.5, GROUND - 7))
    art.solid('mid', box(x - 15.5, 647, x + 15.5, 652))
    art.solid('mid', box(x - 11, 640, x + 11, 647))
    art.solid('mid', [(x - 7.5, 548), (x + 7.5, 548), (x + 8.8, 640), (x - 8.8, 640)])
    vein(x, 550, 638, 7.8)
    art.solid('mid', box(x - 9, 543, x + 9, 548))
    art.solid('mid', [(x - 9, 543), (x + 9, 543), (x + 12, 536), (x - 12, 536)])
    art.solid('mid', box(x - 13.5, SPRING_LOW, x + 13.5, 536))


for x in (MID - 1.5 * BAY, MID - .5 * BAY, MID + .5 * BAY, MID + 1.5 * BAY):
    fine_column(x)
    stout_column(x)
for x in (MID - .5 * BAY, MID + .5 * BAY):      # busts between the arches
    art.solid('fine', [(x - 7, 188), (x + 7, 188), (x + 3, 200), (x - 3, 200)])
    art.solid('fine', box(x - 9, 184, x + 9, 188))
    bust(x, 184, 29, 'mid')
    outline('mid', ring(x, 484, 11.5, steps=24)[:-1])
    for k in range(7):                          # a shell
        a = -pi + pi * k / 6
        art.stroke('fine', [(x + 3 * cos(a), 488 + 3 * sin(a)), (x + 10 * cos(a), 486 + 10 * sin(a))])
    bust(x, 494, 13)
    art.solid('fine', [(x - 5, 496), (x + 5, 496), (x + 2, 506), (x - 2, 506)])

# ---------- the wings ----------
for s, x0, x1 in both(*WING):
    art.solid('mid', box(x0, EAVES, x1, GROUND))
    near, far = (x1, x0) if s < 0 else (x0, x1)   # the side towards the arches, and the outer side

    def at(d):
        """d: distance from the arches."""
        return near + s * d

    def span(a, b, y0, y1):
        return box(min(at(a), at(b)), y0, max(at(a), at(b)), y1)
    # upstairs: two patterned strips with a panel of painted brick between them
    for a, b in ((5, 48), (200, 243)):
        outline('fine', span(a, b, 150, 403))
        for r in range(19):
            for c in range(3 if r % 2 == 0 else 2):
                x, y = at(a + (b - a) * ((c + 1) / 4 if r % 2 == 0 else (c + 1.5) / 4)), 160 + r * 12.95
                outline('fine', [(x - 2.6, y), (x, y - 3.8), (x + 2.6, y), (x, y + 3.8)])
    outline('mid', span(56, 192, 150, 403))
    for r in range(22):
        y, shift = 155.5 + r * 11.2, 0 if r % 2 else 11
        for c in range(7):
            a = 60 + shift + c * 22
            if a + 13 <= 189:
                outline('fine', span(a, a + 13, y, y + 5.2))
    art.solid('mid', span(79, 169, 206, 354))                 # window
    outline('fine', span(84, 164, 214, 349))
    art.solid('mid', span(74, 174, 199, 206))
    art.solid('mid', span(94, 154, 225, 339))
    outline('fine', span(97, 123, 229, 335), span(125, 151, 229, 335))
    level('fine', min(at(97), at(151)), max(at(97), at(151)), 264, 300)
    for c in (110, 138):                                      # curtains
        for d in (-8, -3, 3, 8):
            art.stroke('fine', curve([(at(c + d * .5), 230), (at(c + d), 262), (at(c + d * 1.15), 334)], steps=3))
    # downstairs: pairs of pilasters and a tall window
    for a in (8, 38, 183, 213):
        art.solid('mid', span(a, a + 24, 476, GROUND))
        outline('fine', span(a + 5, a + 19, 484, 640))
        art.solid('mid', span(a - 2, a + 26, 464, 470))
        art.solid('mid', span(a, a + 24, 470, 476))
        art.solid('mid', span(a - 2, a + 26, 648, GROUND))
        outline('fine', span(a + 4, a + 20, 655, GROUND - 7))
    art.solid('mid', span(84, 164, 504, 650))
    outline('fine', span(89, 159, 509, 645))
    art.solid('mid', span(79, 169, 496, 504))
    outline('mid', span(97, 151, 518, 638))
    art.stroke('fine', [(at(124), 518), (at(124), 638)], [(at(97), 556), (at(151), 556)], [(at(97), 596), (at(151), 596)])
    for y in range(486, 686, 10):                             # brickwork
        for a in (66, 170):
            b = a + (3 if y % 20 == 6 else 0)
            art.stroke('fine', [(at(b), y), (at(b + 7), y)])

# ---------- the bands across the front ----------
L, R = MID - WING[1], MID + WING[1]
art.solid('mid', box(L, 428, R, 464))
level('fine', L, R, 459)
level('mid', L, R, 455)
n = 33
for k in range(n):
    x = L + 14 + (R - L - 28) * k / (n - 1)
    art.solid('fine', box(x - 7, 431, x + 7, 453))
    art.stroke('fine', [(x - 2.4, 433), (x - 2.4, 453)], [(x + 2.4, 433), (x + 2.4, 453)])
moulding(L, R, 421, 428, 5)
moulding(L, R, 414, 421, 9)
moulding(L, R, FLOOR, 414, 13)
art.solid('mid', box(L, 98, R, 141))
level('fine', L, R, 136, 132)
for s, x0, x1 in both(*WING):
    art.solid('mid', box(x0 - 3, 98, x1 + 3, 143))
    level('fine', x0 - 3, x1 + 3, 138, 133)
moulding(L, R, 91, 98, 6)

# ---------- the wrought-iron balcony ----------
x0, x1 = MID - 208, MID + 208
level('mid', x0, x1, 357, 360)
level('fine', x0, x1, 402)
for k in range(41):
    x = x0 + (x1 - x0) * k / 40
    art.stroke('mid' if k % 10 == 0 else 'fine', [(x, 360), (x, 402 if k % 10 else FLOOR)])
    outline('fine', [(x - 1.7, 381), (x, 377), (x + 1.7, 381), (x, 385)])

# ---------- the tiled roof ----------
x0, x1, n = L - 18, R + 18, 66
step = (x1 - x0) / n
art.solid('mid', [(x0 + 12, 66), (x1 - 12, 66), (x1, 84), (x0, 84)])
for k in range(n + 1):
    x = x0 + (x1 - x0) * k / n
    art.stroke('fine', [(x, max(66, 84 - 1.5 * min(x - x0, x1 - x))), (x, 84)])
for k in range(n):
    x = x0 + step * (k + .5)
    art.solid('mid', ring(x, 87, step / 2, 6, start=-pi, end=0, steps=8))
art.solid('mid', box(x0, 87, x1, 91))
art.stroke('bold', [(x0 + 12, 66), (x1 - 12, 66)])
moulding(L, R, GROUND, F0, 14)
art.stroke('bold', [(L - 14, GROUND), (R + 14, GROUND)])


# ---------- the garden ----------
def scatter(allowed, x0, y0, x1, y1, gap, tries=6000):
    spots = []
    for _ in range(tries):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if allowed(x, y) and all(hypot(x - p, (y - q) * 1.1) > gap for p, q in spots):
            spots.append((x, y))
    return spots


def clipped(shape, gap=8.2, size=9.5):
    """Topiary: a leafy but crisp edge, filled with small leaves."""
    around = shape + shape[:1]
    steps = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(around, around[1:])]
    count = round(sum(steps) / 6.5)
    edge = []
    for k in range(count):
        want, i = sum(steps) * k / count, 0
        while want > steps[i]:
            want, i = want - steps[i], i + 1
        (ax, ay), (bx, by) = around[i], around[i + 1]
        t, d = want / steps[i], steps[i]
        out = rnd.uniform(2.2, 4.2) if k % 2 else -.6
        edge.append((ax + (bx - ax) * t + (by - ay) / d * out, ay + (by - ay) * t - (bx - ax) / d * out))
    art.solid('mid', curve(edge, close=True, steps=3)[:-1])
    xs, ys = [a for a, _ in shape], [b for _, b in shape]
    cx, top, low = (min(xs) + max(xs)) / 2, min(ys), max(ys)

    def well_in(x, y):
        return all(inside(x + dx, y + dy, shape) for dx, dy in ((5, 0), (-5, 0), (0, 5), (0, -5)))
    for x, y in scatter(well_in, min(xs), top, max(xs), low, gap):
        a = atan2(y - (low + 10), (x - cx) * 1.2) + rnd.uniform(-.8, .8)
        art.solid('fine', leaf(x - cos(a) * size / 2, y - sin(a) * size / 2, a, size, 2.7))


def trunk(x, y0, y1, w):
    art.solid('mid', [(x - w * .8, y0), (x + w * .8, y0), (x + w, y1), (x - w, y1)])


def dome(x, top, low, half, foot):
    """The orange trees, clipped into domes."""
    trunk(x, low - 12, foot, 4)
    h = low - 14 - top
    clipped([(x + half * cos(a), low - 14 + h * sin(a)) for a in (-pi + pi * k / 30 for k in range(31))]
            + [(x + half * .9, low - 5), (x + half * .5, low), (x - half * .5, low), (x - half * .9, low - 5)])


def ball(x, y, r, foot):
    trunk(x, y + r - 4, foot, 2.4)
    clipped(ring(x, y, r, start=-pi, end=pi, steps=30)[:-1], 7.4, 8)


def cone(x, top, foot, half):
    side = [(x + half * min(1, (k / 14) ** .5 * 1.1), top + (foot - top) * k / 14) for k in range(15)]
    clipped([(2 * x - a, b) for a, b in side[:0:-1]] + side, 7.2, 8)


def hedge(x0, x1, top, foot):
    """Clipped box: a crisp edge filled with small strokes."""
    ridge = [(x0 + (x1 - x0) * k / 40, top + rnd.uniform(-1.4, 1.4)) for k in range(41)]
    art.solid('mid', [(x0, foot)] + ridge + [(x1, foot)])
    for x, y in scatter(lambda p, q: True, x0 + 4, top + 5, x1 - 4, foot - 4, 7.4):
        a = rnd.uniform(0, pi)
        art.stroke('fine', bow((x - 2.8 * cos(a), y - 2.8 * sin(a)), (x + 1.4 * sin(a), y - 1.4 * cos(a)), (x + 2.8 * cos(a), y + 2.8 * sin(a)), steps=2))


def rose(x, y, r):
    art.solid('fine', curve([(x + r * (1 + .1 * (k % 2)) * cos(k * pi / 5), y + r * (1 + .1 * (k % 2)) * sin(k * pi / 5)) for k in range(10)], close=True, steps=3)[:-1])
    art.stroke('fine', curve([(x + r * t * .8 * cos(1 + 9 * t), y + r * t * .8 * sin(1 + 9 * t)) for t in (k / 12 for k in range(1, 13))], steps=2))


def roses(x0, x1, top, foot, blooms):
    def below(p, q):
        return q > top + 7 * sin(p / 13) + 5 * cos(p / 7)
    for p, q in sorted(scatter(below, x0, top - 8, x1, foot, 8.6), key=lambda c: c[1]):
        a = -pi / 2 + rnd.uniform(-1.2, 1.2)
        for turn in (-.85, .85, 0):
            art.solid('fine', leaf(p, q + 5, a + turn, 10.5, 3))
    for k in range(blooms):
        x = x0 + (x1 - x0) * (k + .5) / blooms + rnd.uniform(-9, 9)
        rose(x, rnd.uniform(top - 4, foot - 14), rnd.uniform(5.2, 6.8))


for s, x0, x1 in both(262, 566):
    ball(MID + s * 446, 648, 27, 716)
    cone(MID + s * 497, 584, 716, 17)
    ball(MID + s * 545, 662, 25, 720)
    hedge(x0 + (18 if s > 0 else -12), x1 + (12 if s > 0 else -18), 706, 728)
    dome(MID + s * 326, 548, 646, 80, 752)
    roses(x0 + 6, x1 - 6, 748, 782, 8)
    hedge(x0, x1, 776, FRONT - 2)


# ---------- marble benches with scrolled backs ----------
def scroll(x, y, r, s):
    art.solid('mid', ring(x, y, r, steps=20)[:-1])
    art.stroke('fine', [(x + s * r * .78 * (1 - t) * cos(11 * t), y + r * .78 * (1 - t) * sin(11 * t)) for t in (k / 26 for k in range(24))])


for s, x0, x1 in both(118, 250):
    c, w = (x0 + x1) / 2, (x1 - x0) / 2
    top = [(d * w, h) for d, h in ((-1, 751), (-.8, 750), (-.5, 744), (-.24, 735), (-.1, 733), (.1, 733), (.24, 735), (.5, 744), (.8, 750), (1, 751))]
    art.solid('mid', [(x0, 768)] + curve([(c + d, h) for d, h in top], steps=5) + [(x1, 768)])
    art.stroke('fine', curve([(c + d * .9, h + 5) for d, h in top], steps=4))
    level('fine', x0 + 4, x1 - 4, 761)
    for d, side in ((-1, -1), (1, 1)):
        scroll(c + d * (w - 2), 750, 6, side)
        scroll(c + d * 7, 734, 6, -side)
    art.solid('mid', box(x0 + 3, 774, x1 - 3, 794))
    tiles = 9
    for k in range(tiles):                      # painted palmettes
        a = x0 + 3 + (x1 - x0 - 6) * k / tiles
        m = a + (x1 - x0 - 6) / tiles / 2
        if k:
            art.stroke('fine', [(a, 774), (a, 794)])
        for turn in (-1.05, -.5, 0, .5, 1.05):
            art.stroke('fine', bow((m, 791), (m + 5 * sin(turn), 785), (m + 5.6 * sin(turn), 790 - 11 * cos(turn))))
    art.solid('mid', box(x0 - 2, 767, x1 + 2, 774))

# ---------- the fountain ----------
def octagon(y, rx, ry):
    return [(MID + rx * cos(a), y + ry * sin(a)) for a in (pi / 8 + k * pi / 4 for k in range(8))]


Y = 780
rim, foot = octagon(Y, 98, 17), octagon(Y + 17, 98, 17)
art.solid('bold', [rim[3], foot[3], foot[2], foot[1], foot[0], rim[0], rim[7], rim[6], rim[5], rim[4]])
outline('bold', rim)
well = octagon(Y, 84, 12.5)
outline('mid', well)
art.stroke('mid', *[[rim[k], foot[k]] for k in (1, 2)])
for a, b in ((0, 1), (1, 2), (2, 3)):           # a line of small tiles
    for t0 in (5, 12):
        art.stroke('fine', [(rim[a][0], rim[a][1] + t0), (rim[b][0], rim[b][1] + t0)])
    count = 16 if a == 1 else 6
    for k in range(count):
        t = (k + .5) / count
        x, y = rim[a][0] + (rim[b][0] - rim[a][0]) * t, rim[a][1] + (rim[b][1] - rim[a][1]) * t + 8.5
        outline('fine', [(x - 1.9, y), (x, y - 2.6), (x + 1.9, y), (x, y + 2.6)])
art.solid('mid', [(MID - 17, 772), (MID + 17, 772), (MID + 17, 784), (MID + 10, 787), (MID - 10, 787), (MID - 17, 784)])
stem = [(12, 772), (12, 768), (9, 765), (14, 757), (15, 748), (12, 739), (9.5, 731), (12, 724)]
side = curve([(MID + a, b) for a, b in stem], steps=5)
art.solid('mid', side + [(2 * MID - a, b) for a, b in side[::-1]])
level('fine', MID - 12, MID + 12, 768)
level('fine', MID - 9.6, MID + 9.6, 734)
for d in (-1, 1):                               # carved garlands
    art.stroke('fine', curve([(MID + d * 13, 745), (MID + d * 7, 752), (MID, 746)], steps=5), curve([(MID + d * 13, 749), (MID + d * 7, 757), (MID, 750)], steps=5),
               curve([(MID + d * 3, 737), (MID + d * 7, 741), (MID + d * 4, 744)], steps=4))
lobes = 9
under = [(MID - 56, 709)] + curve([(MID - 56, 709), (MID - 46, 718), (MID - 24, 725), (MID, 727), (MID + 24, 725), (MID + 46, 718), (MID + 56, 709)], steps=5)
art.solid('bold', under)
for k in range(1, lobes):
    d = -1 + 2 * k / lobes
    art.stroke('fine', bow((MID + 56 * d, 712), (MID + 44 * d, 721), (MID + 14 * d, 726)))
lip = []
for k in range(72):                             # the scalloped lip
    a = 2 * pi * k / 72
    lip.append((MID + (57 + 1.6 * cos(18 * a)) * cos(a), 708 + (8 + 1 * cos(18 * a)) * sin(a)))
art.solid('bold', lip)
outline('fine', ring(MID, 708, 50, 5.4, steps=30)[:-1])
spout = [(6, 709), (6, 703), (3.4, 700), (5, 695), (3.6, 690), (1.8, 687), (2.8, 683), (1.2, 679), (0, 673)]
side = [(MID + a, b) for a, b in spout]
art.solid('mid', side + [(2 * MID - a, b) for a, b in side[::-1]])
for d in (-1, 1):                               # water
    art.stroke('fine', curve([(MID, 675), (MID + d * 8, 670), (MID + d * 18, 681), (MID + d * 23, 706)], steps=6))

art.save()
