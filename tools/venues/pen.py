"""A small drawing kit for the fine-line venue drawings.

Things are drawn from back to front. A solid shape hides every line already drawn behind it, and the hidden parts
are really cut away, so a finished drawing is nothing but lines and works on any background.
"""
import re
from contextlib import contextmanager
from math import cos, hypot, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
WEIGHTS = ('bold', 'mid', 'fine', 'figure', 'hair')
# The few touches of colour; everything else takes the colour of the words around the drawing.
COLOURS = {'orange': '#e58a35', 'olive': '#858248', 'brick': '#ad444a', 'marigold': '#c27d52', 'ginger': '#e2b27e', 'blue': '#5d7083',
           'redglass': '#c2392f', 'glass': 'currentColor', 'far': 'currentColor'}
FAINTER = {'redglass': .76, 'glass': .76, 'far': .62}   # ...glass: seen through a window; far: in the distance


def curve(pts, close=False, steps=8):
    """Points along a smooth line through `pts`."""
    p = [pts[-1], *pts, pts[0], pts[1]] if close else [pts[0], *pts, pts[-1]]
    out = [p[1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(1, steps + 1):
            t = k / steps
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t
                                   + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out


def flowing(path):
    """Points along an SVG path made of M, L and C."""
    out = []
    for letter, body in re.findall(r'([MLC])([^MLC]*)', path):
        n = list(map(float, re.findall(r'-?[\d.]+', body)))
        pts = list(zip(n[::2], n[1::2]))
        if letter == 'C':
            for k in range(0, len(pts), 3):
                a, (b, c, d) = out[-1], pts[k:k + 3]
                for i in range(1, 15):
                    t = i / 14
                    out.append(tuple((1 - t) ** 3 * a[j] + 3 * t * (1 - t) ** 2 * b[j] + 3 * t * t * (1 - t) * c[j] + t ** 3 * d[j] for j in (0, 1)))
        else:
            out += pts
    return out


def mirrored(path, middle=0):
    """The same path reflected left to right."""
    return re.sub(r'(-?[\d.]+) (-?[\d.]+)', lambda m: f'{2 * middle - float(m[1]):g} {m[2]}', path)


def ring(x, y, rx, ry=None, start=0.0, end=2 * pi, steps=40):
    ry = rx if ry is None else ry
    return [(x + rx * cos(start + (end - start) * k / steps), y + ry * sin(start + (end - start) * k / steps)) for k in range(steps + 1)]


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bow(a, b, c, steps=6):
    """A single curved stroke from a to c, pulled towards b."""
    return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in (0, 1)) for t in (k / steps for k in range(steps + 1))]


def leaf(x, y, angle, length, width, bend=0.0):
    """The outline of a pointed leaf growing from (x, y)."""
    ux, uy = cos(angle), sin(angle)
    tip = (x + ux * length - uy * bend, y + uy * length + ux * bend)

    def side(s):
        return x + ux * length * .45 - uy * (s * width + bend * .35), y + uy * length * .45 + ux * (s * width + bend * .35)
    return bow((x, y), side(1), tip) + bow(tip, side(-1), (x, y))[1:-1]


def foliage(shape, rnd, step=6.5, depth=1.0):
    """Clipped greenery as a simple outline: the shape with a softly leafy edge."""
    around = shape + shape[:1]
    steps = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(around, around[1:])]
    count = 2 * round(sum(steps) / step / 2)
    edge = []
    for k in range(count):
        want, i = sum(steps) * k / count, 0
        while want > steps[i]:
            want, i = want - steps[i], i + 1
        (ax, ay), (bx, by) = around[i], around[i + 1]
        t, d = want / steps[i], steps[i]
        out = depth * (rnd.uniform(2.2, 4.2) if k % 2 else -.6)
        edge.append((ax + (bx - ax) * t + (by - ay) / d * out, ay + (by - ay) * t - (bx - ax) / d * out))
    return curve(edge, close=True, steps=3)[:-1]


def inside(x, y, poly):
    odd = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            odd = not odd
    return odd


