"""Draws Kulfi the cat in the manner of a fine-line botanical plate -> tools/venues/kulfi.json

Usage (from the repo root; needs numpy and ffmpeg):
    /usr/bin/python3 tools/venues/trace_kulfi.py <bookshelf photo> <vase photo>

He is made only of short tapering pen strokes. They follow the lie of his fur, and crowd together where the photographs
are darker. His body comes from the photograph of him on the bookshelf and his face from the one with the vase. The
photographs are private and are not kept in this repository; the finished strokes are, and faena.py uses those.
"""
import json
import subprocess
import sys
from math import atan2, cos, hypot, pi, radians, sin
from pathlib import Path

import numpy as np

rng = np.random.default_rng(5)
X0, Y0, WIDE, TALL, S = 585, 1140, 560, 300, 3          # the part of the bookshelf photograph used, and its enlargement
TURN, SHRINK, FACE, AT = radians(-7), .5, (697, 1085), (676, 1239)


def grey(path):
    size = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path], capture_output=True, text=True).stdout.split()
    w, h = int(size[-3]), int(size[-1])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w).astype(float)


def sample(img, x, y):
    x, y = np.clip(x, 0, img.shape[1] - 1.01), np.clip(y, 0, img.shape[0] - 1.01)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (img[j, i] * (1 - u) + img[j, i + 1] * u) * (1 - v) + (img[j + 1, i] * (1 - u) + img[j + 1, i + 1] * u) * v


def blur(a, sigma):
    r = int(sigma * 3) + 1
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma ** 2))
    k /= k.sum()
    for axis in (0, 1):
        pad = [(r, r) if n == axis else (0, 0) for n in (0, 1)]
        a = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), axis, np.pad(a, pad, mode='edge'))
    return a


