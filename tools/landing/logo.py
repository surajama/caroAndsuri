"""Draws the wedding logo from the C and S of the font Zaslia, and puts it everywhere the website needs it.

Usage (from the repo root):  python3 tools/landing/logo.py
then raise the number in 'invite-art.js?v=' and 'logo.svg?v=' (template.html, invitation.html) so phones don't reuse the old artwork,
and rebuild what embeds it:  tools/landing/build.py, tools/venues/pitamo.py, tools/site/build.py

The two letters stand upright, one on top of the other, and share one line along the top and one along the bottom. That pair is
repeated five times. Every curve is an exact piece of the font's C or S; a thin line of the same colour thickens them slightly.
Writes geom.json and letters.json (landing page), LOGO in invite-art.js (invitation), and logo.svg: a bolder drawing for small
sizes (menu, back button, browser tab, the hacienda's wall). The earlier hand-traced logo is in tools/logo-ideas/original-logo.
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

# The complete letters, exactly as in Zaslia (font units, y pointing down).
C_WHOLE = 'M349 95 L345 95 C128 95 20 -103 20 -301 C20 -500 129 -698 346 -698 L349 -698 C489 -698 583 -616 633 -505 L535 -322 L532 -324 C561 -395 577 -452 577 -499 C577 -525 572 -548 562 -568 C514 -641 443 -690 347 -690 C157 -690 62 -496 62 -302 C62 -108 157 86 347 86 C467 86 567 18 612 -78 L623 -78 C571 23 480 95 349 95 Z'
S_WHOLE = 'M291 95 C141 95 52 -2 20 -104 L100 -253 L103 -251 C87 -214 80 -175 80 -138 C80 -19 156 86 293 86 C397 86 490 4 490 -92 C490 -136 471 -183 424 -227 C328 -318 167 -364 117 -465 C106 -487 99 -510 99 -536 C99 -548 100 -559 103 -572 C121 -654 193 -696 273 -698 C373 -698 426 -644 462 -563 L382 -414 L379 -416 C401 -469 410 -507 410 -538 C410 -567 403 -590 391 -615 C367 -664 325 -690 271 -690 C195 -690 124 -629 124 -551 C124 -533 128 -515 137 -497 C184 -399 358 -353 457 -254 C507 -204 528 -153 528 -106 C528 6 411 95 291 95 Z'
# The S without the parts the C draws for it (top right tip, lower left).
S_SHARED = 'M273 -698 C193 -696 121 -654 103 -572 C100 -559 99 -548 99 -536 C99 -510 106 -487 117 -465 C167 -364 328 -318 424 -227 C471 -183 490 -136 490 -92 C490 4 397 86 293 86 L291 95 C411 95 528 6 528 -106 C528 -153 507 -204 457 -254 C358 -353 184 -399 137 -497 C128 -515 124 -533 124 -551 C124 -629 195 -690 271 -690 Z'

# Same height and place as the original letters: tops at y = -435.7, the C centred on x = -20, the S moved 57 units along.
K = 414.6 / 794
def place(dx):
    return lambda x, y: (-20 + (x + dx - 326.5) * K, -435.7 + (y + 698) * K)
C_AT, S_AT = place(0), place(57)

def placed(d, at):
    return re.sub(r'(-?[\d.]+) (-?[\d.]+)', lambda m: '%.2f %.2f' % at(float(m[1]), float(m[2])), d)

# ---- The break in each C, just outside the neighbouring S ----
def split(b, t):
    ab = [b]
    while len(ab[-1]) > 1:
        p = ab[-1]
        ab.append([tuple(a + (c - a) * t for a, c in zip(p[i], p[i + 1])) for i in range(len(p) - 1)])
    return [r[0] for r in ab], [r[-1] for r in ab][::-1]

def point(b, t):
    return split(b, t)[0][-1]

def polygon(d):
    pts, tokens = [], re.findall(r'([MLC])([^MLCZ]*)', d)
    for cmd, args in tokens:
        n = [float(v) for v in args.split()]
        p = list(zip(n[::2], n[1::2]))
        if cmd == 'C':
            pts += [point([pts[-1], *p], i / 40) for i in range(1, 41)]
        else:
            pts += p
    return pts

def inside(p, poly):
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit

turn = math.radians(-72)
neighbour = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn))
             for x, y in polygon(placed(S_SHARED, S_AT))]
outer = [C_AT(*p) for p in [(20, -301), (20, -103), (128, 95), (345, 95)]]    # the C's left side, going down
inner = [C_AT(*p) for p in [(62, -302), (62, -108), (157, 86), (347, 86)]]

def crossing(b):
    """Where the edge enters and leaves the neighbouring S."""
    ts = [i / 4000 for i in range(4001)]
    first = next(t for t in ts if inside(point(b, t), neighbour))
    return first, next(t for t in ts if t > first and not inside(point(b, t), neighbour))

(o1, o2), (i1, i2) = crossing(outer), crossing(inner)
po, pi = point(outer, o1), point(inner, i1)
nx, ny = pi[1] - po[1], -(pi[0] - po[0])            # across the S's edge...
size = math.hypot(nx, ny) * (-1 if ny > 0 else 1)   # ...pointing up, away from it

def cut(b, gap):
    away = lambda p: ((p[0] - po[0]) * nx + (p[1] - po[1]) * ny) / size
    return next(i / 4000 for i in range(4001) if away(point(b, i / 4000)) < gap)

xy = lambda p: '%.2f %.2f' % p
curve = lambda b: 'C' + ' '.join(xy(p) for p in b[1:])
f = lambda d: placed(d, C_AT)

def broken_c(gap):
    """The C, stopping `gap` units short of the neighbouring S and carrying on from beneath it."""
    up_o, up_i = split(outer, cut(outer, gap))[0], split(inner, cut(inner, gap))[0]
    low_o, low_i = split(outer, (o1 + o2) / 2)[1], split(inner, (i1 + i2) / 2)[1]
    upper = ('M' + xy(up_o[-1]) + curve(up_o[::-1])
             + f('C20 -500 129 -698 346 -698 L349 -698 C489 -698 583 -616 633 -505 L535 -322 L532 -324 C561 -395 577 -452 577 -499 C577 -525 572 -548 562 -568 C514 -641 443 -690 347 -690 C157 -690 62 -496 62 -302')
             + curve(up_i) + 'Z')
    return upper + 'M' + xy(low_o[0]) + curve(low_o) + f('L349 95 L349 86 L347 86') + curve(low_i[::-1]) + 'Z'

C_SHARED = f('M349 95 L345 95 C128 95 20 -103 20 -301 C20 -500 129 -698 346 -698 L349 -698 C489 -698 583 -616 633 -505 L535 -322 L532 -324 C561 -395 577 -452 577 -499 C577 -525 572 -548 562 -568 C514 -641 443 -690 347 -690 C157 -690 62 -496 62 -302 C62 -108 157 86 347 86 L349 86 Z')
S_DONE = placed(S_SHARED, S_AT)
C_BROKEN = broken_c(17)

# ---- The landing page ----
geom = json.loads((HERE / 'geom.json').read_text())
geom.update(unitCenter=[-20, -228.4], cSolid=C_BROKEN, cFill=C_SHARED, sSolid=S_DONE, sFill='')
(HERE / 'geom.json').write_text(json.dumps(geom, indent=1))
(HERE / 'letters.json').write_text(json.dumps({
    'c': [C_SHARED, placed(C_WHOLE, C_AT)], 's': [S_DONE, placed(S_WHOLE, S_AT)],
    'cCenter': [-20, -228.4], 'sCenter': [round(S_AT(274, 0)[0], 2), -228.4]}, indent=1))

# ---- The invitation ----
art = ROOT / 'invite-art.js'
text = art.read_text()
i = text.index('const LOGO = {')
new = re.sub(r"\bc: '[^']*'", lambda m: f"c: '{C_BROKEN}'", text[i:], count=1)
new = re.sub(r"\bs: '[^']*'", lambda m: f"s: '{S_DONE}'", new, count=1)
art.write_text(text[:i] + new)

# ---- logo.svg, thickened for small sizes, with wider breaks so they stay open ----
BOLD = 10
def flat(d):
    """The same shape as short straight lines: tools/venues/pitamo.py reads it point by point."""
    return ''.join('M' + 'L'.join('%.1f %.1f' % p for p in polygon('M' + part)) + 'Z' for part in d.split('M')[1:])

(ROOT / 'logo.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -500 1000 1000"><defs><g id="p"><path d="{flat(broken_c(17 + BOLD))}"/><path d="{flat(S_DONE)}"/></g></defs>'
    f'<path d="{geom["outline"]}" fill="#937c91" stroke="#937c91" stroke-width="22" stroke-linejoin="round"/>'
    f'<g fill="#491b12" stroke="#491b12" stroke-width="{BOLD}" stroke-linejoin="round">'
    + ''.join(f'<use href="#p" transform="rotate({a})"/>' for a in range(0, 360, 72)) + '</g></svg>')
print('geom.json, letters.json, invite-art.js, logo.svg')
