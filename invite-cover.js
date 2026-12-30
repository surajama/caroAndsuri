// The drawing on the invitation's cover: a dotted frame, a rounded window with star-lattice corners, sunbursts, and rays around the
// flower, all in burgundy lines. Everything is worked out from the card's shape, so nothing stretches: computers have a 1000 x 1300 card, phones 1000 x 1600
// with bolder lines. Uses H, CX, CY, rad, flowerR, onPhone and SWATCH from invite-art.js. The opening words follow the window's curve and are
// drawn here; the rest are placed by coverNames() in invitation.html.

// Sizes that differ between the two cards. frame: the outer line, the dots and the inner line, from the card's edge.
// square: 2 would be a true oval, more is squarer.
// words: the opening words, and how far their line lies inside the window's edge. tile: from one lattice rosette to the next.
const coverSizes = () => (onPhone()
  ? { words: { size: 28.5, inset: 88, spacing: 0.1 }, frame: [24, 37, 50], square: 3, top: 18, tile: 176, dark: 2.8, light: 3.1, dot: 3.1, gap: 17, scale: 1.25 }
  : { words: { size: 21.5, inset: 80, spacing: 0.17 }, frame: [35, 45, 55], square: 2.6, top: 15, tile: 142, dark: 1.8, light: 2.1, dot: 2.1, gap: 10.4, scale: 1 });

