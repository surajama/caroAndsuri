"""Draws the three venues from above, for the flowers on the Guide page's map: maps/plan-*.svg.

    python3 tools/guide/plans.py

Traced by hand from Caroline's satellite screenshots; points are pixels of those pictures. Same rules as the other
venue drawings (tools/venues/pen.py): back to front, a solid shape hides what is behind it.
"""
import random
import sys
from math import atan2, cos, hypot, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / 'venues'))
from pen import Drawing, curve, foliage, inside, ring

SCALE = .5
WATER, PAPER = '#8494a1', '#ece5d8'


class Plan(Drawing):
    """A drawing in screenshot pixels, centred on `middle` and reaching `reach` to the flower's tips."""

    def __init__(self, name, label, middle, reach, seed):
        size = 2 * reach * SCALE
        super().__init__(name, label, (-size / 2, -size / 2, size, size))
        self.middle, self.rnd, self.pools, self.shores, self.bridges = middle, random.Random(seed), [], [], []

    def at(self, pts):
        return [((x - self.middle[0]) * SCALE, (y - self.middle[1]) * SCALE) for x, y in pts]

    def shape(self, weight, *shapes):
        self.solid(weight, *(self.at(s) for s in shapes))

    def line(self, weight, *lines):
        self.stroke(weight, *(self.at(s) for s in lines))

    def water(self, pts):
        """Water is tinted, and hides nothing."""
        self.pools.append(self.at(pts))

    def road(self, pts, width, weight='fine'):
        """A smooth road: two kerbs, hiding what it crosses."""
        a, b = kerbs(curve(pts), width)
        self.shape(None, a + b[::-1])
        self.line(weight, a, b)

    def tree(self, x, y, r, weight='mid'):
        self.shape(None, ring(x, y, r))
        leaves = foliage(self.at(ring(x, y, r, steps=24)[:-1]), self.rnd, step=max(3.4, r * .17), depth=min(1.1, r * .022))
        self.solid(weight, leaves)
        self.shores.append(leaves)
        if r > 24:   # a little curl of shade
            turn = self.rnd.uniform(.1, .7)
            self.line('fine', ring(x, y, r * .55, start=turn, end=turn + 1.5, steps=8))

    def roof(self, a, b, c, d, tiles=9, ridge=True, weight='mid'):
        """A long roof a-b-c-d whose ridge runs from the middle of side d-a to the middle of side b-c."""
        self.shape(weight, [a, b, c, d])
        if ridge:
            self.line(weight, [mix(d, a, .5), mix(b, c, .5)])
        self.line('fine', *([mix(a, b, k / tiles), mix(d, c, k / tiles)] for k in range(1, tiles)))

    def parasol(self, x, y, r, turn=.78):
        square = [(x + r * cos(turn + k * pi / 2), y + r * sin(turn + k * pi / 2)) for k in range(4)]
        self.shape('mid', square)
        self.line('fine', [square[0], square[2]], [square[1], square[3]])

    def save(self):
        super().save()
        out = ROOT / 'venues' / f'{self.name}.svg'
        svg = out.read_text()
        out.unlink()
        pools = ''.join(self._path(p, 10) + 'z' for p in self.pools)
        head, tail = svg.split('>', 1)
        final = ROOT / 'maps' / f'{self.name}.svg'
        # trees that stand over water are filled with paper, so the water doesn't show through them
        wet = ''.join(self._path(t, 10) + 'z' for t in self.shores if any(inside(*q, pool) for q in t for pool in self.pools))
        wet += ''.join(self._path(b, 10) + 'z' for b in self.bridges)
        fills = f'<path class="pool" fill="{WATER}" stroke="none" d="{pools}"/><path class="paper-fill" fill="{PAPER}" stroke="none" d="{wet}"/>'
        final.write_text(f'{head}>{fills}{tail}'.replace('venue-art', 'plan'))
        print('->', final.relative_to(ROOT))


def mix(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def grid(o, u, v, i, j):
    return o[0] + u[0] * i + v[0] * j, o[1] + u[1] * i + v[1] * j


def kerbs(pts, width):
    sides = [], []
    for k, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(k - 1, 0)], pts[min(k + 1, len(pts) - 1)]
        d = hypot(bx - ax, by - ay) or 1
        for side, s in zip(sides, (1, -1)):
            side.append((x - (by - ay) / d * width / 2 * s, y + (bx - ax) / d * width / 2 * s))
    return sides


