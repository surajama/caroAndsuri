// Shared artwork: the invitation cards' palette, window shapes, patterns and motifs.
// Used by invitation.html and by the website pages (site.js), so both draw exactly the same art.

// ---------------------------------------------------------------------------------------
// The invitation's cards, top to bottom. Each sheet's window (cut-out) is smaller than the one
// above, so together they build a layered mandala; the outermost window is the flower logo.
// Sheet 0 is the cover; each later sheet is one event.
// ---------------------------------------------------------------------------------------
const NAMES = ['Caroline Kearney Wesley', 'Suraj Dilip Amarnani'];
// Colours from Caroline's swatch card: olive #858248, lilac #937C91, blue #8494A1,
// cream #D7CFBE, burgundy #491B12, dark brown #2D2011.
const DAYS = ['Friday May 21, 2027', 'Saturday May 22, 2027', 'Sunday May 23, 2027'];
const SWATCH = { olive: '#858248', lilac: '#937C91', blue: '#8494A1', cream: '#D7CFBE', burgundy: '#491B12', brown: '#2D2011' };
const SHEETS = [
  { event: null, paper: SWATCH.lilac, ink: SWATCH.burgundy, accent: SWATCH.burgundy, window: 'flower' },
  // Printed all over with Caroline's Mughal floral trellis (recoloured) instead of the border and sprigs.
  { event: 'Mehendi & Welcome Party', date: DAYS[0], venue: 'Faena River Club',
    paper: SWATCH.burgundy, ink: SWATCH.cream, accent: SWATCH.cream, window: 'mehendiFrame', pattern: 'trellis', dark: true },
  // Two flowering sprigs, little pixel crosses and a column of diamonds, placed as on the Mehendi reference card.
  { event: 'Wedding Ceremony', date: DAYS[1], venue: 'Casa de Pilatos', paper: SWATCH.cream, ink: SWATCH.olive, accent: SWATCH.olive, window: 'gardenOctagon',
    prints: 'sprigsAndPixels' },
  // The venue's carved ceiling, drawn in fine lines.
  { event: 'Andalusian Reception', date: DAYS[1], venue: 'Casa de Pilatos', paper: '#3a2a1c', ink: SWATCH.cream, accent: SWATCH.cream, window: 'fountain',
    prints: 'ceiling', dark: true },
  // A printed border of lilies on wavy stripes (Caroline's fabric reference), no corner sprigs.
  { event: 'Pheras', date: DAYS[2], venue: 'Hacienda Villanueva del Pitamo',
    paper: SWATCH.olive, ink: SWATCH.cream, accent: SWATCH.cream, window: 'square', border: 'lilies' },
  // Small burgundy flowers, half see-through, scattered evenly over the whole card (Caroline's Haldi card reference).
  { event: 'Indian Reception & Sangeet', date: DAYS[2], venue: 'Hacienda Villanueva del Pitamo', paper: SWATCH.blue, ink: SWATCH.burgundy, accent: SWATCH.burgundy, window: 'weddingQuatrefoil',
    prints: 'scatteredFlowers' },
];
// The back of the invitation, seen through the last card's window.
const BACK = { paper: SWATCH.brown, flower: SWATCH.cream, logo: SWATCH.lilac, lines: SWATCH.burgundy };  // the little flower turns into the lilac logo

// Page coordinates: 1000 across, H down (1300 for the invitation's cards, 1600 on phones).
// The mandala is centred at (CX, CY), the exact middle of the card.
let H = 1000;
const CX = 500;
let CY = 500;

// ---- Shapes, as radius-by-angle functions (angles in degrees, 0 = right, clockwise) ----
const rad = (deg) => (deg * Math.PI) / 180;
// Angular distance from `deg` to the nearest of `count` evenly spaced directions starting at `start`.
const nearest = (deg, start, count) => {
  const step = 360 / count;
  const d = ((((deg - start) % step) + step) % step);
  return d > step / 2 ? d - step : d;
};

// The logo's flower: five overlapping circles (centre 242 out, radius 241, in logo units, tip at 483).
const flowerR = (tip, turn = 0) => (deg) => {
  const s = tip / 483, d = 242 * s, R = 241 * s;
  const a = rad(nearest(deg, -90 + turn, 5));
  return d * Math.cos(a) + Math.sqrt(R * R - (d * Math.sin(a)) ** 2);
};
const SHAPES = {
  // Card 0: the logo's flower.
  flower: flowerR(240),
  // Card 1: the outer frame of the Mehendi invitation's mandala: flat sides with small stepped
  // notches at their ends, and scalloped curves around each corner.
  mehendiFrame: (deg) => {
    const a = 173, d = Math.abs(nearest(deg, 0, 4));
    if (d <= 15) return a / Math.cos(rad(d));
    if (d <= 18.5) return (0.935 * a) / Math.cos(rad(d));
    return a * (0.985 + 0.07 * Math.pow(Math.sin((Math.PI * (d - 18.5)) / 26.5), 0.6));
  },
  // Card 2: the octagonal fountain plaza at the centre of the Casa de Pilatos garden.
  gardenOctagon: (deg) => (139 / Math.cos(rad(nearest(deg, -90, 8)))),
  // Card 3: the courtyard fountain basin: a square with a rounded lobe bulging from each side.
  fountain: (deg) => {
    const s = 81, lobe = 38, d = rad(Math.abs(nearest(deg, 0, 4)));
    const square = s / Math.cos(d);
    const arc = s * Math.sin(d) <= lobe ? s * Math.cos(d) + Math.sqrt(lobe * lobe - (s * Math.sin(d)) ** 2) : 0;
    return Math.max(square, arc);
  },
  // Card 4: a square.
  square: (deg) => 60 / Math.cos(rad(nearest(deg, 0, 4))),
  // Card 5: the Wedding invitation's window: four pointed arch tips with soft curves between.
  weddingQuatrefoil: (deg) => {
    const R = 55, f = Math.abs(nearest(deg, -90, 4)) / 45;
    return R * (1 - 0.42 * Math.pow(f, 0.55) + 0.1 * Math.pow(Math.sin(Math.PI * f), 1.5));
  },
};

