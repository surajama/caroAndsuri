"""Caroline, Suraj and Ekta (his sister, who is marrying them) as a few smooth lines, in the same style as Kulfi, to stand in the venue drawings.

Each figure has its feet at (0, 0) and is about 200 units tall, then scaled into place. Caroline's gown is made up on
purpose: it is not her real dress.
"""
from math import cos, hypot, pi, radians, sin

from pen import flowing, mirrored, ring


class Placed:
    """Draws in a figure's own measurements: feet at (x, y), `size` of the drawing's units to one of the figure's."""
    def __init__(self, art, x, y, size, tilt=0):
        self.art, self.x, self.y, self.size, self.tilt = art, x, y, size, radians(tilt)

    def head(self, y, size, tilt):
        """A place for a head centred on (0, 0), at height y on the figure."""
        return Placed(self.art, self.x, self.y + y * self.size, self.size * size, tilt)

    def to(self, pts):
        c, s = cos(self.tilt), sin(self.tilt)
        pts = flowing(pts) if isinstance(pts, str) else pts
        return [(self.x + (a * c - b * s) * self.size, self.y + (a * s + b * c) * self.size) for a, b in pts]

    def solid(self, weight, *shapes):
        self.art.solid(weight, *[self.to(s) for s in shapes])

    def stroke(self, weight, *lines):
        self.art.stroke(weight, *[self.to(s) for s in lines])

    def both(self, weight, *paths):
        """Each path, and its reflection."""
        self.stroke(weight, *paths, *[mirrored(p) for p in paths])


def curly(spots, bulge=1.0):
    """A curly edge: a rounded bump between each spot and the next, bulging to the left of the way they run."""
    out = []
    for (ax, ay), (bx, by) in zip(spots, spots[1:]):
        mx, my, half = (ax + bx) / 2, (ay + by) / 2, hypot(bx - ax, by - ay) / 2
        ux, uy = (ax - mx) / half, (ay - my) / half
        out += [(mx + half * (ux * cos(a) - uy * sin(a) * bulge), my + half * (uy * cos(a) + ux * sin(a) * bulge)) for a in (pi * k / 12 for k in range(13))]
    return out