def pilatos():
    p = Plan('plan-pilatos', 'Casa de Pilatos from above', (640, 660), 590, 5)
    # the streets around it
    p.road([(-20, 590), (110, 790), (225, 950), (430, 1200), (520, 1310)], 30)
    p.road([(560, -60), (700, 110), (850, 235), (965, 420), (1090, 600), (1240, 760)], 34)
    # the old garden behind, to the north
    for x, y, r in ((300, 110, 34), (360, 60, 40), (420, 150, 46), (485, 95, 38), (540, 130, 44), (300, 225, 34), (440, 212, 30), (365, 190, 26)):
        p.tree(x, y, r, 'fine')
    # north hall, and the west hall along the street
    p.roof((545, 200), (700, 368), (850, 255), (665, 82), 10)
    p.shape('mid', [(545, 200), (700, 368), (728, 345), (572, 172)])
    p.roof((30, 632), (205, 885), (368, 722), (188, 520), 12)
    # the grand garden: eight square beds around a central fountain
    o, u, v = (436, 479), (81, -70), (63, 72)
    at = lambda i, j: grid(o, u, v, i, j)
    p.shape('mid', [at(-2.05, -1.08), at(2.05, -1.08), at(2.05, 1.08), at(-2.05, 1.08)])
    for i in (-1.5, -.5, .5, 1.5):
        for j in (-.5, .5):
            for s, w in ((.39, 'mid'), (.3, 'fine')):
                p.line(w, [at(i - s, j - s), at(i + s, j - s), at(i + s, j + s), at(i - s, j + s), at(i - s, j - s)])
            x, y = at(i, j)
            p.line('fine', [at(i - .3, j - .3), at(i + .3, j + .3)], [at(i + .3, j - .3), at(i - .3, j + .3)])
            p.shape('fine', ring(x, y, 13, steps=16)[:-1])
    for i in (-2, -1, 1, 2):
        for j in (-1, 0, 1):
            p.shape('fine', ring(*at(i, j), 12, steps=14)[:-1])
    for j in (-1, 1):
        p.shape('fine', ring(*at(0, j), 12, steps=14)[:-1])
    p.shape('mid', ring(*o, 27, start=.4, end=.4 + 2 * pi, steps=8)[:-1])
    p.water(ring(*o, 13, steps=20))
    p.line('mid', ring(*o, 13, steps=20))
    # the palace around its courtyard
    p.shape('mid', [(500, 655), (645, 522), (600, 465), (700, 370), (770, 330), (840, 395), (862, 480), (1098, 712), (750, 1020), (690, 985),
                    (765, 920), (535, 850), (520, 750)])
    p.line('fine', [(645, 522), (742, 440)], [(1098, 712), (905, 762)])
    outer, inner = [(560, 742), (778, 545), (985, 762), (752, 962)], [(632, 744), (778, 620), (905, 762), (750, 890)]
    p.line('mid', [outer[0], outer[1], outer[2], outer[3]])
    p.line('fine', *([a, b] for a, b in zip(outer, inner)))
    for (a, b), (c, d), n in zip(zip(outer, outer[1:]), zip(inner, inner[1:]), (13, 13, 13)):   # roof tiles
        p.line('fine', *([mix(a, b, k / n), mix(c, d, k / n)] for k in range(1, n)))
    p.shape('mid', [(540, 850), (628, 762), (768, 915), (690, 985), (622, 962)])     # the terrace
    p.line('fine', [(556, 850), (628, 780), (748, 914), (690, 966), (630, 946)])
    p.shape('bold', inner)
    c = (769, 756)
    p.line('mid', [mix(c, q, .84) for q in inner + inner[:1]])
    for q in [mix(c, q, .84) for q in inner] + [mix(c, mix(a, b, .5), .84) for a, b in zip(inner, inner[1:] + inner[:1])]:
        p.line('fine', *kerbs([c, q], 9))
    for a, b in zip(inner, inner[1:] + inner[:1]):
        for t in (.27, .73):
            p.shape('fine', ring(*mix(c, mix(a, b, t), .56), 9, steps=12)[:-1])
    p.shape('mid', ring(*c, 25, steps=8)[:-1])
    p.water(ring(*c, 15, steps=20))
    p.line('mid', ring(*c, 15, steps=20))
    p.line('fine', ring(*c, 5, steps=12))
    # the two fan-shaped roofs, and the tower with its blue tiles
    for x, y, r, turn in ((752, 385, 62, .2), (757, 478, 76, 0)):
        rim = ring(x, y, r, start=turn, end=turn + 2 * pi, steps=10)[:-1]
        p.shape('mid', rim)
        p.line('fine', *([(x, y), q] for q in rim))
    # entrance court, front halls
    p.shape('mid', [(215, 890), (368, 742), (478, 850), (345, 985)])
    p.line('fine', [(292, 816), (412, 918)], [(368, 742), (292, 816)], [(345, 985), (412, 918)])
    p.shape('mid', [(345, 985), (478, 850), (612, 965), (460, 1130)])
    court = [(372, 985), (478, 876), (584, 966), (459, 1098)]
    p.shape('mid', court)
    for k in range(1, 9):
        p.line('hair', [mix(court[0], court[1], k / 9), mix(court[3], court[2], k / 9)], [mix(court[0], court[3], k / 9), mix(court[1], court[2], k / 9)])
    p.solid('fine', foliage(p.at([(478, 838), (505, 832), (622, 955), (604, 978)]), p.rnd, step=4, depth=.7))
    tower = [(370, 745), (450, 668), (530, 745), (452, 828)]
    p.shape('bold', tower)
    p.line('mid', [tower[0], tower[2]], [tower[1], tower[3]])
    p.line('fine', *([mix((450, 745), q, t) for q in tower + tower[:1]] for t in (.4, .7)))
    for x, y, r in ((400, 1010, 27), (460, 1070, 29)):
        p.tree(x, y, r)
    p.roof((460, 1130), (612, 965), (740, 1075), (590, 1240), 9)
    p.roof((735, 1030), (870, 1165), (790, 1245), (655, 1105), 7)
    # the long south range, and the small garden beyond it
    p.roof((750, 1020), (1098, 712), (1150, 770), (822, 1075), 15)
    p.shape('mid', [(868, 1062), (1010, 930), (1215, 1130), (1070, 1270)])
    o, u, v = (956, 1086), (40, -36), (36, 38)
    for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
        for s, w in ((.4, 'mid'), (.24, 'fine')):
            p.line(w, [grid(o, u, v, i + a, j + b) for a, b in ((-s, -s), (s, -s), (s, s), (-s, s), (-s, -s))])
    pool = [(1028, 1062), (1066, 1030), (1135, 1112), (1096, 1146)]
    p.water(pool)
    p.line('mid', pool + pool[:1])
    for x, y, r in ((1120, 868, 62), (1190, 930, 40), (1062, 985, 24), (1040, 1190, 52), (1135, 1000, 26), (1165, 1060, 24)):
        p.tree(x, y, r)
    for x, y, r in ((350, 650, 34), (398, 640, 46), (458, 612, 34)):
        p.tree(x, y, r)
    p.save()


