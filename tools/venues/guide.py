"""Draws the Guide page's sights as small fine-line pictures -> venues/guide/*.svg

Usage (from the repo root):  python3 tools/venues/guide.py

Drawn by hand, in the same manner as the hotels; no photograph is used or traced.
"""
import random
from math import cos, pi, sin

from hotels import arch, bars
from pen import Drawing, bow, box, curve, foliage, inside, leaf, ring

VIEW = (0, 0, 240, 220)
GROUND = 208


def sheet(key, label):
    return Drawing(f'guide/{key}', label, VIEW, tolerance=.08, grid=20, scraps=1.5), random.Random(7)


def within(shape, line, step=1.0):
    """The parts of a line that fall inside a shape."""
    runs, run = [], []
    for a, b in zip(line, line[1:]):
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / step))
        for k in range(n):
            q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            if inside(*q, shape):
                run.append(q)
            elif run:
                runs, run = runs + [run], []
    return [r for r in runs + [run] if len(r) > 2]


def lobed(x, spring, base, r, lobes):
    """A Mudéjar arch with a scalloped edge."""
    at = lambda a, d: (x + d * cos(a), spring + d * sin(a))
    pts = [(x - r, base)]
    for k in range(lobes):
        a, b = pi + pi * k / lobes, pi + pi * (k + 1) / lobes
        pts += bow(at(a, r), at((a + b) / 2, r * 1.34), at(b, r), 6)
    return pts + [(x + r, base)]


def lattice(art, x0, x1, y0, y1, across, down):
    """The diamond brickwork, or sebka, of Mudéjar walls."""
    w, h = (x1 - x0) / across, (y1 - y0) / down
    for i in range(across):
        for s in (0, 1):
            art.stroke('fine', [(x0 + w * (i + (s + (1 - 2 * s) * (k % 2) / 2)), y0 + h * k) for k in range(down + 1)])


def orange_tree(art, rnd, x, base, r, trunk):
    art.solid('mid', box(x - 1.3, base - trunk - 3, x + 1.3, base))
    with art.coloured('olive'):
        art.solid('mid', foliage(ring(x, base - trunk - r * .85, r, r * .92, steps=24)[:-1], rnd, 4.6, .7))
    with art.coloured('orange'):
        for dx, dy in ((-.45, -.6), (.35, -1.15), (.42, -.35), (-.2, -1.35)):
            art.solid('fine', ring(x + dx * r, base - trunk + dy * r, 1.9, steps=12)[:-1])


# ---------- The Real Alcázar: the scalloped arches and long pool of the Patio de las Doncellas ----------
def alcazar():
    art, rnd = sheet('alcazar', 'Line drawing of the Patio de las Doncellas in the Real Alcázar')
    floor = 128
    art.solid('mid', box(10, 22, 230, floor))
    art.solid('bold', box(5, 14, 235, 22))
    art.stroke('fine', [(10, 27), (230, 27)])
    middles = ((120, 24, 84, 9), (72, 15, 96, 7), (168, 15, 96, 7), (32, 15, 96, 7), (208, 15, 96, 7))
    lattice(art, 12, 92, 32, 74, 10, 6)
    lattice(art, 148, 228, 32, 74, 10, 6)
    lattice(art, 92, 148, 32, 52, 7, 3)
    for x, r, spring, lobes in middles:
        top = 48 if r > 20 else 74
        art.solid('mid', box(x - r - 4.5, top, x + r + 4.5, floor))
        with art.coloured('brick'):
            art.stroke('fine', lobed(x, spring, 94, r + 2.8, lobes))
        art.solid('mid', lobed(x, spring, floor, r, lobes))
        w = r * .5
        art.solid('fine', arch(x - w, x + w, floor - (24 if r > 20 else 16), floor))
        art.stroke('fine', [(x - r + .5, floor - 11), (x - w, floor - 11)], [(x + w, floor - 11), (x + r - .5, floor - 11)])
    for x in (12.5, 52, 92, 148, 188, 227.5):
        art.solid('mid', box(x - 1.7, 100, x + 1.7, floor - 3))
        art.solid('mid', [(x - 2, 100), (x - 3.8, 94), (x + 3.8, 94), (x + 2, 100)])
        art.solid('mid', box(x - 3.4, floor - 3, x + 3.4, floor))
    art.stroke('bold', [(4, floor), (236, floor)])
    # the sunken gardens, and the pool between them
    for s in (-1, 1):
        at = lambda x, y: (120 + s * x, y)
        art.solid('mid', [at(26, 137), at(97, 137), at(114, 210), at(48, 210)])
        art.stroke('fine', [at(32, 141), at(94, 141)], [at(32, 141), at(53, 208)])
        for x, y, r in ((46, 158, 9), (74, 157, 9), (64, 181, 12), (97, 179, 12)):
            orange_tree(art, rnd, 120 + s * x, y + r * .9, r, r * .7)
    with art.coloured('blue'):
        art.solid('mid', [(105, 137), (135, 137), (157, 210), (83, 210)])
        for x, y, w in ((116, 146, 5), (125, 155, 6), (112, 165, 7), (127, 176, 8), (108, 187, 9), (131, 198, 10)):
            art.stroke('fine', curve([(x - w, y), (x - w / 2, y - 1.3), (x, y), (x + w / 2, y + 1.3), (x + w, y)], steps=5))
    art.save()


