// Temporary: cover mockup artwork, drawn by hand in the swatch colours (and lighter / darker shades of them).
const C = { burgundy: '#491B12', cream: '#D7CFBE', olive: '#858248', lilac: '#937C91', blue: '#8494A1', line: '#2D2011',
  deep: '#5c5a2a', moss: '#a8a468', tan: '#b9a88a', wine: '#7a3a35', rose: '#a8655f', blush: '#c79a90', pale: '#ece6d8', sky: '#aebac4', slate: '#5f6e7b', bark: '#5a3022' };
const shade = (id, stops, extra = '') => `<radialGradient id="${id}" ${extra}>${stops.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</radialGradient>`;
const DEFS = `<defs>${shade('g-cream', [[0, C.tan], [0.45, C.cream], [1, C.pale]])}${shade('g-blue', [[0, C.slate], [0.5, C.blue], [1, C.sky]])}
  ${shade('g-berry', [[0, C.blush], [0.5, C.wine], [1, C.burgundy]], 'cx=".36" cy=".32" r=".75"')}${shade('g-cap', [[0, '#8d5a45'], [0.55, C.bark], [1, '#331409']], 'cx=".4" cy=".3" r=".8"')}
  ${shade('g-cap2', [[0, C.tan], [0.5, '#8a6148'], [1, C.bark]], 'cx=".42" cy=".34" r=".8"')}${shade('g-gold', [[0, C.tan], [1, C.cream]])}</defs>`;
const F = (n) => +n.toFixed(1);
const ln = (d, c = C.line, w = 5, o = 1) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${o < 1 ? ` opacity="${o}"` : ''}/>`;
const shape = (d, f, w = 5) => `<path d="${d}" fill="${f}" stroke="${C.line}" stroke-width="${w}" stroke-linejoin="round"/>`;
const at = (x, y, a, s, b) => `<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})">${b}</g>`;
const ring = (angles, f) => angles.map((a, k) => `<g transform="rotate(${a})">${f(k)}</g>`).join('');
const every = (n, start = 0) => Array.from({ length: n }, (_, k) => start + (k * 360) / n);
const dot = (x, y, r, f, w = 0) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}"${w ? ` stroke="${C.line}" stroke-width="${w}"` : ''}/>`;
// a stem with a dark edge and a light side
const stem = (d, w, c = C.moss, hi = C.cream) => ln(d, C.line, w + 7) + ln(d, c, w) + (w > 9 ? ln(d, hi, w * 0.24, 0.55) : '');
const berry = (x, y, r) => dot(x, y, r, 'url(#g-berry)', 4) + `<circle cx="${F(x - r * 0.3)}" cy="${F(y - r * 0.35)}" r="${F(r * 0.22)}" fill="${C.pale}" opacity=".8"/>`;
// a pointed leaf from its foot (x, y) to its tip, w wide at its broadest, with a midrib and side veins
function leaf(x, y, tx, ty, w, f = C.deep, v = C.moss) {
  const L = Math.hypot(tx - x, ty - y), a = (Math.atan2(ty - y, tx - x) * 180) / Math.PI, h = w / 2, teeth = L > 110;
  const edge = (s) => { if (!teeth) return ''; let d = ''; for (let k = 1; k < 8; k++) { const t = k / 8, y0 = s * h * 1.02 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.72)), 0.85); d += `L${F(t * L)} ${F(y0)} l${F(L * 0.02)} ${F(s * 5)} `; } return d; };
  const back = (() => { if (!teeth) return ''; let d = ''; for (let k = 7; k > 0; k--) { const t = k / 8, y0 = h * 1.02 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.72)), 0.85); d += `L${F(t * L + L * 0.02)} ${F(y0 + 5)} l${F(-L * 0.02)} -5 `; } return d; })();
  const body = teeth ? `M0 0 ${edge(-1)} L${F(L)} 0 ${back} Z` : `M0 0 C ${F(L * 0.18)} ${F(-h * 1.3)}, ${F(L * 0.62)} ${F(-h * 1.3)}, ${F(L)} 0 C ${F(L * 0.62)} ${F(h * 1.3)}, ${F(L * 0.18)} ${F(h * 1.3)}, 0 0 Z`;
  const n = teeth ? 6 : 2; let veins = `M${F(L * 0.02)} 0 H${F(L * 0.94)} `;
  for (let k = 1; k <= n; k++) { const t = 0.1 + (k * 0.72) / (n + 0.6), r = h * 0.78 * Math.sin(Math.PI * Math.pow(t + 0.08, 0.75)); veins += `M${F(t * L)} 0 l${F(L * 0.09)} ${F(-r)} M${F(t * L)} 0 l${F(L * 0.09)} ${F(r)} `; }
  return at(x, y, F(a), 1, shape(body, f, teeth ? 5 : 4) + ln(veins, v, teeth ? 3 : 2.4, 0.85));
}
function heart(x, y, tx, ty, f = C.deep, v = C.moss) {
  const s = Math.hypot(tx - x, ty - y) / 100, a = (Math.atan2(ty - y, tx - x) * 180) / Math.PI;
  return at(x, y, F(a), F(s * 100) / 100, `<path d="M0 0 C -16 -20, -2 -50, 30 -45 C 60 -41, 72 -12, 100 0 C 74 10, 64 40, 34 44 C 0 48, -16 20, 0 0 Z" fill="${f}" stroke="${C.line}" stroke-width="${F(5 / s)}" stroke-linejoin="round"/>` +
    ln('M2 0 H88 M10 0 L 28 -34 M30 0 L 50 -27 M52 0 L 66 -13 M10 0 L 28 33 M30 0 L 50 26 M52 0 L 66 12', v, 3 / s, 0.85));
}
const sprig = (twigs, berries, leaves) => ln(twigs, C.line, 9) + ln(twigs, C.tan, 4) + leaves.map((l) => leaf(...l, C.olive, C.cream)).join('') + berries.map((b) => berry(...b)).join('');

