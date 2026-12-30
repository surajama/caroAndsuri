# Landing page source

The `index*.html` pages in the repo root are **generated** — edit `template.html` here, then run:

```bash
python3 tools/landing/build.py
```

| File | What it is |
|---|---|
| `template.html` | Page markup, CSS and the animation script, with placeholders `__GEOM__`, `__LETTERS__`, `__SHOW_GRID__`, `__STAINED_GLASS__`, `__WOOD__` |
| `logo.py` | Draws the wedding logo from the C and S of the font Zaslia and writes it to `geom.json`, `letters.json`, `invite-art.js` and `logo.svg` (a bolder drawing for small sizes). Run it before `build.py` when changing the logo |
| `geom.json` | Logo artwork as SVG path data, centred on the flower (viewBox -540..540). One C+S petal (`cSolid` with its line breaks, `cFill` without, `sSolid`); the flower outline (five circular arcs); `holePath`, where the lattice is cut away; `panelPath`, the walnut panel |
| `letters.json` | The C and S, each as it is in the finished logo and then complete, as it first appears in the animation |
| `build.py` | Injects the JSON and per-variant flags into the template and writes the four pages |

The logo is one C+S pair rotated five times. The earlier, hand-traced logo is kept in `tools/logo-ideas/original-logo/`.

`index.html` is the front door of the website: the stained-glass wall (`stained-glass-wall.webp`) with the lilac flower and burgundy logo (also drawn at the start of `invitation.html`: keep the two alike). It leads to `invitation.html`, and sends returning guests straight to `home.html` (add `?intro` to the address to see it anyway).

The other variants are earlier designs, kept for reference: `index-white-grid.html`, `index-no-grid.html`, `index-stained-glass.html`, `index-wood-and-glass.html` (uses `wood.jpg`) and `index-ceiling.html` (uses `ceiling.jpg`).