function outline(shape, offset = 0, steps = 360) {
  const pts = [];
  for (let i = 0; i < steps; i++) {
    const deg = (i / steps) * 360;
    const r = SHAPES[shape](deg) + offset;
    pts.push([CX + r * Math.cos(rad(deg)), CY + r * Math.sin(rad(deg))]);
  }
  return pts;
}
const toPath = (pts) => 'M' + pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L') + 'Z';

// ---- Paper grain: a soft speckled texture, multiplied over each sheet's colour. Darkening hardly shows on burgundy or dark brown, so ----
// ---- there `dark` makes specks to lay over the top instead: half of them pale, half of them black, all nearly see-through ----
function paperGrain(dark) {
  const size = 220, c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d'), img = g.createImageData(size, size);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < size * size; i++) {
    if (dark) {
      const pale = rnd() < 0.5;
      img.data.set([...(pale ? [255, 236, 214] : [0, 0, 0]), rnd() * (pale ? 15 : 38) + (rnd() < 0.012 ? 18 : 0)], i * 4);
      continue;
    }
    const v = 236 + rnd() * 19 - (rnd() < 0.012 ? 18 : 0);
    img.data.set([v, v, v, 255], i * 4);
  }
  g.putImageData(img, 0, 0);
  return c.toDataURL();
}
const GRAIN = `url(${paperGrain()})`;
const DARK_GRAIN = `url(${paperGrain(true)})`;

// ---- Printed decoration (SVG markup in page coordinates) ----
const petal = (x, y, angle, len, wid, fill) =>
  `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="${len}" ry="${wid}" transform="rotate(${angle.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)})" fill="${fill}"/>`;

function smallBloom(x, y, size, petalFill, centreFill) {
  let s = '';
  for (let k = 0; k < 5; k++) {
    const a = -90 + k * 72, px = x + Math.cos(rad(a)) * size * 0.55, py = y + Math.sin(rad(a)) * size * 0.55;
    s += petal(px, py, a, size * 0.55, size * 0.32, petalFill);
  }
  return s + `<circle cx="${x}" cy="${y}" r="${size * 0.22}" fill="${centreFill}"/>`;
}

// ---- An all-over Mughal floral pattern (Caroline's reference, recoloured into the swatch palette) ----
// mehendi-pattern.png is one seamless repeat, 907 x 666 px: a scrolled trellis with four kinds of
// bouquet in a half-drop (diamond) layout. Shown small (bouquet columns 90 units apart), with one
// lily cell (centre 465, 462 px in the tile) centred on the card.
const PATTERN = { src: 'mehendi-pattern.png', width: 907, height: 666, cellX: 465, cellY: 462, scale: 90 / 226.75 };

function trellisPattern(id) {
  const { src, width, height, cellX, cellY, scale } = PATTERN;
  const w = width * scale, h = height * scale;
  return `<pattern id="${id}" patternUnits="userSpaceOnUse" width="${w}" height="${h}" x="${CX - cellX * scale}" y="${CY - cellY * scale}">
    <image href="${src}" width="${w}" height="${h}" preserveAspectRatio="none"/>
  </pattern>`;
}

// The pattern over the whole card, with clear space around the window and behind the words.
// ---- A printed border of lilies on wavy stripes (Caroline's fabric reference, recoloured) ----
// Green, to go with the card. The website's Sunday page uses it too (site.css).
// lily-border-green.png is one repeat, 392 x 317 px, with a lily bouquet centred at (196, 120). It runs round the
// card in a band about 8% of the card's width (as on the Sangeet reference card), lilies centred in the band.
const LILY = { src: 'lily-border-green.png', width: 392, height: 317, cx: 196, cy: 120, scale: 0.287, band: 80 };

function lilyBorder(id) {
  const { src, width, height, cx, cy, scale, band } = LILY;
  const w = width * scale, h = height * scale, half = band / 2;
  const tile = (key, x, y) => `<pattern id="${id}-${key}" patternUnits="userSpaceOnUse" width="${w}" height="${h}"
      x="${x - cx * scale}" y="${y - cy * scale}"><image href="${src}" width="${w}" height="${h}" preserveAspectRatio="none"/></pattern>`;
  return `<defs>${tile('top', 500, half)}${tile('bottom', 500, H - half)}${tile('left', half, CY)}${tile('right', 1000 - half, CY)}</defs>
    <rect x="0" y="0" width="1000" height="${band}" fill="url(#${id}-top)"/>
    <rect x="0" y="${H - band}" width="1000" height="${band}" fill="url(#${id}-bottom)"/>
    <rect x="0" y="${band}" width="${band}" height="${H - 2 * band}" fill="url(#${id}-left)"/>
    <rect x="${1000 - band}" y="${band}" width="${band}" height="${H - 2 * band}" fill="url(#${id}-right)"/>
    <rect x="${band}" y="${band}" width="${1000 - 2 * band}" height="${H - 2 * band}" fill="none" stroke="${SWATCH.cream}" stroke-width="3"/>`;
}