# ---------- The Giralda, with the cathedral beside it ----------
def pinnacle(art, x, base, wide, tall):
    w = wide / 2
    art.solid('mid', box(x - w, base - tall * .5, x + w, base))
    art.solid('mid', [(x - w * 1.35, base - tall * .5), (x, base - tall), (x + w * 1.35, base - tall * .5)])


def giralda():
    art, rnd = sheet('giralda', 'Line drawing of La Giralda and the cathedral')
    # the cathedral: nave, flying buttresses and side chapels
    for x in (24, 54, 84, 114):
        pinnacle(art, x, 104, 5, 30)
    art.solid('mid', box(10, 100, 132, GROUND))
    art.stroke('fine', [(10, 106), (132, 106)])
    bars(art, 10, 132, 100, 106, 24)
    for x in (39, 69, 99):
        art.solid('mid', bow((x - 8, 126), (x - 7, 115), (x, 111)) + bow((x, 111), (x + 7, 115), (x + 8, 126)) + [(x + 8, 146), (x - 8, 146)])
        art.stroke('fine', [(x, 111), (x, 146)], ring(x, 122, 3.6, steps=14))
    art.solid('mid', box(4, 152, 134, GROUND))
    art.stroke('fine', [(4, 158), (134, 158)])
    bars(art, 4, 134, 152, 158, 26)
    for x in (24, 54, 84, 114):
        pinnacle(art, x, 162, 6, 32)
        art.solid('mid', box(x - 4, 158, x + 4, GROUND))
    for x in (39, 69, 99):
        art.solid('mid', bow((x - 7, 180), (x - 6, 170), (x, 166)) + bow((x, 166), (x + 6, 170), (x + 7, 180)) + [(x + 7, 198), (x - 7, 198)])
        art.stroke('fine', [(x, 167), (x, 198)])
    art.solid('mid', box(180, 172, 234, GROUND))
    art.stroke('mid', [(180, 178), (234, 178)])
    for x in range(184, 234, 10):
        art.solid('mid', [(x - 3, 172), (x - 3, 167), (x, 163), (x + 3, 167), (x + 3, 172)])
    # the tower
    x0, x1, c = 130, 186, 158
    art.solid('bold', box(x0, 84, x1, GROUND))
    for y in (124, 166):
        art.stroke('fine', [(x0, y), (x1, y)])
    for y0, y1 in ((90, 120), (128, 162)):
        for a, b in ((x0 + 4, c - 10), (c + 10, x1 - 4)):
            art.solid('mid', arch(a, b, y0 + 7, y1))
            lattice(art, a + 1, b - 1, y0 + 9, y1 - 1, 3, 6)
        art.solid('mid', arch(c - 7, c + 7, y0 + 8, y1))
        art.stroke('mid', [(c, y0 + 10), (c, y1)])
        art.stroke('fine', ring(c - 3.4, y0 + 12, 3.2, None, pi, 2 * pi, 10), ring(c + 3.4, y0 + 12, 3.2, None, pi, 2 * pi, 10))
        art.solid('mid', box(c - 9, y1 - 7, c + 9, y1))
        bars(art, c - 9, c + 9, y1 - 7, y1, 7)
    art.solid('mid', arch(c - 5, c + 5, 180, 196))
    art.solid('bold', box(x0 - 3, 80, x1 + 3, 84))
    # the bells
    art.solid('mid', box(x0 + 1, 58, x1 - 1, 80))
    for k in range(5):
        x, r = c + 10.4 * (k - 2), 3.9 if k != 2 else 4.4
        art.solid('mid', arch(x - r, x + r, 67, 80))
        with art.coloured('orange'):
            art.solid('fine', [(x - 2.6, 76), (x - 1.6, 70), (x + 1.6, 70), (x + 2.6, 76)])
    art.solid('mid', box(x0 - 2, 54, x1 + 2, 58))
    for x in (x0 + 1, x1 - 1):
        art.stroke('mid', [(x, 54), (x, 48)])
        art.solid('mid', ring(x, 46.500, 1.8, steps=10)[:-1])
    for w, top, base in ((18, 41, 54), (13, 30, 41)):
        art.solid('mid', box(c - w, top + 3, c + w, base))
        art.solid('mid', box(c - w - 1.5, top, c + w + 1.5, top + 3))
        for k in range(3):
            x = c + (k - 1) * w * .62
            art.solid('fine', arch(x - w * .17, x + w * .17, top + 7, base))
    art.solid('mid', ring(c, 30, 8, 8, pi, 2 * pi, 18))
    art.solid('mid', ring(c, 20, 2.4, steps=12)[:-1])
    # the bronze figure that turns with the wind
    with art.coloured('brick'):
        art.solid('mid', [(c - 2.6, 17.500), (c - 1.2, 9), (c + 1.2, 9), (c + 2.6, 17.500)])
        art.solid('mid', ring(c, 7, 1.7, steps=10)[:-1])
        art.stroke('mid', [(c - 1, 11), (c - 6, 9)], [(c - 6, 3), (c - 6, 16)], [(c + 1, 11), (c + 6, 8)])
    for x, r in ((204, 12), (226, 10)):
        orange_tree(art, rnd, x, GROUND, r, 10)
    art.stroke('bold', [(4, GROUND), (236, GROUND)])
    art.save()


