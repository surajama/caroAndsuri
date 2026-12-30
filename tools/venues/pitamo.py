"""Draws the garden front of Hacienda Villanueva del Pitamo as a fine-line elevation -> venues/pitamo.svg

Usage (from the repo root):  python3 tools/venues/pitamo.py

Proportions are traced from Caroline's own two photographs, taken from the lawn. A tree hides most of the left tower
there, so it is matched to the right one. The gateway wall on the right is drawn shorter than it really is, so that
everything fits, the trees around the left tower are left out, and the couple's logo takes the place of the two
monograms painted on it.
"""
import random
import re
from math import atan2, cos, pi, sin, sqrt

from pen import ROOT, Drawing, bow, box, curve, foliage, leaf, ring, thin
from ralphie import ball, ralphie

rnd = random.Random(23)
GROUND, FRONT = 690, 768
art = Drawing('pitamo', 'Line drawing of the garden front of Hacienda Villanueva del Pítamo under the stars',
              (0, -34, 1200, 804), tolerance=.06, grid=20, scraps=5)
U = .465                                            # drawing units per unit measured on the photograph
LEFT, TOWER, MAIN = 104, 290 * U, 840 * U           # left edge of the house, width of a tower, width between them
T1, T2 = LEFT, LEFT + TOWER + MAIN                  # left edges of the towers
M0, M1 = T1 + TOWER, T2                             # the part between them
MID, END = (M0 + M1) / 2, T2 + TOWER


def up(h):
    """Height above the ground, as measured on the photograph -> drawing position."""
    return GROUND - h * U


BAND1, BAND2, CORNICE, TOP = up(282), up(560), up(825), up(915)


def outline(weight, *shapes):
    art.stroke(weight, *[list(s) + [s[0]] for s in shapes])


def level(weight, x0, x1, *heights):
    art.stroke(weight, *[[(x0, y), (x1, y)] for y in heights])


# ---------- the stars, after the wedding invitation Caroline likes ----------
def starry():
    """They twinkle, each in its own time: see .twinkle in site.css."""
    n = lambda v: f'{v:.1f}'
    at = lambda x, y, r, a: f'{n(x + r * cos(a))} {n(y + r * sin(a))}'
    path = lambda d, weight='fine': f'<path class="{weight}" d="{d}"/>'
    chance = random.Random(5)

    def star(drawn):
        slow, wait = chance.uniform(2.6, 5.2), chance.uniform(0, 5)
        art.over(f'<g class="twinkle" style="animation-duration:{slow:.1f}s;animation-delay:-{wait:.1f}s">{drawn}</g>')

    # bursts: eight strokes around an empty middle
    for x, y, r in ((82, 170, 13), (300, 40, 12), (604, 84, 13), (1052, 224, 12), (1150, 34, 14), (440, 262, 11)):
        star(path(''.join(f'M{at(x, y, r * .3, k * pi / 4)}L{at(x, y, r * (.72 if k % 2 else 1), k * pi / 4)}' for k in range(8)), 'mid'))
    # slim four-pointed stars with short rays between their points
    for x, y, r in ((70, 32, 17), (184, 106, 15), (396, 122, 16), (496, 14, 14), (584, 190, 15), (760, 34, 16), (1000, 76, 15), (1160, 172, 16), (1104, 318, 11)):
        d = ''.join(f'{"L" if k else "M"}{at(x, y, r * (1 if k % 2 else .72), k * pi / 2)}Q{at(x, y, r * .16, (k + .5) * pi / 2)} {at(x, y, r * (.72 if k % 2 else 1), (k + 1) * pi / 2)}' for k in range(4))
        star(path(d + 'Z', 'mid') + path(''.join(f'M{at(x, y, r * .42, (k + .5) * pi / 2)}L{at(x, y, r * .66, (k + .5) * pi / 2)}' for k in range(4))))
    # small five-pointed ones
    for x, y, r in ((176, 10, 6.5), (270, 176, 6.5), (390, 20, 6), (496, 160, 6), (690, 130, 6.5), (890, 30, 6), (1090, 124, 6.5), (980, 180, 6), (330, 272, 6)):
        star(path('M' + 'L'.join(at(x, y, r * .42 if k % 2 else r, -pi / 2 + k * pi / 5) for k in range(10)) + 'Z'))
    # falling lines that break up into a dash and a dot
    for x, y, tall in ((70, 62, 62), (496, 40, 52), (1160, 64, 76), (1000, 104, 44)):
        star(path(f'M{x} {y}V{y + tall * .55:.1f}M{x} {y + tall * .66:.1f}V{y + tall * .82:.1f}M{x} {y + tall:.1f}v.1', 'mid'))
    # and the dots between, in three slow groups
    dots = ((24, 84), (118, 72), (136, 158), (232, 60), (244, 124), (330, 100), (352, 176), (446, 76), (452, 186), (548, 44), (548, 128), (640, 24), (660, 200), (706, 72), (764, 124), (828, 6), (940, 86),
            (1044, 28), (1056, 166), (1112, 82), (1126, 252), (1186, 236), (1010, 262), (40, 226), (278, 246), (386, 306), (516, 296), (596, 270))
    for k in range(3):
        star(f'<g fill="currentColor" stroke="none">{"".join(f'<circle cx="{x}" cy="{y}" r="{1.5 + (x % 3) * .35:.1f}"/>' for x, y in dots[k::3])}</g>')