def smooth(pts, steps=8, close=False):
    p = [pts[-1], *pts, pts[0], pts[1]] if close else [pts[0], *pts, pts[-1]]
    out = [p[1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(1, steps + 1):
            t = k / steps
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out


def face(*pts):
    """A place in the vase photograph -> the same place on the finished cat."""
    c, s = cos(TURN) * SHRINK, sin(TURN) * SHRINK
    return [(AT[0] + (x - FACE[0]) * c - (y - FACE[1]) * s, AT[1] + (x - FACE[0]) * s + (y - FACE[1]) * c) for x, y in pts]


def face_way(*rows):
    c, s = cos(TURN), sin(TURN)
    return [(*face((x, y))[0], u * c - v * s, u * s + v * c) for x, y, u, v in rows]


# ---------- the shapes, traced from the photographs ----------
EAR_L = [(584, 992), (589, 972), (597, 955), (606, 942), (614, 931), (621, 927), (630, 931), (640, 941), (648, 955), (655, 970)]
EAR_R = [(762, 994), (772, 990), (786, 983), (801, 977), (815, 975), (823, 979), (822, 992), (816, 1007), (808, 1021), (801, 1034)]
HEAD = (smooth(EAR_L, 4) + smooth([(655, 970), (672, 968), (692, 972), (712, 979), (735, 986), (762, 994)], 4)[1:] + smooth(EAR_R, 4)[1:]
        + smooth([(801, 1034), (812, 1056), (822, 1082), (831, 1110), (836, 1138), (832, 1164), (818, 1186), (794, 1204), (764, 1216), (732, 1222), (700, 1224), (668, 1220), (638, 1210),
                  (610, 1194), (588, 1172), (573, 1146), (565, 1116), (561, 1084), (562, 1052), (570, 1020), (584, 992)], 4)[1:-1])
SHAPES = {
    'head': face(*HEAD),
    'leg': smooth([(652, 1280), (652, 1300), (660, 1320), (670, 1334), (674, 1348), (672, 1360), (667, 1370), (665, 1381), (669, 1391), (679, 1397), (692, 1397), (704, 1391), (713, 1380),
                   (723, 1367), (731, 1350), (733, 1325), (728, 1290), (700, 1270)], 5, True)[:-1],
    'body': smooth([(700, 1196), (722, 1191), (748, 1197), (776, 1199), (806, 1207), (832, 1221), (856, 1238), (876, 1259), (893, 1285), (905, 1312), (915, 1338), (921, 1360), (917, 1382),
                    (902, 1386), (886, 1394), (866, 1398), (848, 1396), (838, 1406), (820, 1410), (802, 1403), (782, 1392), (754, 1389), (736, 1380), (722, 1362), (706, 1300), (690, 1230)], 5, True)[:-1],
    'tail': smooth([(890, 1340), (926, 1348), (950, 1346), (975, 1339), (1002, 1334), (1032, 1335), (1060, 1341), (1086, 1351), (1105, 1364), (1118, 1381), (1120, 1397), (1110, 1410),
                    (1096, 1420), (1080, 1425), (1064, 1417), (1049, 1403), (1038, 1390), (1018, 1382), (990, 1380), (955, 1381), (900, 1386)], 5, True)[:-1],
}
ORDER = ['head', 'leg', 'body', 'tail']                  # front to back

# which way the fur lies: x, y, and the direction from root to tip
WAYS = {
    'tail': [(925, 1362, 1, -.1), (960, 1362, 1, -.15), (1000, 1356, 1, -.05), (1030, 1345, 1, .1), (1030, 1372, 1, .25), (1060, 1352, 1, .35), (1056, 1378, .8, .65), (1085, 1364, .9, .6), (1078, 1390, .65, .9),
             (1104, 1380, .7, .9), (1098, 1402, .45, 1), (1062, 1402, .55, .95), (1080, 1414, .4, 1)],
    'body': [(728, 1200, 1, .2), (765, 1206, 1, .3), (805, 1218, .9, .5), (840, 1236, .75, .75), (868, 1262, .55, .95), (892, 1298, .35, 1), (906, 1335, .25, 1), (912, 1368, .1, 1),
             (742, 1225, .35, .95), (740, 1265, -.05, 1), (732, 1310, -.05, 1), (738, 1355, .1, 1), (780, 1240, .3, 1), (775, 1290, -.12, 1), (770, 1345, -.1, 1), (815, 1260, .2, 1), (810, 1315, -.18, 1),
             (850, 1290, .15, 1), (850, 1335, .05, 1), (880, 1330, .2, 1), (800, 1370, -.15, 1), (830, 1385, -.05, 1), (870, 1375, .1, 1), (760, 1380, .15, 1), (898, 1376, .15, 1)],
    'leg': [(668, 1300, .15, 1), (700, 1300, .05, 1), (722, 1320, -.05, 1), (690, 1340, .05, 1), (716, 1350, -.35, 1), (690, 1366, -.15, 1), (678, 1384, -.2, 1), (700, 1384, -.1, 1)],
    'head': face_way((702, 1128, 0, -1), (690, 1100, -.15, -1), (718, 1100, .15, -1), (705, 1060, 0, -1), (706, 1010, 0, -1), (676, 1035, -.25, -1), (738, 1035, .25, -1), (672, 990, -.3, -1), (745, 1002, .3, -1),
                     (640, 1045, -.7, -.7), (770, 1055, .75, -.6), (610, 1040, -.9, -.3), (800, 1050, .95, -.1), (600, 1085, -1, 0), (806, 1090, 1, .1), (640, 1115, -1, .1), (764, 1125, 1, .15), (596, 1135, -.9, .4),
                     (812, 1140, .85, .5), (660, 1140, -.95, .3), (744, 1146, .95, .3), (620, 1172, -.65, .75), (790, 1180, .6, .8), (668, 1172, -.4, .9), (736, 1176, .4, .9), (702, 1185, 0, 1), (702, 1212, 0, 1),
                     (650, 1204, -.3, 1), (756, 1206, .3, 1), (612, 975, -.35, -1), (632, 965, .15, -1), (786, 1005, .5, -.85), (806, 995, .8, -.6)),
}


def to_px(x, y):
    return (np.asarray(x, float) - X0) * S, (np.asarray(y, float) - Y0) * S


def fill(poly):
    """Which enlarged pixels are inside the shape."""
    yy, xx = np.mgrid[0:TALL * S, 0:WIDE * S]
    px, py = to_px(*zip(*poly))
    odd = np.zeros(xx.shape, bool)
    for x0, y0, x1, y1 in zip(px, py, np.roll(px, -1), np.roll(py, -1)):
        if y0 != y1:
            odd ^= ((y0 > yy) != (y1 > yy)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0) + x0)
    return odd


masks = {k: fill(v) for k, v in SHAPES.items()}
label = np.full((TALL * S, WIDE * S), -1)
for n in range(len(ORDER) - 1, -1, -1):
    label[masks[ORDER[n]]] = n

# ---------- light and dark, taken from the photographs ----------
shelf, vase = grey(sys.argv[1]), grey(sys.argv[2])
yy, xx = np.mgrid[0:TALL * S, 0:WIDE * S]
bx, by = xx / S + X0, yy / S + Y0
photo = sample(shelf, bx, by)
c, s = cos(-TURN) / SHRINK, sin(-TURN) / SHRINK
fx, fy = FACE[0] + (bx - AT[0]) * c - (by - AT[1]) * s, FACE[1] + (bx - AT[0]) * s + (by - AT[1]) * c
photo[masks['head']] = sample(vase, fx, fy)[masks['head']]
on_vase = masks['head'] & (fx < 604) & (fy > 1035)       # the vase hides this cheek, so there is nothing to copy there

dark = np.zeros_like(photo)
for n, name in enumerate(ORDER):
    m = (label == n).astype(float)
    if name == 'head':
        m[on_vase] = 0
    weight = blur(m, 9 * S) + 1e-6
    broad = blur(photo * m, 9 * S) / weight
    near = blur(m, .9 * S) + 1e-6
    fine = blur(photo * m, .9 * S) / near
    detail = np.where(m > 0, broad - fine, 0)
    spread = np.sqrt((detail ** 2 * m).sum() / m.sum())
    overall = photo[m > 0].mean() - broad
    dark += np.where(m > 0, detail / spread * .8 + overall / (photo[m > 0].std() + 1e-6) * .35, 0)
for n, name in enumerate(ORDER[1:], 1):                  # soft shadow where one part passes behind another
    front = np.isin(label, range(n)).astype(float)
    dark += np.where(label == n, 1.7 * blur(front, 5 * S) * 2, 0)
low = np.clip((by - 1352) / 40, 0, 1) * np.isin(label, [2]) * .5
dark = np.clip(dark + low, -1.6, 2.4)
# his tabby markings, strengthened where the photographs show them
MARKS = [face(*m) for m in (((672, 1066), (668, 1040), (660, 1016), (648, 998)), ((692, 1062), (688, 1036), (684, 1004), (682, 984)), ((716, 1062), (718, 1036), (716, 1006), (716, 988)),
                            ((736, 1066), (741, 1042), (746, 1020), (752, 1004)), ((628, 1078), (606, 1074), (584, 1060)), ((636, 1106), (608, 1112), (580, 1108)), ((780, 1096), (802, 1090), (822, 1086)),
                            ((774, 1116), (800, 1120), (826, 1120)), ((690, 1132), (686, 1114), (686, 1098)), ((716, 1132), (719, 1116), (720, 1100)))] + [
    [(680, 1340), (700, 1346), (728, 1340)], [(676, 1354), (698, 1360), (722, 1355)], [(684, 1326), (704, 1331), (730, 1325)],
    [(786, 1212), (792, 1232), (788, 1256)], [(818, 1226), (825, 1248), (820, 1274)], [(850, 1244), (857, 1268), (851, 1294)], [(878, 1276), (884, 1300), (877, 1324)], [(756, 1210), (760, 1228), (757, 1248)],
    [(955, 1350), (962, 1364), (958, 1378)], [(985, 1342), (994, 1358), (990, 1376)], [(1014, 1340), (1024, 1356), (1020, 1376)]]
for m, line in enumerate(MARKS):
    near = np.full(photo.shape, 1e9)
    for x, y in smooth(line, 10):
        near = np.minimum(near, (bx - x) ** 2 + (by - y) ** 2)
    wide = 2.6 if m < 10 else 4.2
    dark = np.maximum(dark, np.where(label >= 0, np.exp(-near / (2 * wide ** 2)) * (2.6 if m < 10 else 1.9) - .6, -9))

# the lie of the fur in the photographs, used where it is clear enough to follow
g = blur(photo, 1.1 * S)
gy, gx = np.gradient(g)
jxx, jyy, jxy = (blur(v, 3.2 * S) for v in (gx * gx, gy * gy, gx * gy))
lie = .5 * np.arctan2(2 * jxy, jxx - jyy) + pi / 2
clear = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)
clear[on_vase] = 0


