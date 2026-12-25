// Shared artwork: the invitation cards' palette, window shapes, patterns and motifs.
// Used by invitation.html and by the website pages (site.js), so both draw exactly the same art.

// ---------------------------------------------------------------------------------------
// The invitation's cards, top to bottom. Each sheet's window (cut-out) is smaller than the one
// above, so together they build a layered mandala; the outermost window is the flower logo.
// Sheet 0 is the cover; each later sheet is one event.
// ---------------------------------------------------------------------------------------
const NAMES = 'Caroline & Suraj';
// Colours from Caroline's swatch card: olive #858248, lilac #937C91, blue #8494A1,
// cream #D7CFBE, burgundy #491B12, dark brown #2D2011.
const SWATCH = { olive: '#858248', lilac: '#937C91', blue: '#8494A1', cream: '#D7CFBE', burgundy: '#491B12', brown: '#2D2011' };
const SHEETS = [
  { event: null, paper: SWATCH.lilac, ink: SWATCH.cream, accent: SWATCH.cream, window: 'flower' },
  // Printed all over with Caroline's Mughal floral trellis (recoloured) instead of the border and sprigs.
  { event: 'Mehendi & Welcome Party', venue: 'Faena River Club',
    paper: SWATCH.burgundy, ink: SWATCH.cream, accent: SWATCH.cream, window: 'mehendiFrame', pattern: 'trellis' },
  // Two flowering sprigs, little pixel crosses and a column of diamonds, placed as on the Mehendi reference card.
  { event: 'Wedding Ceremony', venue: 'Casa de Pilatos', paper: SWATCH.cream, ink: SWATCH.olive, accent: SWATCH.olive, window: 'gardenOctagon',
    prints: 'sprigsAndPixels' },
  // Printed with the venue ceiling, its twelve-pointed star centred behind this card's window.
  // Words in blue oval panels, no corner sprigs.
  { event: 'Reception', venue: 'Casa de Pilatos', paper: '#3a2a1c', ink: SWATCH.cream, accent: SWATCH.cream, window: 'fountain',
    panels: { fill: SWATCH.blue, edge: SWATCH.cream },
    // aspect = photo height / width; (fx, fy) = the star's centre in the photo; minZoom = photo width in card widths
    photo: { src: 'ceiling.jpg', aspect: 4032 / 3024, fx: 1468 / 3024, fy: 1992 / 4032, minZoom: 1.03 } },
  // A printed border of lilies on wavy stripes (Caroline's fabric reference), no corner sprigs.
  { event: 'Pheras', venue: 'Hacienda Villanueva del Pitamo',
    paper: SWATCH.olive, ink: SWATCH.cream, accent: SWATCH.cream, window: 'square', border: 'lilies' },
  { event: 'Reception & Sangeet', venue: 'Hacienda Villanueva del Pitamo', paper: SWATCH.blue, ink: SWATCH.burgundy, accent: SWATCH.burgundy, window: 'weddingQuatrefoil' },
];
// The back of the invitation, seen through the last card's window.
const BACK = { paper: SWATCH.brown, flower: SWATCH.cream };

// Page coordinates: 1000 across, H down (1000 for a square card, more for a tall phone card).
// The mandala is centred at (CX, CY), the exact centre of the card.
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

// ---- Paper grain: a soft speckled texture, multiplied over each sheet's colour ----
function paperGrain() {
  const size = 220, c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d'), img = g.createImageData(size, size);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < size * size; i++) {
    const v = 236 + rnd() * 19 - (rnd() < 0.012 ? 18 : 0);
    img.data.set([v, v, v, 255], i * 4);
  }
  g.putImageData(img, 0, 0);
  return c.toDataURL();
}
const GRAIN = `url(${paperGrain()})`;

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

// A little flowering sprig for each inner corner.
function sprig(ink, accent) {
  let s = `<path d="M0 0 C 30 8, 52 26, 64 58 M18 6 C 26 -10, 44 -14, 58 -8 M34 22 C 50 18, 66 24, 76 36"
                 fill="none" stroke="${ink}" stroke-width="2.2" stroke-linecap="round"/>`;
  s += petal(46, 34, 40, 9, 3.6, ink) + petal(30, 8, -20, 9, 3.6, ink) + petal(62, 44, 70, 8, 3.2, ink);
  s += smallBloom(0, 0, 11, accent, ink) + smallBloom(58, -8, 7, accent, ink) + smallBloom(76, 36, 6, accent, ink);
  return s;
}

