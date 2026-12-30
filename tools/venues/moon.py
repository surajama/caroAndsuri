"""The waning gibbous moon that rises behind Faena, as fine lines: see faena.py, and .moon in site.js.

Nothing but its craters, with no shading: the glow behind (see faena.py) shines through. The craters stand at their true
places and sizes, as seen from Earth. North is up and the night side is on the right, as it is a few days after full
moon; only the sunlit part is drawn.
"""
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt

BULGE = .87                       # how far the edge of the night has come: 1 is full moon, 0 is half
# latitude, longitude (degrees north and east), and width in kilometres
CRATERS = dict(
    Tycho=(-43.3, -11.4, 85), Copernicus=(9.6, -20.1, 96), Kepler=(8.1, -38, 40), Aristarchus=(23.7, -47.4, 46), Plato=(51.6, -9.4, 101),
    Clavius=(-58.8, -14.1, 231), Longomontanus=(-49.5, -21.8, 157), Maginus=(-50.5, -6.3, 155), Ptolemaeus=(-9.3, -1.9, 153),
    Alphonsus=(-13.7, -3.2, 108), Arzachel=(-18.2, -1.9, 96), Purbach=(-25.5, -2.3, 115), Walther=(-33.1, 1, 134), Deslandres=(-33.1, -5.6, 227),
    Theophilus=(-11.4, 26.4, 100), Cyrillus=(-13.2, 24.1, 98), Catharina=(-18, 23.4, 104), Maurolycus=(-42, 14, 115), Stofler=(-41.1, 6, 130),
    Piccolomini=(-29.7, 32.2, 88), Gassendi=(-17.6, -40.1, 110), Schickard=(-44.3, -55.3, 206), Grimaldi=(-5.2, -68.6, 172),
    Archimedes=(29.7, -4, 81), Eratosthenes=(14.5, -11.3, 59), Bullialdus=(-20.7, -22.2, 61), Aristoteles=(50.2, 17.4, 87),
    Eudoxus=(44.3, 16.3, 67), Posidonius=(31.8, 29.9, 95), Hercules=(46.7, 39.1, 68), Werner=(-28, 3.3, 70), Hipparchus=(-5.1, 5.2, 138),
    Albategnius=(-11.2, 4.1, 129), Pitatus=(-29.9, -13.5, 97), Schiller=(-51.9, -39, 120), Moretus=(-70.6, -5.8, 114), Herschel=(-5.7, -2.1, 41),
    Manilius=(14.5, 9.1, 39), Langrenus=(-8.9, 61.1, 132), Wargentin=(-49.6, -60.2, 84), Tycho_centre=(-43.3, -11.4, 26))
SMALLER = (
    (72.1, -32.4, 70), (73.4, -10.1, 50), (73.2, -3.8, 113), (73.6, 18.8, 130), (66.8, 35.9, 94), (53.9, 57, 123), (46.7, 44.4, 87),
    (38.8, 47.7, 56), (40.8, 45.8, 39), (45, 28.2, 39), (40.2, 4.6, 56), (33.9, 1.2, 55), (30.7, 1.5, 39), (26.7, -13.1, 33), (25.8, -21, 30),
    (23.3, -29.2, 27), (63.5, -63, 142), (62, -42, 165), (52.6, -43.4, 39), (41.6, -43.4, 40), (48.7, -34.3, 38), (29.9, -34.6, 25),
    (25.5, -44.1, 46), (11.9, -50.8, 41), (7, -54.9, 29), (2.2, -67.6, 115), (-4.5, -44.3, 21), (-10.8, -42.5, 116), (-13.8, -50.1, 45),
    (-21.5, -49.2, 84), (-29.2, -56.3, 87), (-0.3, -26.6, 38), (3.3, -22.8, 42), (-6.1, -17, 101), (-11.5, -14.1, 63), (-28, -27.8, 48),
    (-29.3, -26.1, 46), (-43.4, -20.4, 100), (-41.3, -33.5, 70), (16.3, 16, 27), (9, 15.4, 85), (4.1, 10.5, 44), (1.8, 10.2, 34), (15.4, 23.7, 43),
    (21.3, 46, 64), (25.4, 36.4, 39), (-1.9, 17.5, 51), (-13.8, 13.9, 65), (-23.7, 16.7, 98), (-21.5, 33, 112), (-40.3, 43.3, 87), (-42.9, 42, 78),
    (-7.5, 35, 49), (-10, 45, 72), (-15.1, 45.8, 76), (-21, 44, 64), (-37.1, 47.2, 70), (-44.9, 16.8, 82), (-47.1, 6.7, 75), (-50.3, 9.9, 75),
    (-67.7, 26.8, 98), (-63.8, -21.4, 117), (-60.5, -27.5, 110), (-30.6, 5.2, 80), (-34.2, 13.3, 88), (-26.9, 7.9, 63), (-4.4, -8.6, 24))
