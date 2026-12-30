"""The small national flags beside the entry rules on the Travel page, as SVG.

Drawn rather than typed as emoji, because Windows shows no flag emoji and some phones leave some out.
"""
from math import cos, pi, sin


def star(x, y, r, turn=-pi / 2, points=5, inner=.382):
    return 'M' + 'L'.join(f'{x + q * cos(a):.2f} {y + q * sin(a):.2f}' for q, a in
                          ((r if k % 2 == 0 else r * inner, turn + pi * k / points) for k in range(2 * points))) + 'z'


def flag(width, height, art):
    return f'<svg class="flag" viewBox="0 0 {width} {height}" aria-hidden="true">{art}</svg>'


LEAF = ('M4890 4430l-45-863a95 95 0 0 1 111-98l859 151-116-320a65 65 0 0 1 20-73l941-762-212-99a65 65 0 0 1-34-79l186-572-542 115a65 65 0 0 1-73-38'
        'l-105-247-423 454a65 65 0 0 1-111-57l204-1052-327 189a65 65 0 0 1-91-27l-332-652-332 652a65 65 0 0 1-91 27l-327-189 204 1052a65 65 0 0 1-111 57'
        'l-423-454-105 247a65 65 0 0 1-73 38l-542-115 186 572a65 65 0 0 1-34 79l-212 99 941 762a65 65 0 0 1 20 73l-116 320 859-151a95 95 0 0 1 111 98l-45 863z')
canada = flag(9600, 4800, f'<path fill="#d80621" d="M0 0H9600V4800H0z"/><path fill="#fff" d="M2400 0H7200V4800H2400z"/><path fill="#d80621" d="{LEAF}"/>')

spokes = ''.join(f'M45 30L{45 + 8 * cos(pi * k / 12):.2f} {30 + 8 * sin(pi * k / 12):.2f}' for k in range(24))
india = flag(90, 60, '<path fill="#f93" d="M0 0H90V20H0z"/><path fill="#fff" d="M0 20H90V40H0z"/><path fill="#138808" d="M0 40H90V60H0z"/>'
             f'<g stroke="#000080" fill="none"><circle cx="45" cy="30" r="8.4" stroke-width="1.3"/><path stroke-width=".6" d="{spokes}"/></g><circle cx="45" cy="30" r="1.8" fill="#000080"/>')

taiwan = flag(90, 60, '<path fill="#fe0000" d="M0 0H90V60H0z"/><path fill="#000095" d="M0 0H45V30H0z"/>'
              f'<path fill="#fff" d="{star(22.5, 15, 11.25, points=12, inner=.6)}"/><circle cx="22.5" cy="15" r="6.4" fill="#000095"/><circle cx="22.5" cy="15" r="5.6" fill="#fff"/>')

stripes = ''.join(f'M0 {10 * k}H247V{10 * k + 10}H0z' for k in range(0, 13, 2))
stars = ''.join(star(98.8 / 12 * (c + 1), 7 * (r + 1), 4) for r in range(9) for c in range(11) if (r + c) % 2 == 0)
usa = flag(247, 130, f'<path fill="#fff" d="M0 0H247V130H0z"/><path fill="#b31942" d="{stripes}"/><path fill="#0a3161" d="M0 0H98.800V70H0z"/><path fill="#fff" d="{stars}"/>')

FLAGS = dict(canada=canada, india=india, taiwan=taiwan, usa=usa)