starry()

# ---------- the lawn ----------
def tuft(x, y, size):
    for k in range(rnd.randint(3, 6)):
        lean = rnd.uniform(-.75, .75)
        h = size * rnd.uniform(.55, 1)
        x0 = x + lean * size * .5
        art.stroke('fine', bow((x0, y), (x0 + lean * h * .25, y - h * .65), (x0 + lean * h * .9, y - h)))


for cx, cy, n, wide in ((300, 742, 5, 60), (430, 726, 4, 50), (540, 750, 5, 70), (660, 735, 4, 40), (850, 752, 4, 40), (960, 750, 5, 60), (1090, 748, 5, 60), (215, 728, 3, 30)):
    for k in range(n):
        tuft(cx + rnd.uniform(-wide, wide), cy + rnd.uniform(-7, 7), rnd.uniform(6, 10))
level('mid', 14, 1186, FRONT)


# ---------- pieces of the house ----------
def arched(x, half, top, low, rise):
    """The outline of an opening with a shallow arch, from the bottom left round to the bottom right."""
    r = (half * half + rise * rise) / (2 * rise)
    a = atan2(half, r - rise)
    return [(x - half, low)] + [(x + r * sin(-a + 2 * a * k / 14), top + r - r * cos(-a + 2 * a * k / 14)) for k in range(15)] + [(x + half, low)]


def surround(x, half, top, low, rise, frame, door=False):
    """The painted brick frame. Its feet run down past the sill and end in points."""
    wide = half + frame
    out = arched(x, wide, top - frame, low, rise * 1.15) if rise else [(x - wide, low), (x - wide, top - frame), (x + wide, top - frame), (x + wide, low)]
    into = arched(x, half, top, low, rise) if rise else [(x - half, low), (x - half, top), (x + half, top), (x + half, low)]
    feet = 0 if door else 8
    art.solid('mid', out[:-1] + [(x + wide, low + 1), (x + half + frame / 2, low + feet), (x + half, low + 1), (x + half, low), (x - half, low), (x - half, low + 1), (x - half - frame / 2, low + feet), (x - wide, low + 1)] if feet else out)
    art.solid('mid', into)
    return into


def height_at(x, cx, half, top, rise):
    """Where a vertical bar meets the underside of the arch."""
    if not rise:
        return top
    r = (half * half + rise * rise) / (2 * rise)
    return top + r - sqrt(r * r - (x - cx) ** 2)


def grille(x, half, top, low, rise):
    """Wrought iron over the ground-floor windows."""
    for k in range(1, 7):
        a = x - half + 2 * half * k / 7
        art.stroke('fine', [(a, height_at(a, x, half, top, rise)), (a, low)])
    for f in (.2, .5, .8):
        y = top + (low - top) * f
        level('fine', x - half, x + half, y - 1.2, y + 1.2)