def suraj(art, x, y, size):
    """Black tie, one hand in his pocket and a glass raised towards the middle of the drawing."""
    p = Placed(art, x, y, size)
    shoe = 'M-13 -6 C-18 -4 -18.5 0 -14.5 0 L-3 0 L-2.4 -6'
    p.solid('mid', shoe, mirrored(shoe))
    p.solid('mid', 'M-15 -98 C-15.6 -62 -14.4 -30 -13.6 -5 L-2.2 -5 C-1.8 -34 -.8 -58 0 -76 C.8 -58 1.8 -34 2.2 -5 L13.6 -5 C14.4 -30 15.6 -62 15 -98')
    # the raised arm, then the jacket over it
    p.solid('fine', 'M28.6 -172 C28.4 -164 30 -159.4 33.6 -159.2 C37.2 -159.4 38.8 -164 38.6 -172')
    p.stroke('fine', 'M33.6 -159 L33.4 -147', 'M29 -167.6 C32 -166.4 35.4 -166.4 38.4 -167.6')
    p.solid('mid', 'M17 -152 C24 -149 26.6 -139 28 -127.6 C28.6 -133 28.8 -139 29.6 -145 C29.6 -150.6 36.8 -150.8 37 -145 C37 -132 35.4 -117 31 -113.4 C24.6 -110 20 -121 16 -132')
    p.stroke('fine', 'M29.4 -141.4 C31.8 -140.4 34.4 -140.4 36.8 -141.2')
    p.solid('mid', 'M-7 -160 C-12 -156 -20 -155.4 -22.4 -149 C-20.6 -130 -17.4 -114 -18 -87 C-11 -83.4 -4.4 -84.4 .6 -89 C5 -84.4 11 -83.4 18 -87 '
           'C17.4 -114 20.6 -130 22.4 -149 C20 -155.4 12 -156 7 -160')
    p.solid('mid', 'M-20.4 -152.6 C-27 -147 -29.6 -131 -31.4 -119 C-32 -110.6 -26 -103 -18 -97.4 L-13.6 -102 C-18 -107 -20.6 -112.6 -20.6 -118 C-20 -125 -19 -131 -17.8 -137')
    p.stroke('fine', 'M-6 -157 C-6.4 -140 -4 -126 .6 -114 C5 -126 6.4 -140 6 -157', 'M.6 -114 C1.2 -106 1.2 -96 .6 -89')
    p.both('fine', 'M-8.4 -157.6 C-13 -148 -12.4 -143 -9.4 -139.6 C-7.4 -131 -4 -121 .4 -114')
    tie = 'M0 -151.6 C-3 -155.4 -7 -156 -7.6 -154.4 C-8 -152.6 -8 -150.6 -7.6 -148.8 C-7 -147.2 -3 -147.8 0 -151.6'
    p.solid('fine', tie, mirrored(tie))

    h = p.head(-176, .92, 5)
    ear = 'M-11 -4 C-15 -5 -15 2.4 -11 3'
    h.solid('fine', ear, mirrored(ear))
    h.solid('mid', 'M-11 -15 L-11.6 -7 C-12.2 2 -12 9 -9.6 14 C-7 19 -3.6 21 0 21 C3.6 21 7 19 9.6 14 C12 9 12.2 2 11.6 -7 L11 -15')
    h.both('fine', 'M-11.8 1.4 C-9.8 6.4 -7.6 8.6 -5.4 7.6 C-3.6 6.6 -1.8 5.2 0 6')              # beard
    h.stroke('fine', 'M-3.6 10.6 C-1.6 12.8 1.6 12.8 3.6 10.6', 'M-1.2 2.6 C-.4 3.4 .6 3.4 1.4 2.6')
    h.both('fine', 'M-8 -1.8 C-6.8 .8 -3.6 .8 -2.4 -1.2', 'M-8.4 -6.6 C-6.8 -8.2 -4 -8.2 -2.4 -7')
    spots = [(-12.4, -7.4), (-14.2, -14.6), (-10.4, -21.4), (-3.6, -25), (4, -25), (10.6, -21.2), (14.2, -14.4), (12.4, -7.4)]
    h.solid('mid', curly(spots) + flowing('M11.6 -7 C10.6 -8.6 10.4 -11 9 -12.6 C6 -15 3.4 -13.6 1 -12.6 C-2 -14.8 -5.4 -14.8 -7.6 -12.6 C-10 -11.6 -10.6 -9 -11.6 -7'))
    h.stroke('fine', 'M-8.4 -17.4 C-7 -20.6 -3 -20 -3.4 -17', 'M2 -21 C5 -22.6 7.6 -19.6 5.4 -17.6')


