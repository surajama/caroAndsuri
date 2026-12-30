"""Draws maps/sevilla.svg, the fine-line street map on the Guide page.

    python3 tools/guide/map.py

sevilla.json holds the streets and river (map data © OpenStreetMap contributors, Open Database Licence), as steps of
0.00001 degrees east and north of (WEST, SOUTH). The page must keep its credit line.
"""
import json
import sys
from math import cos, hypot, radians
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / 'venues'))
from pen import Drawing, thin

WEST, SOUTH, EAST, NORTH = -6.0255, 37.367, -5.963, 37.4125
PER_KM = 300                                     # drawing units per kilometre
Y = 111.32 * PER_KM                              # units per degree north
X = Y * cos(radians((NORTH + SOUTH) / 2))        # units per degree east
WIDTH, HEIGHT = (EAST - WEST) * X, (NORTH - SOUTH) * Y
KM_WIDE = WIDTH / PER_KM
INK, RIVER = '#2d2011', '#8494a1'
WEIGHTS = ((2.1, .9), (1.05, .8), (.55, .72))    # width and strength of main roads, avenues, lanes


def place(lat, lon):
    """Where a place falls on the map, as percentages across and down."""
    return (lon - WEST) * X / WIDTH * 100, (NORTH - lat) * Y / HEIGHT * 100


def build():
    data = json.loads((HERE / 'sevilla.json').read_text())

    def on_map(line):
        return [(x * 1e-5 * X, HEIGHT - y * 1e-5 * Y) for x, y in line]

    def seen(line):
        return any(-20 < x < WIDTH + 20 and -20 < y < HEIGHT + 20 for x, y in line)

    lake, a, east_bank, canal, b, c = data['water']
    rivers = [on_map(r) for r in (lake, canal, a + b[1:] + c[1:] + east_bank)]
    water = ''.join(Drawing._path(thin(r[:len(r) // 2], .3)[:-1] + thin(r[len(r) // 2 - 1:], .3), 10) + 'z' for r in rivers)
    art = f'<path d="{water}" fill="{RIVER}"/>'
    for (width, strength), lines in reversed(list(zip(WEIGHTS, data['streets']))):
        lines = [thin(p, .35) for p in map(on_map, lines) if seen(p)]
        lines = [p for p in lines if sum(hypot(q[0] - r[0], q[1] - r[1]) for q, r in zip(p, p[1:])) > 5]
        art += f'<path d="{"".join(Drawing._path(p, 10) for p in lines)}" stroke="{INK}" stroke-width="{width}" stroke-opacity="{strength}"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH:.0f} {HEIGHT:.0f}" fill="none" '
           f'stroke-linecap="round" stroke-linejoin="round">{art}</svg>\n')
    out = ROOT / 'maps' / 'sevilla.svg'
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg)
    print(out.relative_to(ROOT), len(svg) // 1024, 'KB', f'{WIDTH:.0f} x {HEIGHT:.0f}')


def around(lat, lon, km):
    """The roads within `km` of a place, as one path in a circle of radius 100."""
    roads, scale = json.loads((HERE / 'pitamo.json').read_text()), 100 / km
    kx, ky = scale * 111.32 * cos(radians(lat)), scale * 111.32
    lines = ([((x * 1e-5 + WEST - lon) * kx, (lat - SOUTH - y * 1e-5) * ky) for x, y in road] for road in roads)
    return ''.join(Drawing._path(thin(p, .5), 10) for p in lines if any(hypot(*q) < 110 for q in p))


if __name__ == '__main__':
    build()
