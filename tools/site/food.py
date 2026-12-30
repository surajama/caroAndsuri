"""Fine-line drawings for the choices on Saturday's menu, in the same 48 x 48 frame and line weight as the other icons.
Each one is a few smooth lines. To look at them all, large: python3 tools/site/food.py > /tmp/food.html"""
from math import cos, radians, sin


def at(cx, cy, r, degrees):
    return cx + r * cos(radians(degrees)), cy + r * sin(radians(degrees))


def p(point):
    return f'{point[0]:.2f} {point[1]:.2f}'


def scallop():
    """An open fan: ribs meeting at the hinge, a scalloped edge, and the two small ears."""
    hinge, lobes, first, last = (24, 40), 7, -157, -23
    step = (last - first) / lobes
    reach = lambda a: 20.5 + 11 * sin(radians((a - first) / (last - first) * 180))   # tallest in the middle
    edge = [at(*hinge, reach(first + step * i), first + step * i) for i in range(lobes + 1)]
    outline = f'M18.8 37.6Q9 36.500 {p(edge[0])}' + ''.join(f'A4.3 4.3 0 0 1 {p(e)}' for e in edge[1:]) + 'Q39 36.500 29.200 37.600'
    ribs = ''.join(f'M{p(at(*hinge, 7.5, first + step * i))}L{p(at(*hinge, reach(first + step * i) - 3.2, first + step * i))}' for i in range(1, lobes))
    return f'<path d="{outline}"/><path d="M18.800 37.600L14.800 38.600 16.200 42.800Q24 44.300 31.800 42.800L33.200 38.600 29.200 37.600Q24 35.800 18.800 37.600z"/><path d="{ribs}"/>'


def lamb():
    """Standing in profile, with a cloud of wool."""
    wool = [(16.6, 17.2), (21, 13.8), (26.6, 13), (32.4, 13.8), (37.4, 17), (40.2, 22), (39, 27.6), (34.6, 31.2), (29, 32.4), (23.2, 32.2), (18, 29.8), (15.2, 25)]
    d = f'M{p(wool[0])}' + ''.join(f'A3.4 3.4 0 0 1 {p(w)}' for w in wool[1:])
    return (f'<path d="{d}"/>'
            '<path d="M16.600 17.200C15 14 11.800 13.300 9.800 15.200 7.600 17.300 5.600 20 4.700 22.300 4 24.400 5.300 25.700 7.300 25.700 10.200 25.700 13 25.500 15.200 25"/>'
            '<path d="M13.600 17.900C16.200 16.600 19.200 17.500 20.600 20.200 17.800 21.700 14.700 20.900 13.600 17.900z"/>'
            '<path d="M20.200 34V42h3.200V34.800M32 34.500V42h3.200V32.600M27 35v4.800M38.400 30.400v8"/><circle class="dot" cx="9.800" cy="19.600" r=".9"/>')


def tortelloni():
    """One plump parcel, folded to a peak with its two ends wrapped in front, and a small aubergine."""
    parcel = ('<path d="M9 25C12 14 18 8.500 24 5 30 8.500 36 14 39 25M14.200 22.800C16.700 15.800 20 12.500 24 10 28 12.500 31.300 15.800 33.800 22.800M9 25Q24 17.500 39 25"/>'
              '<path d="M9 25C2.500 28.500 3 38 10.500 40.500 18 43 26 40 31 34.500 27 30.500 21 30.500 17 34M39 25C45.500 28.500 45 38 37.500 40.500 32.500 42.200 27 41.500 22.700 39.800"/>')
    aubergine = ('<path d="M12.800 10.200C8 10.500 3 15 2.800 21.500 2.600 27 6 30.500 10 29.500 15.500 28 15 21.500 18.600 16.200"/>'
                 '<path d="M12.800 10.200C14 11.200 14.200 12.300 13.900 13.700 15.500 13.500 16.500 14 17 15.300 17.500 15.900 18 16.200 18.600 16.200 19.800 13.500 19 10.500 17.200 9.200 15.800 8.500 14 8.800 12.800 10.200zM17.200 9.200Q18.200 7 20.600 5.800"/>')
    k = 0.7
    return f'{aubergine}<g transform="translate({47.2 - 44 * k:.2f} {46.2 - 42 * k:.2f}) scale({k})" stroke-width="{1.15 / k:.2f}">{parcel}</g>'