def way(name, x, y):
    rows = np.array(WAYS[name])
    w = 1 / ((rows[:, 0] - x) ** 2 + (rows[:, 1] - y) ** 2 + 30) ** 1.6
    u, v = (rows[:, 2] * w).sum(), (rows[:, 3] * w).sum()
    a = atan2(v, u)
    i, j = int((y - Y0) * S), int((x - X0) * S)
    if 0 <= i < TALL * S and 0 <= j < WIDE * S:
        turn = (lie[i, j] - a + pi / 2) % pi - pi / 2
        if abs(turn) < .75:
            a += turn * min(.75, clear[i, j])
    return a


# ---------- pen strokes ----------
strokes, coats, shapes = [], [], []                                # pen strokes, and the few solid shapes


def pen(pts, w, peak=.4, onto=None):
    """One stroke, swelling to width w and tapering to nothing at both ends."""
    pts = [np.array(p, float) for p in pts]
    n = len(pts) - 1
    left, right = [], []
    for k, p in enumerate(pts):
        d = pts[min(n, k + 1)] - pts[max(0, k - 1)]
        d = d / (np.hypot(*d) or 1)
        t = k / n
        half = w / 2 * (sin(pi / 2 * min(1, t / peak)) if t < peak else cos(pi / 2 * (t - peak) / (1 - peak)))
        left.append(p + np.array([-d[1], d[0]]) * half)
        right.append(p - np.array([-d[1], d[0]]) * half)
    (strokes if onto is None else onto).append(left + right[-2:0:-1])