def panes(x, half, top, low, rise, rows=3, solid=.26):
    """A pair of glazed casements, with a solid panel at the bottom."""
    art.stroke('fine', [(x - 1, height_at(x, x, half, top, rise)), (x - 1, low)], [(x + 1, height_at(x, x, half, top, rise)), (x + 1, low)])
    base = low - (low - top) * solid
    for s in (-1, 1):
        a, b = sorted((x + s * 3.4, x + s * (half - 2.6)))
        art.stroke('fine', [(a, low - 2.5), (a, height_at(a, x, half, top, rise) + 2.6), (b, height_at(b, x, half, top, rise) + 2.6), (b, low - 2.5), (a, low - 2.5)])
        for k in range(1, rows + 1):
            level('fine', a, b, top + (base - top) * k / rows)


def window(x, h0, h1, wide, rise, iron=False):
    """h0, h1: bottom and top of the opening; wide: its width, all as measured on the photograph."""
    half, top, low = wide * U / 2, up(h1), up(h0)
    surround(x, half, top, low, rise, 6.6)
    grille(x, half, top, low, rise) if iron else panes(x, half, top, low, rise)


def quoins(x0, x1, y0, y1):
    """Courses of painted brick up a corner."""
    n = round((y1 - y0) / 12)
    step = (y1 - y0) / n
    with art.coloured('brick'):
        for k in range(n):
            art.solid('fine', box(x0, y0 + k * step + .9, x1, y0 + (k + 1) * step - .9))


def lantern(x, y, s):
    """x, y: where its bracket meets the wall."""
    art.stroke('fine', curve([(x, y), (x + s * 5, y - 1), (x + s * 8, y - 6), (x + s * 8, y - 9)], steps=4))
    x += s * 8
    art.solid('fine', [(x - 2.4, y - 8), (x + 2.4, y - 8), (x + 4, y - 18), (x - 4, y - 18)])
    art.solid('fine', [(x - 5, y - 18), (x + 5, y - 18), (x + 1.8, y - 22.5), (x - 1.8, y - 22.5)])


def finial(x, y, size=1.0):
    """The turned iron finials on the chimneys and posts."""
    side = [(x + a * size, y - b * size) for a, b in ((1.4, 0), (1.4, 3), (4.2, 6), (4.2, 9), (1.4, 11.5), (2.6, 14), (1, 17), (0, 23))]
    art.solid('fine', side + [(2 * x - a, b) for a, b in side[::-1]])


def post(x, low, top, half=8, tall=1.0):
    art.solid('mid', box(x - half, top, x + half, low))
    art.solid('mid', [(x - half - 2.6, top), (x - half - 2.6, top - 3), (x - half * .5, top - 8), (x + half * .5, top - 8), (x + half + 2.6, top - 3), (x + half + 2.6, top)])
    if tall:
        finial(x, top - 8, tall)


# ---------- between the towers ----------
ROOF = up(545)
for x, h in ((MID - 104, 26), (MID - 60, 20), (MID + 44, 22)):      # chimneys further back
    post(x, ROOF, ROOF - h + 8, 9 if h > 21 else 6, 0)
rail = ROOF - 30
level('mid', M0, M1, rail)
level('fine', M0, M1, rail + 3, ROOF - 4)
for k in range(1, 56):
    x = M0 + (M1 - M0) * k / 56
    art.stroke('fine', [(x, rail + 3), (x, ROOF - 4)])
for x, s in ((M0 + 13.5, 0), (MID - 70, .8), (MID + 70, .8), (M1 - 13.5, 0)):
    post(x, ROOF, rail - 5, 9, s)
art.solid('mid', box(M0, ROOF, M1, GROUND))
art.solid('mid', box(M0, ROOF - 3, M1, ROOF + 1))
art.solid('mid', box(M0, BAND1 - 3.2, M1, BAND1 + 3.2))
for s in (-1, 1):
    x = MID + s * 222 * U
    window(x, 38, 192, 78, 7, iron=True)
    window(x, 318, 462, 72, 5.5)
