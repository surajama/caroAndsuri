"""Works out how the logo's lines turn into the cover's ampersand -> invite-morph.js

Usage (from the repo root):  python3 tools/landing/morph.py      (after any change to the logo or to --ampersand in fonts/fonts.css)

Both are made of ribbons: a C (cut in two where the S passes over it) and an S, five times round the flower; and the ampersand's
slanting stroke, its bowl, the little arm the bowl runs into, and the flag at the top. Each ribbon of the logo is paired with one of
the ampersand's, and both are walked in step, side by side, so that a ribbon stays a ribbon all the way from one to the other.
"""
import json
import re
from math import hypot
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent.parent
STEPS = 56          # points along each side of a ribbon


def segments(path):
    """The pieces of one closed outline, each as its points."""
    out, here, start = [], None, None
    for letter, body in re.findall(r'([MLCVHZ])([^MLCVHZ]*)', path):
        n = list(map(float, re.findall(r'-?[\d.]+', body)))
        if letter == 'M':
            here = start = (n[0], n[1])
            continue
        if letter == 'Z':
            ends = [start]
        elif letter == 'H':
            ends = [(n[0], here[1])]
        elif letter == 'V':
            ends = [(here[0], n[0])]
        else:
            ends = list(zip(n[::2], n[1::2]))
        for k in range(0, len(ends), 3 if letter == 'C' else 1):
            if letter == 'C':
                a, (b, c, d) = here, ends[k:k + 3]
                out.append([tuple((1 - t) ** 3 * a[i] + 3 * t * (1 - t) ** 2 * b[i] + 3 * t * t * (1 - t) * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in (j / 30 for j in range(31))])
            else:
                out.append([here, ends[k]])
            here = out[-1][-1]
    return out


def walk(pieces):
    """Evenly spaced points along some pieces laid end to end."""
    pts = [pieces[0][0]] + [p for piece in pieces for p in piece[1:]]
    sums = [0]
    for a, b in zip(pts, pts[1:]):
        sums.append(sums[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    out, i = [], 0
    for k in range(STEPS):
        want = sums[-1] * k / (STEPS - 1)
        while i < len(pts) - 2 and sums[i + 1] < want:
            i += 1
        t = (want - sums[i]) / ((sums[i + 1] - sums[i]) or 1)
        out.append(tuple(pts[i][j] + (pts[i + 1][j] - pts[i][j]) * t for j in (0, 1)))
    return out


def ribbon(path, first, second, backwards=False):
    """The two sides of a ribbon, both walked from its beginning to its end. first, second: which pieces of the outline make each side."""
    s = segments(path)
    a, b = walk(s[first[0]:first[1]]), walk(s[second[0]:second[1]])[::-1]
    return (b[::-1], a[::-1]) if backwards else (a, b)


art = (ROOT / 'invite-art.js').read_text()
logo = art[art.index('const LOGO = {'):]
C, S = (re.search(rf"  {k}: '(.*?)'", logo)[1] for k in 'cs')
large, small = re.findall(r'M[^M]*', C)
amp = re.search(r"d='(.*?)'", unquote(re.search(r'--ampersand: url\("data:image/svg\+xml,(.*?)"\)', (ROOT / 'fonts' / 'fonts.css').read_text())[1]))[1]
slant, bowl, arm, flag = re.findall(r'M[^M]*', amp)


def halves(path):
    """Two equal sides with a short straight cap at the far end (and the closing one at the start)."""
    n = len(segments(path))
    return (0, n // 2 - 1), (n // 2, n - 1)


for name, path in (('slant', slant), ('bowl', bowl), ('arm', arm)):
    caps = [k for k, piece in enumerate(segments(path)) if len(piece) == 2]
    n = len(segments(path))
    assert caps == [n // 2 - 1, n - 1], (name, n, caps)

# The C is walked from its hook round to its foot, the way the ampersand's bowl runs on into its arm.
n = len(segments(large))
hook = min(range(n), key=lambda k: min(hypot(x - 87.31, y + 240.41) for x, y in segments(large)[k][-1:]))   # ends at the hook's tip
outer, inner = ribbon(large, (0, hook), (hook + 1, n - 1))
C_LARGE = (outer[::-1], inner[::-1])
m = len(segments(small))
C_SMALL = ribbon(small, (0, m - 4), (m - 2, m - 1))
q = len(segments(S))
S_WHOLE = ribbon(S, (0, 6), (7, q - 1))
S_WHOLE = S_WHOLE if S_WHOLE[0][0][1] < S_WHOLE[0][-1][1] else tuple(side[::-1] for side in S_WHOLE)

SLANT, BOWL, ARM = (ribbon(p, *halves(p)) for p in (slant, bowl, arm))
f = segments(flag)                      # down its short end, along underneath, across the tip, up the outside, and back along the top
FLAG = (walk(f[1:-3]), walk(f[-2:])[::-1])

# The ampersand is 822 tall; it is stored a hundred tall, centred like its drawing.
centre, size = (172 + 622 / 2, 108 + 822 / 2), 100 / 822


def packed(sides, move=lambda p: p, digits=1):
    a, b = sides
    return [round(v, digits) for p in list(a) + list(b)[::-1] for v in move(p)]


def small_amp(p):
    return (p[0] - centre[0]) * size, (p[1] - centre[1]) * size


pairs = dict(slant=(S_WHOLE, SLANT), flag=(S_WHOLE, FLAG), bowl=(C_LARGE, BOWL), arm=(C_SMALL, ARM))
data = {k: [packed(a), packed(b, small_amp, 2)] for k, (a, b) in pairs.items()}
(ROOT / 'invite-morph.js').write_text(f'''// Made by tools/landing/morph.py: the outlines of the logo's ribbons, and of the ampersand's they turn into (100 tall), point for point.
const RIBBONS = {json.dumps(data, separators=(',', ':'))};

// The logo turning into the ampersand: the outlines at `t`, from 0 (the logo, 483 to its tips) to 1 (an ampersand `tall` high).
// The five petals close like a fan into a single C and S; those flow into the ampersand's strokes, drawn large; and it settles to its size.
function logoToAmpersand(t, tall) {{
  const part = (from, to) => {{ const v = Math.min(1, Math.max(0, (t - from) / (to - from))); return v < 0.5 ? 4 * v * v * v : 1 - (2 - 2 * v) ** 3 / 2; }};
  const fold = part(0, 0.56), flow = part(0.3, 0.84), settle = part(0.5, 1), LARGE = 340;
  const size = 1 + (tall / LARGE - 1) * settle, drop = 228 * fold * (1 - flow);
  let d = '';
  for (let k = -2; k <= 2; k++) {{
    if (fold === 1 && k > 0) break;                       // folded together: one of each is enough
    const turn = (k * 72 * (1 - fold) * Math.PI) / 180, cos = Math.cos(turn) * size, sin = Math.sin(turn) * size;
    for (const name of ['bowl', 'arm', k % 2 ? 'flag' : 'slant']) {{
      const [from, to] = RIBBONS[name];
      for (let i = 0; i < from.length; i += 2) {{
        const x = from[i] + ((to[i] * LARGE) / 100 - from[i]) * flow, y = from[i + 1] + ((to[i + 1] * LARGE) / 100 - from[i + 1]) * flow;
        d += `${{i ? 'L' : 'M'}}${{(x * cos - y * sin).toFixed(1)}} ${{(x * sin + y * cos + drop * size).toFixed(1)}}`;
      }}
      d += 'Z';
    }}
  }}
  return d;
}}
''')
print('invite-morph.js', (ROOT / 'invite-morph.js').stat().st_size // 1024, 'KB')
