"""Draws the entrance of Faena River Club as a fine-line elevation -> venues/faena.svg

Usage (from the repo root):  python3 tools/venues/faena.py

Proportions are traced from Caroline's own photograph of the entrance. Not visible in any photograph, so a guess:
the posts the archway stands on.
"""
import random
from math import atan2, cos, pi, sin, sqrt

from moon import moon
from pen import Drawing, bow, box, curve, foliage, leaf, ring
from pets import kulfi

rnd = random.Random(21)
art = Drawing('faena', 'Line drawing of the entrance to Faena River Club, with Taipei 101 in the distance',
              (0, -176, 1200, 920), tolerance=.06, grid=20, scraps=5)
BASE, TOP = 640, 300
CORNICE, FRIEZE, BEAM = TOP + 24, TOP + 80, TOP + 94     # undersides of the cornice, the crisscross band and the beam
GROUND = 738

# ---------- zigzag floor ----------
F0, F1 = BASE + 7, GROUND


def on_floor(u, v):
    """u: across, -1 to 1; v: 0 at the building, 1 at the front edge."""
    d = v * (.72 + .28 * v)
    return 600 + u * (478 + 104 * d), F0 + (F1 - F0) * d


ROWS, ZIGS = 7, 32
for r in range(ROWS):
    v = .03 + r / ROWS * .94
    art.stroke('fine', [on_floor(-1 + k / ZIGS, v + (0 if k % 2 else .062)) for k in range(2 * ZIGS + 1)])
art.stroke('mid', [on_floor(-1, 0), on_floor(-1, 1), on_floor(1, 1), on_floor(1, 0)])


# ---------- Taipei 101, far behind ----------
def tower(cx, foot, tip):
    """Heights and widths are in metres, scaled so that the spire's tip is at `tip` and the building goes on down behind the roof."""
    m = (foot - tip) / 400                                   # the lowest hundred metres or so are hidden
    y = lambda h: tip + (508 - h) * m
    both = lambda pts: [(cx + x * m, y(h)) for x, h in pts] + [(cx - x * m, y(h)) for x, h in pts[::-1]]
    shape = lambda weight, *pts: art.solid(weight, both(pts))
    rule = lambda weight, x, h: art.stroke(weight, [(cx - x * m, y(h)), (cx + x * m, y(h))])
    # the spire
    art.stroke('mid', [(cx, y(508)), (cx, y(470))])
    shape('fine', (2.2, 455), (1.6, 474))
    shape('fine', (3.6, 449), (3.0, 456))
    # the stepped crown
    shape('mid', (9, 438), (7.5, 449))
    shape('mid', (12, 424), (11, 438))
    shape('mid', (15.5, 392), (14, 424))
    for h in (399, 406, 413):
        rule('fine', 14.6, h)
    for x in (-7, 7):
        art.stroke('fine', [(cx + x * m, y(392)), (cx + x * m, y(424))])
    shape('mid', (20, 386), (21, 392))
    # eight flaring sections, each standing in the one below like a stalk of bamboo
    TALL, low, high = 33.6, 22, 28.5
    shape('mid', (30, 60), (23, 117.2))                       # the sloping base, mostly out of sight
    for k in range(8):
        h0 = 386 - TALL * (8 - k)
        if y(h0 + TALL) > foot:
            continue
        shape('mid', (low, h0), (high - .8, h0 + TALL - 3), (high + 1, h0 + TALL - 3), (high + 1, h0 + TALL))
        rule('fine', high, h0 + TALL - 3)
        for f in (.2, .36, .52, .68):
            rule('fine', low + (high - low) * f, h0 + TALL * f)
        for x0, x1 in ((low - 5, high - 6.5), (6, 7.5)):     # the stepped corners, and the bay in the middle
            for s in (-1, 1):
                art.stroke('fine', [(cx + s * x0 * m, y(h0)), (cx + s * x1 * m, y(h0 + TALL - 3))])
        # the ruyi: a curling cloud at the head of each section
        top = h0 + TALL - 5
        cloud = [(0, 11), (3.4, 8.6), (7.6, 8), (8.8, 4.6), (6.2, 2.4), (3.6, 3.6)]
        art.solid('fine', curve([(cx + x * m, y(top - 11 + d)) for x, d in ([(-x, d) for x, d in cloud[::-1]] + cloud[1:])], close=True, steps=4)[:-1])
        for s in (-1, 1):                                     # small ones on the corners
            art.stroke('fine', ring(cx + s * (high - 1.5) * m, y(top - 3.5), 2.6 * m, steps=12))