// ---- 1. the bouquet (drawn in a 950 x 1090 field) ----
const notched = 'M0 -24 C -20 -42, -62 -66, -58 -106 C -52 -140, -20 -142, 0 -126 C 20 -142, 52 -140, 58 -106 C 62 -66, 20 -42, 0 -24 Z';
const openFlower = (x, y, turn, f, streak) => at(x, y, turn, 1,
  ring(every(5), () => shape(notched, f, 5) + ln('M-14 -62 C -24 -80, -30 -96, -30 -114 M14 -62 C 24 -80, 30 -96, 30 -114 M0 -76 V -108 M-26 -58 C -38 -74, -44 -86, -45 -98 M26 -58 C 38 -74, 44 -86, 45 -98', streak, 3, 0.55)) +
  ring(every(5), () => `<path d="M0 -30 C -28 -34, -26 -66, 0 -70 C 26 -66, 28 -34, 0 -30 Z" fill="${C.burgundy}" stroke="${C.line}" stroke-width="3"/><path d="M-9 -44 C -11 -54, -5 -60, 2 -60" fill="none" stroke="${C.blush}" stroke-width="5" stroke-linecap="round"/>`) +
  dot(0, 0, 34, C.tan, 5) + ring(every(10), () => dot(0, -26, 3.6, C.line)) + dot(0, 0, 18, C.cream, 4) + dot(0, 0, 7, C.burgundy));