def grow(name, x, y, length, bend=0.0):
    """Follow the fur from its root."""
    pts, step = [(x, y)], 1.5
    for k in range(int(length / step)):
        a = way(name, x, y) + bend * k * step / length
        x, y = x + cos(a) * step, y + sin(a) * step
        pts.append((x, y))
    return pts


def at(img, x, y, other):
    i, j = int((y - Y0) * S), int((x - X0) * S)
    return img[i, j] if 0 <= i < TALL * S and 0 <= j < WIDE * S else other


taken = np.zeros(label.shape, bool)


def claim(pts, gap):
    r = max(1, int(gap * S))
    for x, y in pts:
        i, j = int((y - Y0) * S), int((x - X0) * S)
        a, b = np.ogrid[-r:r + 1, -r:r + 1]
        i0, i1, j0, j1 = max(0, i - r), min(taken.shape[0], i + r + 1), max(0, j - r), min(taken.shape[1], j + r + 1)
        if i0 < i1 and j0 < j1:
            taken[i0:i1, j0:j1] |= (a * a + b * b <= r * r)[i0 - i + r:i1 - i + r, j0 - j + r:j1 - j + r]


def features():
    """Eyes, nose, mouth and ears, drawn deliberately rather than left to the fur."""
    keep = []
    for upper, lower, pupil in (
            ([(628, 1069), (640, 1065), (655, 1067), (669, 1077), (678, 1091), (684, 1107)], [(631, 1070), (637, 1086), (647, 1099), (660, 1106), (672, 1106), (683, 1107)], (657, 1085)),
            ([(721, 1111), (726, 1097), (736, 1085), (751, 1079), (765, 1081), (779, 1090)], [(721, 1111), (733, 1116), (747, 1115), (760, 1109), (770, 1100), (777, 1091)], (747, 1098))):
        up, lo = smooth(face(*upper), 6), smooth(face(*lower), 6)
        pen(up, 3, .55)
        pen(lo, 1.7, .5)
        pen(smooth(face(*[(x + (x - pupil[0]) * .12, y - 7) for x, y in upper[1:-1]]), 6), .8, .5)
        px, py = face(pupil)[0]
        ring = [(px + 4.6 * cos(a), py + 5.9 * sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]]
        shapes.append([np.array(p) for p in ring])
        shapes.append([np.array((px - 1.4 + 1.25 * cos(a), py - 2.2 + 1.25 * sin(a))) for a in np.linspace(2 * pi, 0, 13)[:-1]])     # catchlight, cut out
        keep += up + lo
        taken[fill(up + lo[::-1])] = True
    nose = face((683, 1137), (692, 1140), (702, 1141), (712, 1139), (721, 1137), (717, 1146), (709, 1154), (702, 1159), (695, 1154), (687, 1146), (683, 1137))
    pen(smooth(nose[:5], 5), 1.3, .5)
    pen(smooth(nose[4:8], 5), 1.6, .4)
    pen(smooth(nose[7:], 5), 1.6, .6)
    for d in (-11, -7, -3, 1, 5, 9):
        pen(face((702 + d, 1142), (702 + d * .75, 1147), (702 + d * .4, 1153)), .8)
    pen(face((702, 1159), (701.5, 1164), (701, 1170)), 1.2)
    pen(smooth(face((701, 1169), (693, 1175), (683, 1177), (673, 1175), (664, 1170)), 5), 1.3, .3)
    pen(smooth(face((701, 1169), (710, 1176), (721, 1177), (732, 1174), (741, 1168)), 5), 1.3, .3)
    keep += nose + smooth(face((658, 1166), (680, 1178), (701, 1169), (724, 1178), (747, 1164)), 5)
    for ear, tip in ((EAR_L, 5), (EAR_R, 4)):
        edge = smooth(face(*ear), 5)
        pen(edge[:tip * 5 + 4], 2.6, .8)
        pen(edge[tip * 5 - 4:], 2.6, .2)
        keep += edge
    for hair in (((646, 990), (636, 972), (624, 950)), ((640, 994), (628, 977), (616, 957)), ((633, 997), (620, 984), (608, 967)), ((626, 1000), (613, 990), (602, 978)), ((649, 984), (642, 967), (633, 949)),
                 ((774, 1012), (790, 1002), (808, 990)), ((779, 1019), (795, 1010), (812, 998)), ((785, 1026), (799, 1020), (812, 1010)), ((770, 1005), (784, 996), (799, 988))):
        line = smooth(face(*hair), 5)
        pen(line, 1.0, .25)
        keep += line
    claim(keep, 1.7)