with art.coloured('far'):
    tower(905, 336, -166)
# the arch and the roof stand in front of it, with a hair's breadth to spare so that no line ends on top of them
edge = [[(600 + r * cos(a), 765.7 + r * sin(a)) for a in (-pi * k / 90 for k in range(91))] for r in (659, 620.4)]
art.solid(None, edge[0] + edge[1][::-1])
art.solid(None, box(120, 297, 1080, 330))

# ---------- palms behind the roof ----------

def fan(x, y, r, blades=13):
    for k in range(blades):
        a = -pi * 1.06 + pi * 1.12 * k / (blades - 1)
        size = r * (.84 + .16 * (k % 2))
        art.stroke('fine', bow((x, y), (x + size * .6 * cos(a), y + size * .6 * sin(a) - 3), (x + size * cos(a), y + size * sin(a) + size * .1)))


for spot in ((262, 270, 36), (232, 291, 27), (296, 291, 27)):
    fan(*spot)


# ---------- the pavilion ----------
def lattice(x0, y0, x1, y1, across):
    """Crossed laths filling a box, `across` diamonds wide."""
    step = (x1 - x0) / across
    rows = max(1, round((y1 - y0) / (step * 1.25)))
    dy = (y1 - y0) / rows
    for k in range(1 - across, rows):
        a, b = max(0, -k), min(across, rows - k)
        for x, s in ((x0, 1), (x1, -1)):
            art.stroke('fine', [(x + s * a * step, y0 + (k + a) * dy), (x + s * b * step, y0 + (k + b) * dy)])


def frieze(x0, x1, panels):
    art.stroke('mid', [(x0, FRIEZE), (x1, FRIEZE)], [(x0, BEAM), (x1, BEAM)])
    top, low, step, w = CORNICE + 7, FRIEZE - 5, (x1 - x0) / panels, 2.5
    art.stroke('fine', [(x0, top), (x1, top)], [(x0, low), (x1, low)], [(x0, BEAM - 5), (x1, BEAM - 5)])
    for k in range(panels):
        a, b = x0 + k * step + (3 if k else 0), x0 + (k + 1) * step - (3 if k < panels - 1 else 0)
        if k:
            art.stroke('fine', [(a, top), (a, low)], [(a - 6, top), (a - 6, low)])
        s = (low - top) / (b - a)

        def lath(y_at):
            """The part of a sloping edge that lies inside the panel."""
            xs = [a + (b - a) * i / 200 for i in range(201)]
            inside = [(x, y_at(x)) for x in xs if top <= y_at(x) <= low]
            return [inside[0], inside[-1]]
        for e in (-w, w):
            art.stroke('fine', lath(lambda x: top + (x - a) * s + e))
            # the other lath passes behind, so it stops either side of the first
            p, q = sorted([lath(lambda x: low - (x - a) * s + e)[0], lath(lambda x: low - (x - a) * s + e)[1]])
            for m, end in ((a + (low - top + e - w) / (2 * s), p), (a + (low - top + e + w) / (2 * s), q)):
                art.stroke('fine', [end, (m, low - (m - a) * s + e)])


def pilaster(x0, x1):
    art.solid('mid', box(x0, CORNICE + 7, x1, BASE))
    art.solid('mid', box(x0 - 4, CORNICE, x1 + 4, CORNICE + 7))
    art.stroke('mid', [(x0, BEAM), (x1, BEAM)], [(x0, BASE - 26), (x1, BASE - 26)])
    for b in (box(x0 + 10, CORNICE + 17, x1 - 10, FRIEZE - 6), box(x0 + 7, BEAM + 8, x1 - 7, BASE - 34), box(x0 + 7, BASE - 19, x1 - 7, BASE - 6)):
        art.stroke('fine', b + b[:1])
    lattice(x0 + 7, BEAM + 8, x1 - 7, BASE - 34, 3)