const strap = (d, rib) => shape(d, C.deep) + ln(rib, C.moss, 4, 0.8);
function bouquet() {
  return stem('M390 1040 C 425 960, 412 880, 385 800 C 372 720, 430 640, 580 455', 15, C.tan) + stem('M470 610 C 466 540, 455 470, 440 420', 9, C.tan)
    + sprig('M385 345 C 350 315, 310 300, 270 292 C 240 272, 200 270, 160 260 M238 276 C 230 245, 226 220, 222 200 M205 325 C 212 302, 240 292, 270 294 M285 298 C 288 315, 284 330, 282 340 M300 300 L 320 262', [[220, 193, 26], [157, 258, 28], [320, 260, 22], [282, 343, 24]], [[262, 292, 255, 212, 34], [275, 296, 198, 318, 32], [374, 334, 345, 268, 32]])
    + sprig('M400 512 C 375 520, 358 540, 355 560', [[355, 576, 24]], [[384, 518, 298, 524, 32]])
    + sprig('M650 272 C 650 240, 655 215, 650 190 C 630 170, 600 160, 580 150 M700 304 C 740 272, 790 274, 868 313 M755 205 C 757 240, 750 260, 740 278 M798 280 C 814 300, 806 330, 806 345', [[578, 147, 27], [650, 188, 24], [755, 205, 28], [868, 313, 26], [806, 358, 27]], [[640, 200, 566, 204, 30], [652, 240, 702, 210, 32], [738, 286, 708, 216, 34], [828, 286, 860, 226, 32], [716, 306, 772, 338, 32]])
    + sprig('M400 838 C 350 815, 290 808, 240 825 C 190 850, 160 890, 60 915 M150 895 C 135 925, 125 940, 112 960 M215 840 L 205 885', [[57, 913, 26], [150, 895, 24], [205, 890, 23], [110, 962, 25]], [[328, 812, 276, 746, 38], [230, 830, 138, 828, 40], [272, 818, 236, 890, 40], [92, 962, 36, 984, 28]])
    + sprig('M420 822 C 470 780, 530 765, 600 770 C 650 800, 720 820, 780 880 M700 830 C 694 870, 700 900, 700 930 M655 812 L 676 772 M700 828 L 750 802', [[604, 770, 27], [676, 768, 22], [658, 815, 22], [752, 800, 22], [783, 881, 26], [700, 933, 26]], [[484, 776, 542, 720, 38], [530, 768, 594, 828, 38], [706, 838, 652, 882, 36], [738, 850, 752, 936, 38]])
    + stem('M478 1035 C 446 960, 446 860, 408 775 C 378 700, 340 645, 285 585', 17, C.deep, C.moss) + stem('M270 1035 C 372 930, 390 850, 422 785 C 460 710, 545 640, 600 512', 17, C.deep, C.moss)
    + strap('M440 745 C 410 640, 380 560, 380 420 C 380 260, 420 165, 512 174 C 455 192, 425 260, 432 400 C 440 520, 468 600, 456 715 Z', 'M440 700 C 420 600, 402 520, 404 400 C 406 280, 430 210, 480 182')
    + strap('M420 785 C 520 680, 580 620, 660 622 C 720 625, 770 660, 804 690 C 770 706, 740 695, 700 685 C 610 660, 520 705, 432 796 Z', 'M445 768 C 530 690, 600 640, 670 648 C 720 654, 756 676, 785 690')
    + strap('M385 706 C 340 680, 270 668, 210 685 C 130 710, 88 790, 100 872 C 116 860, 120 830, 135 800 C 180 720, 290 690, 398 740 Z', 'M380 718 C 300 688, 230 690, 175 722 C 130 755, 112 800, 108 845')
    + strap('M452 915 C 466 840, 510 815, 550 820 C 590 825, 610 850, 624 860 C 590 872, 540 855, 510 865 C 482 875, 468 890, 462 925 Z', 'M462 900 C 480 850, 520 836, 555 840 L 605 858')
    + openFlower(208, 480, 0, 'url(#g-cream)', C.olive) + openFlower(633, 402, 10, 'url(#g-blue)', C.slate);
}