function coverArt() {
  const { words, frame: [outer, dots, inner], square, top, tile, dark, light, dot, gap, scale } = coverSizes();
  const n = (v) => +v.toFixed(1), at = (r, deg, x = 0, y = 0) => [x + r * Math.cos(rad(deg)), y + r * Math.sin(rad(deg))];
  const line = (...points) => 'M' + points.map(([x, y]) => `${n(x)} ${n(y)}`).join('L'), closed = (points) => line(...points) + 'Z';
  const mid = H / 2, INK = SWATCH.burgundy;
  const strokes = (d, colour, width, more = '') => `<path d="${d}" fill="none" stroke="${colour}" stroke-width="${n(width)}" stroke-linecap="round" stroke-linejoin="round" ${more}/>`;
  const disc = (x, y, r) => { const e = r.toFixed(2); return `M${(x - r).toFixed(2)} ${y.toFixed(2)}a${e} ${e} 0 1 0 ${(2 * e).toFixed(2)} 0a${e} ${e} 0 1 0 ${(-2 * e).toFixed(2)} 0Z`; };
  // a star's outline: `waist` is how far in it goes between its points
  const star = (x, y, r, count, waist, turn = -90) => closed(Array.from({ length: count * 2 }, (_, k) => at(k % 2 ? r * waist : r, turn + (k * 180) / count, x, y)));
  // eight points, the four upright ones longer
  const bigStar = (x, y, r) => closed(Array.from({ length: 16 }, (_, k) => at(k % 2 ? r * 0.4 : k % 4 ? r * 0.72 : r, k * 22.5, x, y)));
  const sparkle = (x, y, r, turn = 0) => [0, 90, 180, 270].map((a, k) => {   // four points with hollow sides
    const [px, py] = at(r, a - 90 + turn, x, y), [qx, qy] = at(r, a + turn, x, y), [cx, cy] = at(r * 0.24, a - 45 + turn, x, y);
    return `${k ? 'L' : 'M'}${n(px)} ${n(py)}Q${n(cx)} ${n(cy)} ${n(qx)} ${n(qy)}`;
  }).join('') + 'Z';
  const asterisk = (x, y, r) => Array.from({ length: 8 }, (_, k) => line(at(r * 0.32, k * 45, x, y), at(k % 2 ? r * 0.8 : r, k * 45, x, y))).join('');
  // everything beside the middle is drawn once, on the left, and mirrored
  const both = (art) => `<g>${art}</g><g transform="matrix(-1 0 0 1 1000 0)">${art}</g>`;

  // ---- The rounded window ----
  const wide = 500 - inner, tall = mid - inner - top;
  const reach = (part) => (1 - Math.min(1, Math.abs(part)) ** square) ** (1 / square);
  const edgeX = (y, inset = 0) => 500 - (wide - inset) * reach((y - mid) / (tall - inset));            // its left side, at a height
  const edgeY = (x, inset = 0) => mid - (tall - inset) * reach((x - 500) / (wide - inset));            // its top, at a place across
  const arc = (inset, from = 0, to = 90, down = 1) => Array.from({ length: 46 }, (_, k) => {            // a quarter, from the side (0) to the middle (90)
    const a = rad(from + ((to - from) * k) / 45);
    return [500 - (wide - inset) * Math.cos(a) ** (2 / square), mid + down * (tall - inset) * Math.sin(a) ** (2 / square)];
  });

  // ---- The lattice: twelve-petalled rosettes side by side, a five-pointed star wherever two of them meet a third ----
  const T = 0.5 * tile, B = 0.3778 * tile, side = B * Math.sin(rad(15)), Q = 2 * side, V = Math.SQRT2 * side;  // petal tips, shoulders and inner ends; the star's hollows
  function lattice(full) {
    const seen = new Set(), rows = [], [x0, y0] = [inner + T, inner + T];
    let darks = '', lights = '', petals = '';
    for (let j = 0; j < 6; j++) for (let i = -3; i < 5; i++) {
      const x = x0 + (i + j / 2) * tile, y = y0 + j * tile * Math.sin(rad(60));
      if (x > inner - 1 && x < 500 && y < mid && (x < edgeX(y) + T || y < edgeY(x) + T)) rows.push([x, y, i === 0 && j === 0]);
    }
    for (const [x, y, corner] of rows) {
      for (let k = 0; k < 12; k++) {
        const a = k * 30, p = (r, turn) => at(r, a + turn, x, y);
        darks += line(p(B, -15), p(T, 0), p(B, 15)) + line(p(B, 15), p(Q, 30), p(V, 45)) + line(p(B, -15), p(Q, -30), p(V, -45));
        if (corner || full) {   // a smaller petal inside each one
          const within = (r, turn, size) => { const [px, py] = p(r, turn), [mx, my] = p(0.355 * tile, 0); return [mx + (px - mx) * size, my + (py - my) * size]; };
          petals += closed([within(T, 0, 0.68), within(B, 15, 0.68), within(Q, 0, 0.68), within(B, -15, 0.68)]);
        }
        // the five-pointed star at this corner of the rosette, shared with its neighbour
        const contact = Math.round(a / 60) * 60 === a ? a : null;
        if (contact === null) continue;
        for (const s of [1, -1]) {
          const other = at(tile, a, x, y), opposite = (r, turn) => at(r, a + 180 - turn, ...other);
          const [cx, cy] = p(T / Math.cos(rad(15)), 15 * s), key = `${Math.round(cx)} ${Math.round(cy)}`;
          if (seen.has(key)) continue;
          seen.add(key);
          const tips = [p(T, 0), p(B, 15 * s), p(T, 30 * s), opposite(T, 30 * s), opposite(B, 15 * s)];
          const ten = (size) => tips.flatMap((tip, m) => {
            const next = tips[(m + 1) % 5], hollow = [(tip[0] + next[0]) / 2, (tip[1] + next[1]) / 2];
            return [[cx + (tip[0] - cx) * size, cy + (tip[1] - cy) * size], [cx + (hollow[0] - cx) * size * 0.5, cy + (hollow[1] - cy) * size * 0.5]];
          });
          darks += closed(ten(1));
          lights += closed(ten(0.56));
        }
      }
      lights += star(x, y, Q * 0.8, 12, 0.74, 0);
    }
    return strokes(petals, INK, light * 0.55) + strokes(lights, INK, light * 0.7) + strokes(darks, INK, dark * 0.86);
  }
  const cut = 52 * scale;   // the corner cut off behind the small star
  const bottom = H - inner;

  // ---- The frame: broken by a star in the middle of every side ----
  const R = onPhone() ? 53 : 47, crownY = inner + (onPhone() ? 15 : 20);       // the rosette at the top
  const sideStar = 26 * scale, low = [500, H - inner + 3], lift = 180 * (onPhone() ? 1.3 : 1), upper = mid - lift, small = 22 * scale, smallX = inner + 20 * scale;
  const room = 6 * scale;
  const dotted = (from, to, place) => { const count = Math.round((to - from) / gap); return Array.from({ length: count + 1 }, (_, k) => disc(...place(from + ((to - from) * k) / count), dot * 0.86)).join(''); };
  const start = inner + cut, hole = sideStar + room;
  const sides = line([outer, start + 10], [outer, mid - hole]) + line([outer, mid + hole], [outer, H - start + 6])
    + line([inner, start], [inner, upper - small - room]) + line([inner, upper + small + room], [inner, mid - hole])
    + line([inner, mid + hole], [inner, H - upper - small - room]) + line([inner, H - upper + small + room], [inner, bottom], [low[0] - hole, bottom])
    + line([inner, start], [start, inner], [500, inner]) + line([start, outer], [500, outer]) + line([start - 2, H - outer], [low[0] - hole, H - outer]);
  const sideDots = dotted(start + 2, mid - hole - 3, (y) => [dots, y]) + dotted(mid + hole + 3, H - start - 2, (y) => [dots, y])
    + dotted(start + 8, 500 - R - 12, (x) => [x, dots]) + dotted(start + 2, low[0] - hole - 10, (x) => [x, H - dots]);
  const stops = (inset, y) => { let a = 0; while (a < 80 && arc(inset, a, a + 1)[0][1] - mid < y) a += 0.5; return a; };   // where the curve sets off, clear of the small stars
  const curveFrom = stops(0, lift + small + room), lightFrom = stops(10 * scale, lift + small + room);
  const latticeArea = (cut) => closed([[inner, arc(0, curveFrom, 90, -1)[0][1]], [inner, inner + cut], [inner + cut, inner], [500, inner], ...arc(0, curveFrom, 90, -1).reverse()]);
  const darkCurve = line(...arc(0, curveFrom, 90, -1)) + line(...arc(0, curveFrom, 90));
  // the sunbursts sit where the window's corners turn; the light line stops on either side of them
  const [burstX, burstY] = arc(0, 45, 45, -1)[0], clear = 24 * scale;
  const lightCurve = (down) => {
    const [bx, by] = [burstX, down > 0 ? H - burstY : burstY];
    const points = arc(10 * scale, lightFrom, 90, down), far = points.map(([x, y]) => Math.hypot(x - bx, y - by) > clear);
    const first = far.indexOf(false), again = far.lastIndexOf(false) + 1;
    return line(...points.slice(0, first)) + line(...points.slice(again));
  };
  const burst = (x, y, down) => {
    const dashes = [[0, [30, 6, 9, 5, 9]], [18, [18, 5, 7, 4, 6]], [34, [16, 5, 9, 5, 7]], [49, [40, 6, 8]], [66, [17, 5, 7, 4, 6]], [90, [26, 6, 11]]];
    const stretch = onPhone() ? 0.66 : 0.95;
    let d = '';
    for (const [a, parts] of dashes) {
      let r = 21 * scale;
      parts.forEach((length, k) => { if (k % 2 === 0) d += line(at(r, a * down, x, y), at(r + length * stretch, a * down, x, y)); r += length * stretch; });
    }
    return strokes(star(x, y, 14 * scale, 8, 0.5) + d, INK, light);
  };

  // ---- The opening words, along a line inside the window's edge ----
  const wordLine = [...arc(words.inset, 0, 90, -1), ...arc(words.inset, 0, 90, -1).reverse().slice(1).map(([x, y]) => [1000 - x, y])];
  const opening = `<path id="cover-words" d="${line(...wordLine)}" fill="none"/><text font-size="${words.size}" letter-spacing="${words.size * words.spacing}" text-anchor="middle" dx="${n(words.size * words.spacing / 2)}"
    fill="${SWATCH.burgundy}" class="opening-words"><textPath href="#cover-words" startOffset="50%">THE HONOUR OF YOUR PRESENCE</textPath></text>`;

  // ---- The place and the dates, curving round the flower, one on each side ----
  const beside = onPhone() ? { size: 27, spacing: 0.1, radius: 266, clear: 36 } : { size: 20.5, spacing: 0.17, radius: 264, clear: 31 };
  const placeAndDates = [['place', 'SEVILLA, SPAIN', 130, 230], ['dates', '21-23.5.2027', -50, 50]].map(([id, text, a, b]) => {
    const curve = Array.from({ length: 41 }, (_, k) => at(beside.radius, a + ((b - a) * k) / 40, CX, CY));
    return `<path id="cover-${id}" d="${line(...curve)}" fill="none"/><text font-size="${beside.size}" letter-spacing="${n(beside.size * beside.spacing)}" text-anchor="middle"
    fill="${INK}" class="opening-words"><textPath href="#cover-${id}" startOffset="50%">${text}</textPath></text>`;
  }).join('');

  // ---- Rays around the flower, above and below those words ----
  const petals = flowerR(240);
  let rays = '', rayStars = '';
  for (let k = 0; k <= 36; k++) {
    const a = -67 + k * (157 / 36), from = petals(a) + 11, slope = Math.abs(Math.sin(rad(a)));   // from just beside the top, round to straight down
    const to = Math.min(302 - 34 * slope - [0, 14, 4, 22][k % 4], a > 0 ? 300 : 246 / Math.max(slope, 0.01));
    if (to - from < 9 || Math.abs(a) < beside.clear) continue;
    const span = to - from, piece = (p, q) => { rays += line(at(from + span * p, a, CX, CY), at(from + span * q, a, CX, CY)); };
    if (k % 4 === 0) { for (let r = 0; r <= span; r += 7.5) rays += line(at(from + r, a, CX, CY), at(from + r + 1.6, a, CX, CY)); }
    else if (k % 4 === 1) { piece(0, 0.5); for (let r = span * 0.5 + 8; r <= span; r += 7.5) rays += line(at(from + r, a, CX, CY), at(from + r + 1.6, a, CX, CY)); }
    else if (k % 4 === 2) { piece(0, 0.42); piece(0.55, 1); }
    else piece(0, 1);
  }
  for (const [a, r] of [[-41, 302], [41, 302], [60, 283]]) rayStars += sparkle(...at(r, a, CX, CY), 8 * scale);

  // ---- Small stars and dots following the window's edge ----
  const beads = (count, place, size) => Array.from({ length: count }, (_, k) => disc(...place(k / (count - 1)), size(k / (count - 1)) * scale)).join('');
  const inset = 27 * scale, between = (a, b) => (t) => a + (b - a) * t;
  const down = between(burstY + (upper - burstY) * 0.66, upper - small - 10 * scale), across = between(burstX + 118 * scale, burstX + 196 * scale);
  const grow = (t) => 1.4 + 2 * t, shrink = (t) => 3.4 - 2 * t, swell = (t) => 1.6 + 2 * Math.sin(Math.PI * t);
  const beadLine = beads(7, (t) => [edgeX(down(t), inset), down(t)], grow) + beads(7, (t) => [across(t), edgeY(across(t), inset)], shrink)
    + beads(7, (t) => [edgeX(down(t), inset), H - down(t)], grow)
    + beads(onPhone() ? 11 : 17, (t) => { const x = between(burstX + (onPhone() ? 175 : 82), 500 - 46 * scale)(t); return [x, H - edgeY(x, 22 * scale)]; }, swell);
  const starX = (y, more) => edgeX(y, more * scale), y1 = burstY + (upper - burstY) * 0.42, y2 = burstY + (upper - burstY) * 0.57;
  const corner = inner + 13 * scale;
  const outlines = bigStar(inner - 2, mid, sideStar) + bigStar(smallX, upper, small) + bigStar(smallX, H - upper, small)
    + star(starX(y1, 32), y1, 15 * scale, 8, 0.46) + sparkle(starX(y2, 27), y2, 11 * scale) + sparkle(starX(y2, 27), H - y2, 11 * scale)
    + [[0.24, 34], [0.42, 16]].flatMap(([part, x]) => [-1, 1].map((s) => sparkle(inner + x * scale, mid + s * lift * (1 - part), 11 * scale))).join('')
    + sparkle(corner - 25 * scale, corner - 25 * scale, 9 * scale, 45) + sparkle(corner + 3 * scale, corner - 31 * scale, 8 * scale) + sparkle(corner - 31 * scale, corner + 3 * scale, 8 * scale)
    + asterisk(outer + 9 * scale, H - outer - 9 * scale, 15 * scale);
  const sideRays = [[-68, 24, 8, 34], [-44, 27, 6, 0], [-24, 28, 7, 24], [0, 22, 7, 0]].flatMap(([a, first, space, second]) => (a ? [a, -a] : [0]).map((b) => {
    const from = 31 * scale, p = (r) => at(from + r * scale, b, inner - 2, mid);
    let d = line(p(0), p(first));
    if (second) d += line(p(first + space), p(first + space + second));
    else for (let k = 0; k < 4; k++) d += line(p(first + space + k * 7), p(first + space + k * 7 + 1.4));
    return d;
  })).join('');
  const darks = star(corner, corner, 17 * scale, 8, 0.6) + star(corner, corner, 10.5 * scale, 8, 0.6, -67.5)
    + sparkle(outer - 1, H - outer - 41 * scale, 11 * scale) + sparkle(outer + 41 * scale, H - outer + 1, 11 * scale);

  // ---- The rosette at the top ----
  const ring = (r, turn) => at(r * R, turn - 90, 500, crownY), twelve = (draw) => Array.from({ length: 12 }, (_, k) => draw(k * 30)).join('');
  const crown = star(500, crownY, R, 12, 0.72);
  const crownArt = strokes(star(500, crownY, R * 0.87, 12, 0.72) + twelve((a) => closed([ring(0.71, a), ring(0.6, a + 6), ring(0.5, a), ring(0.6, a - 6)])) + star(500, crownY, R * 0.2, 12, 0.74), INK, light * 0.75)
    + strokes(crown + twelve((a) => line(ring(0.72, a - 15), ring(0.45, a), ring(0.72, a + 15)) + line(ring(0.45, a), ring(0.26, a + 15), ring(0.45, a + 30)) + line(ring(0.78, a), ring(0.62, a + 9))), INK, dark * 0.8);

  const everything = `M0 0H1000V${H}H0Z`;
  return `<defs>
      <clipPath id="cover-lattice"><path d="${latticeArea(cut)}"/></clipPath><clipPath id="cover-lattice-low"><path d="${latticeArea(0)}"/></clipPath>
      <clipPath id="cover-clear"><path clip-rule="evenodd" d="${everything}${crown}${disc(burstX, burstY, 17 * scale)}${disc(1000 - burstX, burstY, 17 * scale)}${disc(burstX, H - burstY, 17 * scale)}${disc(1000 - burstX, H - burstY, 17 * scale)}${disc(...low, hole)}"/></clipPath>
    </defs>
    <g clip-path="url(#cover-clear)">
      ${both(`<g clip-path="url(#cover-lattice)">${lattice(false)}</g>`)}
      <g transform="matrix(1 0 0 -1 0 ${H})">${both(`<g clip-path="url(#cover-lattice-low)">${lattice(true)}</g>`)}</g>
      ${both(strokes(sides + darkCurve, INK, dark) + `<path d="${sideDots}" fill="${INK}"/>` + strokes(lightCurve(-1) + lightCurve(1), INK, light))}
    </g>
    ${both(strokes(darks, INK, dark * 0.9) + `<path d="${beadLine}" fill="${INK}"/>` + strokes(outlines + sideRays + rays + rayStars, INK, light) + burst(burstX, burstY, 1) + burst(burstX, H - burstY, -1))}
    ${strokes(bigStar(...low, sideStar), INK, light)}${crownArt}${opening}${placeAndDates}`;
}
