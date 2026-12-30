"""Turns a drawing (gold lines, white shading, clear background) into outlines for the venue drawings, and places them there.

Usage:  python3 tools/venues/trace.py drawing.webp tools/venues/kulfi.json
        python3 tools/venues/trace.py drawing.webp tools/venues/ralphie.json mirrored "<shape to leave out>"
Ralphie has no tail, but the drawing did. This is what was left out, a shape in the picture's own pixels, following the line of her back:
  "1072 400 1072 787 1087 790 1108 802 1125 815 1137 829 1137 839 1150 849 1165 863 1179 879 1190 895 1197 906 1203 917 1215 925 1420 925 1420 400"
Needs ffmpeg. Writes {"lines": [...], "shape": [...]}, in the picture's own pixels (mirrored left to right if asked): the edges of every
pen stroke, and the edge of the whole figure (which hides what stands behind it). Loose decorations around the figure are left out.
Ralphie's mouth was then redrawn by hand, without teeth, so that it stays clear when she is small: those lines are "strokes" in ralphie.json.
Tracing her again would lose them.
"""
import json
import math
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from pen import curve, inside, thin

LINE_BLUE, WHITE_BLUE = 100, 250    # how blue the gold lines and the white shading are
SMALLEST = 9                        # specks with fewer pixels than this are dropped

# Places in a drawing that are redrawn, in the picture's own pixels: speckled shading to clear away, and lines to put there (width where
# it starts, width where it ends, spots along it). Ralphie: no shading on her nose or in her mouth, and her nose as plain lines.
TOUCH_UPS = {'ralphie': ((
    ((408.0, 615.0), (520.0, 615.0), (522.0, 686.0), (480.0, 704.0), (463.0, 709.4), (452.0, 709.4), (408.0, 690.0)),
    ((421.6, 741.6), (440.0, 737.6), (456.0, 734.8), (468.0, 740.0), (474.4, 744.8), (465.0, 753.0), (458.0, 768.0), (448.0, 778.0), (418.4, 764.0)),
    ((487.0, 748.4), (516.8, 753.2), (509.6, 772.0), (500.0, 778.0), (462.4, 778.0), (468.0, 762.0), (476.4, 751.2)),
    ((382.8, 730.8), (390.0, 738.0), (395.0, 751.0), (403.2, 768.4), (399.6, 774.8), (390.0, 756.0)),
    ((587.6, 722.4), (585.0, 732.4), (564.0, 759.0), (540.0, 784.0), (514.4, 806.0), (514.4, 801.0), (532.0, 786.0), (552.0, 768.0), (574.0, 744.0)),
    ((574.4, 730.4), (566.0, 748.0), (548.0, 770.0), (552.4, 752.4), (557.0, 743.6)),
    ((517.0, 694.0), (525.0, 694.0), (525.0, 702.4), (517.0, 702.4)),
    ((580.0, 728.0), (587.2, 730.0), (566.0, 763.0), (558.0, 759.0)),
), (
    (5.6, 5.6, ((417.0, 653.0), (420.4, 639.6), (430.4, 629.4), (448.0, 624.0), (468.0, 624.0), (488.0, 628.4), (504.0, 638.4), (512.4, 653.0), (511.0, 667.0), (503.0, 679.0), (488.0, 691.0), (472.0, 699.6), (458.0, 703.2), (444.0, 697.6), (430.4, 686.6), (422.0, 675.0), (417.6, 663.6), (417.0, 653.0))),
    (2.4, 4.8, ((432.4, 657.6), (437.6, 652.4), (444.4, 655.6), (445.2, 664.4), (437.6, 670.4), (428.0, 670.0), (420.8, 667.2))),
    (2.4, 4.8, ((492.4, 663.6), (487.0, 657.6), (480.0, 659.6), (478.0, 668.4), (484.8, 675.6), (496.0, 677.2), (505.2, 675.2))),
    (2.2, 5, ((459.2, 668.0), (458.0, 686.0), (457.6, 703.2), (456.6, 711.0))),
))}