def stripes():
    for mark in MARKS[:10]:
        line = smooth(mark, 8)
        n = len(line)
        for shift, a, b, w in ((0, n // 8, 5 * n // 8, 1.15), (.5, n // 2, n, 1.05), (1.7, n // 4, 7 * n // 8, .9), (-1.7, 0, n // 2, .9)):
            part = line[a:b]
            d = np.array(part[-1]) - np.array(part[0])
            d = np.array([-d[1], d[0]]) / np.hypot(*d) * shift
            part = [tuple(np.array(q) + d) for q in part]
            pen(part, w, .4)
            claim(part, 1.4)


def whiskers():
    for x0, y0, x1, y1, x2, y2 in ((664, 1150, 600, 1122, 512, 1124), (660, 1156, 596, 1144, 508, 1160), (664, 1162, 606, 1164, 528, 1198), (742, 1150, 806, 1126, 890, 1134), (746, 1156, 812, 1150, 896, 1170),
                                   (742, 1162, 802, 1170, 872, 1208)):
        a, b, c = face((x0, y0), (x1, y1), (x2, y2))
        pen([tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in (0, 1)) for t in np.linspace(0, 1, 15)], .95, .15)


def edges(name, spacing, length, w, lift, skip=()):
    """The outline: a run of overlapping hairs that lift slightly away from the body."""
    n, poly = ORDER.index(name), SHAPES[name]
    pts = poly + poly[:1]
    long = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total, want = sum(long), 0
    cx, cy = np.mean(poly, axis=0)
    while want < total:
        i, d = 0, want
        while d > long[i]:
            d, i = d - long[i], i + 1
        (ax, ay), (bx_, by_) = pts[i], pts[i + 1]
        x, y = ax + (bx_ - ax) * d / long[i], ay + (by_ - ay) * d / long[i]
        want += spacing * rng.uniform(.6, 1.4)
        along = atan2(by_ - ay, bx_ - ax)
        out = along - pi / 2 if at(masks[name], x + 2.5 * cos(along - pi / 2), y + 2.5 * sin(along - pi / 2), False) == False else along + pi / 2
        lying = way(name, x, y)
        if cos(lying - along) < 0:
            along += pi
        off = (lying - along + pi) % (2 * pi) - pi
        outward = 1 if sin(out - along) > 0 else -1
        lean = off * outward                              # how far the fur points away from the edge
        if lean > .75:                                    # it sticks straight out: keep its own direction, but shorter
            a, reach, lifted = lying + rng.normal(0, .09), .6, 0
        else:
            a, reach, lifted = along + (max(0, lean) * .6 + lift * rng.uniform(.3, 1.2)) * outward, 1, lift
        x, y = x - cos(out) * .8, y - sin(out) * .8
        behind = at(label, x + 2.2 * cos(out), y + 2.2 * sin(out), -1)
        if any(a0 < x < a1 and b0 < y < b1 for a0, b0, a1, b1 in skip):
            continue
        if (0 <= behind < n) or at(label, x, y, -1) not in (n, -1):
            continue
        size, line = reach * length * rng.uniform(.7, 1.35), [(x, y)]
        for k in range(7):
            a -= (lifted * .16) * outward * rng.uniform(.3, 1.2)
            x, y = x + cos(a) * size / 7, y + sin(a) * size / 7
            line.append((x, y))
        if any(0 <= at(label, *p, -1) < n for p in line[1:]):
            continue
        pen(line, w * rng.uniform(.75, 1.2), .35)
        claim(line, .9)


def coat(name, tries, longest, shortest, airy):
    """airy: how much paper to leave between hairs. He is shown small, so he needs far more than a full-page plate would."""
    n = ORDER.index(name)
    ii, jj = np.nonzero(label == n)
    order = rng.permutation(len(ii))[:tries]
    # darkest places first, so the shadows and markings are drawn before the gaps are filled
    order = order[np.argsort(-(dark[ii[order], jj[order]] + rng.normal(0, .35, len(order))))]
    for k in order:
        x, y = jj[k] / S + X0, ii[k] / S + Y0
        d = dark[ii[k], jj[k]]
        if taken[ii[k], jj[k]] or d < -1.05:
            continue
        gap = float(np.interp(d, [-1, -.3, .4, 1.4, 2.4], [9.5, 6, 3.6, 2.2, 1.7])) * airy
        line = grow(name, x, y, longest * rng.uniform(.55, 1.15) * float(np.interp(d, [-1, 1], [.7, 1.1])), rng.uniform(-.35, .35))
        cut = next((m for m, p in enumerate(line) if m > 1 and (0 <= at(label, *p, -1) < n or at(taken, *p, False))), len(line))
        line = line[:cut]
        on_foot = any(a0 < x < a1 and b0 < y < b1 for a0, b0, a1, b1 in feet)
        beyond = [m for m, p in enumerate(line) if at(label, *p, -1) == -1]
        if beyond:                                        # stop at the edge, or just past it where he is fluffy
            line = line[:beyond[0] + (0 if on_foot or name == 'leg' else 1 if name == 'head' else 3)]
        if len(line) < shortest:
            continue
        pen(line, float(np.interp(d, [-1, 0, 1.5], [.6, .85, 1.25])) * rng.uniform(1.0, 1.35), .3, coats)
        claim(line, gap)


features()
stripes()
ears = [(min(x for x, _ in e) - 3, min(y for _, y in e) - 3, max(x for x, _ in e) + 3, max(y for _, y in e) - 4) for e in (face(*EAR_L), face(*EAR_R))]
feet = [(660, 1376, 716, 1402), (798, 1392, 922, 1414)]
edges('head', 4.2, 17, 1.7, .22, ears)
edges('leg', 5, 20, 1.7, .05, feet)
edges('body', 5, 28, 1.8, .13, feet)
edges('tail', 4.4, 32, 1.8, .17)
# paws: clean lines, with the toes marked
for line, w in (([(671, 1364), (665, 1374), (665, 1385), (671, 1394), (681, 1397.5)], 1.6), ([(676, 1397), (688, 1398.5), (700, 1394), (710, 1384), (717, 1375)], 1.7),
                ([(680, 1397), (677, 1391), (679, 1383)], 1.8), ([(692, 1397.5), (690, 1390), (693, 1382)], 1.8), ([(703, 1392.5), (702, 1386), (705, 1380)], 1.6),
                ([(797, 1398), (806, 1406), (820, 1410), (834, 1408), (840, 1400)], 1.7), ([(838, 1402), (850, 1397.5), (866, 1398.5), (884, 1395), (898, 1387)], 1.5),
                ([(812, 1407), (809, 1400), (812, 1392)], 1.6), ([(823, 1410), (820, 1402), (823, 1393)], 1.6), ([(833, 1408), (831, 1400), (834, 1392)], 1.6),
                ([(860, 1300), (834, 1310), (812, 1329), (799, 1352), (796, 1374), (800, 1392)], 1.1)):
    line = smooth(line, 6)
    pen(line, w, .5)
    claim(line, 1.3)
coat('head', 60000, 17, 6, 1.75)
coat('leg', 40000, 24, 9, 1.5)
coat('body', 80000, 44, 13, 1.6)
coat('tail', 60000, 48, 14, 1.5)
whiskers()


def path(poly):
    """Coordinates are photograph pixels, measured from his front toes."""
    q = [(round((x - 608) * 10), round((y - 1389) * 10)) for x, y in poly]
    d = f'M{q[0][0]} {q[0][1]}l' + ' '.join(f'{b[0] - a[0]} {b[1] - a[1]}' for a, b in zip(q, q[1:]) if a != b)
    return d.replace(' -', '-') + 'z'


def lighter(poly):
    """Keep only the points that shape a stroke."""
    n = len(poly)
    if n <= 26 and n > 10:
        half = n // 2
        keep = sorted({0, half // 4, half // 2, 3 * half // 4, half, n - 3 * half // 4, n - half // 2, n - half // 4})
        return [poly[k] for k in keep if k < n]
    return poly


out = Path(__file__).with_name('kulfi.json')
out.write_text(json.dumps(dict(note='Made by trace_kulfi.py. Tenths of a photograph pixel, from his front toes.',
                               hides=[[[round((x - 608) * 10), round((y - 1389) * 10)] for x, y in SHAPES[k][::2]] for k in ORDER],
                               strokes=''.join([path(lighter(p)) for p in strokes] + [path(p) for p in shapes]),
                               coat=''.join(path(lighter(p)) for p in coats))))
print(len(strokes), 'main strokes,', len(coats), 'coat hairs,', out.stat().st_size // 1024, 'KB')