window(MID, 322, 462, 74, 0)
half, top = 35 * U, up(186)
surround(MID, half, top, GROUND, 6.5, 7.4, door=True)                # the front door
art.stroke('fine', [(MID, top), (MID, GROUND)])
level('fine', MID - half, MID + half, top + 13)
for s in (-1, 1):
    for y0, y1 in ((top + 17, top + 45), (top + 49, top + 61), (top + 65, GROUND - 4)):
        outline('fine', box(MID + s * half / 2 - 5, y0, MID + s * half / 2 + 5, y1))
art.dot((MID + 2.8, top + 55, 1))
x, y = MID + 332 * U, up(422)                                        # the little four-lobed opening
art.solid('mid', [(x + (5.4 + 2.6 * abs(cos(2 * a))) * cos(a), y + (5.4 + 2.6 * abs(cos(2 * a))) * sin(a)) for a in (2 * pi * k / 48 for k in range(48))])

# ---------- the towers ----------
for x0 in (T1, T2):
    x1, cx = x0 + TOWER, x0 + TOWER / 2
    art.solid('bold', [(x0 - 1, CORNICE), (x0 - 1, TOP - 6), (x0 + 21, TOP - 6), (x0 + 21, TOP + 7), (x1 - 21, TOP + 7), (x1 - 21, TOP - 6), (x1 + 1, TOP - 6), (x1 + 1, CORNICE)])
    level('fine', x0 - 1, x0 + 21, TOP - 2.5)
    level('fine', x1 - 21, x1 + 1, TOP - 2.5)
    level('fine', x0 + 21, x1 - 21, TOP + 10.5)
    for k in range(13):                                              # small openings along the parapet
        x = x0 + 9 + (TOWER - 18) * k / 12
        outline('fine', box(x - 1.6, CORNICE - 9, x + 1.6, CORNICE - 4.5))
    art.solid('bold', box(x0, CORNICE, x1, GROUND))
    for x in (x0, x1 - 14):
        x += 2.2 if x == x0 else -2.2
        quoins(x, x + 14, CORNICE + 8, BAND2 - 3.2)
        quoins(x, x + 14, BAND2 + 3.2, BAND1 - 3.2)
        quoins(x, x + 14, BAND1 + 3.2, GROUND - 14)
    for y in (BAND2, BAND1):
        art.solid('mid', box(x0, y - 3.2, x1, y + 3.2))
    art.solid('mid', box(x0 - 1, GROUND - 14, x1 + 1, GROUND))
    art.solid('mid', [(x0 - 5, CORNICE), (x1 + 5, CORNICE), (x1 + 4, CORNICE + 4), (x1, CORNICE + 8), (x0, CORNICE + 8), (x0 - 4, CORNICE + 4)])
    level('fine', x0 - 4, x1 + 4, CORNICE + 4)
    window(cx, 616, 706, 62, 5.5)
    window(cx, 46, 194, 76, 7, iron=True)
    # the balcony door
    half, top, low = 31 * U, up(462), BAND1 - 6
    surround(cx, half, top, low, 0, 6.6, door=True)
    panes(cx, half, top, low, 0)
    art.stroke('fine', [(cx - 2.5, top - 6.6), (cx - 2, top - 1.5), (cx + 2, top - 1.5), (cx + 2.5, top - 6.6)])
    wide, rail = 27, low - 33
    for k in range(13):
        x = cx - wide + 2 * wide * k / 12
        art.stroke('mid' if k in (0, 12) else 'fine', [(x, rail), (x, low)])
    level('mid', cx - wide, cx + wide, rail)
    level('fine', cx - wide, cx + wide, rail + 3.4)
    for s in (-1, 1):
        art.solid('mid', [(cx + s * 21, low + 10), (cx + s * 13.5, low + 10), (cx + s * 14.5, low + 21), (cx + s * 17.5, low + 23), (cx + s * 20, low + 20)])
    art.solid('mid', [(cx - 32, low), (cx + 32, low), (cx + 30, low + 5), (cx + 26, low + 10), (cx - 26, low + 10), (cx - 30, low + 5)])
    level('fine', cx - 30, cx + 30, low + 4)