function corners(ink, accent) {
  const one = sprig(ink, accent), d = 118;
  return [[d, d, 1, 1], [1000 - d, d, -1, 1], [d, H - d, 1, -1], [1000 - d, H - d, -1, -1]]
    .map(([x, y, sx, sy]) => `<g transform="translate(${x} ${y}) scale(${sx} ${sy})">${one}</g>`).join('');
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
// lily-border.png is one repeat, 392 x 317 px, with a lily bouquet centred at (196, 120). It runs round the
// card in a band about 8% of the card's width (as on the Sangeet reference card), lilies centred in the band.
const LILY = { src: 'lily-border.png', width: 392, height: 317, cx: 196, cy: 120, scale: 0.287, band: 80 };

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
  // (the upper sprig sits a little further left than on the reference, clear of the longer title)
  for (const [fx, fy] of [[0.13, 0.215], [0.787, 0.667]]) {
    s += `<g transform="translate(${fx * 1000} ${at(fy) + 10}) scale(0.72)">${sprig}</g>`;
  }
  for (const [fx, fy] of [[0.362, 0.074], [0.865, 0.242], [0.067, 0.307], [0.164, 0.503], [0.675, 0.78]]) {
    s += pixelCross(fx * 1000, at(fy));
  }
  s += diamondColumn(936, 68, 11);
  return s;
}