def pitamo():
    p = Plan('plan-pitamo', 'Hacienda Villanueva del Pitamo from above', (610, 840), 640, 9)
    # ploughed fields and the farm track, lined with trees
    for k in range(9):
        x = 690 + k * 62
        p.line('hair', curve([(x, 90), (x + 230, 300), (x + 520, 610), (x + 700, 800)]))
    p.road([(410, 60), (640, 210), (900, 470), (1030, 610), (1130, 760), (1290, 900)], 34)
    for x, y in ((700, 215), (760, 262), (822, 322), (893, 388), (955, 440), (1012, 500), (1082, 572), (1150, 650)):
        p.tree(x, y, 31)
    p.road([(-40, 250), (90, 360), (235, 480), (330, 590), (430, 760)], 46)
    p.road([(60, 900), (20, 800), (90, 740), (200, 770)], 5, 'hair')
    trough = [(163, 842), (256, 724), (272, 738), (178, 856)]
    p.shape('mid', trough)
    # the pool garden
    p.shape('mid', [(288, 385), (462, 192), (640, 345), (905, 590), (1068, 716), (1034, 748), (860, 640), (640, 600), (560, 610), (480, 540)])
    p.line('fine', [(302, 385), (462, 208), (628, 352)])
    pool = [(462, 240), (550, 316), (478, 394), (390, 318)]
    p.shape('mid', [mix((470, 317), q, 1.12) for q in pool])
    p.water(pool)
    p.line('mid', pool + pool[:1])
    p.line('fine', curve([(430, 318), (448, 308), (466, 318), (484, 308), (502, 318)]), curve([(448, 342), (464, 333), (480, 342), (496, 333)]))
    for x, y, r in ((560, 356, 54), (650, 420, 40), (712, 470, 38), (600, 492, 50), (346, 372, 26), (404, 470, 36), (430, 535, 32),
                    (790, 545, 28), (862, 590, 30), (540, 235, 34), (610, 285, 38)):
        p.tree(x, y, r)
    # the great walled yard
    p.shape('mid', [(222, 1010), (440, 806), (612, 850), (900, 1080), (405, 1495), (345, 1310), (330, 1160)])
    p.line('fine', [(238, 1012), (440, 822)], [(360, 1185), (520, 1368)], [(374, 1180), (530, 1356)])
    # the house around its patio
    p.shape('mid', [(545, 700), (640, 612), (808, 712), (900, 830), (778, 975), (612, 860)])
    for x, y, r in ((716, 792, 38), (790, 770, 22), (828, 806, 20), (582, 712, 17), (628, 690, 14), (700, 682, 14), (640, 850, 15), (700, 895, 13)):
        p.tree(x, y, r)
    p.shape('fine', ring(655, 770, 13, steps=16)[:-1])
    p.line('fine', ring(655, 770, 6, steps=12))
    p.roof((612, 562), (806, 716), (862, 660), (668, 486), 13)
    p.roof((505, 718), (536, 744), (598, 690), (566, 660), 4)
    p.roof((465, 782), (575, 882), (616, 830), (508, 728), 8)
    p.roof((604, 902), (756, 1044), (792, 985), (642, 858), 10)
    p.roof((790, 738), (876, 828), (908, 788), (824, 700), 6)
    p.roof((828, 694), (908, 786), (944, 744), (862, 662), 6)
    # barns, and the big white marquee
    p.roof((925, 770), (1064, 896), (1102, 866), (946, 738), 10)
    p.roof((828, 902), (930, 772), (978, 824), (872, 948), 6)
    p.roof((776, 972), (930, 1126), (988, 1064), (826, 930), 9)
    tent = (870, 946), (984, 1058), (1120, 902), (1010, 818)
    p.shape('bold', tent)
    p.line('mid', *([mix(tent[0], tent[1], k / 3), mix(tent[3], tent[2], k / 3)] for k in (1, 2)))
    p.line('fine', *([mix(tent[0], tent[1], k / 6), mix(tent[3], tent[2], k / 6)] for k in (1, 3, 5)))
    # the long barn
    p.shape('mid', [(678, 1168), (790, 1080), (806, 1100), (694, 1192)])
    p.roof((405, 1484), (868, 1076), (936, 1132), (455, 1532), 26)
    # the small farmyard to the west
    p.line('mid', [(80, 1150), (-60, 1262)], [(0, 1215), (190, 1470)])
    p.shape('mid', [(118, 1148), (212, 1060), (332, 1158), (245, 1228)])
    p.roof((118, 1148), (212, 1012), (246, 1062), (152, 1160), 6)
    p.roof((132, 1152), (204, 1256), (248, 1214), (172, 1124), 6)
    p.roof((214, 1194), (300, 1114), (334, 1156), (246, 1230), 5)
    p.roof((206, 1256), (308, 1348), (348, 1310), (246, 1222), 7)
    p.shape('mid', [(78, 1150), (100, 1130), (122, 1152), (100, 1174)])
    p.tree(222, 1122, 13, 'fine')
    # trees by the gate
    for x, y, r in ((400, 740, 46), (404, 655, 36), (262, 560, 60), (212, 640, 34), (310, 500, 36), (330, 210, 50), (258, 300, 36), (392, 130, 44),
                    (30, 660, 50), (372, 1330, 20), (470, 1290, 13), (1000, 1190, 20), (1110, 1080, 24)):
        p.tree(x, y, r)
    p.save()