lantern(M0, BAND1 + 32, 1)
lantern(M1, BAND1 + 32, -1)

# ---------- the terrace steps ----------
for k, (y0, y1) in enumerate(((GROUND, GROUND + 5), (GROUND + 5, GROUND + 10), (GROUND + 10, GROUND + 15))):
    art.solid('mid', box(M0 + 5 - 3 * k, y0, M1 - 5 + 3 * k, y1))
art.stroke('bold', [(M0 + 5, GROUND), (M1 - 5, GROUND)])

# ---------- the covered passage and the gateway wall ----------
P0, W0, W1, WALL = END, END + 100, 1166, up(398)
art.solid('mid', box(P0, up(300), W0, GROUND))
cx, r = P0 + 42, 36
opening = [(cx - r, GROUND)] + ring(cx, up(212), r, r * .74, start=-pi, end=0, steps=26) + [(cx + r, GROUND)]
art.solid('mid', opening)
art.stroke('fine', [(cx - r, up(196)), (cx + r - 12, up(222))], [(cx - r, up(190)), (cx + r - 12, up(216))],    # the white building beyond
           [(cx + r - 12, up(212) - r * .74 * sqrt(1 - ((r - 12) / r) ** 2)), (cx + r - 12, GROUND)])

# the wall, with a curved shoulder at each end
shoulder = [(0, 40), (2, 27), (12, 24), (17, 14), (20, 3), (30, 0)]
art.solid('bold', [(W0, GROUND)] + curve([(W0 + a, WALL + b) for a, b in shoulder], steps=5) + curve([(W1 - a, WALL + b) for a, b in shoulder[::-1]], steps=5) + [(W1, GROUND)])
C = (W0 + W1) / 2
for k in range(-13, 14):                                             # battlements
    x = C + k * 9.7
    if 5 <= abs(k) <= 12:
        art.solid('mid', [(x - 2.8, WALL - 17), (x - 1.6, WALL - 18.5), (x + 1.6, WALL - 18.5), (x + 2.8, WALL - 17), (x + 3.2, WALL - 3), (x - 3.2, WALL - 3)])
art.solid('mid', box(W0 + 30, WALL - 4, W1 - 30, WALL + 3))

# the shrine
for s in (-1, 1):
    art.solid('mid', [(C, WALL - 4), (C + s * 45, WALL - 4), (C + s * 45, WALL - 8), (C + s * 21, WALL - 30), (C, WALL - 30)])
    outline('fine', [(C + s * 25, WALL - 9), (C + s * 38, WALL - 9), (C + s * 25, WALL - 21)])
art.solid('mid', box(C - 21, WALL - 62, C + 21, WALL - 4))
quoins(C - 18, C - 12, WALL - 58, WALL - 18)
quoins(C + 12, C + 18, WALL - 58, WALL - 18)
art.solid('mid', box(C - 11, WALL - 57, C + 11, WALL - 19))
outline('fine', box(C - 8.5, WALL - 54.5, C + 8.5, WALL - 21.5))
art.stroke('fine', ring(C, WALL - 44, 5.4, steps=18), curve([(C - 2.6, WALL - 44), (C, WALL - 47.5), (C + 2.6, WALL - 44), (C, WALL - 40.5), (C - 2.6, WALL - 44)], steps=4),     # the painted tile inside
           curve([(C - 2.4, WALL - 40), (C - 5.6, WALL - 32), (C - 6.6, WALL - 22)], steps=4), curve([(C + 2.4, WALL - 40), (C + 5.6, WALL - 32), (C + 6.6, WALL - 22)], steps=4),
           bow((C - 3.4, WALL - 34), (C, WALL - 30), (C + 3.4, WALL - 34)))
outline('fine', box(C - 13, WALL - 15.5, C + 13, WALL - 7))
level('fine', C - 9.5, C + 9.5, WALL - 12.6, WALL - 9.8)
art.solid('mid', [(C - 25, WALL - 62), (C, WALL - 84), (C + 25, WALL - 62)])
outline('fine', [(C - 16, WALL - 65.5), (C, WALL - 79.5), (C + 16, WALL - 65.5)])
for a, b in (((0, 84), (0, 131)), ((-10.5, 118), (10.5, 118))):       # the iron cross and its weather vane
    art.stroke('mid', [(C + a[0], WALL - a[1]), (C + b[0], WALL - b[1])])