# ---------- Plaza de España: the curving arcade between its towers, and a bridge over the canal ----------
def plaza():
    art, rnd = sheet('plaza', 'Line drawing of Plaza de España')
    c = 120
    u = lambda x: ((x - c) / 82) ** 2
    top, base = (lambda x: 92 - 20 * u(x)), (lambda x: 140 + 12 * u(x))
    mix = lambda x, t: base(x) + (top(x) - base(x)) * t
    xs = [38 + 164 * k / 40 for k in range(41)]
    line = lambda t, a=38, b=202: [(a + (b - a) * k / 40, mix(a + (b - a) * k / 40, t)) for k in range(41)]
    # the curving wings
    with art.coloured('brick'):
        art.stroke('mid', [(x, top(x) - 10 - 2 * u(x)) for x in xs])
    art.solid('mid', line(1) + line(0)[::-1])
    art.stroke('fine', line(.93), line(.62))
    stops = [40, 51.5, 62.5, 73, 83, 92.500]
    for a, b in list(zip(stops, stops[1:])) + [(2 * c - b, 2 * c - a) for a, b in zip(stops, stops[1:])]:
        m, r = (a + b) / 2, (b - a) / 2 - 1.5
        art.solid('mid', arch(m - r, m + r, mix(m, .36), base(m), r * 1.05))
        art.solid('fine', box(m - r * .45, mix(m, .86), m + r * .45, mix(m, .68)))
    # the grand entrance in the middle
    art.solid('mid', box(93, 70, 147, 140))
    art.solid('mid', box(90, 66, 150, 70))
    art.solid('mid', box(102, 48, 138, 66))
    art.solid('mid', [(99, 48), (120, 37), (141, 48)])
    art.stroke('fine', [(93, 98), (147, 98)])
    for x in (103, 120, 137):
        art.solid('mid', arch(x - 6, x + 6, 114, 140))
        art.solid('fine', arch(x - 3.5, x + 3.5, 80, 94))
    for x in (110, 120, 130):
        art.solid('fine', box(x - 2.2, 53, x + 2.2, 62))
    # the two towers
    for x in (27, 213):
        art.solid('bold', box(x - 12, 70, x + 12, 160))
        art.stroke('fine', [(x - 12, 100), (x + 12, 100)], [(x - 12, 130), (x + 12, 130)])
        for y in (76, 106, 136):
            art.solid('mid', arch(x - 4, x + 4, y + 5, y + 18))
        for w, a, b in ((14, 66, 70), (9.5, 44, 66), (11.5, 41, 44), (6.5, 26, 41), (8, 24, 26)):
            art.solid('mid', box(x - w, a, x + w, b))
        art.solid('mid', arch(x - 4, x + 4, 52, 66))
        art.solid('mid', arch(x - 2.6, x + 2.6, 32, 41))
        for s in (-1, 1):
            art.stroke('mid', [(x + s * 12, 66), (x + s * 12, 59)])
        with art.coloured('brick'):
            art.solid('mid', curve([(x - 6, 24), (x - 5, 17), (x, 13), (x + 5, 17), (x + 6, 24)], steps=5))
        art.stroke('mid', [(x, 13), (x, 5)])
    # the canal and the tiled bridge
    art.stroke('mid', [(4, 160), (236, 160)])
    with art.coloured('blue'):
        for x, y, w in ((30, 178, 14), (62, 190, 12), (22, 199, 11), (208, 180, 15), (178, 192, 12), (221, 200, 10), (112, 203, 9), (130, 197, 8)):
            art.stroke('fine', curve([(x - w, y), (x - w / 2, y - 1.6), (x, y), (x + w / 2, y + 1.6), (x + w, y)], steps=5))
    deck = lambda x: 186 - 20 * cos((x - c) / 72 * pi / 2)
    span = [48 + 144 * k / 36 for k in range(37)]
    under = ring(c, 209, 38, 29, pi, 2 * pi, 30)
    art.solid('bold', [(x, deck(x)) for x in span] + [(192, 209)] + under[::-1] + [(48, 209)])
    art.stroke('fine', ring(c, 209, 42, 32.5, pi, 2 * pi, 30))
    art.solid('mid', [(x, deck(x) - 13) for x in span] + [(x, deck(x)) for x in span[::-1]])
    art.stroke('fine', [(x, deck(x) - 3) for x in span])
    with art.coloured('blue'):
        for k in range(1, 24):
            x = 48 + 6 * k
            if k % 6:
                art.solid('fine', [(x, deck(x) - 11.500), (x + 1.5, deck(x) - 8), (x, deck(x) - 4.500), (x - 1.5, deck(x) - 8)])
    for x in (48, 84, 120, 156, 192):
        y = deck(x)
        art.solid('mid', box(x - 3, y - 15, x + 3, y + (2 if 50 < x < 190 else 23)))
        with art.coloured('blue'):
            art.solid('mid', ring(x, y - 18, 3, steps=14)[:-1])
    art.stroke('bold', [(4, 209), (82, 209)], [(158, 209), (236, 209)])
    art.save()