// ---- Small printed motifs from the Mehendi reference card: Mughal flower sprigs, pixel crosses, diamonds ----
// A flowering sprig centred on (0, 0), about 150 wide and 185 tall, after the sprigs on the Mehendi reference
// card: a full open flower of rounded, finely toothed petals; two side flowers in profile tucked beneath it;
// broad leaves; two hanging buds; and a pair of base leaves. Petals burgundy with lilac; greenery olive.
function mughalSprig() {
  const { burgundy, lilac, olive, brown, cream } = SWATCH;
  const line = (d, colour, width = 1.2) => `<path d="${d}" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round"/>`;

  // a broad leaf from (x, y) at an angle: olive, a thin dark crescent of shade along one side of the vein, a pale vein
  const leaf = (x, y, angle, len, wid) =>
    `<g transform="translate(${x} ${y}) rotate(${angle})">
      <path d="M0 0 C ${len * 0.22} ${-wid * 1.15}, ${len * 0.7} ${-wid * 1.1}, ${len} 0 C ${len * 0.7} ${wid * 1.1}, ${len * 0.22} ${wid * 1.15}, 0 0 Z" fill="${olive}"/>
      <path d="M${len * 0.08} 0 C ${len * 0.3} ${wid * 0.55}, ${len * 0.65} ${wid * 0.55}, ${len * 0.93} 0 C ${len * 0.65} ${wid * 0.2}, ${len * 0.3} ${wid * 0.2}, ${len * 0.08} 0 Z" fill="${brown}"/>
      ${line(`M${len * 0.06} 0 C ${len * 0.4} ${-wid * 0.1}, ${len * 0.7} ${-wid * 0.06}, ${len * 0.95} 0`, cream, 1)}
    </g>`;

  // the open flower, front-on: a burgundy outer ring of ten rounded, finely toothed petals; a lilac middle
  // scalloped like a second ring of petals; fine burgundy streaks between the petals; a pale dotted centre
  let flower = '';
  const ring = (count, r, lobe, teeth) => {
    let d = '';
    for (let k = 0; k < count; k++) {
      const a0 = (k / count) * 360, a1 = ((k + 1) / count) * 360;
      for (let j = 0; j <= teeth; j++) {
        const a = a0 + ((a1 - a0) * j) / teeth;
        const bulge = Math.sin((Math.PI * j) / teeth);                  // each petal is rounded
        const tooth = j % 2 === 0 ? 0 : 1.6;                           // with tiny teeth on its rim
        const rr = r - lobe + lobe * bulge + tooth;
        d += `${j === 0 && k === 0 ? 'M' : 'L'}${(Math.cos(rad(a)) * rr).toFixed(1)} ${(Math.sin(rad(a)) * rr).toFixed(1)}`;
      }
    }
    return d + 'Z';
  };
  flower += `<path d="${ring(10, 33, 6, 8)}" fill="${burgundy}"/>`;
  flower += `<path d="${ring(10, 23, 4, 4)}" fill="${lilac}" transform="rotate(18)"/>`;
  for (let k = 0; k < 10; k++) flower += `<g transform="rotate(${k * 36})">${line('M11 0 L 27 0', burgundy, 1.6)}</g>`;
  for (let k = 0; k < 10; k++) flower += `<g transform="rotate(${k * 36 + 18})">${line('M14 0 L 20 0', burgundy, 0.9)}</g>`;
  flower += `<circle r="9" fill="${cream}" stroke="${burgundy}" stroke-width="1.2"/>`;
  for (let k = 0; k < 10; k++) flower += `<circle cx="${(Math.cos(rad(k * 36)) * 6).toFixed(1)}" cy="${(Math.sin(rad(k * 36)) * 6).toFixed(1)}" r="1.2" fill="${burgundy}"/>`;
  flower += `<circle r="2.2" fill="${burgundy}"/>`;

  // a side flower in profile, opening upward: pointed olive calyx, rounded burgundy cup with a fringed rim,
  // lilac inner petals with burgundy streaks
  const sideFlower = (x, y, angle) =>
    `<g transform="translate(${x} ${y}) rotate(${angle})">
      <path d="M-5 11 C -8 6, -8 2, -6 -1 L 6 -1 C 8 2, 8 6, 5 11 Z" fill="${olive}"/>
      <path d="M-7 3 L -14 -5 L -4 -1 Z M 7 3 L 14 -5 L 4 -1 Z" fill="${olive}"/>
      <path d="M-17 -3 C -21 -13, -17 -24, -10 -27 L -8 -23 L -5 -28 L -2 -24 L 1 -28 L 4 -24 L 7 -28 L 10 -24
        C 17 -24, 21 -13, 17 -3 C 10 3, -10 3, -17 -3 Z" fill="${burgundy}"/>
      <path d="M-11 -5 C -13 -13, -9 -20, -4 -21 C -2 -18, 2 -18, 4 -21 C 9 -20, 13 -13, 11 -5 C 6 -1, -6 -1, -11 -5 Z" fill="${lilac}"/>
      ${line('M0 -5 L 0 -17 M -5 -6 L -6 -16 M 5 -6 L 6 -16', burgundy, 1.1)}
    </g>`;

  // a hanging bud: spiky olive sepals above a lilac bell with fine burgundy lines
  const bud = (x, y, angle) =>
    `<g transform="translate(${x} ${y}) rotate(${angle})">
      <path d="M-6 -1 C -8 6, -5 12, 0 15 C 5 12, 8 6, 6 -1 Z" fill="${lilac}"/>
      ${line('M-2.5 3 L -2 12 M 2.5 3 L 2 12', burgundy, 1)}
      <path d="M-6 0 L -9 -7 L -3.5 -3 L 0 -9 L 3.5 -3 L 9 -7 L 6 0 Z" fill="${olive}"/>
    </g>`;

  let s = `<g fill="none" stroke="${olive}" stroke-width="3" stroke-linecap="round">
    <path d="M0 78 C 1 40, -1 -10, 0 -46"/>
    <path d="M0 -14 C -14 -20, -26 -24, -38 -30"/><path d="M0 -14 C 14 -20, 26 -24, 38 -30"/>
    <path d="M0 26 C -18 18, -42 12, -56 20"/><path d="M0 26 C 18 18, 42 12, 56 20"/>
  </g>`;
  s += leaf(-2, 4, -158, 44, 15) + leaf(2, 4, -22, 44, 15);       // broad middle leaves
  s += leaf(-2, 66, -170, 50, 14) + leaf(2, 66, -10, 50, 14);     // base leaves
  s += leaf(-30, 15, -140, 14, 5) + leaf(30, 15, -40, 14, 5);     // little leaflets on the bud stems
  s += sideFlower(-44, -34, -32) + sideFlower(44, -34, 32);
  s += bud(-58, 24, 10) + bud(58, 24, -10);
  s += `<g transform="translate(0 -76)">${flower}</g>`;
  return s;
}

