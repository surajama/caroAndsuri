"""Ralphie, standing on the lawn at Pitamo and smiling, and her ball. Caroline chose the drawing of her;
trace.py turned it into ralphie.json: facing right, without a tail, about 1090 x 1400 with her front paw at y 1735."""
from math import hypot

from pen import bow
from trace import Traced

DOG = Traced('ralphie', (758, 1735))
EYES = ((1103, 568, 24.5, 25.5, 1094, 558), (912, 594.5, 28, 26.5, 911, 581))   # inside each eye's outline: middle, half width and height, and the glint


def smaller_head(size):
    """Shrinks her head towards her chin, and lets the change fade out through the fur of her neck."""
    def move(point):
        x, y = point
        far = hypot((x - 1000) / 370, (y - 590) / 320)
        fade = min(1, max(0, (1.65 - far) / .65))
        by = 1 - (1 - size) * fade * fade * (3 - 2 * fade)
        return 1000 + (x - 1000) * by, 860 + (y - 860) * by
    return move


def ralphie(art, x, foot, height, head=1):
    """x: the middle of her body; foot: where her front paw stands."""
    k = height / 1400
    DOG.reshape = smaller_head(head) if head != 1 else None
    put = lambda points: DOG.put(points, x, foot, k)
    DOG.draw(art, x, foot, k)
    # pale lines on a dark page would give her white pupils: there, her eyes are dark with a glint instead (.eyes in site.css)
    for a, b, rx, ry, gx, gy in EYES:
        [(ex, ey), (px, py)] = put([(a, b), (gx, gy)])
        art.over(f'<g class="eyes" stroke="none"><ellipse cx="{ex:.2f}" cy="{ey:.2f}" rx="{rx * k * head:.2f}" ry="{ry * k * head:.2f}" fill="#2d2011"/><circle cx="{px:.2f}" cy="{py:.2f}" r="{8 * k * head:.2f}" fill="currentColor"/></g>')


def ball(art, x, foot, r):
    """Her orange ball, on a layer of its own: it rolls in from the right when it is scrolled onto (.ball in site.css and site.js)."""
    y = foot - r
    path = lambda points: 'M' + ' '.join(f'{a:.2f} {b:.2f}' for a, b in points)
    bands = (bow((-r * .93, -r * .36), (r * .1, r * .28), (r * .8, -r * .6)), bow((-r * .8, r * .6), (r * .3, r * .9), (r * .98, -r * .1)))
    art.moving('ball', (x - r - 2, y - r - 2, 2 * r + 4, 2 * r + 4), (
        f'<g transform="translate({x} {y})"><g class="roll"><g class="hop"><g class="spin"><circle class="mid" r="{r}"/>'
        + ''.join(f'<path class="fine" d="{path(b)}"/>' for b in bands) + '</g></g></g></g>'))