class Traced:
    """A traced drawing, to be placed so that the point `at` of the picture stands at (x, y), `k` of the drawing's units to a pixel."""

    def __init__(self, name, at):
        self.name, self.at, self.reshape = name, at, None
        self.__dict__.update(json.loads((Path(__file__).parent / f'{name}.json').read_text()))

    def put(self, points, x, y, k):
        """reshape, if set, moves the points of the picture first."""
        return [(x + (a - self.at[0]) * k, y + (b - self.at[1]) * k) for a, b in (map(self.reshape, points) if self.reshape else points)]

    def draw(self, art, x, y, k, colour='currentColor', behind=(), extra=.1):
        """extra: how much heavier than drawn. behind: shapes, in the drawing's units, that stand in front of the figure and hide its lines."""
        art.solid(None, self.put(self.shape, x, y, k))
        path = lambda points: art._path(points, 100) + 'z'
        mask = ''
        if behind:
            mask = f' mask="url(#{self.name}-front)"'
            art.over(f'<mask id="{self.name}-front" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="900"><path fill="#fff" stroke="none" d="M0 0H1200V900H0z"/>'
                     f'<path fill="#000" stroke="none" d="{"".join(map(path, behind))}"/></mask>')
        art.over(f'<path class="traced {self.name}" fill="{colour}" stroke="{colour}" fill-rule="evenodd" stroke-width="{extra}"{mask} d="' + ''.join(path(self.put(line, x, y, k)) for line in self.lines) + '"/>')
        if strokes := getattr(self, 'strokes', None):   # redrawn lines, which may cross
            art.over(f'<path class="traced {self.name}" fill="{colour}" stroke="{colour}" stroke-width="{extra}" d="' + ''.join(path(self.put(line, x, y, k)) for line in strokes) + '"/>')


def loops(field, w, h, level):
    """The edges of everything darker than `level` (marching squares)."""
    after = {}
    def cross(x0, y0, x1, y1):
        a, b = field[y0 * w + x0], field[y1 * w + x1]
        t = (level - a) / (b - a)
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    for y in range(h - 1):
        for x in range(w - 1):
            i = y * w + x
            a, b, c, d = field[i] > level, field[i + 1] > level, field[i + w + 1] > level, field[i + w] > level
            if a == b == c == d:
                continue
            top, right, bottom, left = ('h', x, y), ('v', x + 1, y), ('h', x, y + 1), ('v', x, y)
            for start, end in {(1, 0, 0, 0): [(left, top)], (0, 1, 0, 0): [(top, right)], (0, 0, 1, 0): [(right, bottom)], (0, 0, 0, 1): [(bottom, left)],
                               (1, 1, 0, 0): [(left, right)], (0, 1, 1, 0): [(top, bottom)], (0, 0, 1, 1): [(right, left)], (1, 0, 0, 1): [(bottom, top)],
                               (0, 1, 1, 1): [(top, left)], (1, 0, 1, 1): [(right, top)], (1, 1, 0, 1): [(bottom, right)], (1, 1, 1, 0): [(left, bottom)],
                               (1, 0, 1, 0): [(left, top), (right, bottom)], (0, 1, 0, 1): [(top, right), (bottom, left)]}[a, b, c, d]:
                after[start] = end
    where = lambda e: cross(e[1], e[2], e[1] + (e[0] == 'h'), e[2] + (e[0] == 'v'))
    out = []
    while after:
        first, at = next(iter(after.items()))
        line, edge = [], first
        while edge in after:
            line.append(where(edge))
            edge = after.pop(edge)
        out.append(line)
    return out


def area(line):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(line, line[1:] + line[:1])) / 2


def soften(field, w, h):
    out = field[:]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x
            out[i] = (4 * field[i] + 2 * (field[i - 1] + field[i + 1] + field[i - w] + field[i + w])
                      + field[i - w - 1] + field[i - w + 1] + field[i + w - 1] + field[i + w + 1]) / 16
    return out


def parts(solid, w):
    """Which connected part each solid pixel belongs to."""
    part, count = [0] * len(solid), 0
    for i, on in enumerate(solid):
        if not on or part[i]:
            continue
        count += 1
        part[i], todo = count, [i]
        while todo:
            j = todo.pop()
            for k in (j - 1, j + 1, j - w, j + w, j - w - 1, j - w + 1, j + w - 1, j + w + 1):
                if solid[k] and not part[k]:
                    part[k] = count
                    todo.append(k)
    return part