// Oval panels behind the event title and the venue (and a matching panel around the window when asked),
// like little printed labels, so the words read clearly over a pattern or photo.
function wordPanels(page, fill, edge, aroundWindow) {
  const panel = `fill="${fill}" stroke="${edge}" stroke-width="2.5"`;
  let s = aroundWindow ? `<path d="${toPath(outline(page.window, 26))}" ${panel}/>` : '';
  const titleY = 185 - 30, venueY = H - 215 - 22;
  const titleWidth = Math.max(400, 100 + page.event.length * 28);
  s += `<rect x="${500 - titleWidth / 2}" y="${titleY}" width="${titleWidth}" height="106" rx="53" ${panel}/>`;
  if (page.venue) {
    const width = 60 + page.venue.length * 20;
    s += `<rect x="${500 - width / 2}" y="${venueY}" width="${width}" height="72" rx="36" ${panel}/>`;
  }
  return s;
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

// ---- The wedding logo (hand-traced; the master copy is tools/landing/geom.json), tip at 483 units ----
const LOGO = {
  outline: 'M-229.43 -315.78A241.00 241.00 0 0 1 229.43 -315.78A241.00 241.00 0 0 1 371.22 120.62A241.00 241.00 0 0 1 0.00 390.33A241.00 241.00 0 0 1 -371.22 120.62A241.00 241.00 0 0 1 -229.43 -315.78Z',
  c: 'M149.7 -352.8L149.0 -354.7L148.1 -356.6L147.3 -358.5L146.4 -360.4L145.5 -362.2L144.5 -364.1L143.5 -365.9L142.5 -367.7L141.4 -369.4L140.3 -371.2L139.2 -372.9L138.0 -374.6L136.9 -376.3L135.7 -377.9L134.4 -379.6L133.2 -381.2L131.9 -382.8L130.6 -384.4L129.3 -385.9L127.9 -387.5L126.5 -389.0L125.2 -390.5L123.7 -392.0L122.3 -393.4L120.9 -394.8L119.4 -396.3L117.9 -397.6L116.4 -399.0L114.8 -400.4L113.3 -401.7L111.7 -403.0L110.1 -404.3L108.6 -405.5L106.9 -406.8L105.3 -408.0L103.7 -409.2L102.0 -410.4L100.3 -411.5L98.6 -412.6L96.9 -413.7L95.2 -414.8L93.5 -415.9L91.7 -416.9L89.9 -417.9L88.2 -418.9L86.4 -419.9L84.6 -420.8L82.8 -421.8L80.9 -422.7L79.1 -423.5L77.2 -424.4L75.4 -425.2L73.5 -426.0L71.6 -426.8L69.7 -427.5L67.8 -428.2L65.9 -428.9L64.0 -429.6L62.1 -430.2L60.1 -430.9L58.2 -431.4L56.2 -432.0L54.3 -432.6L52.3 -433.1L50.3 -433.6L48.4 -434.0L46.4 -434.5L44.4 -434.9L42.4 -435.3L40.4 -435.7L38.4 -436.0L36.4 -436.3L34.4 -436.6L32.4 -436.9L30.4 -437.1L28.3 -437.4L26.3 -437.6L24.3 -437.7L22.3 -437.9L20.2 -438.0L18.2 -438.1L16.2 -438.2L14.2 -438.3L12.1 -438.3L10.1 -438.3L8.1 -438.3L6.0 -438.3L4.0 -438.2L2.0 -438.1L-0.0 -438.0L-2.1 -437.9L-4.1 -437.7L-6.1 -437.6L-8.1 -437.4L-10.2 -437.2L-12.2 -436.9L-14.2 -436.7L-16.2 -436.4L-18.2 -436.1L-20.2 -435.7L-22.2 -435.4L-24.2 -435.0L-26.2 -434.6L-28.2 -434.2L-30.1 -433.7L-32.1 -433.3L-34.1 -432.8L-36.1 -432.3L-38.0 -431.8L-40.0 -431.2L-41.9 -430.6L-43.9 -430.0L-45.8 -429.4L-47.7 -428.7L-49.6 -428.1L-51.5 -427.4L-53.4 -426.7L-55.3 -425.9L-57.2 -425.2L-59.1 -424.4L-60.9 -423.6L-62.8 -422.8L-64.6 -421.9L-66.5 -421.0L-68.3 -420.1L-70.1 -419.2L-71.9 -418.3L-73.7 -417.3L-75.5 -416.3L-77.2 -415.3L-79.0 -414.3L-80.7 -413.2L-82.4 -412.1L-84.1 -411.0L-85.8 -409.9L-87.5 -408.7L-89.2 -407.6L-90.8 -406.4L-92.5 -405.2L-94.1 -404.0L-95.7 -402.7L-97.3 -401.5L-98.8 -400.2L-100.4 -398.9L-102.0 -397.6L-103.5 -396.2L-105.0 -394.9L-106.5 -393.5L-108.0 -392.1L-109.4 -390.7L-110.9 -389.3L-112.3 -387.9L-113.8 -386.4L-115.2 -385.0L-116.6 -383.5L-117.9 -382.0L-119.3 -380.5L-120.6 -379.0L-122.0 -377.5L-123.3 -375.9L-124.6 -374.4L-125.9 -372.8L-127.1 -371.2L-128.4 -369.6L-129.6 -368.0L-130.9 -366.4L-132.1 -364.8L-133.3 -363.2L-134.5 -361.5L-135.6 -359.9L-136.8 -358.2L-137.9 -356.5L-139.0 -354.8L-140.1 -353.1L-141.2 -351.4L-142.3 -349.7L-143.3 -348.0L-144.4 -346.2L-145.4 -344.5L-146.4 -342.7L-147.4 -341.0L-148.4 -339.2L-149.4 -337.4L-150.3 -335.6L-151.2 -333.8L-152.2 -332.0L-153.1 -330.2L-153.9 -328.3L-154.8 -326.5L-155.6 -324.7L-156.5 -322.8L-157.3 -320.9L-158.1 -319.1L-158.9 -317.2L-159.6 -315.3L-160.4 -313.4L-161.1 -311.5L-161.8 -309.6L-162.5 -307.7L-163.2 -305.8L-163.9 -303.9L-164.5 -301.9L-165.1 -300.0L-165.8 -298.1L-166.3 -296.1L-166.9 -294.2L-167.5 -292.2L-168.0 -290.2L-168.5 -288.3L-169.0 -286.3L-169.5 -284.3L-170.0 -282.3L-170.4 -280.3L-170.8 -278.3L-171.2 -276.4L-171.6 -274.3L-172.0 -272.3L-172.3 -270.3L-172.7 -268.3L-173.0 -266.3L-173.3 -264.3L-173.6 -262.3L-173.8 -260.3L-174.0 -258.2L-174.3 -256.2L-174.5 -254.2L-174.6 -252.1L-174.8 -250.1L-175.0 -248.1L-175.1 -246.1L-175.2 -244.0L-175.3 -242.0L-175.4 -239.9L-175.4 -237.9L-175.4 -235.9L-175.5 -233.8L-175.5 -231.8L-175.4 -229.8L-175.4 -227.7L-175.4 -225.7L-175.3 -223.7L-175.2 -221.6L-175.1 -219.6L-175.0 -217.6L-174.9 -215.5L-174.7 -213.5L-174.5 -211.5L-174.4 -209.5L-174.2 -207.4L-173.9 -205.4L-173.7 -203.4L-173.5 -201.4L-173.2 -199.4L-172.9 -197.4L-172.7 -195.4L-172.4 -193.3L-172.1 -191.3L-171.7 -189.4L-171.4 -187.4L-171.2 -185.9L-162.7 -187.2L-162.9 -188.7L-163.1 -190.6L-163.4 -192.6L-163.7 -194.6L-163.9 -196.5L-164.1 -198.5L-164.4 -200.4L-164.6 -202.4L-164.8 -204.4L-165.0 -206.3L-165.1 -208.3L-165.3 -210.2L-165.4 -212.2L-165.6 -214.2L-165.7 -216.1L-165.8 -218.1L-165.9 -220.1L-166.0 -222.0L-166.0 -224.0L-166.1 -225.9L-166.1 -227.9L-166.2 -229.9L-166.2 -231.8L-166.2 -233.8L-166.2 -235.8L-166.1 -237.7L-166.1 -239.7L-166.1 -241.7L-166.0 -243.6L-165.9 -245.6L-165.8 -247.5L-165.7 -249.5L-165.6 -251.5L-165.4 -253.4L-165.3 -255.4L-165.1 -257.3L-164.9 -259.3L-164.7 -261.2L-164.5 -263.2L-164.3 -265.1L-164.0 -267.1L-163.8 -269.0L-163.5 -271.0L-163.2 -272.9L-162.9 -274.8L-162.6 -276.8L-162.3 -278.7L-161.9 -280.6L-161.5 -282.6L-161.1 -284.5L-160.7 -286.4L-160.3 -288.3L-159.9 -290.3L-159.4 -292.2L-158.9 -294.1L-158.4 -296.0L-157.9 -297.9L-157.4 -299.8L-156.9 -301.7L-156.3 -303.5L-155.7 -305.4L-155.1 -307.3L-154.5 -309.2L-153.9 -311.0L-153.2 -312.9L-152.5 -314.7L-151.9 -316.6L-151.1 -318.4L-150.4 -320.2L-149.7 -322.1L-148.9 -323.9L-148.1 -325.7L-147.3 -327.5L-146.5 -329.3L-145.7 -331.1L-144.8 -332.8L-144.0 -334.6L-143.1 -336.4L-142.2 -338.1L-141.3 -339.9L-140.3 -341.6L-139.4 -343.3L-138.4 -345.0L-137.4 -346.8L-136.4 -348.4L-135.4 -350.1L-134.3 -351.8L-133.3 -353.5L-132.2 -355.1L-131.1 -356.8L-130.0 -358.4L-128.9 -360.0L-127.7 -361.7L-126.6 -363.3L-125.4 -364.8L-124.2 -366.4L-123.0 -368.0L-121.8 -369.5L-120.6 -371.1L-119.3 -372.6L-118.0 -374.1L-116.8 -375.6L-115.5 -377.1L-114.2 -378.6L-112.8 -380.0L-111.5 -381.5L-110.1 -382.9L-108.7 -384.3L-107.4 -385.7L-105.9 -387.1L-104.5 -388.5L-103.1 -389.8L-101.6 -391.2L-100.2 -392.5L-98.7 -393.8L-97.2 -395.1L-95.7 -396.3L-94.2 -397.6L-92.6 -398.8L-91.1 -400.0L-89.5 -401.2L-87.9 -402.4L-86.3 -403.5L-84.7 -404.7L-83.1 -405.8L-81.4 -406.9L-79.8 -407.9L-78.1 -409.0L-76.4 -410.0L-74.7 -411.0L-73.0 -412.0L-71.3 -412.9L-69.6 -413.8L-67.8 -414.8L-66.1 -415.6L-64.3 -416.5L-62.5 -417.4L-60.7 -418.2L-58.9 -419.0L-57.1 -419.7L-55.3 -420.5L-53.5 -421.2L-51.6 -421.9L-49.8 -422.6L-47.9 -423.3L-46.1 -423.9L-44.2 -424.5L-42.3 -425.1L-40.4 -425.7L-38.5 -426.3L-36.6 -426.8L-34.7 -427.3L-32.8 -427.8L-30.9 -428.3L-29.0 -428.7L-27.1 -429.1L-25.1 -429.5L-23.2 -429.9L-21.3 -430.3L-19.3 -430.6L-17.4 -430.9L-15.4 -431.2L-13.5 -431.5L-11.5 -431.7L-9.6 -431.9L-7.6 -432.1L-5.6 -432.3L-3.7 -432.5L-1.7 -432.6L0.2 -432.8L2.2 -432.9L4.2 -432.9L6.2 -433.0L8.1 -433.0L10.1 -433.0L12.1 -433.0L14.0 -433.0L16.0 -432.9L18.0 -432.9L19.9 -432.8L21.9 -432.6L23.9 -432.5L25.8 -432.3L27.8 -432.1L29.8 -431.9L31.7 -431.7L33.7 -431.4L35.6 -431.2L37.6 -430.9L39.5 -430.5L41.4 -430.2L43.4 -429.8L45.3 -429.4L47.2 -429.0L49.1 -428.5L51.0 -428.1L52.9 -427.6L54.8 -427.1L56.7 -426.5L58.6 -426.0L60.5 -425.4L62.4 -424.7L64.2 -424.1L66.1 -423.4L67.9 -422.8L69.7 -422.0L71.6 -421.3L73.4 -420.5L75.2 -419.7L77.0 -418.9L78.7 -418.1L80.5 -417.2L82.3 -416.3L84.0 -415.4L85.7 -414.5L87.4 -413.5L89.1 -412.5L90.8 -411.5L92.5 -410.5L94.2 -409.4L95.8 -408.4L97.4 -407.3L99.0 -406.1L100.6 -405.0L102.2 -403.8L103.8 -402.6L105.3 -401.4L106.9 -400.2L108.4 -398.9L109.9 -397.7L111.3 -396.4L112.8 -395.1L114.2 -393.7L115.6 -392.4L117.0 -391.0L118.4 -389.6L119.7 -388.1L121.1 -386.7L122.4 -385.2L123.6 -383.8L124.9 -382.3L126.1 -380.7L127.3 -379.2L128.5 -377.6L129.6 -376.1L130.8 -374.5L131.8 -372.8L132.9 -371.2L133.9 -369.6L134.9 -367.9L135.9 -366.2L136.8 -364.5L137.7 -362.8L138.6 -361.0L139.4 -359.3L140.2 -357.5L140.9 -355.7L141.6 -353.9L142.3 -352.1L142.9 -350.3Z',
  s: 'M-161.7 -142.2L-160.9 -140.2L-160.0 -138.2L-159.1 -136.3L-158.1 -134.5L-157.1 -132.7L-156.1 -131.0L-155.2 -129.3L-154.3 -127.6L-153.5 -125.8L-152.6 -124.0L-151.8 -122.2L-150.9 -120.4L-150.0 -118.6L-149.1 -116.8L-148.2 -114.9L-147.2 -113.1L-146.2 -111.3L-145.1 -109.5L-144.1 -107.8L-143.0 -106.1L-141.8 -104.4L-140.7 -102.7L-139.5 -101.0L-138.2 -99.4L-137.0 -97.7L-135.8 -96.1L-134.5 -94.5L-133.2 -93.0L-131.9 -91.4L-130.6 -89.9L-129.2 -88.3L-127.9 -86.8L-126.5 -85.3L-125.1 -83.9L-123.7 -82.4L-122.3 -80.9L-120.9 -79.5L-119.4 -78.1L-118.0 -76.7L-116.5 -75.3L-115.1 -73.9L-113.6 -72.5L-112.1 -71.1L-110.6 -69.8L-109.1 -68.4L-107.6 -67.1L-106.0 -65.8L-104.5 -64.5L-102.9 -63.2L-101.4 -61.9L-99.8 -60.6L-98.2 -59.4L-96.6 -58.1L-95.0 -56.9L-93.4 -55.7L-91.7 -54.5L-90.1 -53.3L-88.4 -52.2L-86.7 -51.0L-85.0 -49.9L-83.4 -48.8L-81.6 -47.7L-79.9 -46.6L-78.2 -45.6L-76.5 -44.6L-74.7 -43.5L-72.9 -42.5L-71.2 -41.5L-69.4 -40.6L-67.6 -39.6L-65.8 -38.7L-64.0 -37.8L-62.1 -36.9L-60.3 -36.1L-58.5 -35.2L-56.6 -34.4L-54.7 -33.6L-52.9 -32.8L-51.0 -32.0L-49.1 -31.3L-47.2 -30.6L-45.3 -29.9L-43.4 -29.2L-41.5 -28.6L-39.6 -27.9L-37.6 -27.3L-35.7 -26.7L-33.7 -26.1L-31.8 -25.6L-29.8 -25.1L-27.9 -24.5L-25.9 -24.1L-23.9 -23.6L-22.0 -23.1L-20.0 -22.7L-18.0 -22.3L-16.0 -21.9L-14.0 -21.5L-12.0 -21.2L-10.0 -20.9L-8.0 -20.6L-6.0 -20.3L-4.0 -20.0L-2.0 -19.8L0.0 -19.6L2.1 -19.4L4.1 -19.2L6.1 -19.0L8.1 -18.9L10.1 -18.8L12.2 -18.7L14.2 -18.6L16.2 -18.5L18.3 -18.5L20.3 -18.5L22.3 -18.5L24.3 -18.5L26.4 -18.6L28.4 -18.7L30.4 -18.8L32.4 -18.9L34.5 -19.0L36.5 -19.2L38.5 -19.4L40.5 -19.6L42.5 -19.8L44.6 -20.1L46.6 -20.4L48.6 -20.7L50.6 -21.0L52.6 -21.4L54.6 -21.7L56.6 -22.2L58.6 -22.6L60.5 -23.0L62.5 -23.5L64.5 -24.0L66.5 -24.5L68.4 -25.1L70.4 -25.6L72.3 -26.3L74.2 -26.9L76.2 -27.5L78.1 -28.2L80.0 -28.9L81.9 -29.6L83.8 -30.4L85.7 -31.2L87.5 -32.0L89.4 -32.9L91.2 -33.7L93.1 -34.6L94.9 -35.5L96.7 -36.5L98.5 -37.5L100.3 -38.5L102.0 -39.5L103.8 -40.6L105.5 -41.7L107.2 -42.8L108.9 -43.9L110.6 -45.1L112.2 -46.3L113.9 -47.5L115.5 -48.8L117.1 -50.1L118.6 -51.4L120.2 -52.7L121.7 -54.1L123.2 -55.5L124.7 -56.9L126.1 -58.4L127.5 -59.8L128.9 -61.3L130.3 -62.9L131.6 -64.4L133.0 -66.0L134.2 -67.6L135.5 -69.2L136.7 -70.8L137.9 -72.5L139.1 -74.2L140.2 -75.9L141.3 -77.6L142.4 -79.4L143.4 -81.1L144.4 -82.9L145.4 -84.7L146.3 -86.6L147.2 -88.4L148.0 -90.3L148.8 -92.2L149.6 -94.1L150.3 -96.1L150.9 -98.0L151.6 -100.0L152.1 -102.0L152.6 -104.0L153.0 -106.1L153.4 -108.1L153.7 -110.2L154.0 -112.2L154.2 -114.3L154.3 -116.4L154.4 -118.4L154.5 -120.5L154.4 -122.6L154.3 -124.6L154.2 -126.7L154.0 -128.8L153.7 -130.8L153.4 -132.9L153.1 -134.9L152.7 -136.9L152.2 -139.0L151.7 -141.0L151.1 -143.0L150.5 -145.0L149.8 -146.9L149.0 -148.9L148.2 -150.8L147.4 -152.7L146.5 -154.6L145.6 -156.4L144.6 -158.2L143.6 -160.0L142.5 -161.8L141.4 -163.6L140.2 -165.3L139.0 -167.0L137.8 -168.6L136.6 -170.3L135.3 -171.9L134.0 -173.5L132.6 -175.1L131.3 -176.6L129.9 -178.1L128.4 -179.6L127.0 -181.1L125.5 -182.5L124.0 -183.9L122.5 -185.3L121.0 -186.7L119.5 -188.0L117.9 -189.4L116.3 -190.7L114.7 -192.0L113.1 -193.2L111.5 -194.5L109.9 -195.7L108.3 -196.9L106.6 -198.1L105.0 -199.3L103.3 -200.5L101.6 -201.6L99.9 -202.8L98.2 -203.9L96.5 -205.0L94.8 -206.1L93.1 -207.2L91.4 -208.3L89.7 -209.3L87.9 -210.4L86.2 -211.4L84.5 -212.4L82.7 -213.5L81.0 -214.5L79.2 -215.5L77.4 -216.5L75.7 -217.4L73.9 -218.4L72.1 -219.4L70.3 -220.3L68.6 -221.3L66.8 -222.2L65.0 -223.2L63.2 -224.1L61.4 -225.0L59.6 -225.9L57.8 -226.8L56.0 -227.7L54.2 -228.6L52.4 -229.5L50.6 -230.4L48.8 -231.3L47.0 -232.1L45.2 -233.0L43.4 -233.9L41.5 -234.7L39.7 -235.6L37.9 -236.4L36.1 -237.3L34.3 -238.1L32.5 -239.0L30.7 -239.8L28.9 -240.7L27.1 -241.5L25.3 -242.4L23.4 -243.2L21.6 -244.0L19.8 -244.9L18.0 -245.7L16.2 -246.6L14.4 -247.4L12.6 -248.3L10.8 -249.1L9.0 -250.0L7.3 -250.8L5.5 -251.7L3.7 -252.6L1.9 -253.4L0.2 -254.3L-1.6 -255.2L-3.4 -256.1L-5.1 -257.0L-6.9 -257.9L-8.6 -258.8L-10.3 -259.8L-12.1 -260.7L-13.8 -261.7L-15.5 -262.6L-17.2 -263.6L-18.9 -264.6L-20.6 -265.6L-22.2 -266.6L-23.9 -267.7L-25.6 -268.7L-27.2 -269.8L-28.8 -270.8L-30.4 -271.9L-32.0 -273.1L-33.6 -274.2L-35.2 -275.3L-36.8 -276.5L-38.3 -277.7L-39.8 -278.9L-41.3 -280.1L-42.8 -281.4L-44.3 -282.7L-45.7 -284.0L-47.2 -285.3L-48.6 -286.6L-50.0 -288.0L-51.3 -289.3L-52.7 -290.7L-54.0 -292.2L-55.3 -293.6L-56.5 -295.1L-57.8 -296.6L-59.0 -298.1L-60.2 -299.6L-61.3 -301.2L-62.4 -302.7L-63.5 -304.3L-64.6 -306.0L-65.6 -307.6L-66.6 -309.3L-67.5 -311.0L-68.4 -312.7L-69.3 -314.4L-70.1 -316.1L-70.9 -317.9L-71.6 -319.7L-72.3 -321.5L-73.0 -323.3L-73.6 -325.1L-74.1 -326.9L-74.6 -328.8L-75.1 -330.7L-75.5 -332.6L-75.9 -334.4L-76.2 -336.3L-76.5 -338.3L-76.7 -340.2L-76.9 -342.1L-77.0 -344.0L-77.1 -346.0L-77.2 -347.9L-77.2 -349.8L-77.1 -351.7L-77.0 -353.7L-76.8 -355.6L-76.6 -357.5L-76.3 -359.4L-76.0 -361.3L-75.6 -363.2L-75.2 -365.1L-74.7 -367.0L-74.2 -368.8L-73.6 -370.6L-73.0 -372.5L-72.3 -374.3L-71.6 -376.1L-70.8 -377.9L-70.0 -379.6L-69.2 -381.4L-68.3 -383.1L-67.3 -384.8L-66.3 -386.4L-65.3 -388.1L-64.3 -389.7L-63.2 -391.3L-62.0 -392.9L-60.9 -394.5L-59.7 -396.0L-58.5 -397.5L-57.2 -399.0L-55.9 -400.5L-54.6 -402.0L-53.3 -403.4L-51.9 -404.8L-50.5 -406.2L-49.1 -407.5L-47.6 -408.8L-46.2 -410.1L-44.7 -411.4L-43.2 -412.7L-41.6 -413.9L-40.1 -415.1L-38.5 -416.3L-36.9 -417.4L-35.3 -418.5L-33.7 -419.7L-32.0 -420.7L-30.4 -421.8L-28.7 -422.8L-27.0 -423.8L-25.3 -424.8L-23.6 -425.7L-23.1 -426.0L-24.6 -428.9L-25.0 -428.7L-26.9 -427.8L-28.7 -426.9L-30.5 -425.9L-32.3 -425.0L-34.0 -424.0L-35.8 -422.9L-37.5 -421.9L-39.2 -420.8L-40.9 -419.6L-42.6 -418.5L-44.2 -417.3L-45.8 -416.0L-47.5 -414.8L-49.0 -413.5L-50.6 -412.2L-52.1 -410.9L-53.7 -409.5L-55.1 -408.1L-56.6 -406.7L-58.0 -405.2L-59.4 -403.7L-60.8 -402.2L-62.2 -400.7L-63.5 -399.1L-64.8 -397.5L-66.0 -395.8L-67.2 -394.2L-68.4 -392.5L-69.5 -390.8L-70.6 -389.1L-71.7 -387.3L-72.7 -385.5L-73.7 -383.7L-74.6 -381.8L-75.5 -380.0L-76.3 -378.1L-77.1 -376.2L-77.9 -374.3L-78.6 -372.3L-79.2 -370.3L-79.8 -368.4L-80.3 -366.4L-80.8 -364.3L-81.2 -362.3L-81.6 -360.3L-81.9 -358.2L-82.2 -356.2L-82.4 -354.1L-82.5 -352.0L-82.6 -350.0L-82.7 -347.9L-82.6 -345.8L-82.6 -343.8L-82.5 -341.7L-82.3 -339.6L-82.1 -337.6L-81.9 -335.5L-81.6 -333.5L-81.2 -331.4L-80.8 -329.4L-80.4 -327.4L-79.8 -325.4L-79.3 -323.4L-78.7 -321.4L-78.0 -319.4L-77.4 -317.5L-76.6 -315.5L-75.8 -313.6L-75.0 -311.7L-74.1 -309.8L-73.2 -308.0L-72.2 -306.1L-71.3 -304.3L-70.2 -302.5L-69.2 -300.7L-68.0 -299.0L-66.9 -297.3L-65.7 -295.6L-64.5 -293.9L-63.3 -292.2L-62.1 -290.6L-60.8 -289.0L-59.5 -287.4L-58.1 -285.8L-56.7 -284.3L-55.4 -282.8L-53.9 -281.3L-52.5 -279.8L-51.0 -278.3L-49.6 -276.9L-48.1 -275.5L-46.5 -274.1L-45.0 -272.7L-43.4 -271.4L-41.9 -270.1L-40.3 -268.8L-38.7 -267.5L-37.1 -266.2L-35.4 -265.0L-33.8 -263.8L-32.1 -262.6L-30.5 -261.4L-28.8 -260.2L-27.1 -259.1L-25.4 -257.9L-23.7 -256.8L-22.0 -255.7L-20.2 -254.7L-18.5 -253.6L-16.8 -252.5L-15.0 -251.5L-13.3 -250.5L-11.5 -249.5L-9.7 -248.5L-8.0 -247.5L-6.2 -246.5L-4.4 -245.5L-2.6 -244.6L-0.8 -243.6L1.0 -242.7L2.8 -241.8L4.6 -240.9L6.4 -240.0L8.2 -239.1L10.0 -238.2L11.8 -237.3L13.6 -236.4L15.4 -235.5L17.2 -234.7L19.0 -233.8L20.8 -232.9L22.6 -232.1L24.5 -231.2L26.3 -230.4L28.1 -229.5L29.9 -228.7L31.7 -227.9L33.5 -227.0L35.4 -226.2L37.2 -225.3L39.0 -224.5L40.8 -223.7L42.6 -222.8L44.4 -222.0L46.2 -221.2L48.0 -220.3L49.8 -219.5L51.6 -218.6L53.4 -217.8L55.2 -216.9L57.0 -216.1L58.8 -215.2L60.6 -214.4L62.4 -213.5L64.1 -212.6L65.9 -211.8L67.7 -210.9L69.5 -210.0L71.2 -209.1L73.0 -208.2L74.8 -207.3L76.5 -206.4L78.3 -205.4L80.0 -204.5L81.7 -203.6L83.5 -202.6L85.2 -201.7L86.9 -200.7L88.6 -199.7L90.3 -198.7L92.0 -197.7L93.7 -196.7L95.4 -195.7L97.1 -194.7L98.8 -193.6L100.4 -192.6L102.1 -191.5L103.7 -190.4L105.3 -189.3L106.9 -188.2L108.5 -187.1L110.1 -185.9L111.7 -184.8L113.2 -183.6L114.8 -182.4L116.3 -181.2L117.8 -179.9L119.3 -178.7L120.8 -177.4L122.2 -176.1L123.6 -174.7L125.0 -173.4L126.4 -172.0L127.7 -170.6L129.1 -169.2L130.3 -167.7L131.6 -166.3L132.8 -164.8L134.0 -163.3L135.2 -161.7L136.3 -160.1L137.4 -158.5L138.4 -156.9L139.4 -155.3L140.4 -153.6L141.3 -151.9L142.2 -150.2L143.0 -148.5L143.8 -146.7L144.5 -144.9L145.2 -143.1L145.8 -141.3L146.3 -139.5L146.9 -137.6L147.3 -135.7L147.7 -133.9L148.1 -132.0L148.4 -130.1L148.7 -128.2L148.9 -126.2L149.0 -124.3L149.1 -122.4L149.2 -120.5L149.2 -118.5L149.1 -116.6L149.0 -114.7L148.8 -112.8L148.6 -110.9L148.3 -109.0L147.9 -107.1L147.5 -105.2L147.1 -103.3L146.6 -101.5L146.0 -99.6L145.4 -97.8L144.7 -96.0L144.0 -94.2L143.3 -92.4L142.5 -90.6L141.6 -88.9L140.8 -87.1L139.9 -85.4L138.9 -83.7L137.9 -82.0L136.9 -80.4L135.9 -78.7L134.8 -77.1L133.7 -75.5L132.5 -73.9L131.3 -72.4L130.1 -70.8L128.9 -69.3L127.7 -67.8L126.4 -66.3L125.1 -64.9L123.7 -63.5L122.4 -62.0L121.0 -60.7L119.6 -59.3L118.2 -58.0L116.7 -56.7L115.2 -55.4L113.7 -54.1L112.2 -52.9L110.7 -51.7L109.1 -50.5L107.5 -49.4L105.9 -48.3L104.3 -47.2L102.6 -46.1L101.0 -45.1L99.3 -44.0L97.6 -43.1L95.9 -42.1L94.2 -41.1L92.5 -40.2L90.7 -39.4L89.0 -38.5L87.2 -37.7L85.4 -36.9L83.6 -36.1L81.8 -35.3L80.0 -34.6L78.1 -33.9L76.3 -33.2L74.4 -32.5L72.6 -31.9L70.7 -31.3L68.8 -30.7L66.9 -30.2L65.1 -29.6L63.2 -29.1L61.2 -28.7L59.3 -28.2L57.4 -27.8L55.5 -27.4L53.6 -27.0L51.6 -26.6L49.7 -26.3L47.8 -25.9L45.8 -25.6L43.9 -25.4L41.9 -25.1L39.9 -24.9L38.0 -24.7L36.0 -24.5L34.1 -24.3L32.1 -24.2L30.1 -24.1L28.2 -24.0L26.2 -23.9L24.2 -23.8L22.2 -23.8L20.3 -23.8L18.3 -23.8L16.3 -23.8L14.4 -23.9L12.4 -23.9L10.4 -24.0L8.4 -24.1L6.5 -24.3L4.5 -24.4L2.5 -24.6L0.6 -24.8L-1.4 -25.0L-3.3 -25.2L-5.3 -25.5L-7.2 -25.7L-9.2 -26.0L-11.1 -26.3L-13.1 -26.7L-15.0 -27.0L-17.0 -27.4L-18.9 -27.8L-20.8 -28.2L-22.8 -28.6L-24.7 -29.1L-26.6 -29.5L-28.5 -30.0L-30.4 -30.5L-32.3 -31.1L-34.2 -31.6L-36.1 -32.2L-38.0 -32.8L-39.9 -33.4L-41.7 -34.0L-43.6 -34.7L-45.4 -35.4L-47.3 -36.1L-49.1 -36.8L-50.9 -37.5L-52.8 -38.3L-54.6 -39.0L-56.4 -39.8L-58.2 -40.7L-60.0 -41.5L-61.7 -42.4L-63.5 -43.2L-65.3 -44.1L-67.0 -45.0L-68.7 -46.0L-70.5 -46.9L-72.2 -47.9L-73.9 -48.9L-75.6 -49.9L-77.3 -50.9L-78.9 -52.0L-80.6 -53.0L-82.3 -54.1L-83.9 -55.2L-85.5 -56.3L-87.1 -57.5L-88.7 -58.6L-90.3 -59.8L-91.9 -61.0L-93.5 -62.2L-95.1 -63.4L-96.6 -64.6L-98.1 -65.9L-99.7 -67.1L-101.2 -68.4L-102.7 -69.7L-104.2 -71.0L-105.6 -72.3L-107.1 -73.6L-108.6 -75.0L-110.0 -76.3L-111.4 -77.7L-112.8 -79.1L-114.3 -80.5L-115.7 -81.9L-117.0 -83.3L-118.4 -84.7L-119.8 -86.1L-121.1 -87.6L-122.4 -89.0L-123.7 -90.5L-125.0 -92.0L-126.3 -93.5L-127.6 -95.0L-128.8 -96.5L-130.0 -98.1L-131.2 -99.6L-132.4 -101.2L-133.6 -102.8L-134.7 -104.4L-135.8 -106.0L-136.8 -107.6L-137.9 -109.3L-138.9 -110.9L-139.9 -112.6L-140.8 -114.3L-141.7 -116.0L-142.6 -117.8L-143.4 -119.5L-144.2 -121.3L-145.0 -123.1L-145.8 -124.9L-146.6 -126.8L-147.5 -128.6L-148.3 -130.5L-149.2 -132.3L-150.1 -134.2L-151.0 -136.0L-151.9 -137.8L-152.8 -139.5L-153.6 -141.2L-154.3 -142.9L-154.9 -144.6Z',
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
    if (under && under.photo) {
      const { src, aspect, fx, fy, minZoom } = under.photo, w = minZoom * 1000, h = w * aspect;
      defs += `<clipPath id="${id}-c${k}"><path d="${d}"/></clipPath>`;
      body += `<image href="${src}" x="${CX - fx * w}" y="${CY - fy * h}" width="${w}" height="${h}" clip-path="url(#${id}-c${k})"/>`;
    }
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