# ---------- Las Setas: the timber canopy ----------
def setas():
    art, rnd = sheet('setas', 'Line drawing of Las Setas')
    shape = curve([(7, 80), (18, 58), (46, 47), (72, 56), (92, 52), (118, 33), (148, 40), (166, 54), (190, 49), (218, 58), (234, 78)], steps=8)
    shape += curve([(234, 78), (228, 92), (211, 104), (203, 126), (201, 196)], steps=8) + [(185, 196)]
    shape += curve([(185, 196), (183, 126), (174, 106), (158, 99), (143, 107), (134, 128), (132, 196)], steps=8) + [(112, 196)]
    shape += curve([(112, 196), (110, 128), (101, 107), (85, 99), (69, 106), (60, 126), (58, 196)], steps=8) + [(42, 196)]
    shape += curve([(42, 196), (40, 126), (31, 104), (14, 94), (7, 80)], steps=8)[:-1]
    art.solid('bold', shape)
    trunks = (50, 122, 193)

    def lean(x, y):
        """Upright boards gather towards the nearest trunk as they come down."""
        t = min(trunks, key=lambda q: abs(q - x))
        k = max(0, (y - 74) / 60)
        return t + (x - t) / (1 + 2.6 * k * k)
    for k in range(27):
        x = 7 + 8.7 * k + 1.2
        art.stroke('fine', *within(shape, [(lean(x, y), y) for y in range(30, 197 if k % 3 == 0 else 112, 2)]))
    for k in range(8):
        y = 48 + 8.5 * k
        art.stroke('fine', *within(shape, [(x, y - 7 * sin((x + 6 * k) / 240 * 5.2 * pi) * (1 - k / 9) - (9 - k) * cos((x - 122) / 70)) for x in range(4, 238, 3)]))
    for t in trunks:
        for y in (118, 130, 143, 157, 172):
            art.stroke('fine', *within(shape, [(x, y + 2 * sin((x - t) / 6)) for x in range(t - 20, t + 21, 2)]))
    # the walkway over the top
    way = curve([(58, 45), (84, 47), (108, 31), (128, 26), (152, 34), (172, 46), (196, 42)], steps=6)
    with art.coloured('brick'):
        art.stroke('mid', way)
        art.stroke('fine', *[[p, (p[0], p[1] + 6)] for p in way[::3]])
    # steps, market and passers-by
    art.solid('mid', box(16, 196, 224, 202))
    art.solid('mid', box(10, 202, 230, GROUND))
    for x, s in ((82, 1), (90, .92), (160, 1), (22, .95), (221, .95)):
        art.solid('mid', [(x - 2.6 * s, 196), (x - 2.2 * s, 185), (x + 2.2 * s, 185), (x + 2.6 * s, 196)])
        art.solid('mid', ring(x, 181.500, 2.3 * s, steps=12)[:-1])
    art.stroke('bold', [(4, GROUND), (236, GROUND)])
    art.save()


# ---------- The flamenco museum: a dress on its stand, and a fan ----------
def frill(x0, x1, y0, y1, half0, half1, waves, dip):
    """One tier of a skirt: its top and bottom edges centred on x0 and x1, the hem in soft scallops."""
    hem = []
    for k in range(waves):
        a, b = (x1 - half1 + 2 * half1 * j / waves for j in (k, k + 1))
        sag = lambda x: y1 + dip * (1 - ((x - x1) / half1) ** 2)
        hem += bow((a, sag(a)), ((a + b) / 2, sag((a + b) / 2) + 9), (b, sag(b)), 6)
    return [(x0 - half0, y0)] + hem + [(x0 + half0, y0)], hem