// ---- 2. the daisy with curling tendrils (950 x 1080) ----
const forget = (x, y) => at(x, y, (x * 7) % 72, 1, ring(every(5), () => `<ellipse cx="0" cy="-17" rx="13" ry="14" fill="${C.blue}" stroke="${C.line}" stroke-width="3.6"/>`) + dot(0, 0, 9, C.sky) + dot(0, 0, 4, C.burgundy));
function daisy() {
  const vine = 'M480 690 C 480 640, 500 570, 560 465 C 590 400, 608 350, 602 300 C 590 200, 530 118, 470 118 C 430 120, 410 150, 385 190 C 370 215, 345 220, 322 214',
    tail = 'M605 305 C 640 260, 700 235, 760 235 C 812 226, 822 160, 782 152 C 744 150, 738 204, 778 226 C 805 240, 830 242, 866 254', curls = 'M418 150 C 446 142, 462 170, 444 184 C 428 194, 412 180, 420 166 M384 190 C 404 192, 410 212, 394 216 C 382 218, 374 208, 380 198 M826 240 C 822 214, 838 196, 852 204 C 866 214, 858 236, 838 234';
  return stem('M480 962 C 540 900, 566 800, 540 700 C 520 640, 440 600, 350 600 C 270 620, 240 690, 102 622', 9, C.tan) + stem('M152 664 C 130 700, 130 735, 160 758', 7, C.tan) + stem('M512 692 C 560 650, 640 690, 655 770 C 656 800, 662 850, 703 910 C 750 912, 790 905, 840 896 M772 906 L 780 950', 8, C.tan)
    + stem('M372 962 C 450 890, 540 862, 600 820 C 660 780, 705 755, 738 690', 22, C.olive, C.cream) + stem('M612 806 C 660 740, 720 740, 772 786', 9, C.olive)
    + stem(vine, 12, C.deep, C.moss) + stem(tail, 10, C.deep, C.moss) + stem(curls, 6, C.deep) + stem('M556 462 C 552 400, 592 330, 562 280', 9, C.deep) + stem('M655 946 C 600 880, 500 800, 475 690 C 465 640, 460 600, 440 555', 19, C.deep, C.moss)
    + stem('M412 736 C 440 702, 500 704, 512 735 C 516 765, 492 772, 484 750', 8, C.deep)
    + heart(412, 734, 300, 880) + heart(596, 404, 754, 358) + heart(574, 272, 488, 208) + heart(686, 236, 690, 166) + heart(734, 264, 746, 338) + heart(772, 780, 850, 850, C.olive, C.cream)
    + [[102, 620], [172, 658], [250, 688], [352, 602], [160, 760], [665, 836], [703, 910], [770, 886], [780, 954], [842, 896]].map(([x, y]) => forget(x, y)).join('')
    + shape('M396 540 L 462 500 L 466 572 C 454 592, 436 584, 396 540 Z', C.deep) + ln('M416 542 L 448 566 M446 516 L 454 566', C.moss, 3)
    + at(362, 425, 0, 1, ring(every(17), () => shape('M-13 -46 C -36 -80, -40 -140, 0 -147 C 40 -140, 36 -80, 13 -46 Z', C.pale, 4.5) + ln('M-7 -72 C -12 -92, -12 -108, -10 -122 M7 -72 C 12 -92, 12 -108, 10 -122', C.tan, 3, 0.9))
      + ring(every(17, 8), () => shape('M-13 -44 L 0 -68 L 13 -44 Z', C.cream, 4)) + dot(0, 0, 50, C.tan) + dot(0, 0, 36, C.olive) + ring(every(9), (k) => dot(0, -22 - (k % 2) * 8, 5, C.line)) + ring(every(5), () => dot(0, -8, 5, C.line)))
    + shape('M706 752 C 712 706, 726 684, 742 672 L 772 688 C 760 722, 744 744, 706 752 Z', C.olive)
    + at(770, 588, 12, 1, ring(every(5), () => shape('M0 -20 C -56 -44, -52 -88, 0 -120 C 52 -88, 56 -44, 0 -20 Z', C.wine) + ln('M0 -34 V -106 M0 -44 L -22 -66 M0 -44 L 22 -66 M0 -62 L -18 -82 M0 -62 L 18 -82', C.blush, 3.4, 0.8)) + ring(every(5), () => dot(0, -17, 12, C.cream, 3.6)) + dot(0, 0, 12, C.tan, 3));
}

// flowers shared by the butterfly's branch and the mushrooms
const star = (x, y, turn, s) => at(x, y, turn, s, ring(every(5), () => shape('M0 -10 C -34 -36, -30 -62, 0 -96 C 30 -62, 34 -36, 0 -10 Z', C.wine) + ln('M0 -22 V -80 M-8 -34 L -14 -58 M8 -34 L 14 -58', C.blush, 4, 0.8)) + dot(0, 0, 13, C.blush, 4));
// a trumpet hanging from (x, y), turned by a
const bell = (x, y, a, s) => at(x, y, a, s, shape('M-26 46 C -36 90, -58 108, -84 124 C -58 130, -46 126, -38 120 L -24 154 L -2 128 L 16 156 L 36 120 C 50 128, 62 128, 82 120 C 54 104, 36 90, 28 46 Z', C.wine) + ln('M-14 62 L -24 136 M0 62 V 118 M14 62 L 18 138 M-22 70 C -32 96, -44 110, -58 118 M22 70 C 34 96, 44 110, 58 116', C.blush, 4, 0.8)
  + shape('M-10 0 C -32 18, -36 46, -30 62 L -14 54 L 0 66 L 14 54 L 32 62 C 36 46, 32 18, 10 0 Z', C.olive) + ln('M-6 12 C -16 26, -18 36, -18 46 M6 12 C 16 26, 18 36, 18 46', C.cream, 3, 0.8));
