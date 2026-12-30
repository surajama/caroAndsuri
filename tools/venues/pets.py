"""Kulfi the cat, dozing on a ledge with a paw and his tail hanging over it. Caroline chose the drawing of him; trace.py turned it into
kulfi.json, about 1760 x 1030. There he lies on the floor, so hang.py bends his near front paw and his tail, in the artist's own lines.
Ralphie the dog is in ralphie.py."""
from math import hypot

from hang import PARTS
from pen import COLOURS, curve
from trace import Traced

CAT, PAW, TAIL = [Traced(name, (125, 1172)) for name in ('kulfi', 'kulfi-paw', 'kulfi-tail')]


def spot(x, y):
    """The new parts were drawn over an enlarged picture of him; this turns its positions into the traced drawing's own."""
    return -49 + 1.501 * x, 1172 + (y - 682) * 1.501


EDGE = spot(0, 637)[1]          # the ledge, a little above his belly, so that he lies behind its edge


def pen(points, *widths):
    """One stroke of the pen as a thin closed shape. widths: at its start, its middle and its end."""
    way = curve([spot(*p) for p in points], steps=8)
    left, right = [], []
    for i, (x, y) in enumerate(way):
        (ax, ay), (bx, by) = way[max(0, i - 1)], way[min(len(way) - 1, i + 1)]
        n = hypot(bx - ax, by - ay) or 1
        t = i / (len(way) - 1) * 2
        w = (widths[0] + (widths[1] - widths[0]) * t if t < 1 else widths[1] + (widths[2] - widths[1]) * (t - 1)) / 2
        left.append((x - (by - ay) / n * w, y + (bx - ax) / n * w))
        right.append((x + (by - ay) / n * w, y - (bx - ax) / n * w))
    return left + right[::-1]


# Left out of the traced drawing: the paw and the tail, as they lie there
OLD = [PARTS[name]['cut'] for name in ('paw', 'tail')]
HAUNCH = [pen([(928, 579), (966, 587), (996, 602), (1018, 622), (1030, 645)], 6, 7.5, 7), pen([(1000, 612), (1022, 612), (1044, 624), (1056, 642)], 1, 4, 2)]


def kulfi(art, left, ledge, width):
    """left: the end of his front paws; ledge: how far down its edge is. His tail is a part of its own, which site.js sways."""
    k = width / 1760
    for part in (CAT, PAW, TAIL):
        part.at = (125, EDGE)
    put = lambda points: CAT.put(points, left, ledge, k)
    path = lambda shapes: ''.join(art._path(put(s), 100) + 'z' for s in shapes)
    orange = COLOURS['ginger']

    # what he hides: all of him above the edge, and his three paws in front of it
    paws = [[spot(*p) for p in shape] for shape in ([(112, 600), (250, 600), (258, 640), (244, 668), (200, 682), (150, 678), (118, 660)],
                                                     [(738, 600), (836, 600), (840, 640), (822, 672), (796, 682), (760, 672), (738, 650)])]
    above = [(x, min(y, EDGE)) for x, y in CAT.shape]
    for shape in (above, *paws, PAW.shape):
        art.solid(None, put(shape))
    x0, y0, x1, y1 = left - 10, ledge - 120, left + width + 20, ledge + 60
    box = f'M{x0} {y0}H{x1}V{y1}H{x0}z'
    below = f'M{x0} {ledge}H{x1}V{y1}H{x0}z'
    gone = [[spot(*p) for p in shape] for shape in OLD]
    art.over(f'<mask id="kulfi-edge" maskUnits="userSpaceOnUse" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"><g stroke="none"><path fill="#fff" d="{box}"/>'
             f'<path fill="#000" d="{below}"/><path fill="#fff" d="{path(paws)}"/><path fill="#000" d="{path(gone)}"/></g></mask>'
             f'<g class="traced" fill="{orange}" stroke="none"><path fill-rule="evenodd" mask="url(#kulfi-edge)" d="{path(CAT.lines)}"/>'
             f'<path fill-rule="evenodd" d="{path(PAW.lines + HAUNCH)}"/></g>')

    points = [p for s in [TAIL.shape, *TAIL.lines] for p in put(s)]
    (u0, u1), (v0, v1) = [(min(c) - 12, max(c) + 12) for c in zip(*points)]
    art.moving('tail', (round(u0), round(v0), round(u1 - u0), round(v1 - v0)),
               f'<g stroke="none"><path class="fur" d="{path([TAIL.shape])}"/><path fill="{orange}" fill-rule="evenodd" d="{path(TAIL.lines)}"/></g>')