// A pixel cross: four little squares round a darker centre square.
const pixelCross = (x, y) => {
  const u = 8;
  return [[0, -1], [1, 0], [0, 1], [-1, 0]].map(([dx, dy]) =>
      `<rect x="${x + dx * u - u / 2}" y="${y + dy * u - u / 2}" width="${u}" height="${u}" fill="${SWATCH.lilac}"/>`).join('') +
    `<rect x="${x - u / 2}" y="${y - u / 2}" width="${u}" height="${u}" fill="${SWATCH.burgundy}"/>`;
};

// A column of small diamonds, touching tip to tip.
const diamondColumn = (x, top, count) => Array.from({ length: count }, (_, k) => {
  const y = top + k * 14;
  return `<path d="M${x} ${y - 7} L ${x + 6} ${y} L ${x} ${y + 7} L ${x - 6} ${y} Z" fill="${SWATCH.lilac}"/>`;
}).join('');

// Placed as on the reference card (positions as fractions of a square card). Motifs in the top third keep
// their distance from the top edge, those in the bottom third from the bottom edge, so taller phone cards
// spread them out rather than stretching them.
function referencePrints() {
  const at = (fy) => (fy < 0.35 ? fy * 1000 : fy > 0.65 ? H - (1 - fy) * 1000 : fy * H);
  const sprig = mughalSprig();
  let s = '';
  // (the upper sprig and the lowest cross are moved from their places on the reference, clear of the words)
  for (const [fx, fy] of [[0.13, 0.215], [0.787, 0.667]]) {
    s += `<g transform="translate(${fx * 1000} ${at(fy) + 10}) scale(0.72)">${sprig}</g>`;
  }
  for (const [fx, fy] of [[0.362, 0.074], onPhone() ? [0.9, 0.28] : [0.865, 0.242], [0.067, 0.307], [0.164, 0.503], onPhone() ? [0.86, 0.82] : [0.8, 0.86]]) {
    s += pixelCross(fx * 1000, at(fy));
  }
  s += diamondColumn(936, 68, 11);
  return s;
}

// The same motifs, a few of them, over an area `wide` by `high`: two sprigs in opposite corners as on the card, and here and there a cross
// or a line of diamonds. For the website's Saturday page (site.js). Each has its place: a share of the width, then units down from the
// top (or, below zero, up from the bottom); the lines of diamonds also have a length. clear(x, y, w, h) says whether something w by h may be printed there.
const GARDEN = {
  wide: { sprigs: [[0.085, 128], [0.925, -108]], crosses: [[0.27, 62], [0.6, 88], [0.045, -128], [0.39, -84], [0.965, 262]], diamonds: [[0.945, 44, 11], [0.2, -156, 7]] },
  phone: { sprigs: [[0.17, 104], [0.83, -112]], crosses: [[0.52, 56], [0.14, -72]], diamonds: [[0.9, 40, 8], [0.45, -142, 5]] },
};
function gardenPrint({ wide, high, small, clear }) {
  const { sprigs, crosses, diamonds } = GARDEN[small ? 'phone' : 'wide'], sprig = mughalSprig();
  const at = ([x, y]) => [x * wide, y < 0 ? high + y : y];
  return sprigs.map(at).map(([x, y]) => `<g transform="translate(${x} ${y + 11}) scale(0.78)">${sprig}</g>`).join('')
    + crosses.map(at).filter(([x, y]) => clear(x, y, 24, 24)).map(([x, y]) => pixelCross(x, y)).join('')
    + diamonds.map((d) => [...at(d), d[2]]).filter(([x, y, count]) => clear(x, y + 7 * (count - 1), 12, 14 * count)).map(([x, y, count]) => diamondColumn(x, y, count)).join('');
}

// The lettering of an event card, in the card's units: its lines, sizes and places. Phones (the 1600-tall cards) get far larger words,
// long ones on two lines, because Zaslia is very fine when small.
const ON_TWO_LINES = {
  'Mehendi & Welcome Party': ['Mehendi &', 'Welcome Party'], 'Wedding Ceremony': ['Wedding', 'Ceremony'], 'Andalusian Reception': ['Andalusian', 'Reception'],
  'Indian Reception & Sangeet': ['Indian Reception', '& Sangeet'], 'Hacienda Villanueva del Pitamo': ['Hacienda Villanueva', 'del Pitamo'],
};
const ZASLIA = { letter: 0.49, capital: 0.793, line: 1.12 };  // average width of a letter, height of a capital, distance between lines
const onPhone = () => H >= 1500;
const blockHeight = (lines, size) => (ZASLIA.capital + ZASLIA.line * (lines.length - 1)) * size;
const blockWidth = (lines, size) => Math.max(...lines.map((line) => line.length)) * ZASLIA.letter * size;

function lettering({ event, venue }) {
  const phone = onPhone();
  const lines = (words) => (phone && ON_TWO_LINES[words]) || [words];
  const title = { lines: lines(event), top: phone ? 170 : 178 };
  title.size = phone ? Math.min(108, 780 / blockWidth(title.lines, 1)) : event.length > 14 ? 56 : 64;
  const date = phone ? { size: 39, gap: 42 } : { size: 25.5, gap: 24.5 };
  const place = { lines: lines(venue), size: phone ? (venue.length > 20 ? 78 : 85) : venue.length > 20 ? 45 : 49 };  // on phones the hacienda's name has to clear the border of lilies
  place.top = phone ? H - 168 - blockHeight(place.lines, place.size) : H - 200 - blockHeight(place.lines, place.size) / 2;
  return { title, date, place, bottom: title.top + blockHeight(title.lines, title.size) + date.gap + 0.72 * date.size };
}

// Small flowers in the ink colour, half see-through, in staggered rows over the whole card and off its edges. The rows are
// centred on the window; a flower that would touch the window or run behind the words is left out, so the fine letters stay clear.
const FLOWER_ROWS = { across: 134, down: 74, width: 58, height: 66, opacity: 0.42 };
function scatteredFlowers(page) {
  const { width, height } = FLOWER_ROWS;
  const { title, date, place } = lettering(page), pad = onPhone() ? 12 : 9;
  const words = [title, place].flatMap(({ lines, size, top }) => lines.map((line, i) =>
    [line.length * ZASLIA.letter * size / 2, top + i * ZASLIA.line * size, top + (i * ZASLIA.line + ZASLIA.capital) * size]));
  const under = title.top + blockHeight(title.lines, title.size) + date.gap;
  words.push([page.date.length * 0.79 * date.size / 2, under, under + 0.72 * date.size]);
  const clear = (x, y) => Math.hypot(x - CX, y - CY) > 110 && !words.some(([w, top, bottom]) =>
    Math.abs(x - 500) < w + width / 2 + pad && y + height / 2 + pad > top && y - height / 2 - pad < bottom);
  return flowerRows({ wide: 1000, high: H, x: CX, y: CY, ink: page.ink, clear });
}