def door(x0, x1, shine=False, handle=False):
    pane = box(x0 + 6, BEAM + 13, x1 - 6, BASE - 14)
    art.stroke('mid', box(x0, BEAM + 6, x1, BASE) + [(x0, BEAM + 6)])
    art.stroke('fine', pane + pane[:1])
    if shine:
        cx, cy = (x0 + x1) / 2, BEAM + 70
        art.stroke('fine', [(cx - 14, cy + 22), (cx + 12, cy - 22)], [(cx - 6, cy + 24), (cx + 14, cy - 10)])
    if handle:
        art.stroke('mid', [(x1 - 3, 518), (x1 - 3, 536)])


art.solid(None, box(142, TOP, 1058, BASE))
for x0, x1, panels in ((190, 380, 3), (430, 770, 5), (820, 1010, 3)):
    frieze(x0, x1, panels)
for k in range(5):
    door(430 + 68 * k, 498 + 68 * k, shine=k in (1, 3), handle=k == 2)


# ---------- three silk lanterns inside, one behind every other pane ----------
def lantern(x, top, wide, tall, shape, cord):
    """shape: how far out the silk reaches at each step down, as parts of its width."""
    half, low = wide / 2, top + tall
    side = curve([(f, k / (len(shape) - 1)) for k, f in enumerate(shape)], steps=6)

    def rib(f):
        return [(x + half * f * w, top + tall * h) for w, h in side]
    art.stroke('fine', [(x, cord), (x, top - 5)], *[rib(f) for f in (-.7, -.37, 0, .37, .7)])
    art.stroke('mid', rib(-1), rib(1))
    for y, w in ((top, half * shape[0]), (low, half * shape[-1])):       # the wooden caps
        art.solid('mid', box(x - w - 2, y - 4, x + w + 2, y + 1) if y == top else box(x - w - 2, y - 1, x + w + 2, y + 4))
    knot = low + 11
    art.stroke('fine', [(x, low + 4), (x, knot - 2.6)], *[bow((x + f, knot + 7), (x + f * 3, knot + 16), (x + f * 3.6, knot + 31 - abs(f) * 2)) for f in (-1, -.5, 0, .5, 1)])
    art.stroke('fine', ring(x, knot, 2.6, steps=12))
    art.stroke('mid', [(x - 2.4, knot + 3), (x + 2.4, knot + 3), (x + 2.4, knot + 7), (x - 2.4, knot + 7), (x - 2.4, knot + 3)])


for x, top, wide, tall, colour, shape in ((464, 446, 47, 58, 'glass', (.42, .86, 1, .95, .76, .52, .3)),
                                          (600, 430, 48, 50, 'redglass', (.42, .8, .98, 1, .9, .66, .36)),
                                          (736, 452, 49, 41, 'glass', (.3, .56, .9, 1, .82, .5, .26))):
    with art.coloured(colour):
        lantern(x, top, wide, tall, shape, BEAM + 13)
for k in range(3):
    door(820 + 190 / 3 * k, 820 + 190 / 3 * (k + 1), shine=k == 0)
for x0, x1 in ((150, 190), (380, 430), (770, 820), (1010, 1050)):
    pilaster(x0, x1)
art.stroke('mid', [(190, BEAM + 6), (380, BEAM + 6)])
for k in range(4):     # the left-hand doors stand open, folded against the column
    art.solid('mid', box(338 + 10 * k, BEAM + 6, 348 + 10 * k, BASE - (0 if k % 2 else 4)))
art.solid('bold', box(142, TOP + 7, 1058, CORNICE))
art.solid('bold', box(136, TOP, 1064, TOP + 7))
art.stroke('fine', [(142, TOP + 12), (1058, TOP + 12)])
art.solid('mid', box(122, BASE, 1078, BASE + 7))
art.stroke('bold', [(122, BASE), (1078, BASE)])

