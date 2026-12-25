"""Kulfi the cat, to sit in the venue drawings: a few smooth lines, posed as in Caroline's photograph of him on a shelf."""
from math import cos, radians, sin

from pen import flowing, mirrored


TAIL = ('M84 -22 C100 -30 121 -28 130 -13 C139 3 137 24 126 38 C119 46 109 50 97 50 C102 46 104.5 43 105.5 39 C101.5 40 98 39.5 94.5 37.5 '
        'C100 33 102.5 28 102.5 21 C102.5 11 103 4 94 0 L84 0')
BODY = 'M42 -62 C66 -69 88 -53 95 -31 C99 -17 97 -4 88 0 L30 0 L22 -40'
LEGS = 'M45 -46 C49 -33 42 -18 41 -8 C42 -3 40 0 36 0 L17 0 C10.5 0 9.5 -6.5 15 -8.5 C18 -11 16 -28 12 -44'
HIND = 'M74 0 L55 0 C48.5 0 47.5 -7.5 54 -9 C60 -10.5 67 -8.5 71 -5'
HALF = 'C44 -86.5 47.6 -90 51.6 -91.8 C54 -92.6 55.4 -91.4 55.4 -89.2 C55.6 -84.6 55 -80.6 54 -76.8 C57.6 -71.5 59.2 -66 59.2 -61 C60 -58 62 -56 64.5 -54.4 C61.5 -54 59.4 -53 58 -51.4 C58.4 -49.4 59.4 -47.8 61 -46.4 C56.5 -46.6 53 -45.6 50 -43.6 C44 -39.6 36.5 -38 29 -38'
EYE = 'M11.6 -66.4 C13.6 -62.2 20.6 -61 24.2 -64.8'
SIDE = ('M22.6 -81.5 C23 -79 23.8 -77 24.8 -75', 'M9 -86.6 C8.8 -83.8 9.6 -81.2 10.8 -79', 'M12 -56 C5 -57.6 -3 -57.2 -9.5 -55.4', 'M12.6 -52.8 C6.6 -52.4 0 -50.2 -5.4 -47')
MOUTH = ('M26.2 -57.6 C28 -58.4 30 -58.4 31.8 -57.6 C31.4 -55.8 30 -54.9 29 -54.4 C28 -54.9 26.6 -55.8 26.2 -57.6',
         'M23 -51.6 C25 -49.4 28.4 -50 29 -54.4 C29.6 -50 33 -49.4 35 -51.6')
TILT = -5


def kulfi(art, left, ledge, size=1.0):
    """Sitting on a ledge with his tail hanging over it. left: near his front paws."""
    def place(points, tilt=0):
        c, s = cos(radians(tilt)), sin(radians(tilt))
        return [(left + size * (29 + (x - 29) * c - (y + 62) * s), ledge + size * (-62 + (x - 29) * s + (y + 62) * c)) for x, y in points]

    def put(path, tilt=0):
        return place(flowing(path), tilt)
    art.solid('mid', put(TAIL))
    art.stroke('fine', put('M103 -19 C117 -20 125 -7 124 9'), put('M114 34 C118 27 119 19 117.5 12'))
    art.solid('mid', put(BODY))
    art.stroke('fine', put('M55 -11 C54 -29 67 -42 83 -35'), put('M72 -56 C76 -54 80 -51 83 -46.5'), put('M65 -55.5 C69 -53.5 72 -50.5 74.5 -47'))
    art.solid('mid', put(HIND))
    art.solid('mid', put(LEGS))
    art.stroke('fine', put('M28 0 C24.5 -2 24.5 -6 27.5 -9 C29 -13 29.4 -16 29.4 -20'), put('M20 -37 C22 -32 26 -31 28.6 -25.5 C31 -31 35 -32 37.5 -37'))
    crown = flowing('M17 -83 C24 -86 34 -86 41 -83 ' + HALF)
    art.solid('mid', place(crown + [(58 - x, y) for x, y in crown[:14:-1]], TILT))
    for path in (EYE, mirrored(EYE, 29)) + MOUTH:
        art.stroke('mid', put(path, TILT))
    for path in SIDE:
        art.stroke('fine', put(path, TILT), put(mirrored(path, 29), TILT))
    art.stroke('fine', put('M29 -82.6 L29 -75.4', TILT))