def _length(pts):
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _bounds(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def thin(pts, tol=.12):
    """Drop points that make no visible difference."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    size = hypot(x1 - x0, y1 - y0)
    far = [abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / size if size else hypot(x - x0, y - y0) for x, y in pts]
    k = max(range(len(pts)), key=far.__getitem__)
    return [pts[0], pts[-1]] if far[k] < tol else thin(pts[:k + 1], tol)[:-1] + thin(pts[k:], tol)


class Drawing:
    def __init__(self, name, label, view, tolerance=.12, grid=10, scraps=.8):
        """A smaller tolerance and a finer grid (steps per unit) keep tiny things, such as faces, smooth.
        scraps: leftovers of a partly hidden line that are shorter than this are dropped."""
        self.name, self.label, self.view, self.items = name, label, view, []
        self.tolerance, self.grid, self.scraps, self.inked = tolerance, grid, scraps, []
        self.colour, self.topped = None, []

    @contextmanager
    def coloured(self, colour):
        """Lines drawn inside `with art.coloured('orange'):` are that colour."""
        self.colour = colour
        yield
        self.colour = None

    def over(self, svg):
        """Ready-made artwork on top of all the lines."""
        self.topped.append(svg)

    def moving(self, name, view, svg):
        """A part that moves -> venues/<drawing>-<name>.svg, a picture of its own laid over this one, so that only it is redrawn."""
        (x, y, w, h), (X, Y, W, H) = view, self.view
        place = f'left:{(x - X) / W:.3%};top:{(y - Y) / H:.3%};width:{w / W:.3%}'
        (ROOT / 'venues' / f'{self.name}-{name}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" class="{name}" style="{place}" viewBox="{x} {y} {w} {h}" aria-hidden="true" '
            f'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">{svg}</svg>\n')

    def stroke(self, weight, *lines):
        self.items += [(weight, list(pts), None, self.colour) for pts in lines]

    def solid(self, weight, *shapes):
        """A closed outline that hides what is behind it. Weight None hides without drawing an outline."""
        self.items += [(weight, list(pts) + [pts[0]], list(pts), self.colour) for pts in shapes]

    def dot(self, *spots):
        self.items += [('dot', [(x, y)], r, None) for x, y, r in spots]

    def ink(self, path, x, y, size, name):
        """Ready-made solid pen strokes. They hide nothing, and nothing drawn later may overlap them."""
        self.inked.append(f'<path class="{name}" transform="translate({x:g} {y:g}) scale({size:g})" d="{path}"/>')

    def _visible(self, pts, covers):
        runs, run = [], []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            lo_x, hi_x, lo_y, hi_y = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
            near = [poly for poly, (a, b, c, d) in covers if a <= hi_x and c >= lo_x and b <= hi_y and d >= lo_y]
            cuts = {0.0, 1.0}
            for poly in near:
                for (px, py), (qx, qy) in zip(poly, poly[1:] + poly[:1]):
                    den = (x1 - x0) * (qy - py) - (y1 - y0) * (qx - px)
                    if den:
                        t = ((px - x0) * (qy - py) - (py - y0) * (qx - px)) / den
                        s = ((px - x0) * (y1 - y0) - (py - y0) * (x1 - x0)) / den
                        if 0 < t < 1 and 0 <= s <= 1:
                            cuts.add(t)
            cuts = sorted(cuts)
            for t0, t1 in zip(cuts, cuts[1:]):
                m = (t0 + t1) / 2
                a, b = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (t0, t1)]
                if any(inside(x0 + (x1 - x0) * m, y0 + (y1 - y0) * m, poly) for poly in near):
                    if run:
                        runs.append(run)
                    run = []
                else:
                    run = run + [b] if run else [a, b]
        return runs + [run] if run else runs

    def save(self):
        paths, covers = {(w, c): [] for c in (None, *COLOURS) for w in WEIGHTS}, []
        dots = []
        for weight, pts, extra, colour in reversed(self.items):
            if weight == 'dot':
                (x, y), r = pts[0], extra
                if not any(inside(x, y, poly) for poly, _ in covers):
                    dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}"/>')
                continue
            tiny = weight in ('figure', 'hair')
            if weight:
                whole = min(self.scraps, .8 * _length(pts))
                for run in self._visible(pts, covers):
                    if _length(run) > (.1 if colour == 'marigold' else max(.8, whole)):   # petals this small need every scrap
                        paths[weight, colour].append(self._path(thin(run, min(.04, self.tolerance) if tiny else self.tolerance), 100 if tiny else self.grid))
            if extra:
                covers.append((extra, _bounds(extra)))
        x, y, w, h = self.view
        art = ''.join(f'<path class="{f"{w} {c}" if c else w}"{f' stroke="{COLOURS[c]}"' if c else ''}{f' stroke-opacity="{FAINTER[c]}"' if c in FAINTER else ''} d="{"".join(reversed(v))}"/>' for (w, c), v in paths.items() if v)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="venue-art" viewBox="{x} {y} {w} {h}" role="img" aria-label="{self.label}" '
               'fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">'
               f'{art}<g class="dots" fill="currentColor" stroke="none">{"".join(dots + self.inked)}</g>{"".join(self.topped)}</svg>\n')
        for weight, width in (('bold', '1.9'), ('fine', '.8'), ('figure', '.8'), ('hair', '.5')):
            svg = re.sub(rf'class="{weight}( \w+)?"', rf'\g<0> stroke-width="{width}"', svg)
        out = ROOT / 'venues' / f'{self.name}.svg'
        out.parent.mkdir(exist_ok=True)
        out.write_text(svg)
        print(out.relative_to(ROOT), len(svg) // 1024, 'KB')

    @staticmethod
    def _path(pts, grid):
        q = [(round(x * grid), round(y * grid)) for x, y in pts]

        def f(v):
            return f'{v / grid:g}'
        d = f'M{f(q[0][0])} {f(q[0][1])}l'
        d += ' '.join(f'{f(b[0] - a[0])} {f(b[1] - a[1])}' for a, b in zip(q, q[1:]))
        return d.replace(' -', '-')