# ---------- the lattice archway ----------
R, BAND, CY = 655.7, 32, 765.7
A0 = atan2(334 - CY, 108 - 600)
A1 = -pi - A0


def on_arch(angle, r):
    return 600 + r * cos(angle), CY + r * sin(angle)


def arc(r, steps=90):
    return [on_arch(A0 + (A1 - A0) * k / steps, r) for k in range(steps + 1)]


art.solid(None, arc(R) + arc(R - BAND)[::-1])
art.stroke('bold', arc(R), arc(R - BAND))
art.stroke('fine', arc(R - 5), arc(R - BAND + 4))
CELLS, outer, inner = 48, R - 5, R - BAND + 4
for k in range(CELLS):
    p, q = A0 + (A1 - A0) * k / CELLS, A0 + (A1 - A0) * (k + 1) / CELLS
    for a, b in ((p, q), (q, p)):
        art.stroke('fine', [on_arch(a, outer), on_arch(b, (outer + inner) / 2), on_arch(a, inner)])
for s in (-1, 1):
    x = 600 + s * 467
    art.solid('mid', box(x - 17, 350, x + 17, BASE + 16))
    b = box(x - 11, 368, x + 11, BASE + 8)
    art.stroke('fine', b + b[:1])
    lattice(x - 11, 368, x + 11, BASE + 8, 2)
    art.solid('mid', box(x - 22, BASE + 14, x + 22, BASE + 27))
    art.solid('mid', box(x - 24, 336, x + 24, 358))
    art.solid('mid', box(x - 30, 329, x + 30, 336))

# ---------- the hanging sign ----------
X0, Y0, X1, Y1 = 502, 188, 698, 248
for x in (546, 654):
    art.stroke('mid', [(x, CY - sqrt((R - BAND) ** 2 - (x - 600) ** 2)), (x, Y0)])
art.solid('bold', [(X0, Y1), (X0 + 8, Y1 + 11), (X1 - 8, Y1 + 11), (X1, Y1)])
art.solid('bold', box(X0, Y0, X1, Y1))
b = box(X0 + 5, Y0 + 5, X1 - 5, Y1 - 5)
art.stroke('fine', b + b[:1])
LETTERS = dict(
    F=[[(0, 0), (21, 0), (21, 8), (8.5, 8), (8.5, 15), (18.5, 15), (18.5, 23), (8.5, 23), (8.5, 38), (0, 38)]],
    A=[[(0, 38), (6, 0), (17, 0), (23, 38), (14.8, 38), (13.8, 31), (9.2, 31), (8.2, 38)], [(10, 24), (13, 24), (11.5, 11)]],
    E=[[(0, 0), (20, 0), (20, 8), (8.5, 8), (8.5, 15), (18, 15), (18, 23), (8.5, 23), (8.5, 30), (20, 30), (20, 38), (0, 38)]],
    N=[[(0, 0), (8, 0), (15, 19), (15, 0), (23, 0), (23, 38), (15, 38), (8, 19), (8, 38), (0, 38)]])
x = 536
for letter, wide in zip('FAENA', (21, 23, 20, 23, 23)):
    for part in LETTERS[letter]:
        art.stroke('mid', [(x + px, 199 + py) for px, py in part + part[:1]])
    x += wide + 4.5
for x in (521, 679):
    art.stroke('mid', [(x + (1.4 if k % 2 else 6) * cos(k * pi / 4), 218 + (1.4 if k % 2 else 6) * sin(k * pi / 4)) for k in range(9)])


# ---------- bougainvillea climbing both ends of the archway ----------
def bract(x, y, r):
    turn = rnd.uniform(0, 2 * pi)
    for k in range(3):
        art.solid('fine', leaf(x, y, turn + k * 2 * pi / 3, r, r * .52))
    art.dot((x, y, 1))