// The rows themselves, over an area `wide` by `high`, with a flower's place centred on (x, y). clear(x, y) says whether a flower may
// be drawn there. The website's Sunday page uses them too (site.js).
function flowerRows({ wide, high, x: midX, y: midY, ink, clear }) {
  const { across, down, height, opacity } = FLOWER_ROWS;
  // one flower, about 58 wide and 66 tall round (0, 0): a pointed bud on a stem, a small pair of leaves and a broad pair
  const half = `<path d="M0 19 C 5 9, 13 13, 17 7 C 19 9, 24 7, 29 3 C 28 10, 25 12, 24 15 C 20 16, 18 20, 13 20 C 8 21, 4 20, 0 23 Z"/>
    <path d="M0 5 C 2 -1, 7 -1, 13 -7 C 13 1, 8 6, 0 8 Z"/>
    <path d="M1.2 -9 C 5 -9, 9 -13, 9 -18 C 9 -23, 7 -26, 7.5 -30 C 3.5 -27, 2 -21, 1.2 -14 Z"/>`;
  const flower = `<path d="M-1.3 -10 H1.3 V33 H-1.3 Z"/><path d="M0 -13 C -3.4 -20, -3 -27, 0 -33 C 3 -27, 3.4 -20, 0 -13 Z"/>${half}<g transform="scale(-1 1)">${half}</g>`;
  const left = Math.ceil(midX / across), right = Math.ceil((wide - midX) / across);
  let s = '';
  for (let row = -Math.ceil(midY / down); midY + row * down < high + height; row++) {
    for (let col = -left; col <= right; col++) {
      const x = midX + (col + (row % 2 ? 0.5 : 0)) * across, y = midY + row * down;
      if (clear(x, y)) s += `<g transform="translate(${x} ${y})">${flower}</g>`;
    }
  }
  return `<g fill="${ink}" opacity="${opacity}">${s}</g>`;
}

// ---- The carved ceiling of Casa de Pilatos as fine lines (measured from ceiling.jpg) ----
// Ten-pointed gold stars in staggered rows, each ringed by ten copper petals with a painted lotus, and ten small stars. The middle star
// gives way to the window. As on the Sangeet card, a shape that would run behind the words is left out.
const CEILING = { gold: '#D2B061', copper: '#B27B4B', flower: '#A3BDBB', size: 188 };
function ceilingArt(page) {
  const phone = onPhone(), line = phone ? 2.4 : 1.7;
  const { title, date, place } = lettering(page), pad = phone ? 20 : 17;
  const words = [title, place].flatMap(({ lines, size, top }) => lines.map((line, i) =>
    [line.length * ZASLIA.letter * size / 2 + size * 0.2, top + i * ZASLIA.line * size, top + (i * ZASLIA.line + ZASLIA.capital) * size]));
  const under = title.top + blockHeight(title.lines, title.size) + date.gap;
  words.push([page.date.length * 0.79 * date.size / 2, under, under + 0.72 * date.size]);
  // a shape is left out if any of it would touch the words or the window
  const free = (pts) => pts.every(([x, y]) => Math.hypot(x - CX, y - CY) > 148 && !words.some(([w, top, bottom]) => Math.abs(x - 500) < w + pad && y > top - pad && y < bottom + pad))
    && !words.some(([w, top, bottom]) => { const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
      return Math.min(...xs) < 500 + w + pad && Math.max(...xs) > 500 - w - pad && Math.min(...ys) < bottom + pad && Math.max(...ys) > top - pad; });
  const ring = 'M' + Array.from({ length: 10 }, (_, k) => `${(CX + 157 * Math.cos(rad(k * 36))).toFixed(1)} ${(CY + 157 * Math.sin(rad(k * 36))).toFixed(1)}`).join('L') + 'Z';
  return ceilingLines({ wide: 1000, high: H, x: CX, y: CY, size: CEILING.size * (phone ? 0.98 : 1), line, free })
    + `<path d="${ring}" fill="none" stroke="${CEILING.gold}" stroke-width="${line}" stroke-linejoin="round" stroke-linecap="round" opacity="0.9"/>`;
}