def caroline(art, x, y, size):
    """A long gown with a small train, a bouquet, and her hair in waves over one shoulder."""
    p = Placed(art, x, y, size)
    p.solid('mid', 'M-4 -162 C-3.6 -154 -4 -150 -8 -148 C-13 -146.4 -16 -145 -16 -138 L-8 -112 L8 -112 L16 -138 C16 -145 13 -146.4 8 -148 C4 -150 3.6 -154 4 -162')
    p.solid('mid', 'M-11 -143 C-9.6 -135 -4 -131.6 0 -134.6 C4 -131.6 9.6 -135 11 -143 C13.4 -130 9.6 -120 8.6 -111 C12 -82 19 -40 37 -5 C24 2 -12 2 -25 -3 '
           'C-18 -40 -12 -82 -8.6 -111 C-9.6 -120 -13.4 -130 -11 -143')
    p.stroke('fine', 'M-8.6 -111 C-4 -108.6 4 -108.6 8.6 -111', 'M-3.6 -96 C-5.6 -64 -9 -32 -13 -9', 'M2 -92 C3 -60 4 -34 7 -10', 'M6 -88 C9.6 -58 15 -32 23 -12')
    arm = 'M-13.6 -145.6 C-19.6 -142 -21 -127 -20.4 -117 C-19.6 -108 -11 -103.6 -3 -102 L-2 -107.4 C-8 -109 -13.6 -112.4 -14 -118.6 C-14 -126 -13 -132 -11.6 -138'
    p.solid('mid', arm, mirrored(arm))
    # the bouquet: three roses among a few leaves
    p.stroke('fine', 'M-1.4 -98 C-2 -92 -3.4 -88 -5 -84', 'M1.4 -98 C1.6 -92 2.6 -88 4.4 -85')
    for leaf in ('M-7 -104 C-13 -105 -16 -102 -17 -98 C-12 -97 -8 -98 -6 -101', 'M-8 -109 C-13 -110.4 -15.6 -113.6 -15.4 -118 C-10.6 -117.4 -6.6 -114.4 -5 -110'):
        p.solid('fine', leaf, mirrored(leaf))
    for a, b, r in ((-6, -106, 5.6), (6, -106, 5.6), (0, -100.6, 6)):
        p.solid('fine', ring(a, b, r, steps=24)[:-1])
        p.stroke('fine', [(a + r * .62 * (1 - t) * cos(1 + 8 * t), b + r * .62 * (1 - t) * sin(1 + 8 * t)) for t in (k / 24 for k in range(22))])

    h = p.head(-172, .96, -5)
    h.solid('mid', 'M-11.4 4 C-16 -10 -11 -23.4 1 -23.8 C13.6 -23.8 18 -12 15.4 -1 C13.8 7 21 10 22 18 C22.8 25 18.4 29 22.6 36.4 C27 44 22 49 23 56 '
           'C23.4 63 19 68 12.6 70 C14.6 63 9.6 60 8.8 53 C8 46 12.6 42 9.6 35 C7 29 9 23 6 18 L-8 11 C-10.6 9 -11 7 -11.4 4')
    h.stroke('fine', 'M12.8 5 C12 13 17.6 16 16.8 23 C16.2 29 14 32 16.8 39 C19.4 46 15.4 51 16.4 59', 'M-3 -18 C4 -21.4 11.4 -16.6 12.4 -7')
    h.solid('mid', 'M-3 -18 C-8 -14.6 -10.4 -8 -10.4 -1 C-10.4 6 -7.6 12.6 -3.6 16 C-1.4 17.6 1.4 17.6 3.6 16 C7.6 12.6 10.4 6 10.4 -1 C10.4 -8 5 -15.6 -3 -18')
    h.both('fine', 'M-7.8 .4 C-6.6 3 -3.4 3 -2.2 1')
    h.stroke('fine', 'M-3 9.6 C-1.4 11.6 1.4 11.6 3 9.6', 'M-11.6 3 C-13.4 8 -11.6 12 -13 17')
    h.stroke('fine', 'M10.6 5 L10.8 7.4', ring(10.9, 9.2, 1.8, steps=14))