def climb(pts, blooms):
    path = curve(pts, steps=12)
    art.stroke('fine', path, [(x + 5 * sin(k * .55), y + 5 * cos(k * .4)) for k, (x, y) in enumerate(path)])
    for k in range(blooms):
        x, y = path[int((k + rnd.random()) / blooms * (len(path) - 1))]
        x, y = x + rnd.uniform(-20, 20), y + rnd.uniform(-14, 14)
        if k % 5 < 3:
            bract(x, y, rnd.uniform(8.5, 12))
        else:
            art.solid('fine', leaf(x, y, rnd.uniform(0, 2 * pi), rnd.uniform(12, 17), 4.5))


for s, blooms in ((-1, 44), (1, 36)):
    def at(turn):
        x, y = on_arch(A0 + turn, R - BAND / 2)
        return 600 + s * (600 - x), y
    climb([(600 + s * 470, 492), (600 + s * 476, 430), (600 + s * 466, 380), (600 + s * 474, 336), at(.06), at(.13), at(.23)], blooms)


# ---------- Kulfi the cat, dozing on the roof ----------
kulfi(art, 752, TOP, 172)


# ---------- the giraffe and its mirror ball ----------
def g(*pts):
    """Photograph position -> drawing position."""
    return [((px - 627) * .4 + 376, (py - 1785) * .4 + 676) for px, py in pts]


art.stroke('fine', curve(g((56, 1240), (36, 1290), (30, 1350), (26, 1400))))          # tail
art.solid('fine', leaf(*g((26, 1396))[0], pi / 2, 24, 7))
art.solid('mid', curve(g((165, 1380), (160, 1490), (172, 1580), (186, 1660), (191, 1712), (186, 1742), (232, 1742), (226, 1712), (221, 1650), (210, 1570), (208, 1490), (232, 1380))))
art.solid('mid', curve(g((250, 1370), (262, 1500), (258, 1620), (256, 1722), (250, 1756), (300, 1756), (294, 1722), (298, 1620), (302, 1500), (316, 1370))))
art.stroke('fine', g((190, 1718), (227, 1718)), g((255, 1730), (295, 1730)))

back = [(545, 707), (522, 706), (500, 715), (475, 742), (450, 770), (425, 797), (398, 830), (370, 865), (347, 900), (325, 940), (308, 975),
        (293, 1005), (275, 1040), (255, 1070), (233, 1100), (210, 1130), (188, 1149), (160, 1161), (125, 1172), (92, 1188), (66, 1212), (50, 1250),
        (45, 1300), (50, 1360), (62, 1420), (72, 1490), (70, 1580), (72, 1670), (76, 1745), (70, 1785)]
belly = [(128, 1785), (122, 1740), (112, 1670), (110, 1590), (120, 1510), (142, 1445), (180, 1402), (225, 1390), (268, 1386), (300, 1398), (318, 1450),
         (330, 1530), (334, 1610), (334, 1690), (336, 1745), (328, 1785)]
chest = [(392, 1785), (384, 1742), (374, 1690), (372, 1610), (374, 1530), (380, 1450), (386, 1370), (391, 1300), (393, 1240), (391, 1180), (389, 1120),
         (391, 1060), (397, 1020), (404, 985), (414, 950), (431, 918), (450, 880), (470, 846), (490, 822), (509, 805), (530, 815), (550, 823),
         (566, 836), (577, 853), (587, 870), (601, 886), (618, 896)]
face = [(627, 904), (635, 899), (640, 880), (641, 856), (637, 834), (627, 813), (612, 790), (601, 766), (596, 745), (588, 724), (572, 711), (546, 707)]
for horn in ([(537, 712), (546, 663), (549, 659), (552, 663), (551, 712)], [(563, 714), (580, 670), (584, 667), (586, 672), (577, 718)]):
    art.solid('mid', g(*horn))