def flamenco():
    art, rnd = sheet('flamenco', 'Line drawing of a flamenco dress on a stand, with a fan')
    c = 136
    # the skirt, from the lowest tier up, with a train to the right
    tiers = ((c + 5, c + 17, 164, 188, 47, 74, 12, 9), (c + 1, c + 7, 140, 168, 34, 55, 10, 7), (c, c + 2, 118, 145, 27, 41, 8, 6))
    for n, tier in enumerate(tiers):
        shape, hem = frill(*tier)
        art.solid('mid', shape)
        with art.coloured('brick'):
            art.stroke('mid', [(x, y - 4) for x, y in hem])
        (x0, x1, y0, _, h0, h1, waves, _) = tier
        for k in range(1, waves):
            x, y = hem[k * 7]
            t = (x - x1) / h1
            art.stroke('fine', bow((x, y - 5), (x - t * 3, y - 11), (x + (x0 + t * h0 - x) * .55, y - (y - y0) * .55), 6))
    # body and hips
    body = curve([(c - 21, 47), (c - 19, 60), (c - 13, 76), (c - 18, 92), (c - 26, 108), (c - 28, 122)], steps=6)
    hips = body + curve([(c - 28, 122), (c - 12, 127), (c + 12, 127), (c + 28, 122)], steps=5) + [(2 * c - x, y) for x, y in body[::-1]]
    neck = curve([(c + 21, 47), (c + 9, 57), (c, 60), (c - 9, 57), (c - 21, 47)], steps=5)
    art.solid('mid', box(c - 4, 22, c + 4, 50))
    art.solid('mid', ring(c, 20, 6.5, 4.5, steps=18)[:-1])
    art.solid('mid', curve([(c - 21, 47), (c - 6, 42), (c - 4.5, 34)], steps=5) + curve([(c + 4.5, 34), (c + 6, 42), (c + 21, 47)], steps=5) + [(c, 64)])
    art.solid('bold', hips + neck[1:-1])
    with art.coloured('brick'):
        for x, y in ((-10, 66), (9, 68), (0, 76), (-7, 87), (8, 88), (-15, 101), (1, 99), (17, 102), (-20, 115), (-7, 113), (9, 114), (21, 116)):
            art.solid('fine', ring(c + x, y, 2.3, steps=12)[:-1])
    # frilled sleeves
    for s in (-1, 1):
        at = lambda x, y: (c + s * x, y)
        art.solid('mid', [at(19, 46), at(30, 50), at(38, 68), at(23, 73), at(18, 60)])
        cuff = curve([at(21, 72), at(20, 82), at(26, 80), at(29, 87), at(34, 80), at(40, 83), at(42, 75), at(48, 73), at(39, 66)], steps=5)
        art.solid('mid', cuff)
        art.stroke('fine', [at(27, 72), at(28.5, 82)], [at(33, 70), at(38, 79)])
    # the fan
    fx, fy = 46, 196
    at = lambda a, r: (fx + r * cos(a), fy + r * sin(a))
    a0, a1, folds = -pi * .93, -pi * .13, 11
    step = (a1 - a0) / folds
    edge = [at(a0 + step * k / 2, 43 if k % 2 else 40.5) for k in range(2 * folds + 1)]
    art.solid('bold', edge + [at(a1 - (a1 - a0) * k / 20, 21) for k in range(21)])
    for k in range(folds + 1):
        art.stroke('fine', [at(a0 + step * k, 0), at(a0 + step * k, 21)])
        if 0 < k < folds:
            art.stroke('fine', [at(a0 + step * k, 21), at(a0 + step * k, 40)])
    with art.coloured('brick'):
        art.stroke('mid', [at(a0 + (a1 - a0) * k / 40, 36) for k in range(41)])
        for k in range(1, folds, 2):
            art.solid('fine', ring(*at(a0 + step * (k + .5), 28.5), 2.4, steps=12)[:-1])
    art.solid('mid', ring(fx, fy, 3, steps=14)[:-1])
    art.stroke('bold', [(4, GROUND), (236, GROUND)])
    art.save()


# ---------- The Murillo Gardens: one of the great ficus trees ----------
def murillo_gardens():
    art, rnd = sheet('ficus', 'Line drawing of a giant ficus tree in the Murillo Gardens')
    with art.coloured('olive'):
        for x, y, rx, ry in ((46, 78, 38, 30), (196, 78, 37, 30), (84, 44, 44, 29), (156, 42, 45, 29), (120, 70, 52, 34)):
            art.solid('mid', foliage(ring(x, y, rx, ry, steps=40)[:-1], rnd, 7, 1))
    # the trunk, spreading into roots like walls
    left = curve([(94, 84), (98, 110), (95, 136), (84, 158), (62, 178), (28, 194), (10, 203)], steps=8)
    right = curve([(230, 203), (208, 193), (178, 178), (158, 158), (147, 136), (145, 110), (150, 84)], steps=8)
    feet = [(10, 203)]
    for a, b in ((34, 50), (66, 80), (96, 110), (128, 142), (158, 174), (190, 208)):
        feet += bow(feet[-1], ((feet[-1][0] + a) / 2, 211), (a, 204), 5) + bow((a, 204), ((a + b) / 2, 193), (b, 204), 5)
    feet += bow(feet[-1], (220, 209), (230, 203), 5)
    art.solid('bold', left + feet + right)
    for pts in ([(42, 199), (76, 182), (97, 156), (105, 124), (104, 100)], [(73, 199), (94, 180), (107, 152), (112, 118), (111, 98)], [(103, 199), (111, 178), (118, 146), (119, 108)],
                [(135, 199), (131, 176), (127, 146), (127, 112)], [(166, 199), (149, 178), (137, 150), (134, 118), (136, 98)], [(199, 199), (168, 180), (147, 154), (141, 124), (142, 102)]):
        art.stroke('mid', curve(pts, steps=8))
    for pts in ([(58, 194), (84, 176), (99, 154)], [(90, 194), (104, 172), (112, 146)], [(150, 195), (140, 176), (133, 152)], [(182, 194), (157, 174), (143, 152)], [(121, 196), (122, 172), (123, 150)]):
        art.stroke('fine', curve(pts, steps=7))
    # branches, and leaves in front of them
    for limb in ([(96, 104), (80, 90), (58, 84), (56, 74), (84, 78), (104, 88)], [(146, 104), (162, 90), (184, 84), (186, 74), (158, 78), (138, 88)]):
        art.solid('mid', curve(limb, steps=6))
    with art.coloured('olive'):
        for x, y, rx, ry in ((60, 76, 31, 17), (182, 76, 31, 17), (121, 76, 42, 21)):
            art.solid('mid', foliage(ring(x, y, rx, ry, steps=36)[:-1], rnd, 7, 1))
        for x, y in ((23, 80), (76, 36), (100, 28), (62, 52), (142, 26), (170, 34), (120, 50), (92, 58), (150, 58), (184, 54), (218, 80), (106, 78), (134, 74), (58, 76), (184, 76), (122, 86)):
            for a in (-2.5, -1.57, -.64):
                art.stroke('fine', leaf(x, y, a, 7.5, 1.9))
    art.stroke('bold', [(4, GROUND), (236, GROUND)])
    art.save()