art.stroke('fine', [(C - 14, WALL - 94), (C + 13, WALL - 94)], [(C + 9, WALL - 97), (C + 13, WALL - 94), (C + 9, WALL - 91)],
           [(C - 4, WALL - 118), (C, WALL - 122), (C + 4, WALL - 118), (C, WALL - 114), (C - 4, WALL - 118)])
for a, b in ((-15, 97), (-15, 91), (-18, 94)):
    art.stroke('fine', ring(C + a, WALL - b, 1.8, steps=10))

# the wedding logo, where the hacienda has its two monograms
def logo(x, y, size):
    """The artwork in logo.svg: a flower outline, with one pair of strokes repeated in each of its five petals."""
    flower = [p for k in range(5) for p in ring(242 * sin(2 * pi * k / 5), -242 * cos(2 * pi * k / 5), 241,
                                                start=2 * pi * k / 5 - pi / 2 - 1.26, end=2 * pi * k / 5 - pi / 2 + 1.26, steps=24)]
    art.solid('mid', [(x + a * size, y + b * size) for a, b in flower])
    petal = re.search(r'<g id="p">(.*?)</g>', (ROOT / 'logo.svg').read_text(), re.S).group(1)
    for d in re.findall(r' d="([^"]+)"', petal):
        shapes = [[tuple(map(float, p)) for p in re.findall(r'(-?[\d.]+) (-?[\d.]+)', part)] for part in d.split('M')[1:]]
        path = ''
        for k in range(5):
            c, s = cos(2 * pi * k / 5), sin(2 * pi * k / 5)
            for shape in shapes:
                half = len(shape) // 2
                line = thin(shape[:half + 1], 1.5)[:-1] + thin(shape[half:], 1.5)
                path += 'M' + 'L'.join(f'{a * c - b * s:.0f} {a * s + b * c:.0f}' for a, b in line) + 'Z'
        art.ink(path, x, y, size, 'logo')


for x in (C - 78, C + 78):
    logo(x, WALL + 50, .064)

# the tiled roof over the passage
ridge, eave = up(364), up(300)
post(P0 + 26, ridge + 4, ridge - 20, 7, .95)
art.solid('mid', [(P0, ridge), (W0 - 8, ridge), (W0 + 16, eave), (P0, eave)])
for r in range(1, 5):
    y = ridge + (eave - ridge) * r / 5
    right = W0 - 8 + 24 * r / 5
    n = 13
    art.stroke('fine', [p for k in range(n) for p in ring(P0 + (right - P0) * (k + .5) / n, y, (right - P0) / n / 2, 2.6, start=-pi, end=0, steps=5)])
for k in range(1, 13):
    art.stroke('fine', [(P0 + (W0 - 8 - P0) * k / 13, ridge), (P0 + (W0 + 16 - P0) * k / 13, eave)])
art.solid('mid', box(P0, eave, W0 + 16, eave + 3.4))
for x in (P0 + 14, P0 + 50, P0 + 86):                                # iron brackets
    art.stroke('fine', [(x, eave + 3.4), (x, eave + 12)], bow((x, eave + 12), (x + 7, eave + 10.5), (x + 9, eave + 3.4)))


# ---------- planting ----------
def leafy(x0, x1, top, foot):
    """Hedges and shrubs. top: a function giving the upper edge."""
    ridge = [(x0 + (x1 - x0) * k / 60, top(x0 + (x1 - x0) * k / 60)) for k in range(61)]
    art.solid('mid', [(x, min(y, foot)) for x, y in foliage([(x0, foot)] + ridge + [(x1, foot)], rnd, 7.5)])


def mound(x0, x1, height, foot):
    leafy(x0, x1, lambda x: foot - 3 - height * sqrt(max(0, 1 - ((2 * x - x0 - x1) / (x1 - x0)) ** 2)), foot)