const bud = (x, y, a, s) => at(x, y, a, s, shape('M0 0 C -26 24, -20 62, 6 84 C 26 60, 26 22, 0 0 Z', C.wine) + shape('M0 0 C -26 20, -20 36, -14 46 L 0 32 L 14 46 C 22 32, 18 14, 0 0 Z', C.olive, 4));

// ---- 3. the butterfly on its flowering branch (1000 x 1069) ----
function butterfly() {
  const upper = 'M12 50 C 78 -15, 158 -78, 228 -80 C 288 -76, 318 -16, 310 55 C 302 116, 248 136, 208 125 C 158 105, 78 105, 26 82 Z', lower = 'M22 80 C 78 105, 158 105, 193 130 C 230 176, 228 256, 183 296 C 128 320, 68 306, 53 256 C 33 206, 12 156, 14 95 Z';
  const wing = shape(lower, C.cream) + `<path d="M24 94 C 78 112, 92 152, 74 206 C 48 196, 26 146, 24 94 Z" fill="${C.rose}"/>`
    + ln('M24 92 C 70 130, 100 170, 112 230 M26 90 C 90 118, 140 150, 176 214 M28 86 C 90 104, 150 114, 200 152 M24 96 C 50 140, 66 190, 72 250', C.line, 3)
    + [[74, 272, 19], [108, 284, 20], [144, 276, 20], [174, 254, 18]].map(([x, y, r]) => dot(x, y, r, C.pale, 4)).join('') + ln('M88 246 L 126 226', C.line, 13) + dot(142, 220, 5, C.line)
    + [[108, 128, 17], [141, 195, 25]].map(([x, y, r]) => dot(x, y, r, C.burgundy, 4) + dot(x, y, r * 0.55, C.blush) + dot(x - r * 0.15, y - r * 0.2, r * 0.22, C.pale)).join('')
    + shape(upper, C.cream) + `<path d="M276 -59 C 252 -4, 250 60, 214 125 C 250 134, 302 116, 310 55 C 316 -4, 300 -46, 276 -59 Z" fill="${C.wine}" stroke="${C.line}" stroke-width="4"/>`
    + ln('M238 -78 C 210 -22, 212 40, 183 115', C.line, 6) + ln('M248 -40 L 306 -14 M242 -8 L 312 20 M238 26 L 310 52 M230 60 L 298 90 M220 92 L 272 122', C.line, 3.4) + ln('M284 -36 L 304 -20 M286 0 L 308 14 M282 36 L 306 46 M272 72 L 292 84', C.blush, 4, 0.7)
    + ln('M16 54 C 80 0, 140 -40, 220 -72 M20 58 C 90 20, 150 -4, 214 -22 M22 64 C 90 44, 150 30, 208 26 M26 72 C 90 70, 140 74, 196 80', C.line, 3)
    + '<g fill="#2D2011"><path d="M64 14 L 88 -4 L 104 28 L 80 42 Z M106 -18 L 134 -40 L 146 -8 L 122 10 Z M154 -48 L 178 -62 L 180 -40 L 162 -30 Z M186 -18 L 208 -30 L 210 2 L 192 14 Z"/><circle cx="158" cy="68" r="16"/></g>';
  const fly = at(562, 385, 0, 1, wing + `<g transform="scale(-1 1)">${wing}</g>` + ln('M-6 6 C -36 -22, -72 -44, -86 -84 M6 6 C 34 -22, 56 -50, 62 -92', C.line, 5) + dot(-86, -86, 6, C.line) + dot(62, -94, 6, C.line) + shape('M0 -6 C 20 6, 20 60, 16 120 C 12 170, 6 200, 0 224 C -6 200, -14 170, -16 120 C -20 60, -20 6, 0 -6 Z', C.line) + ln('M-10 30 H10 M-12 56 H12 M-12 82 H12 M-10 108 H10 M-8 134 H8 M-6 160 H6', C.tan, 4, 0.8));
  return stem('M140 556 C 134 500, 130 450, 155 372', 14) + stem('M150 462 C 205 420, 230 350, 208 262 M150 478 C 162 492, 174 494, 186 488', 10) + stem('M585 392 C 640 340, 682 310, 682 250 C 682 190, 650 150, 620 156 C 600 160, 592 176, 602 188', 13) + stem('M690 288 C 720 240, 770 225, 822 254 M786 312 C 768 292, 756 280, 750 268 M880 528 C 886 470, 878 440, 868 400', 10)
    + stem('M390 790 C 340 800, 300 840, 270 912', 14) + stem('M336 754 C 336 690, 310 642, 262 634 M214 682 C 170 668, 140 690, 138 738 M820 752 C 880 766, 912 782, 918 814 M580 792 C 566 772, 580 750, 600 746', 9) + stem('M868 640 C 884 720, 862 756, 826 742 M690 860 C 690 800, 750 778, 792 792', 9)
    + stem('M200 672 C 260 740, 330 770, 400 785 C 450 792, 480 784, 495 780 C 540 812, 640 806, 670 870 C 690 920, 670 962, 630 946 C 600 930, 622 908, 645 890', 19) + stem('M495 782 C 480 740, 500 700, 516 640', 18) + stem('M465 1020 C 520 930, 600 900, 690 860 C 770 820, 830 750, 868 636', 23) + ln('M262 738 L 250 752 M402 772 L 384 752', C.line, 9)
    + leaf(604, 172, 396, 274, 122) + leaf(272, 632, 52, 612, 112) + leaf(588, 754, 722, 712, 80) + leaf(812, 806, 904, 1014, 122)
    + bell(206, 262, 152, 0.82) + bell(812, 256, -66, 0.76) + bell(136, 726, 4, 0.94) + bud(912, 806, -8, 0.96) + star(212, 962, 4, 0.98) + star(878, 584, 8, 0.8) + fly;
}