// The pattern itself, over an area `wide` by `high`, with a big star centred on (x, y) and `size` from a big star to its ring of small ones.
// free(points) says whether a shape may be drawn there. The website's Saturday page uses it too (site.js).
function ceilingLines({ wide, high, x: midX, y: midY, size: R, line, free }) {
  const { gold, copper, flower } = CEILING, apart = 1.902 * R;
  const dx = apart * Math.sin(rad(36)), dy = apart * Math.cos(rad(36));
  const drawn = { gold: '', copper: '', flower: '' };
  const outlineOf = (pts) => 'M' + pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L') + 'Z';
  const clear = (pts) => pts.some(([x, y]) => x > 0 && x < wide && y > 0 && y < high) && free(pts);
  const across = Math.ceil(Math.max(midX, wide - midX) / (2 * dx)) + 1, down = Math.ceil(Math.max(midY, high - midY) / dy) + 1;
  // points given as (outwards, sideways) in star sizes, seen from (x, y) looking towards `deg`
  const around = (x, y, deg, pts) => pts.map(([r, t]) => [x + R * (r * Math.cos(rad(deg)) - t * Math.sin(rad(deg))), y + R * (r * Math.sin(rad(deg)) + t * Math.cos(rad(deg)))]);
  const star = (x, y, r, count, waist, deg) => Array.from({ length: count * 2 }, (_, k) => { const a = rad(deg + (k * 180) / count), q = R * (k % 2 ? r * waist : r); return [x + q * Math.cos(a), y + q * Math.sin(a)]; });
  const add = (kind, pts, extra = '') => { if (clear(pts)) drawn[kind] += outlineOf(pts) + extra; };
  const PETAL = [[0.86, 0], [0.79, 0.163], [0.585, 0.163], [0.375, 0], [0.585, -0.163], [0.79, -0.163]];
  const SHORT = [[0.52, 0], [0.45, 0.163], [0.285, 0.163], [0.1, 0], [0.285, -0.163], [0.45, -0.163]];
  const petal = (x, y, deg, shape, middle) => {
    const pts = around(x, y, deg, shape); if (!clear(pts)) return;
    drawn.copper += outlineOf(pts);
    // the painted lotus: three leaves opening outwards
    for (const [turn, long] of [[0, 0.17], [38, 0.13], [-38, 0.13]]) {
      const c = Math.cos(rad(turn)), s = Math.sin(rad(turn)), at = (r, t) => { const [[px, py]] = around(x, y, deg, [[middle + r * c - t * s, r * s + t * c]]); return `${px.toFixed(1)} ${py.toFixed(1)}`; };
      drawn.flower += `M${at(0, 0)}Q${at(long * 0.55, 0.05)} ${at(long, 0)}Q${at(long * 0.55, -0.05)} ${at(0, 0)}Z`;
    }
  };
  const seen = new Set();
  for (let j = -down; j <= down; j++) for (let i = -across; i <= across; i++) {
    const x = midX + (2 * i + (j % 2 ? 1 : 0)) * dx, y = midY + j * dy;
    if (y < -R * 1.1 || y > high + R * 1.1 || x < -R * 1.1 || x > wide + R * 1.1) continue;
    const big = star(x, y, 0.235, 10, 0.68, -90);
    if (clear(big)) drawn.gold += outlineOf(big) + big.map(([a, b], k) => k % 2 ? '' : `M${x.toFixed(1)} ${y.toFixed(1)}L${a.toFixed(1)} ${b.toFixed(1)}`).join('');
    for (let k = 0; k < 10; k++) {
      const a = k * 36, [vx, vy] = [x + R * Math.cos(rad(a)), y + R * Math.sin(rad(a))], key = `${Math.round(vx / 4)} ${Math.round(vy / 4)}`;
      if (![0, 1, -1].some((p) => [0, 1, -1].some((q) => seen.has(`${Math.round(vx / 4) + p} ${Math.round(vy / 4) + q}`)))) { seen.add(key); add('gold', star(vx, vy, 0.092, 5, 0.42, a + 180)); }
      petal(x, y, a + 18, PETAL, 0.6);
      if ([a - 18, a + 18].every((turn) => clear(around(x, y, turn, PETAL)))) add('gold', around(x, y, a, [[0.36, 0], [0.41, 0.042], [0.53, 0], [0.41, -0.042]]));
    }
  }
  for (let j = -down; j <= down; j++) for (let i = -across - 1; i <= across; i++) {     // the pairs of petals between four big stars
    const x = midX + (2 * i + (j % 2 ? 0 : 1)) * dx, y = midY + j * dy;
    petal(x, y, 90, SHORT, 0.29); petal(x, y, -90, SHORT, 0.29);
  }
  const path = (d, colour, opacity) => `<path d="${d}" fill="none" stroke="${colour}" stroke-width="${line}" stroke-linejoin="round" stroke-linecap="round" opacity="${opacity}"/>`;
  return path(drawn.copper, copper, 0.75) + path(drawn.flower, flower, 0.8) + path(drawn.gold, gold, 1);
}

// The outline of the Mehendi window (mehendiFrame) drawn out to any width and height: a flat tab in the middle of each side,
// a small step in at its ends, and two scallops round each corner. The step keeps its size, so it shows on small panels too (`least` is its smallest size).
function framePanel(x, y, wide, high, least = 9) {
  const W = wide / 2, B = high / 2, step = Math.max(0.066 * B, least), tab = 0.3 * B, curve = B - step - tab;
  // the window's own corner, from the end of one tab to the end of the next, measured 0 to 1 across and up
  const r = (d) => (0.985 + 0.12 * Math.pow(Math.abs(Math.sin((Math.PI * (d - 18.5)) / 26.5)), 0.6));
  const [lo, hi] = [r(18.5) * Math.sin(rad(18.5)), r(18.5) * Math.cos(rad(18.5))];
  const corner = Array.from({ length: 49 }, (_, k) => {
    const d = 18.5 + (k * 53) / 48;
    return [W - step - curve + ((r(d) * Math.cos(rad(d)) - lo) / (hi - lo)) * curve, tab + ((r(d) * Math.sin(rad(d)) - lo) / (hi - lo)) * curve];
  });
  const quarter = [[W, 0], [W, tab], ...corner, [W - step - curve, B]];
  const half = [...quarter, ...quarter.map(([a, b]) => [-a, b]).reverse()];
  return toPath([...half, ...half.map(([a, b]) => [-a, -b])].map(([a, b]) => [x + a, y + b]));
}

// Panels behind the event title and the venue in the shape of the page's window (and a matching panel around the window
// when asked), like little printed labels, so the words read clearly over a pattern.
function wordPanels(page, fill, edge, aroundWindow) {
  const look = `fill="${fill}" stroke="${edge}" stroke-width="2.5"`, phone = onPhone();
  const { title, date, place, bottom } = lettering(page);
  const panel = (top, height, width) =>
    `<path d="${framePanel(500, top + height / 2, width, height)}" stroke-linejoin="round" ${look}/>`;
  const pad = phone ? 46 : 29, small = phone ? 34 : 21;
  const wide = Math.max(blockWidth(title.lines, title.size), page.date.length * 0.79 * date.size) + (phone ? 150 : 112);
  return (aroundWindow ? `<path d="${toPath(outline(page.window, 26))}" ${look}/>` : '') +
    panel(title.top - pad, bottom - title.top + 2 * pad, wide) +
    panel(place.top - small, blockHeight(place.lines, place.size) + 2 * small, blockWidth(place.lines, place.size) + (phone ? 110 : 74));
}