art.solid('mid', curve(g((580, 724), (598, 711), (614, 716), (610, 728), (590, 738)), close=True))
art.solid('bold', sum((curve(g(*part)) for part in (back, belly, chest, face)), []))
art.solid('mid', curve(g((527, 724), (512, 706), (511, 694), (520, 692), (533, 700), (535, 716)), close=True))
art.dot((*g((560, 764))[0], 1.9))
art.stroke('fine',
           curve(g((550, 763), (557, 756), (566, 759), (572, 767))), curve(g((607, 828), (612, 836), (609, 845))),       # eyelid, nostril
           curve(g((618, 896), (606, 876), (592, 856), (578, 846))),                                                        # mouth
           curve(g((573, 735), (580, 775), (600, 812), (628, 846))), curve(g((497, 768), (522, 762), (546, 760))),         # welded seams
           curve(g((509, 805), (497, 768), (505, 735), (514, 724))),
           curve(g((497, 768), (462, 812), (430, 862), (400, 915), (376, 965), (360, 1020), (352, 1080), (356, 1150))),
           curve(g((262, 1085), (300, 1115), (340, 1130), (389, 1136))), curve(g((233, 1100), (262, 1160), (276, 1230), (270, 1310), (284, 1390))),
           curve(g((270, 1278), (320, 1282), (392, 1262))), curve(g((160, 1161), (170, 1230), (160, 1310), (142, 1445))),
           curve(g((62, 1420), (92, 1436), (122, 1442), (142, 1445))), curve(g((350, 1290), (346, 1370), (352, 1470), (354, 1600))),
           g((74, 1752), (124, 1752)), g((335, 1752), (386, 1752)), g((99, 1785), (99, 1764)), g((360, 1785), (360, 1764)),
           g((71, 1600), (110, 1600)), g((334, 1610), (372, 1610)))

BX, BY, BR = 376, 357, 26
art.stroke('fine', [(BX, 324), (BX, BY - BR)])
art.solid('bold', ring(BX, BY, BR)[:-1])
for f in (-.72, -.34, 0, .34, .72):
    art.stroke('fine', [(BX + f * x, y) for x, y in ring(0, BY, BR, start=-pi / 2, end=pi / 2, steps=16)])
for f in (-.8, -.55, -.28, 0, .28, .55, .8):
    half = BR * sqrt(1 - f * f)
    art.stroke('fine', [(BX - half, BY + BR * f), (BX + half, BY + BR * f)])


# ---------- plants in front ----------
def frond(x, y, angle, length, droop, leaves=12):
    """A feathery palm frond arching out from (x, y)."""
    stem = [(x + cos(angle) * length * t, y + sin(angle) * length * t + droop * t * t) for t in (k / leaves for k in range(leaves + 1))]
    sides = {-1: [], 1: []}
    for k in range(3, leaves + 1):
        (ax, ay), (bx, by) = stem[k - 1], stem[k]
        way, t = atan2(by - ay, bx - ax), k / leaves
        size = length * .32 * sin(pi * (.18 + .74 * t))
        for s in (-1, 1):
            a = way + s * (1.0 - .5 * t)
            sides[s].append([(bx, by), (bx + size * .55 * cos(a), by + size * .55 * sin(a)), (bx + size * cos(a), by + size * sin(a) + size * .16)])
    art.solid(None, stem[2:3] + [p[2] for p in sides[-1]] + [p[2] for p in sides[1]][::-1])
    art.stroke('fine', *[bow(*p) for s in sides.values() for p in s])
    art.stroke('mid', curve(stem, steps=2))


for spec in ((92, 706, -1.80, 142, 20), (104, 706, -1.28, 160, 24), (88, 710, -2.35, 104, 46), (112, 710, -.86, 158, 50), (118, 716, -.42, 128, 56)):
    frond(*spec)

# broad leaves around the foot of the palm
for dx, a, size, wide, bend in ((-20, -2.75, 74, 11, -10), (26, -.36, 84, 12, 12), (-10, -2.2, 66, 11, -8), (16, -.86, 74, 12, 8), (2, -1.5, 62, 12, 4)):
    x, y = 104 + dx, 728
    art.solid('mid', leaf(x, y, a, size, wide, bend=bend))
    art.stroke('fine', bow((x, y), (x + cos(a) * size * .5, y + sin(a) * size * .5), (x + cos(a) * size * .94 - sin(a) * bend * .9, y + sin(a) * size * .94 + cos(a) * bend * .9)))