def faena():
    p = Plan('plan-faena', 'Faena River Club from above', (620, 610), 600, 3)
    bank = curve([(-60, 330), (60, 470), (190, 610), (300, 745), (440, 855), (540, 960), (640, 1070), (730, 1150), (800, 1200), (860, 1330)])
    p.water(bank + [(-60, 1330)])
    p.line('bold', bank)
    ripples = ((60, 700), (180, 800), (110, 900), (290, 960), (230, 1060), (400, 1030), (350, 1140), (520, 1130), (470, 1210), (620, 1200))
    for x, y in ripples:
        p.line('fine', curve([(x - 40, y), (x - 20, y - 7), (x, y), (x + 20, y - 7), (x + 40, y)]))
    # riverside path and road
    p.road([(-20, 150), (90, 325), (200, 475), (330, 615), (450, 745), (560, 855), (680, 950), (780, 984), (900, 975)], 30)
    p.road([(160, 250), (280, 350), (390, 485), (560, 670), (720, 820), (850, 935), (960, 1020)], 44)
    p.road([(320, 372), (380, 318), (440, 278), (510, 276), (640, 375), (840, 545), (960, 680), (995, 790), (975, 890), (930, 960)], 30)
    p.road([(790, -60), (900, 150), (1000, 300), (1150, 460), (1280, 570)], 90)
    p.line('fine', curve([(790, -60), (900, 150), (1000, 300), (1150, 460), (1280, 570)]))
    # neighbours: the old market hall, the domed kiosk
    p.shape('mid', [(215, -20), (325, 218), (462, 160), (480, 85), (440, -20)])
    p.line('fine', [(240, -20), (338, 196), (448, 148)])
    p.roof((520, 212), (580, 300), (612, 272), (552, 188), 5)
    p.shape('mid', [(678, 112), (755, 62), (802, 128), (726, 182)])
    p.shape('mid', ring(738, 118, 42, steps=16)[:-1])
    p.line('fine', *([(738 + 13 * cos(t), 118 + 13 * sin(t)), (738 + 42 * cos(t), 118 + 42 * sin(t))] for t in (k * pi / 4 for k in range(8))))
    p.shape('mid', ring(738, 118, 13, steps=12)[:-1])
    hall = a, b, c, d = (630, 306), (846, 512), (940, 408), (756, 186)
    p.shape('bold', hall)
    p.line('fine', *([mix(a, b, k / 20), mix(d, c, k / 20)] for k in range(1, 20)))
    for t in (.2, .5, .8):
        s, e = mix(a, b, t), mix(d, c, t)
        (qx, qy), (rx, ry) = mix(s, e, .14), mix(s, e, .86)
        l, r = kerbs([(qx, qy), (rx, ry)], 34)
        p.shape('mid', l + r[::-1])
        p.line('fine', [(qx, qy), (rx, ry)])
    p.shape('mid', [(888, 522), (940, 488), (1036, 574), (988, 622)])
    p.line('fine', [(888, 522), (1036, 574)], [(940, 488), (988, 622)])
    # the club: a long white roof among planting and parasols
    p.shape('mid', [(418, 398), (505, 318), (590, 352), (806, 572), (690, 692)])
    for x, y, r in ((452, 382, 17), (482, 356, 17), (516, 338, 17), (606, 384, 16), (640, 412, 17), (680, 440, 20), (712, 470, 19), (782, 582, 17), (752, 612, 16),
                    (700, 664, 17), (628, 655, 17), (572, 598, 17), (520, 530, 16), (466, 452, 17), (736, 520, 18)):
        p.tree(x, y, r)
    a, b, c, d = (522, 402), (714, 634), (772, 572), (584, 364)
    p.shape('bold', [a, b, c, d])
    p.line('mid', *([mix(a, b, t), mix(d, c, t)] for t in (.3, .46, .68)))
    p.line('fine', [mix(a, d, .5), mix(b, c, .5)])
    p.shape('fine', [grid((655, 484), (18, -17), (16, 19), i, j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for x, y, r in ((480, 414, 19), (504, 452, 21), (536, 472, 22), (560, 510, 22), (590, 536, 22), (606, 576, 24), (654, 602, 21), (668, 642, 23), (736, 494, 20), (764, 544, 21)):
        p.parasol(x, y, r)
    # sandy courts by the bridge
    p.shape('fine', [(800, 682), (832, 662), (906, 742), (872, 776)], [(870, 802), (904, 780), (974, 862), (946, 886)])
    # Triana bridge
    left, right = (1240, 610), (640, 1390)
    u = (right[0] - left[0], right[1] - left[1])
    size = hypot(*u)
    n = (-u[1] / size, u[0] / size)
    deck = [(q[0] + n[0] * w, q[1] + n[1] * w) for q, w in ((left, 0), (right, 0), (right, -150), (left, -150))]
    p.shape('bold', deck)
    p.bridges.append(p.at(deck))
    p.line('fine', *([mix(deck[0], deck[3], t), mix(deck[1], deck[2], t)] for t in (.09, .3, .7, .91)))
    p.line('hair', [mix(deck[0], deck[3], .5), mix(deck[1], deck[2], .5)])
    # trees
    for x, y, r in ((50, 250, 40), (85, 180, 36), (150, 385, 46), (60, 390, 36), (222, 450, 42), (285, 520, 46), (238, 575, 38), (150, 520, 30), (360, 300, 30), (420, 236, 32),
                    (480, 222, 26), (400, 815, 62), (640, 745, 28), (570, 768, 28), (664, 884, 24), (720, 890, 24), (652, 1050, 34), (745, 1080, 44), (755, 720, 50),
                    (904, 870, 28), (505, 690, 22), (455, 530, 18), (990, 436, 46), (1070, 505, 44), (1100, 640, 40), (1165, 575, 36), (1150, 1010, 50), (1060, 1130, 44)):
        p.tree(x, y, r)
    p.save()


for draw in (faena, pilatos, pitamo):
    draw()