RAYS = dict(Tycho=((8, 62), (34, 34), (61, 50), (88, 70), (117, 38), (150, 30), (196, 24), (236, 30), (276, 34), (302, 46), (329, 58)),   # direction from north, and length in degrees of the globe
            Copernicus=tuple((a, 9 + a % 3 * 2.5) for a in range(10, 360, 29)), Kepler=tuple((a, 6 + a % 2 * 3) for a in range(0, 360, 45)),
            Aristarchus=tuple((a, 5.5) for a in range(20, 360, 52)))


def place(lat, lon):
    lat, lon = radians(lat), radians(lon)
    return 100 * cos(lat) * sin(lon), -100 * sin(lat)


def going(lat, lon, way, far):
    """The spot `far` degrees from (lat, lon) in the direction `way`."""
    a, b, w, d = map(radians, (lat, lon, way, far))
    up = asin(sin(a) * cos(d) + cos(a) * sin(d) * cos(w))
    return degrees(up), degrees(b + atan2(sin(w) * sin(d) * cos(a), cos(d) - sin(a) * sin(up)))


def moon(radius):
    """The moon as SVG, centred on 0 0."""
    s = radius / 100
    path = lambda pts, close='z', to=2: 'M' + ' '.join(f'{round(x * s, to):g} {round(y * s, to):g}' for x, y in pts) + close
    r = f'{radius:g}'
    lit = f'M0-{r}A{r} {r} 0 0 0 0 {r}A{radius * BULGE:.2f} {r} 0 0 0 0-{r}z'
    rims, floors, rays = '', '', ''
    for lat, lon, km in (*CRATERS.values(), *SMALLER):
        half = degrees(km / 2 / 1737.4)
        ring = lambda f, a0=0, a1=360: [place(*going(lat, lon, a, half * f)) for a in range(a0, a1 + 1, 20)]
        rims += path(ring(1)[:-1])
        if km > 75:                # the inner wall, in shade on the side towards the night
            floors += path(ring(.72, 20, 180), '')
    for name, spokes in RAYS.items():
        lat, lon, km = CRATERS[name]
        half = degrees(km / 2 / 1737.4)
        for way, far in spokes:
            rays += path([place(*going(lat, lon, way, half * 1.5 + (far - half) * k / 6)) for k in range(7)], '')
    return (f'<clipPath id="sunlit"><path d="{lit}"/></clipPath><g clip-path="url(#sunlit)">'
            f'<path class="hair" stroke-width=".5" d="{rims}"/><path class="hair" stroke-width=".35" d="{floors}"/>'
            f'<path class="hair" stroke-width=".3" stroke-opacity=".75" d="{rays}"/></g><path class="mid" stroke-width="1.2" d="M0-{r}A{r} {r} 0 0 0 0 {r}"/>'
            f'<path class="hair" stroke-width=".5" d="M0 {r}A{radius * BULGE:.2f} {r} 0 0 0 0-{r}"/>')   # a crisp edge by day, a faint one where night begins