def ekta(art, x, y, size):
    """The officiant: a sari with a patterned border, long curls over one shoulder, and a small open book."""
    p = Placed(art, x, y, size)
    p.solid('mid', 'M-4 -162 C-3.6 -154 -4 -150 -8 -148 C-13 -146.4 -16 -145 -16 -138 L-9.4 -120 C-7.8 -115 -8 -111 -9.4 -106 L9.4 -106 C8 -111 7.8 -115 9.4 -120 '
           'L16 -138 C16 -145 13 -146.4 8 -148 C4 -150 3.6 -154 4 -162')
    p.stroke('fine', 'M-9.4 -119.6 C-4 -118 4 -118 9.4 -119.6', 'M3 -136 C7 -136 10 -139 11 -143.6')                    # blouse
    p.solid('mid', 'M-9.4 -107 C-14 -80 -19 -40 -22 -4 C-8 1 10 1 23 -4 C20 -40 14.4 -80 9.4 -107 C4 -105 -4 -105 -9.4 -107')
    p.stroke('fine', 'M0 -98 C-1 -66 -2 -34 -3 -5', 'M4 -98 C5 -66 6 -34 7 -5', 'M8 -94 C11 -64 13.6 -34 15.4 -8')
    # the end of the sari, over her shoulder and down in front
    p.solid('mid', 'M-15.6 -145 C-11 -149 -7 -149.4 -5 -147 C-2.6 -141 2 -135 7 -130 C4 -110 -7 -84 -18 -58 C-21 -57 -25 -58 -28.6 -61 C-25 -88 -23 -120 -15.6 -145')
    p.stroke('fine', 'M-1.6 -104 C-7 -88 -14 -73 -22 -61', 'M-14.6 -103 C-16 -96 -18.4 -87 -20.8 -79')
    for t in (.52, .64, .76, .88):                                                                    # the pattern along its border
        a, b = 4.8 - 24.8 * t ** 1.25, -130 + 70.4 * t
        p.solid('fine', ring(a, b, 1.5, steps=12)[:-1])
    arm = 'M13.6 -145.6 C20 -142 22 -127 22 -118 C21.4 -108.6 15 -103.6 7.6 -105 L7.8 -110.6 C12 -110.6 15.4 -114 15.6 -119 C15.4 -126 14 -132 12.6 -138'
    p.solid('mid', arm, mirrored(arm))
    # the book, open towards her
    cover = 'M0 -119.6 C3.6 -122.4 8 -123 12 -122.4 L12 -106.6 C8 -107.2 3.6 -106.6 0 -103.8'
    p.solid('mid', cover, mirrored(cover))
    p.both('fine', 'M0 -122 C3.6 -124.8 7.6 -125.2 11 -124.6 L11 -122.6')
    thumb = 'M13.4 -112.4 C10.6 -114 7.6 -113.4 7.6 -111.4 C7.6 -109.6 10.6 -109 13.4 -108.6'
    p.solid('fine', thumb, mirrored(thumb))

    h = p.head(-172, .96, 3)
    crown = flowing('M-10.6 11 C-13.4 8 -11.4 4.6 -13.6 1.4 C-17 -5 -16 -13 -11.6 -18 C-6 -25.4 8.6 -26.4 14.8 -18 C17.4 -14.4 18.6 -10 18.4 -6')
    curls = curly([(18.4, -6), (22.6, 3), (21.4, 12), (26, 21.6), (23.4, 31), (26.4, 41), (22.6, 50), (16.6, 57)], .7)
    under = curly([(16.6, 57), (11.4, 51), (11.6, 43), (7, 36), (8.4, 27), (4, 18)], .6)
    h.solid('mid', crown + curls + under)
    h.stroke('fine', 'M12.6 -5 C10.4 2 17.4 6 15 13 C12.6 19.4 19.6 23 17 30 C14.4 36.6 20 40.6 17.6 47.6', 'M11.4 14 C9.4 20 13.6 24 11.6 30', 'M-3 -18 C4 -21.8 11.6 -17 13 -8')
    h.solid('mid', 'M-3 -18 C-8 -15 -10.6 -8 -10.6 -1 C-10.6 6 -8 12.4 -4 15.8 C-1.6 17.6 1.6 17.6 4 15.8 C8 12.4 10.6 6 10.6 -1 C10.6 -8 5 -15.6 -3 -18')
    h.both('fine', 'M-7.8 .2 C-6.6 2.8 -3.4 2.8 -2.2 .8')
    h.stroke('fine', 'M-8 -4.6 C-6.6 -6.2 -4 -6.4 -2.4 -5.2', 'M8 -4.6 C6.6 -6.2 4 -6.4 2.4 -5.2', 'M-4 8.4 C-1.6 9.4 1.6 9.4 4 8.4 C3 12.8 -3 12.8 -4 8.4')
    h.solid('fine', ring(-11.4, 7, 1.7, steps=14)[:-1], [(-11.4 + a, 11 + b) for a, b in ((0, -2.2), (1.9, 1.6), (0, 4.4), (-1.9, 1.6))])