# ---------- The river cruise: a boat passing the Torre del Oro ----------
def merlons(art, x0, x1, y, count, tall=4.5):
    w = (x1 - x0) / (2 * count - 1)
    for k in range(count):
        x = x0 + 2 * k * w
        art.solid('fine', [(x, y), (x, y - tall), (x + w / 2, y - tall - 2.4), (x + w, y - tall), (x + w, y)])


def palm(art, x, base, tall, r, lean=0):
    top = (x + lean, base - tall)
    art.solid('mid', bow((x - 2.2, base), (x - 1.8 + lean * .3, base - tall * .5), (top[0] - 1.4, top[1])) + bow((top[0] + 1.4, top[1]), (x + 1.8 + lean * .3, base - tall * .5), (x + 2.2, base)))
    with art.coloured('olive'):
        for a, n in ((-2.9, 1), (-.24, 1), (-2.4, 1), (-.74, 1), (-1.95, .95), (-1.2, .95), (-1.57, .85)):
            art.solid('mid', leaf(*top, a, r * n, r * .13, (1 if cos(a) > 0 else -1) * r * .34))


def cruise():
    art, rnd = sheet('cruise', 'Line drawing of a boat on the Guadalquivir, passing the Torre del Oro')
    quay = 146
    palm(art, 29, quay, 66, 23, -3)
    palm(art, 128, quay, 52, 21, 3)
    for x, r in ((152, 13), (176, 15), (200, 13), (221, 13)):
        with art.coloured('olive'):
            art.solid('mid', foliage(ring(x, quay - 17, r, r * .95, steps=24)[:-1], rnd, 5, .7))
        art.solid('mid', box(x - 1.2, quay - 6, x + 1.2, quay))
    # the tower, in its three stages
    c = 74
    merlons(art, c - 6.5, c + 6.5, 31, 4, 2)
    with art.coloured('orange'):
        art.solid('mid', ring(c, 28, 6.5, 9, pi, 2 * pi, 18))
    art.stroke('mid', [(c, 19), (c, 9)])
    art.solid('mid', box(c - 8, 28, c + 8, 48))
    for x in (c - 4.2, c + 4.2):
        art.solid('fine', arch(x - 2, x + 2, 35, 46))
    merlons(art, c - 17, c + 17, 48, 6, 3)
    art.solid('mid', box(c - 17, 48, c + 17, 80))
    art.stroke('fine', [(c - 17, 53), (c + 17, 53)])
    for x in (c - 10.5, c, c + 10.5):
        art.solid('fine', arch(x - 3, x + 3, 61, 76))
    merlons(art, c - 33, c + 33, 80, 9, 4)
    art.solid('bold', box(c - 33, 80, c + 33, quay))
    for x in (c - 20, c + 20):
        art.stroke('fine', [(x, 80), (x, quay)])
    art.stroke('fine', [(c - 33, 87), (c + 33, 87)], [(c - 33, 112), (c + 33, 112)])
    for x in (c - 26.5, c - 10, c + 10, c + 26.5):
        art.solid('fine', arch(x - 2.4, x + 2.4, 96, 105))
    art.solid('mid', arch(c - 5, c + 5, 129, quay))
    # the quay
    art.solid('mid', box(4, quay, 236, 158))
    art.stroke('fine', [(4, 150), (236, 150)])
    # the boat
    art.solid('mid', [(84, 139), (206, 139), (212, 145), (80, 145)])
    art.solid('mid', box(88, 145, 206, 172))
    for k in range(7):
        x = 91 + 16.5 * k
        art.solid('fine', box(x, 149, x + 13, 165))
        if k != 6:
            art.solid('fine', ring(x + 6.5, 158, 2.7, steps=14)[:-1], ring(x + 6.5, 166, 5, 5, pi, 2 * pi, 12))
    art.stroke('mid', [(222, 172), (222, 140)])
    with art.coloured('brick'):
        art.solid('mid', bow((222, 141), (229, 138), (236, 143), 5) + bow((236, 152), (229, 147), (222, 150), 5))
    hull = curve([(54, 165), (64, 180), (78, 191)], steps=6) + curve([(214, 191), (224, 184), (228, 170)], steps=6)
    art.solid('bold', hull)
    with art.coloured('brick'):
        art.stroke('mid', curve([(61, 174.500), (76, 178), (120, 179), (180, 178), (226, 176)], steps=6))
    with art.coloured('blue'):
        for x, y, w in ((66, 194, 12), (100, 196, 14), (140, 194, 13), (182, 196, 15), (220, 194, 10), (28, 172, 13), (22, 188, 11), (44, 203, 12), (84, 206, 11), (124, 205, 12), (164, 206, 13), (206, 206, 12)):
            art.stroke('fine' if y > 200 or x < 40 else 'mid', curve([(x - w, y), (x - w / 2, y - 1.7), (x, y), (x + w / 2, y + 1.7), (x + w, y)], steps=5))
    art.save()