# a weeping ficus in a round pot
CX, CY2 = 1000, 540
for dx in (-3, 3):
    art.stroke('mid', curve([(CX + dx, 622), (CX + dx * .6, 600), (CX + dx * 1.6, 570)]))
crown = curve([(CX - 42, 588), (CX - 50, 530), (CX - 36, 474), (CX, 448), (CX + 36, 474), (CX + 50, 530), (CX + 42, 588), (CX + 18, 598), (CX, 592), (CX - 18, 598)], close=True)[:-1]
art.solid('mid', foliage(crown, rnd, 8, 1.3))
art.solid('mid', curve([(CX - 40, 628), (CX - 40, 660), (CX - 22, 708)]) + curve([(CX + 22, 708), (CX + 40, 660), (CX + 40, 628)]))
art.solid('mid', box(CX - 44, 619, CX + 44, 628))

# a yucca in a ribbed pot
PX = 898
blades = [(k, -pi - .12 + (pi + .24) * k / 20) for k in range(21)]
for k, a in sorted(blades, key=lambda b: (b[0] % 2, -abs(b[0] - 10))):
    art.solid('fine', leaf(PX, 622, a, (96 if k % 2 == 0 else 74) - 10 * abs(cos(a)), 4.6, bend=20 * cos(a)))
art.solid('mid', [(PX - 27, 626), (PX + 27, 626), (PX + 19, 702), (PX - 19, 702)])
for k in range(1, 6):
    art.stroke('fine', [(PX - 27 + 9 * k, 626), (PX - 19 + 38 * k / 6, 702)])
art.solid('mid', box(PX - 31, 617, PX + 31, 626))

# ---------- the moon, which climbs straight up from behind the roof, beside Taipei 101, as the page is scrolled: see .moon in site.js ----------
# Whatever stands in front of it is cut out of its sky: the arch, and every solid shape near its path.
front = [edge[0] + edge[1][::-1]]
for weight, _, shape, _ in art.items:
    if weight == 'dot' or not shape:
        continue
    xs, ys = zip(*shape)
    if max(xs) > 700 and min(ys) < 300 and max(xs) - min(xs) < 1000 and min(ys) != 297:
        front.append(shape)
trace = lambda pts: 'M' + ' '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
glow = ''.join(f'<stop offset="{o}" stop-color="currentColor" stop-opacity="{a}"/>' for o, a in ((0, .4), (.3, .36), (.38, .27), (.48, .16), (.6, .08), (.74, .035), (.88, .01), (1, 0)))
art.moving('sky', art.view, (
    f'<defs><radialGradient id="glow">{glow}</radialGradient><mask id="sky" maskUnits="userSpaceOnUse" x="600" y="-230" width="740" height="980">'
    '<path fill="#fff" stroke="none" d="M600-230h740v980h-740z"/><path fill="#000" stroke="none" d="M136 300h1064v460h-1064z"/>'
    f'<g fill="#000" stroke="none">{"".join(f'<path d="{trace(p)}z"/>' for p in front)}</g></mask></defs>'
    # its glow also lights the air to the right of the building; the moon itself never shows there
    '<mask id="air" maskUnits="userSpaceOnUse" x="600" y="-230" width="740" height="980"><path fill="#fff" stroke="none" d="M600-230h740v980h-740z"/><path fill="#000" stroke="none" d="M136 300h950v460h-950z"/>'
    f'<g fill="#000" stroke="none">{"".join(f'<path d="{trace(p)}z"/>' for p in front)}</g></mask>'
    '<g mask="url(#air)"><g class="moon" transform="translate(1024 -22)"><circle class="halo" cx="-4" cy="2.5" r="176" fill="url(#glow)" stroke="none"/></g></g>'
    f'<g mask="url(#sky)"><g class="moon" transform="translate(1024 -22)"><g transform="rotate(-32)">{moon(68)}</g></g></g>'))

art.save()