// ---- 4. the mushrooms (1000 x 1069) ----
function mushrooms() {
  const stalk = (d, lines) => shape(d, C.tan) + ln(lines, C.bark, 3.4, 0.8), round = (x, y, rx, ry, a = 0, g = 'g-cap2') => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" transform="rotate(${a} ${x} ${y})" fill="url(#${g})" stroke="${C.line}" stroke-width="5"/>`;
  const frill = (x, y, w, a = 0) => at(x, y, a, 1, shape(`M${-w} -8 C ${-w * 0.4} -16, ${w * 0.4} -16, ${w} -8 L ${w + 8} 12 L ${w * 0.6} 8 L ${w * 0.3} 20 L 0 10 L ${-w * 0.35} 20 L ${-w * 0.65} 8 L ${-w - 8} 14 Z`, C.cream, 4));
  let gills = ''; for (let k = 0; k <= 22; k++) { const t = (Math.PI * (178 + k * 9.2)) / 180, x = 690 + 158 * Math.cos(t), y = 218 + 98 * Math.sin(t); gills += `M${F(664 + 24 * Math.cos(t))} ${F(282 + 14 * Math.sin(t))} L ${F(x)} ${F(y)} `; }
  const grass = (d) => shape(d, C.deep);
  return stem('M124 545 C 108 470, 120 400, 145 352', 14) + stem('M130 442 C 170 405, 196 370, 190 325 M128 462 C 142 480, 154 478, 168 470', 10) + stem('M880 430 C 852 500, 830 530, 815 562 C 850 582, 900 582, 918 612 M884 440 C 884 500, 862 552, 825 552', 10)
    + leaf(222, 578, 36, 606, 108) + leaf(796, 606, 902, 806, 128) + bell(186, 218, 146, 0.8) + bell(118, 716, 6, 0.94) + bud(914, 606, -8, 0.9) + star(880, 378, 6, 0.74)
    + grass('M340 940 C 250 880, 140 890, 72 980 C 130 962, 160 944, 184 940 C 170 980, 140 1010, 108 1034 C 170 1020, 230 990, 286 990 C 250 966, 236 956, 230 946 C 270 960, 310 960, 340 960 Z') + grass('M352 930 C 330 880, 340 830, 392 814 C 412 790, 414 770, 412 742 C 430 790, 420 850, 404 880 Z') + grass('M424 830 C 460 830, 460 880, 440 920 L 420 900 C 440 870, 440 850, 424 830 Z') + grass('M770 850 C 830 800, 900 800, 926 850 C 936 890, 920 920, 894 928 C 910 880, 890 840, 850 838 C 820 838, 800 850, 780 866 Z') + grass('M520 880 C 510 830, 520 800, 505 776 C 540 800, 552 850, 548 890 Z')
    + stalk('M846 832 C 850 870, 820 900, 784 912 L 800 930 C 850 916, 880 880, 876 836 Z', 'M862 840 C 860 880, 830 908, 800 920')
    + round(728, 690, 72, 56, 8) + stalk('M706 616 C 712 690, 706 740, 684 800 L 712 806 C 732 740, 738 690, 734 616 Z', 'M720 630 C 724 700, 716 750, 700 796') + frill(724, 596, 52, 4) + round(738, 538, 68, 60, 10)
    + stalk('M640 285 C 622 400, 600 480, 572 600 C 550 700, 544 780, 545 840 L 592 832 C 592 720, 610 600, 640 480 C 662 400, 680 340, 692 295 Z', 'M660 310 C 640 420, 616 520, 592 620 C 574 700, 566 780, 566 830 M676 310 C 660 400, 634 480, 612 580')
    + shape('M518 190 C 520 110, 620 68, 700 78 C 800 90, 882 170, 875 250 C 868 292, 850 292, 830 300 C 780 326, 740 326, 700 320 C 640 300, 522 270, 518 190 Z', 'url(#g-cap)') + shape('M532 200 C 545 142, 600 120, 680 118 C 770 120, 838 170, 850 250 C 845 296, 790 322, 700 320 C 676 306, 660 300, 634 296 C 580 276, 534 250, 532 200 Z', C.tan, 4) + ln(gills, C.bark, 3.6, 0.85) + frill(636, 396, 32, 14)
    + stalk('M546 600 C 570 670, 590 730, 596 806 L 622 800 C 616 730, 598 670, 576 600 Z', 'M562 612 C 584 680, 600 740, 608 796') + frill(552, 594, 40) + round(549, 553, 54, 52)
    + shape('M133 290 C 138 200, 250 150, 350 152 C 425 155, 465 195, 468 250 L 230 345 C 170 330, 130 325, 133 290 Z', 'url(#g-cap2)') + ln('M160 270 C 190 220, 260 184, 340 180', C.cream, 5, 0.45)
    + stalk('M398 470 C 420 580, 436 640, 446 720 L 482 716 C 474 640, 454 560, 440 470 Z', 'M420 490 C 440 580, 454 640, 462 712') + stalk('M328 430 C 345 600, 326 750, 384 890 L 422 876 C 370 750, 382 600, 372 430 Z', 'M346 450 C 360 600, 344 740, 398 876 M360 450 C 370 580, 360 700, 392 810') + shape('M366 440 C 376 470, 372 490, 390 512 L 402 486 L 428 498 L 440 480 L 462 498 C 466 470, 452 450, 440 436 Z', C.cream, 4)
    + shape('M212 340 C 215 270, 300 224, 400 222 C 490 225, 549 270, 546 335 C 540 398, 470 432, 380 442 C 290 442, 214 412, 212 340 Z', C.tan) + shape('M212 334 C 215 268, 300 224, 400 222 C 490 225, 549 270, 546 326 C 536 378, 464 408, 380 412 C 296 412, 222 394, 212 334 Z', 'url(#g-cap)', 4) + ln('M250 300 C 290 260, 350 246, 410 246', C.blush, 6, 0.45)
    + stalk('M444 770 C 456 820, 478 850, 494 890 L 526 878 C 506 840, 496 810, 490 766 Z', 'M466 780 C 478 830, 498 850, 510 880') + frill(476, 768, 34) + round(475, 728, 42, 40)
    + stalk('M236 710 C 262 780, 286 840, 312 900 L 340 890 C 314 830, 290 770, 270 700 Z', 'M254 720 C 280 790, 304 840, 326 890') + shape('M130 696 C 170 720, 230 730, 260 712 C 280 690, 300 660, 316 624 Z', C.tan) + ln('M170 700 L 226 716 M210 690 L 244 712 M250 670 L 254 706 M290 650 L 264 702', C.bark, 3.4, 0.8) + round(218, 636, 110, 50, -20, 'g-cap') + frill(258, 756, 30, -14)
    + stalk('M220 880 C 244 896, 264 910, 286 926 L 300 908 C 280 894, 262 880, 244 866 Z', 'M234 876 L 288 914') + round(210, 846, 40, 36, 0, 'g-cap')
    + grass('M400 1012 C 420 960, 460 930, 520 920 L 560 996 C 530 1000, 510 990, 500 960 C 470 990, 440 990, 400 1012 Z') + grass('M690 930 C 740 920, 770 950, 786 992 C 750 1000, 720 980, 690 950 Z M770 930 C 830 916, 870 950, 900 976 C 850 976, 810 956, 770 946 Z M600 990 L 640 1024 L 650 990 Z') + ln('M430 990 C 460 960, 480 944, 510 938 M710 940 C 740 950, 756 966, 770 984 M100 962 C 160 910, 230 906, 310 940', C.moss, 4, 0.8)
    + leaf(528, 872, 268, 1026, 104, C.wine, C.blush) + leaf(550, 860, 806, 904, 150, C.burgundy, C.rose) + leaf(546, 886, 694, 1006, 96, C.wine, C.blush);
}

// ---- the border: a thin strip of the envelope's little pixel plus signs, four small squares round an open middle ----
const plusSign = (x, y, u, c) => [[0, -1], [1, 0], [0, 1], [-1, 0]].map(([a, b]) => `<rect x="${F(x + a * u - u / 2)}" y="${F(y + b * u - u / 2)}" width="${u}" height="${u}" fill="${c}"/>`).join('');
function plusBorder(H) {
  const c = 60, u = 6.5, step = 27, sway = 11.5, sign = (x, y) => plus(x, y, u, C.blue);
  let s = '';
  // like footsteps: one a little outward, the next a little inward; an even number of steps, so the four corners match
  const walk = (len) => { const n = 2 * Math.round(len / step / 2); return Array.from({ length: n - 1 }, (_, i) => [c + ((i + 1) * len) / n, i % 2 ? sway : -sway]); };
  for (const [x, o] of walk(1000 - 2 * c)) s += sign(x, c + o) + sign(x, H - c - o);
  for (const [y, o] of walk(H - 2 * c)) s += sign(c + o, y) + sign(1000 - c - o, y);
  for (const x of [c, 1000 - c]) for (const y of [c, H - c]) s += sign(x, y);
  return s;
}
// a plus sign with a burgundy middle, like the wedding ceremony page's
const plus = (x, y, u = 8, colour = C.cream) => plusSign(x, y, u, colour) + `<rect x="${F(x - u / 2)}" y="${F(y - u / 2)}" width="${u}" height="${u}" fill="${C.burgundy}"/>`;

function coverArt(version, H, CY) {
  const phone = H >= 1500, s = phone ? 0.262 : 0.212, m = 98 + 495 * s;
  let out = DEFS + plusBorder(H);
  [[m, m, bouquet, 455, 580], [1000 - m, m, butterfly, 495, 580], [m, H - m, daisy, 470, 540], [1000 - m, H - m, mushrooms, 486, 570]].forEach(([x, y, draw, cx, cy]) => { out += `<g transform="translate(${F(x)} ${F(y)}) scale(${s}) translate(${-cx} ${-cy})">${draw()}</g>`; });
  const crosses = phone ? [[0.5, CY - 420], [0.4, CY - 325], [0.15, CY - 230], [0.8, CY - 255], [0.87, CY - 60], [0.14, CY + 95], [0.81, CY + 215]] : [[0.5, CY - 390], [0.405, CY - 310], [0.16, CY - 150], [0.78, CY - 200], [0.86, CY + 20], [0.18, CY + 140]];
  return out + crosses.map(([x, y]) => plus(x * 1000, y)).join('');
}
if (typeof module !== 'undefined') module.exports = { coverArt, bouquet, daisy, butterfly, mushrooms, DEFS };