# ---------- Parque de Maria Luisa: the little pavilion on the duck pond ----------
def duck(art, x, y, s, k=1.0):
    at = lambda p: (x + s * k * p[0], y + k * p[1])
    art.solid('mid', [at(p) for p in curve([(-15, -5), (-9, -2), (-2, -5), (4, -6), (5, -13), (10, -16), (14, -12), (12, -7), (12, -1), (6, 4), (-6, 4), (-13, 0)], close=True, steps=5)[:-1]])
    with art.coloured('orange'):
        art.solid('fine', [at((13.8, -13)), at((19, -10.8)), at((13.6, -9.8))])
    art.dot((*at((10.5, -12)), 1.1 * k))
    art.stroke('fine', [at(p) for p in bow((-7, -2), (-1, 3), (6, -2.5), 7)])


def maria_luisa():
    art, rnd = sheet('maria-luisa', 'Line drawing of the pavilion on the duck pond in the Parque de Maria Luisa')
    c, shore = 120, 150
    palm(art, 62, shore, 98, 30, -5)
    palm(art, 186, shore, 84, 27, 5)
    with art.coloured('olive'):
        for x, y, rx, ry in ((26, 112, 22, 32), (214, 114, 21, 30), (56, 130, 20, 20), (184, 131, 20, 19)):
            art.solid('mid', foliage(ring(x, y, rx, ry, steps=30)[:-1], rnd, 5.5, .8))
    # the pavilion: three of its six sides
    art.stroke('mid', [(c, 40), (c, 28)])
    art.solid('mid', ring(c, 40, 2.6, steps=12)[:-1])
    with art.coloured('brick'):
        art.solid('mid', curve([(c - 34, 66), (c - 24, 52), (c, 42), (c + 24, 52), (c + 34, 66)], steps=6))
        art.stroke('fine', bow((c - 17, 66), (c - 12, 50), (c, 42)), bow((c + 17, 66), (c + 12, 50), (c, 42)))
    art.solid('bold', [(c - 42, 70), (c - 38, 65), (c + 38, 65), (c + 42, 70)])
    art.solid('mid', box(c - 39, 70, c + 39, shore - 6))
    lattice(art, c - 18, c + 18, 72, 82, 6, 2)
    for s in (-1, 1):
        lattice(art, *sorted((c + s * 22, c + s * 38)), 72, 82, 3, 2)
    art.stroke('fine', [(c - 39, 83), (c + 39, 83)])
    for x, r, spring, lobes in ((c, 15, 104, 7), (c - 30, 6.5, 99, 5), (c + 30, 6.5, 99, 5)):
        art.solid('mid', lobed(x, spring, shore - 6, r, lobes))
    for x in (c - 38, c - 20, c + 20, c + 38):
        art.solid('mid', box(x - 1.6, 108, x + 1.6, shore - 8))
        art.solid('mid', [(x - 2, 108), (x - 3.4, 103), (x + 3.4, 103), (x + 2, 108)])
    # the balustrade
    for a, b in ((c - 36, c - 22), (c + 22, c + 36)):
        art.solid('fine', box(a, 130, b, 132.500))
        bars(art, a, b, 132.500, shore - 6, 5)
    art.solid('mid', box(c - 44, shore - 6, c + 44, shore))
    art.solid('mid', box(c - 50, shore, c + 50, shore + 6))
    # the bank and the water
    art.solid('bold', curve([(6, 158), (30, 153), (68, 155), (120, 157), (172, 155), (210, 153), (234, 158)], steps=6) + curve([(234, 158), (206, 166), (160, 169), (120, 170), (78, 169), (34, 166), (6, 158)], steps=6))
    duck(art, 74, 192, 1, 1.15)
    duck(art, 158, 184, -1, .95)
    duck(art, 190, 202, -1, 1.1)
    with art.coloured('blue'):
        for x, y, w in ((26, 178, 14), (114, 179, 14), (208, 178, 14), (74, 200, 21), (158, 190.500, 16), (190, 209, 20), (30, 200, 13), (122, 203, 14), (222, 192, 10)):
            art.stroke('fine', curve([(x - w, y), (x - w / 2, y - 1.6), (x, y), (x + w / 2, y + 1.6), (x + w, y)], steps=5))
    art.save()