def cypress(x, top, foot, half):
    side = [(x + half * (k / 12) ** .6 * (1 if k < 11 else .8), top + (foot - top) * k / 12) for k in range(13)]
    art.solid('mid', curve([(2 * x - a, b) for a, b in side[:0:-1]] + side, steps=3))


def yucca(x, foot, stems):
    """Potted yuccas either side of the front door."""
    for dx, h, r in stems:
        art.solid('mid', curve([(x - 2, foot - 24), (x + dx * .4 - 1.6, foot - 24 - h * .5), (x + dx - 1.4, foot - 24 - h)], steps=4) + curve([(x + dx + 1.4, foot - 24 - h), (x + dx * .4 + 1.6, foot - 24 - h * .5), (x + 2, foot - 24)], steps=4))
        for k in sorted(range(13), key=lambda k: (k % 2, -abs(k - 6))):
            a = -pi - .5 + (pi + 1) * k / 12
            art.solid('fine', leaf(x + dx, foot - 24 - h, a, r * (.86 if k % 2 else 1), 2.1, bend=5 * cos(a)))
    art.solid('mid', [(x - 11, foot - 20), (x + 11, foot - 20), (x + 7.5, foot), (x - 7.5, foot)])
    art.solid('mid', box(x - 12.5, foot - 25, x + 12.5, foot - 20))


yucca(M0 + 31, GROUND, ((9, 30, 23), (-6, 54, 21)))
yucca(M1 - 31, GROUND, ((9, 42, 23), (-5, 66, 25)))
for x in (T1 + TOWER - 32, T2 + 32):
    cypress(x, 632, GROUND + 6, 8.5)
for x0, x1, h in ((T1 + 34, T1 + 90, 17), (T2 + 46, T2 + 100, 17)):
    mound(x0, x1, h, GROUND + 12)

# the railings, then the hedge in front of them
RAIL, HEDGE = 628, 664
for y in (RAIL + 9, RAIL + 13):
    level('fine', W0 - 4, 1186, y)
n = 26
for k in range(n + 1):
    x = W0 - 2 + (1184 - W0) * k / n
    tall = k % 8 == 4
    art.stroke('mid' if tall else 'fine', [(x, RAIL - (8 if tall else 0)), (x, HEDGE + 12)])
    if tall:
        finial(x, RAIL - 6, .75)
    else:
        art.solid('fine', [(x, RAIL - 9), (x + 2, RAIL - 3.5), (x, RAIL + 1), (x - 2, RAIL - 3.5)])
leafy(END + 2, 1188, lambda x: HEDGE + 2.5 * sin(x / 9) - 26 * max(0, 1 - ((x - 1090) / 46) ** 2) - 14 * max(0, 1 - ((x - 790) / 34) ** 2), GROUND + 42)

# ---------- the tall palm ----------
CROWN = (866, 226)
trunk = curve([(898, 742), (892, 600), (884, 460), (874, 330), CROWN], steps=12)
n = len(trunk) - 1
sides = [[(x + s * (6.4 + 4 * max(0, 1 - k / 6) - 1.6 * k / n), y) for k, (x, y) in enumerate(trunk)] for s in (-1, 1)]
art.solid('mid', sides[0] + sides[1][::-1])
for dx in (-13, -8, -1, 6, 12):
    tuft(trunk[0][0] + dx, trunk[0][1] + 2, 9)
for k in range(56):                                                 # rings left by old fronds
    t = (k + .5) / 56 * n
    i, f = int(t), t % 1
    a, b = [tuple(p[i][j] + (p[i + 1][j] - p[i][j]) * f for j in (0, 1)) for p in sides]
    d = 2.4 if k % 2 else -.4
    art.stroke('fine', bow((a[0] + 1, a[1]), ((a[0] + b[0]) / 2 + d, a[1] + 3.6), (b[0] - 1, b[1])))