// The pattern over the whole card, with clear burgundy panels edged in lilac around the window and words.
function patternArt(page, id) {
  return `<defs>${trellisPattern(id)}</defs><rect width="1000" height="${H}" fill="url(#${id})"/>` +
    wordPanels(page, page.paper, SWATCH.lilac, true);
}

// The window itself: everything except the shape is paper (alpha mask).
function windowMask(shape) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 ${H}" preserveAspectRatio="none">` +
    `<path fill-rule="evenodd" fill="#000" d="M0 0H1000V${H}H0Z ${toPath(outline(shape))}"/></svg>`;
  return `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
}

// ---- Letter-fitting for titles set in Zaslia ----
// The font joins S to a neighbouring A with a big loop, but leaves the other letters of the word where they were. That is fine at
// the start of a word (Saturday); inside one (Casa, Pheras, Taste, Proposal) it left holes, so here the letters on either side are
// spaced by hand to fit the loop. It also mends two pairs the font misjudges: SW, and V after the joined RS.
// loops = false uses the plain S inside words instead, for small labels with the font's joined letters switched off.
// Spaces are in thousandths of the type size, measured from the letters' own widths. Returns HTML.
// Suraj and Suri get the same looped S as Saturday. The font only has it joined to an A, so it is drawn here, with its arm
// reaching the U instead. It sits in the line like a letter: 0.7em wide, standing on the baseline, the loop hanging below.
// Two more fine bars, like Caroline's, cross the A of Suraj; Suri has no A, so there they join the stem and leg of the R.
const FINE_BARS = { suraj: 'M2122 337.75H2319V346.25H2122ZM2106 278.75H2335V287.25H2106Z',
  suri: 'M1470 337.75H1664V346.25H1470ZM1470 278.75H1684V287.25H1470Z' };
const loopedS = (name) => `<svg class="looped-s" viewBox="0 -500 700 500" style="display: inline; position: static; width: 0.7em; height: 0.5em; overflow: visible; vertical-align: baseline" aria-hidden="true"><path transform="scale(1 -1)" fill="currentColor" fill-rule="evenodd" d="M385-324H374C305-324 237-307 182-276C72-215 20-91 20 18C20 154 104 274 246 321C301 339 363 348 428 354C362 395 296 455 296 536C296 547 297 559 300 571C317 652 389 697 468 698C569 698 622 644 659 562L579 413L576 415C598 468 607 506 607 537C607 566 600 589 588 614C564 664 522 690 468 690L456 689C389 686 321 623 321 550C321 532 325 514 334 496C363 435 431 399 502 359C624 363 721 365 806 408V397C721 354 624 355 516 352C601 304 688 250 715 142C723 111 726 80 726 49C726-139 594-319 385-324ZM386-316C580-311 689-141 689 29C689 62 685 95 677 127C646 244 535 290 440 347C371 341 306 332 248 313C109 267 29 151 29 18C29-40 45-105 79-164C141-269 258-316 375-316Z"/><path transform="scale(1 -1)" fill="currentColor" d="${FINE_BARS[name]}"/></svg>`;
// The star in Caroline's C, only on the invitation's cover and the home page: put it right before "Caroline" or "Caro" in Zaslia.
// Two more fine bars cross the A, and the lowest runs out through the opening of the C to the star. It takes up no room of its own.
const STAR_IN_C = '<svg class="star-in-c" viewBox="0 -500 1195 500" style="display: inline; position: static; max-width: none; width: 1.195em; height: 0.5em; margin-right: -1.195em; overflow: visible; vertical-align: baseline" aria-hidden="true"><path transform="scale(1 -1)" fill="currentColor" d="M420.0 283.0L310.8 290.5L283.8 283.0L310.8 275.5ZM350.8 343.8L294.4 298.0L287.1 280.1L305.0 287.4ZM290.0 413.0L282.5 303.8L290.0 276.8L297.5 303.8ZM229.2 343.8L275.0 287.4L292.9 280.1L285.6 298.0ZM160.0 283.0L269.2 275.5L296.2 283.0L269.2 290.5ZM229.2 222.2L285.6 268.0L292.9 285.9L275.0 278.6ZM290.0 153.0L297.5 262.2L290.0 289.2L282.5 262.2ZM350.8 222.2L305.0 278.6L287.1 285.9L294.4 268.0ZM299 283A9 9 0 1 1 281 283A9 9 0 1 1 299 283ZM290 278.75H954V287.25H290ZM743 337.75H940V346.25H743Z"/></svg>';
function letterfit(text, loops = true) {
  // AS: the loop springs from the A before it. SA: the loop swings back round the letter before it, like two linked rings.
  const BEFORE_AS = { C: -75, R: -62, T: -118 }, AFTER_AS = { A: -24, T: -46 }, BEFORE_SA = { O: -190 };
  const BEFORE_S = { A: -76, E: 32, L: 35, N: -40, O: 5 }, AFTER_S = { A: -74, T: -36 };
  const up = text.toUpperCase();
  const isLetter = (c) => !!c && c !== ' ' && c !== '&';
  // a piece with its own kerning setting is set by itself, so the font can neither join it to its neighbours nor kern it
  const fitted = (letters, left, right, joined = false) => `<span style="font-kerning: none;${joined ? '' : ' font-variant-ligatures: none;'} margin: 0 ${(right || 0) / 1000}em 0 ${(left || 0) / 1000}em">${letters}</span>`;
  let html = '';
  for (let i = 0; i < text.length; i++) {
    const [a, b, d] = [up[i - 1], up[i], up[i + 1]], pair = text.slice(i, i + 2);
    const name = loops && !isLetter(a) && /^(Suraj|Suri)\b/i.exec(text.slice(i));
    if (name) {
      const rest = name[0].slice(1).replace(/a(?=j)/i, (c) => fitted(c, -48, -84));   // the A sits a little closer to the R's tail
      html += `<span role="img" aria-label="${name[0]}" style="white-space: nowrap">${loopedS(name[0].toLowerCase())}${rest}</span>`; i += name[0].length - 1;
    }
    else if (loops && b === 'A' && d === 'S' && isLetter(a)) { html += fitted(pair, BEFORE_AS[a], AFTER_AS[up[i + 2]], true); i++; }
    else if (loops && b === 'S' && d === 'A' && isLetter(a)) { html += fitted(pair, BEFORE_SA[a], 0, true); i++; }
    else if (b === 'S' && (a === 'A' || d === 'A') && isLetter(a)) html += fitted(text[i], BEFORE_S[a], AFTER_S[d]);
    else if (b === 'A' && a === 'R' && d === 'S') html += fitted(text[i], -54, 0);   // the R's tail runs into the foot of the A
    else if (b === 'W' && a === 'S') html += fitted(text[i], -88, 5);
    else if (b === 'V' && a === 'S' && up[i - 2] === 'R') html += fitted(text[i], -80, 0);
    else html += b === '&' ? '<span class="amp">&amp;</span>' : text[i];
  }
  return html;
}

// ---- The wedding logo (drawn by tools/landing/logo.py, which writes the c and s lines here), tip at 483 units ----
const LOGO = {
  outline: 'M-229.43 -315.78A241.00 241.00 0 0 1 229.43 -315.78A241.00 241.00 0 0 1 371.22 120.62A241.00 241.00 0 0 1 0.00 390.33A241.00 241.00 0 0 1 -371.22 120.62A241.00 241.00 0 0 1 -229.43 -315.78Z',
  c: 'M-170.33 -155.54C-176.81 -178.88 -180.04 -203.64 -180.04 -228.40C-180.04 -332.31 -123.13 -435.70 -9.82 -435.70 L-8.25 -435.70 C64.85 -435.70 113.94 -392.88 140.04 -334.92 L88.87 -239.37 L87.31 -240.41 C102.45 -277.48 110.80 -307.25 110.80 -331.79 C110.80 -345.37 108.19 -357.38 102.97 -367.82 C77.91 -405.94 40.83 -431.52 -9.30 -431.52 C-108.51 -431.52 -158.11 -330.22 -158.11 -228.92C-158.11 -206.69 -155.72 -184.45 -150.94 -163.29ZM-161.26 -128.93C-136.17 -67.62 -85.92 -21.62 -10.34 -21.62L-8.25 -21.62 L-8.25 -26.32 L-9.30 -26.32C-77.23 -26.32 -121.91 -73.82 -143.32 -136.29Z',
  s: 'M-18.17 -435.70 C-59.95 -434.66 -97.54 -412.72 -106.94 -369.91 C-108.51 -363.12 -109.03 -357.38 -109.03 -351.11 C-109.03 -337.53 -105.37 -325.52 -99.63 -314.04 C-73.52 -261.30 10.55 -237.28 60.67 -189.76 C85.22 -166.78 95.14 -142.24 95.14 -119.27 C95.14 -69.14 46.58 -26.32 -7.73 -26.32 L-8.77 -21.62 C53.89 -21.62 114.98 -68.09 114.98 -126.58 C114.98 -151.12 104.01 -177.75 77.91 -203.86 C26.21 -255.55 -64.65 -279.57 -89.19 -330.74 C-93.89 -340.14 -95.98 -349.54 -95.98 -358.94 C-95.98 -399.67 -58.90 -431.52 -19.22 -431.52 Z',
};
// The logo's swirling lines, centred on (0, 0). `extra` thickens them for small sizes.
const logoLines = (colour, extra = 0) => [0, 72, 144, 216, 288].map((turn) =>
  `<g transform="rotate(${turn})"><path d="${LOGO.c}"/><path d="${LOGO.s}"/></g>`).join('')
  .replace(/^/, `<g fill="${colour}" stroke="${colour}" stroke-width="${extra}" stroke-linejoin="round">`) + '</g>';

// ---- Layered windows for the website pages ----
let artCount = 0;
const insetShadow = (id) => `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%">
    <feOffset in="SourceAlpha" dx="0" dy="4"/><feGaussianBlur stdDeviation="4" result="moved"/>
    <feFlood flood-color="#1a0d06" flood-opacity="0.6"/><feComposite in2="moved" operator="out"/>
    <feComposite in2="SourceAlpha" operator="in"/></filter>`;

// The mandala as seen through card `from`'s window: that window and every smaller one beneath it.
function mandala(from) {
  const id = `mandala-${++artCount}`;
  let defs = insetShadow(`${id}-in`), body = '';
  for (let k = from; k < SHEETS.length; k++) {
    const d = toPath(outline(SHEETS[k].window)), under = SHEETS[k + 1];
    let fill = under ? under.paper : BACK.paper;
    if (under && under.pattern) { defs += trellisPattern(`${id}-t`); body += `<path d="${d}" fill="${fill}"/>`; fill = `url(#${id}-t)`; }
    body += `<path d="${d}" fill="${fill}"/>`;
    body += `<path d="${d}" filter="url(#${id}-in)"/>`;
  }
  SHAPES.backFlower = flowerR(28);
  body += `<path d="${toPath(outline('backFlower'))}" fill="${BACK.flower}"/>`;
  return artSvg(SHEETS[from].window, defs, body);
}

// One window of the given shape, cut through to a photo.
function photoWindow(shape, src, width, aspect, fx, fy) {
  const id = `window-${++artCount}`, d = toPath(outline(shape)), h = width * aspect;
  return artSvg(shape, `${insetShadow(`${id}-in`)}<clipPath id="${id}-c"><path d="${d}"/></clipPath>`,
    `<image href="${src}" x="${CX - fx * width}" y="${CY - fy * h}" width="${width}" height="${h}" preserveAspectRatio="none" clip-path="url(#${id}-c)"/>
     <path d="${d}" filter="url(#${id}-in)"/>`);
}

function artSvg(shape, defs, body) {
  const reach = Math.max(...outline(shape).map(([x, y]) => Math.hypot(x - CX, y - CY))) + 3;
  return `<svg viewBox="${CX - reach} ${CY - reach} ${2 * reach} ${2 * reach}" aria-hidden="true"><defs>${defs}</defs>${body}</svg>`;
}
