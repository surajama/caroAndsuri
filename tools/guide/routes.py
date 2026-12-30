"""Finds the walks between places along the streets in sevilla.json, and where to write the streets' names beside them, for the walking
routes on the Guide page. street-names.json holds the named streets of the centre (map data © OpenStreetMap contributors, Open Database
Licence), in the same steps as sevilla.json."""
import heapq
import json
from functools import lru_cache
from math import atan2, ceil, cos, degrees, hypot, radians
from pathlib import Path

from map import NORTH, SOUTH, WEST

HERE = Path(__file__).resolve().parent
EAST_M, NORTH_M = 1.1132 * cos(radians((NORTH + SOUTH) / 2)), 1.1132     # metres in one step of 0.00001 degrees
STEP = 6
PACE = 75                                                               # metres a minute: an easy stroll


@lru_cache
def streets():
    """Points along every street, at most STEP metres apart, in metres from the map's south-west corner, each with its neighbours."""
    near = {}
    for lines in json.loads((HERE / 'sevilla.json').read_text())['streets']:
        for line in lines:
            points = [(x * EAST_M, y * NORTH_M) for x, y in line]
            for a, b in zip(points, points[1:]):       # in short steps, so a side street can join part-way along
                steps = ceil(hypot(a[0] - b[0], a[1] - b[1]) / STEP) or 1
                along = [a] + [(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps) for k in range(1, steps)] + [b]
                for p, q in zip(along, along[1:]):
                    near.setdefault(p, set()).add(q)
                    near.setdefault(q, set()).add(p)
    # streets that stop within a few steps of one another meet, even where the map leaves a gap (a small square, say)
    cells = {}
    for p in near:
        cells.setdefault((int(p[0] // 8), int(p[1] // 8)), []).append(p)
    for p in list(near):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for q in cells.get((int(p[0] // 8) + i, int(p[1] // 8) + j), ()):
                    if p != q and hypot(p[0] - q[0], p[1] - q[1]) < 8:
                        near[p].add(q)
    return near


def metres(lat, lon):
    return (lon - WEST) * 1e5 * EAST_M, (lat - SOUTH) * 1e5 * NORTH_M


def leg(start, end):
    """The shortest way from one place to the next: its points and its length."""
    near, a, b = streets(), metres(*start), metres(*end)
    far = lambda p, q: hypot(p[0] - q[0], p[1] - q[1])
    ends = {p: far(p, b) for p in near if far(p, b) < 45}
    queue = [(far(a, p) * 1.6, p, None) for p in near if far(a, p) < 45]
    heapq.heapify(queue)
    came, best = {}, (far(a, b) * 1.6 if far(a, b) < 45 else 1e9, None)
    while queue:
        d, p, before = heapq.heappop(queue)
        if p in came:
            continue
        if d > best[0]:
            break
        came[p] = before
        if p in ends and d + ends[p] * 1.6 < best[0]:
            best = d + ends[p] * 1.6, p
        for q in near[p]:
            if q not in came:
                heapq.heappush(queue, (d + far(p, q), q, p))
    if best[0] > 1e8:
        raise SystemExit(f'No way found between {start} and {end}')
    path, p = [b], best[1]
    while p:
        path.append(p)
        p = came[p]
    return [a] + path[::-1], best[0]


def walk(places):
    """The whole walk: one list of points per leg, and each leg's length in metres."""
    return zip(*(leg(p, q) for p, q in zip(places, places[1:])))


@lru_cache
def named():
    """Every named street, as lines of points at most STEP metres apart."""
    out = {}
    for name, lines in json.loads((HERE / 'street-names.json').read_text()).items():
        out[name] = [spread([(x * EAST_M, y * NORTH_M) for x, y in line]) for line in lines]
    return out


def spread(points):
    out = points[:1]
    for a, b in zip(points, points[1:]):
        steps = ceil(hypot(a[0] - b[0], a[1] - b[1]) / STEP) or 1
        out += [(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps) for k in range(1, steps + 1)]
    return out


def street_labels(way, size):
    """The names to write around a walk whose map is `size` metres across: (name, on the walk?, places), the most useful first.
    Each place is (x, y, angle), the straightest stretches first; the page picks the first with room for the name."""
    way = spread(way)
    cells = {}
    for name, lines in named().items():
        for line in lines:
            for p in line:
                cells.setdefault((int(p[0] // 12), int(p[1] // 12)), []).append((p, name))

    def street(p):
        near = [(hypot(p[0] - q[0], p[1] - q[1]), name) for i in (-1, 0, 1) for j in (-1, 0, 1)
                for q, name in cells.get((int(p[0] // 12) + i, int(p[1] // 12) + j), ())]
        return min(near)[1] if near and min(near)[0] < 9 else None

    walked = {}                                         # each street on the walk, with the stretches walked
    for p in way:
        name = street(p)
        if name:
            lines = walked.setdefault(name, [])
            if lines and hypot(lines[-1][-1][0] - p[0], lines[-1][-1][1] - p[1]) < 2.5 * STEP:
                lines[-1].append(p)
            else:
                lines.append([p])

    drawn = {(int(x // STEP), int(y // STEP)) for x, y in streets()}
    on_map = lambda p: any((int(p[0] // STEP) + i, int(p[1] // STEP) + j) in drawn for i in (-1, 0, 1) for j in (-1, 0, 1))
    xs, ys = zip(*way)
    middle = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

    def places(name, lines, most=7, gap=0.8):
        half = len(name) * 7.2 * size / 560 / 2          # about half as long as the name will be, in metres
        found = []
        for line in lines:
            reach = max(1, round(half / STEP))
            for k in range(len(line)):
                a, b, p = line[max(0, k - reach)], line[min(len(line) - 1, k + reach)], line[k]
                if a == b or not on_map(p):
                    continue
                run = hypot(b[0] - a[0], b[1] - a[1])
                bend = max(abs((b[0] - a[0]) * (a[1] - q[1]) - (a[0] - q[0]) * (b[1] - a[1])) / run for q in line[max(0, k - reach):k + reach + 1])
                angle = -degrees(atan2(b[1] - a[1], b[0] - a[0]))
                angle -= 180 * round(angle / 180)        # never upside down
                found.append((bend + max(0, 2 * half - run) * 0.35, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, angle))
        chosen = []
        for cost, x, y, angle in sorted(found):
            if len(chosen) < most and all(hypot(x - c[0], y - c[1]) > half * gap for c in chosen):
                chosen.append((x, y, angle))
        return chosen

    length = lambda lines: sum(len(line) for line in lines)
    out = [(name, True, places(name, lines, 16, 0.3)) for name, lines in sorted(walked.items(), key=lambda s: -length(s[1])) if length(lines) > 2]
    around = {}
    for name, lines in named().items():
        near = [[p for p in line if abs(p[0] - middle[0]) < size * 0.8 and abs(p[1] - middle[1]) < size * 0.62] for line in lines]
        if name not in walked and length(near) * STEP > size * 0.09:
            around[name] = [line for line in near if len(line) > 1]
    out += [(name, False, places(name, lines)) for name, lines in sorted(around.items(), key=lambda s: -length(s[1]))[:26]]
    return [label for label in out if label[2]]