def frond(x, y, angle, length, droop, leaves=13):
    """A feathery palm frond arching out from (x, y)."""
    stem = [(x + cos(angle) * length * t, y + sin(angle) * length * t + droop * t * t) for t in (k / leaves for k in range(leaves + 1))]
    hang = {-1: [], 1: []}
    for k in range(3, leaves + 1):
        (ax, ay), (bx, by) = stem[k - 1], stem[k]
        way, t = atan2(by - ay, bx - ax), k / leaves
        size = length * .27 * sin(pi * (.2 + .68 * t))
        for s in (-1, 1):
            a = way + s * (.85 - .45 * t)
            hang[s].append([(bx, by), (bx + size * .55 * cos(a), by + size * .55 * sin(a)), (bx + size * cos(a), by + size * sin(a) + size * .2)])
    art.solid(None, stem[1:3] + [p[2] for p in hang[-1]] + [p[2] for p in hang[1]][::-1])
    art.stroke('fine', *[bow(*p, steps=4) for s in hang.values() for p in s])
    art.stroke('mid', curve(stem, steps=2))


x, y = CROWN
for a, size, droop in ((-2.95, 78, 84), (-.2, 78, 84), (-2.5, 88, 66), (-.64, 88, 66), (-2.75, 92, 40), (-.4, 92, 40), (-2.2, 92, 34), (-.94, 92, 34), (-1.9, 94, 14), (-1.24, 94, 14), (-1.57, 92, 4),
                       (-3.3, 62, 72), (.16, 62, 72)):
    frond(x + 5 * cos(a), y + 4 * sin(a), a, size, droop)
art.solid('mid', curve([(x - 8, y + 20), (x - 11, y + 4), (x, y - 5), (x + 11, y + 4), (x + 8, y + 20)], steps=5))
for r in range(3):
    art.stroke('fine', *[bow((x + d * 5 - 2.5, y + 3 + r * 6), (x + d * 5, y + 8 + r * 6), (x + d * 5 + 2.5, y + 3 + r * 6)) for d in (-1, 0, 1)])

# ---------- the great stone egg on the lawn ----------
x, y = 760, 712
egg = curve([(x - 44, y + 12), (x - 43, y - 8), (x - 31, y - 25), (x - 10, y - 33), (x + 12, y - 27), (x + 32, y - 9), (x + 43, y + 12), (x + 40, y + 25), (x + 24, y + 31), (x - 26, y + 31), (x - 40, y + 25)], close=True, steps=6)[:-1]
art.solid('bold', egg)
cx, cy = x - 4, y - 4
for k, f in enumerate((.93, .85, .77, .69, .6, .5)):                  # shading that follows the curve of the stone
    line = [(cx + (a - cx) * f, cy + (b - cy) * f) for a, b in egg]
    for i in range(rnd.randint(0, 2) + 2 * k + 14, 46 - 2 * k, 5):
        art.stroke('fine', line[i:i + rnd.randint(3, 5)])
for dx in (-44, -36, 30, 41, 47):
    tuft(x + dx, y + 33 + rnd.uniform(-2, 2), 8)

# ---------- a striped agave in the corner of the lawn ----------
x, y = 92, 752
for k in sorted(range(17), key=lambda k: (-(k % 2), -abs(k - 8))):
    a = -pi - .1 + (pi + .2) * k / 16
    size = (74 if k % 2 else 60) - 14 * abs(sin(a)) * (0 if k % 2 else 1)
    bend = 20 * cos(a)
    art.solid('mid', leaf(x, y, a, size, 6.6, bend=bend))
    for w in (-2.6, 2.6):                                            # the pale edges
        ux, uy = cos(a), sin(a)
        mid = (x + ux * size * .45 - uy * (w * 1.6 + bend * .35), y + uy * size * .45 + ux * (w * 1.6 + bend * .35))
        art.stroke('fine', bow((x, y), mid, (x + ux * size * .9 - uy * bend * .8, y + uy * size * .9 + ux * bend * .8)))

# ---------- Ralphie on the lawn, with her ball ----------
ralphie(art, 372, 763, 186, head=.9)
ball(art, 522, 758, 14)
for x, y, size in ((288, 758, 9), (344, 759, 9), (366, 757, 7), (436, 760, 9), (470, 761, 11), (560, 761, 10), (572, 759, 8)):
    tuft(x, y, size)

art.save()