FOOD = {
    'scallops': scallop(),
    'pumpkin': '<path d="M24 16.500C18.500 16.500 16.500 22 16.500 28.500S18.500 40.500 24 40.500 31.500 35 31.500 28.500 29.500 16.500 24 16.500z"/>'
               '<path d="M20.500 17.800C15.500 14.500 5 17.500 5 28.500S14.500 42 20.500 39.200M27.500 17.800C32.500 14.500 43 17.500 43 28.500S33.500 42 27.500 39.200"/>'
               '<path d="M14.800 17.200C10.800 21 10.300 35 14.800 39.800M33.200 17.200C37.200 21 37.700 35 33.200 39.800"/>'
               '<path d="M22.300 16.500C22.800 12.500 21.500 9.500 19 7.500L22.500 5.500C25.500 8.500 26.300 12.500 25.900 16.500"/>'
               '<path d="M26 12.500C29 8.500 33 8 34.500 10.500S32 14.500 31.500 12 35.500 8.500 39 10.500"/>',
    'lamb': lamb(),
    'turbot': '<path d="M4 25C9 20 14.500 11.500 24 11.500S35.500 20 38 24.200C35.500 29 33 38.500 24 38.500S9 30 4 25z"/>'
              '<path d="M10.500 17.800Q14 7 24.500 6.500 34.500 8 36 20.200M10.500 31.800Q14 42.500 24.500 43.500 34.500 42 36 28.800"/>'
              '<path d="M38 24.200Q41 20.500 45 18.500 43.500 24.500 45 30.500 41 28.500 38 24.200"/>'
              '<path d="M14.800 17.500Q19 24.500 14.800 32M19 25Q28 21.500 38 24.200"/>'
              '<circle cx="11.800" cy="21.300" r="1.300"/><circle class="dot" cx="10.500" cy="25.300" r=".9"/>',
    'tortelloni': tortelloni(),
    'strawberry': '<path d="M12 14.800C9.400 16.300 8.300 19.200 8.500 22.500 9 31.500 17.500 40.500 24 43.500 30.500 40.500 39 31.500 39.500 22.500 39.700 19.200 38.600 16.300 36 14.800"/>'
                  '<path d="M24 11.500C19.500 10.300 15 11.300 12 14.800 14 16.800 16.500 17.300 19 16.700 18 18.800 18 20.600 18.800 22.400 21 21.300 22.500 19.600 23 17.500H25C25.500 19.600 27 21.300 29.200 22.400 30 20.600 30 18.800 29 16.700 31.500 17.300 34 16.800 36 14.800 33 11.300 28.500 10.300 24 11.500zM24 11.500Q23.800 7.500 26.500 4.500"/>'
                  '<path d="M14.200 23.500v1.800M24 25.500v1.800M33.800 23.500v1.800M18.800 29.500v1.800M29.200 29.500v1.800M24 35v1.800"/>',
    'chocolate': '<g transform="rotate(14 24 24)"><path d="M13 21.800V5.500H35V21.800M13 14H35M20.300 5.500V23M27.700 5.500V23"/>'
                 '<path d="M10.500 24L13.300 21.500 16 24 18.700 21.500 21.300 24 24 21.500 26.700 24 29.300 21.500 32 24 34.700 21.500 37.500 24V43H10.500zM10.500 37.500h27"/></g>',
}

if __name__ == '__main__':
    print('<body style="margin:0;background:#2d2011;color:#d7cfbe;font:16px sans-serif"><style>svg{fill:none;stroke:currentColor;stroke-width:1.15;stroke-linecap:round;stroke-linejoin:round}.dot{fill:currentColor;stroke:none}</style>')
    for size in (230, 52):
        print('<div style="display:flex;flex-wrap:wrap;gap:20px;padding:20px">' + ''.join(
            f'<div><svg width="{size}" height="{size}" viewBox="0 0 48 48">{art}</svg><br>{name}</div>' for name, art in FOOD.items()) + '</div>')