# ---------- La Casa del Flamenco: a guitar, a chair and a shawl, before the show ----------
def tablao():
    art, rnd = sheet('tablao', 'Line drawing of a guitar leaning on a chair, with a fringed shawl')
    # the chair
    for x in (112, 192):
        art.solid('mid', box(x - 3, 46, x + 3, 200))
        art.solid('mid', ring(x, 42, 4, 5, steps=16)[:-1])
    for y in (56, 78, 100):
        art.solid('mid', curve([(115, y), (152, y - 5), (189, y)], steps=6) + curve([(189, y + 9), (152, y + 4), (115, y + 9)], steps=6))
    art.solid('mid', box(115, 172, 189, 176))
    art.solid('bold', [(108, 126), (196, 126), (206, 144), (98, 144)])
    for k in range(1, 5):
        t = k / 5
        art.stroke('fine', [(108 - 10 * t + 3, 126 + 18 * t), (152 - 44 * (1 - t), 126 + 18 * t)], [(196 + 10 * t - 3, 126 + 18 * t), (152 + 44 * (1 - t), 126 + 18 * t)])
    art.stroke('fine', [(108, 126), (152, 135), (196, 126)], [(98, 144), (152, 135), (206, 144)])
    art.solid('mid', [(98, 144), (206, 144), (206, 149), (98, 149)])
    for y in (164, 184):
        art.solid('mid', box(104, y, 200, y + 4))
    for x in (102, 202):
        art.solid('mid', box(x - 3.5, 149, x + 3.5, GROUND))
    # the shawl over its back
    hem = curve([(142, 92), (150, 106), (158, 120), (168, 131), (178, 122), (190, 110), (203, 98)], steps=6)
    with art.coloured('brick'):
        art.stroke('fine', *[[p, (p[0] + (.8 if k % 2 else -.8), p[1] + 12)] for k, p in enumerate(hem[::2])])
        art.solid('mid', curve([(142, 92), (140, 70), (144, 52), (170, 47), (198, 48), (204, 70), (203, 98)], steps=6) + hem[::-1])
        art.stroke('fine', curve([(147, 90), (157, 108), (168, 121), (184, 108), (198, 95)], steps=6))
        for x, y, r in ((170, 86, 8), (158, 66, 5.5), (187, 68, 5.5)):
            for k in range(5):
                a = 2 * pi * k / 5 - pi / 2
                art.solid('fine', ring(x + r * .75 * cos(a), y + r * .75 * sin(a), r * .52, steps=12)[:-1])
            art.solid('fine', ring(x, y, r * .36, steps=10)[:-1])
    with art.coloured('olive'):
        for x, y, a in ((170, 98, 1.2), (160, 90, 2.6), (180, 90, .5), (158, 75, 1.9), (187, 77, 1.2)):
            art.stroke('fine', leaf(x, y, a, 9, 2.2))
    # the guitar: up its middle is y, across is x, tilted towards the chair
    turn, gx, gy = .27, 56, 205
    at = lambda x, y: (gx + x * cos(turn) + y * sin(turn), gy + x * sin(turn) - y * cos(turn))
    tilt = lambda pts: [at(*p) for p in pts]
    side = curve([(0, 0), (18, 2), (30, 13), (32, 28), (25, 42), (19, 52), (21, 64), (23, 73), (17, 83), (5, 87)], steps=6)
    whole = side + [(-x, y) for x, y in side[::-1]][:-1]
    art.solid('bold', tilt(whole))
    art.stroke('fine', tilt([(x * .9, 3.5 + y * .925) for x, y in whole + whole[:1]]))
    art.solid('mid', tilt([(-3.6, 60), (3.6, 60), (3, 158), (-3, 158)]))
    with art.coloured('brick'):
        art.stroke('mid', tilt(ring(0, 60, 11.5, steps=36)))
    art.solid('mid', tilt(ring(0, 60, 8.5, steps=32)[:-1]))
    art.solid('mid', tilt([(-3.6, 62), (3.6, 62), (3, 158), (-3, 158)]))
    for k in range(11):
        y = 152 - 7.6 * k + .1 * k * k
        art.stroke('fine', tilt([(-3.2, y), (3.2, y)]))
    art.solid('mid', tilt([(-3.4, 158), (-6, 163), (-5.5, 182), (0, 185), (5.5, 182), (6, 163), (3.4, 158)]))
    for y in (166, 172, 178):
        for s in (-1, 1):
            art.solid('fine', tilt(ring(s * 8.5, y, 2.4, 1.7, steps=10)[:-1]))
    art.solid('mid', tilt([(-13, 24), (13, 24), (13, 28.5), (-13, 28.5)]))
    art.stroke('fine', *[tilt([(x, 28.5), (x * .8, 60)]) for x in (-2.4, 0, 2.4)])
    art.stroke('bold', [(4, GROUND), (236, GROUND)])
    art.save()


if __name__ == '__main__':
    for draw in (alcazar, giralda, plaza, setas, flamenco, murillo_gardens, cruise, maria_luisa, tablao):
        draw()