def main(source, target, way='', without=''):
    w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', source]).decode().strip(',\n').split(','))
    data = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', source, '-vf', ('hflip,' if way == 'mirrored' else '') + 'format=rgba', '-f', 'rawvideo', '-'])
    alpha = [v / 255 for v in data[3::4]]
    ink = [a * min(1, max(0, (WHITE_BLUE - b) / (WHITE_BLUE - LINE_BLUE))) for a, b in zip(alpha, data[2::4])]
    for x in range(w):
        alpha[x] = alpha[-1 - x] = ink[x] = ink[-1 - x] = 0
    for y in range(h):
        for i in (y * w, y * w + w - 1):
            alpha[i] = ink[i] = 0

    cut = [float(v) for v in without.split()]
    cut = [(w - 1 - x if way == 'mirrored' else x, y) for x, y in zip(cut[::2], cut[1::2])]
    if cut:
        for y in range(int(min(p[1] for p in cut)), int(max(p[1] for p in cut)) + 1):
            for x in range(int(min(p[0] for p in cut)), int(max(p[0] for p in cut)) + 1):
                if inside(x, y, cut):
                    alpha[y * w + x] = ink[y * w + x] = 0

    clear, lines = TOUCH_UPS.get(Path(target).stem, ((), ()))
    turned = lambda spots: [(w - 1 - x if way == 'mirrored' else x, y) for x, y in spots]
    box = lambda spots, by: ((x, y) for y in range(int(min(p[1] for p in spots)) - by, int(max(p[1] for p in spots)) + by + 1) for x in range(int(min(p[0] for p in spots)) - by, int(max(p[0] for p in spots)) + by + 1))
    for spots in map(turned, clear):
        for x, y in box(spots, 0):
            if inside(x, y, spots):
                ink[y * w + x] = 0
    for start, end, spots in lines:
        line = curve(turned(spots), steps=16)
        for i, spot in enumerate(line):
            r = (start + (end - start) * min(1, 2 * i / len(line))) / 2
            for x, y in box([spot], 5):
                ink[y * w + x] = max(ink[y * w + x], min(1, max(0, r + .5 - math.dist((x, y), spot))))

    # the figure is the biggest part, with any stray hairs within a few pixels of it
    part, size = parts([a > .4 for a in alpha], w), defaultdict(int)
    for p in part:
        size[p] += 1
    figure = max((n, p) for p, n in size.items() if p)[1]
    near = [False] * len(part)
    for i, p in enumerate(part):
        if p == figure:
            near[i] = True
    keep = {figure}
    for i, p in enumerate(part):
        if p and p not in keep and any(0 <= i + dx + dy * w < len(part) and near[i + dx + dy * w] for dx in (-8, 0, 8) for dy in (-8, 0, 8)):
            keep.add(p)
    print({p: n for p, n in size.items() if p and n > 30}, 'kept', keep)
    grown = [p in keep or (i > 0 and part[i - 1] in keep) or (i + 1 < len(part) and part[i + 1] in keep) or part[i - w] in keep or (i + w < len(part) and part[i + w] in keep) for i, p in enumerate(part)]
    ink = soften([v if g else 0 for v, g in zip(ink, grown)], w, h)
    alpha = [v if g else 0 for v, g in zip(alpha, grown)]

    def tidy(line):
        half = len(line) // 2
        return [[round(x, 1), round(y, 1)] for x, y in thin(line[:half + 1], .35)[:-1] + thin(line[half:] + line[:1], .35)[:-1]]
    lines = [tidy(line) for line in loops(ink, w, h, .42) if abs(area(line)) >= SMALLEST]
    shape = tidy(max(loops(alpha, w, h, .5), key=lambda line: abs(area(line))))
    with open(target, 'w') as f:
        json.dump({'lines': lines, 'shape': shape}, f, separators=(',', ':'))
    print(len(lines), 'edges', sum(map(len, lines)), 'points')


if __name__ == '__main__':
    main(*sys.argv[1:5])
