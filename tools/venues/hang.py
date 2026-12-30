"""Bends two parts of the drawing of Kulfi, so that he can lie on a ledge: his near front paw drops over it, and his tail, which lies
round him in the drawing, hangs down. Every line stays the original artist's: the part is cut out and turned, more and more along its length.

    python3 tools/venues/hang.py      (makes kulfi-paw.json and kulfi-tail.json from kulfi.json)
"""
import json
import subprocess
from math import cos, exp, hypot, pi, radians, sin
from pathlib import Path

from pen import curve, thin
from trace import area, loops

HERE = Path(__file__).parent
SOFT = 9
FINE = 3            # how many times larger the part is cut out, to keep its lines crisp
spot = lambda x, y: (-49 + 1.501 * x, 1172 + (y - 682) * 1.501)     # positions below were read off an enlarged picture of him
back = lambda x, y: ((x + 49) / 1.501, (y - 1172) / 1.501 + 682)

# cut: the outline of the part. along: the line down its middle, from where it joins him to its tip.
# turn: how far the tip is turned, in degrees; bend: where along that line, from 0 to 1, the turning begins and ends.
PARTS = dict(
    paw=dict(cut=[(640, 612), (430, 600), (430, 556), (395, 571), (372, 579), (345, 592), (318, 606), (298, 616), (284, 618), (264, 629), (250, 646), (242, 665), (242, 692), (262, 712), (330, 716), (430, 696), (640, 652)],
             along=[(470, 622), (430, 632), (390, 642), (340, 654), (290, 662), (240, 668)], turn=-26, bend=(.2, .62)),
    tail=dict(cut=[(1310, 527), (1166, 527), (1158, 529), (1130, 544), (1102, 553), (1078, 555), (1060, 547), (1046, 534), (1042, 540), (1050, 557), (1009, 552), (985, 556), (960, 566), (958, 573), (968, 574), (936, 582), (913, 602), (895, 622), (880, 638), (880, 643), (893, 640),
                   (893, 648), (883, 660), (872, 682), (862, 694), (845, 699), (840, 760), (1310, 760)],
              along=[(1186, 470), (1194, 530), (1196, 595), (1162, 652), (1092, 674), (1010, 668), (940, 672), (862, 706)], turn=-68, bend=(.12, .72)),
)


def cut_out(shapes, cut, rule):
    """The part of some filled shapes that lies inside `cut`, traced afresh."""
    x0, y0 = min(p[0] for p in cut) - 6, min(p[1] for p in cut) - 6
    w, h = max(p[0] for p in cut) + 6 - x0, max(p[1] for p in cut) + 6 - y0
    line = lambda s: 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in s) + 'z'
    W, H = round(w * FINE), round(h * FINE)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="{x0} {y0} {w} {h}"><clipPath id="c"><path d="{line(cut)}"/></clipPath>'
           f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}"/><path fill="#fff" fill-rule="{rule}" clip-path="url(#c)" d="{"".join(map(line, shapes))}"/></svg>')
    png = subprocess.run(['rsvg-convert', '--unlimited'], input=svg.encode(), capture_output=True, check=True).stdout
    grey = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', '-', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], input=png, capture_output=True, check=True).stdout
    field = [v / 255 for v in grey]
    return [[(x0 + (x + .5) / FINE, y0 + (y + .5) / FINE) for x, y in found] for found in loops(field, W, H, .5) if abs(area(found)) > 12]


def bender(along, turn, bend):
    way = curve(along, steps=40)
    far = [0]
    for a, b in zip(way, way[1:]):
        far.append(far[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    ease = lambda t: (1 - cos(pi * min(1, max(0, t)))) / 2
    turned = [radians(turn) * ease((d / far[-1] - bend[0]) / (bend[1] - bend[0])) for d in far]
    new = [way[0]]
    for a, b, t in zip(way, way[1:], turned):
        x, y = b[0] - a[0], b[1] - a[1]
        new.append((new[-1][0] + x * cos(t) - y * sin(t), new[-1][1] + x * sin(t) + y * cos(t)))

    def move(p):
        # the nearest places on the middle line share the point between them, so that nothing jumps on the inside of a curl
        off = [hypot(x - p[0], y - p[1]) for x, y in way]
        least = min(off)
        share = [exp(-((o - least) / SOFT) ** 2) for o in off]
        x = y = 0
        for (wx, wy), (nx, ny), t, much in zip(way, new, turned, share):
            if much > .001:
                dx, dy = p[0] - wx, p[1] - wy
                x, y = x + much * (nx + dx * cos(t) - dy * sin(t)), y + much * (ny + dx * sin(t) + dy * cos(t))
        return x / sum(share), y / sum(share)
    return move


if __name__ == '__main__':
    him = json.loads((HERE / 'kulfi.json').read_text())
    lines, shape = [[back(*p) for p in line] for line in him['lines']], [back(*p) for p in him['shape']]
    for name, part in PARTS.items():
        move = bender(part['along'], part['turn'], part['bend'])

        def moved(line):
            line = [spot(*move(p)) for p in line]
            half = len(line) // 2
            return [[round(x, 1), round(y, 1)] for x, y in thin(line[:half + 1], .3)[:-1] + thin(line[half:] + line[:1], .3)[:-1]]
        out = dict(lines=[moved(line) for line in cut_out(lines, part['cut'], 'evenodd')],
                   shape=moved(max(cut_out([shape], part['cut'], 'nonzero'), key=lambda s: abs(area(s)))))
        (HERE / f'kulfi-{name}.json').write_text(json.dumps(out, separators=(',', ':')))
        print(name, len(out['lines']), 'edges', sum(map(len, out['lines'])), 'points')
