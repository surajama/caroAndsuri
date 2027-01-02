"""Builds the landing page variants from template.html.

Usage (from the repo root):  python3 tools/landing/build.py

template.html holds the page, styles and animation code. geom.json and letters.json
hold the hand-traced logo artwork (SVG path data and pen-stroke points); they are
injected into the template along with per-variant feature flags. Edit the template,
not the generated index*.html files.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

# Photo backgrounds. scale = image width in logo widths; aspect = height / width; cx, cy = the point of
# the image (as fractions) that sits under the flower's centre.
GLASS_WALL = json.dumps({  # 24x13 tile wall, tiles 1.036x as tall as wide; centre = where columns 12|13 and rows 6|7 meet
    'image': "url('stained-glass-wall.webp')", 'colour': '#8a5d3b', 'repeat': 'repeat',
    'scale': '6.268', 'aspect': str(1125 / 2000), 'cx': '0.4999', 'cy': '0.4631'})
CEILING = json.dumps({  # whole venue ceiling photo; centre = its twelve-pointed star (found by 12-fold symmetry).
    # Like Caroline's mockup: the flower spans ~0.435 of the photo's width, and the logo is capped at 37% of the
    # screen height so the photo's full height shows; wider screens get the mockup's cream either side.
    'image': "url('ceiling.jpg')", 'colour': '#edefe3', 'repeat': 'no-repeat',
    'scale': '2.02', 'aspect': str(4032 / 3024), 'cx': str(1468 / 3024), 'cy': str(1992 / 4032),
    'logo-size': 'min(88vw, 37dvh)'})

# Counts visits to the front door (https://caronsuri.goatcounter.com). Always as "/", with or without index.html?intro.
COUNTER = """
  <script data-goatcounter="https://caronsuri.goatcounter.com/count" data-goatcounter-settings='{"path": "/"}' async src="https://gc.zgo.at/count.js"></script>"""

# Output file -> feature flags
VARIANTS = {
    'index-white-grid.html':     {'SHOW_GRID': 'true',  'STAINED_GLASS': 'false', 'WOOD': 'false', 'PHOTO_BACKGROUND': 'false', 'OUTLINE_FROM_START': 'false', 'FLOWER_FILL': '#e9b949', 'OUTLINE_COLOUR': '#fff', 'LINE_COLOUR': '#fff', 'BACKGROUND': '{}', 'INVITE_LINK': 'false'},
    'index-no-grid.html':        {'SHOW_GRID': 'false', 'STAINED_GLASS': 'false', 'WOOD': 'false', 'PHOTO_BACKGROUND': 'false', 'OUTLINE_FROM_START': 'false', 'FLOWER_FILL': '#e9b949', 'OUTLINE_COLOUR': '#fff', 'LINE_COLOUR': '#fff', 'BACKGROUND': '{}', 'INVITE_LINK': 'false'},
    'index-stained-glass.html':  {'SHOW_GRID': 'true',  'STAINED_GLASS': 'true',  'WOOD': 'false', 'PHOTO_BACKGROUND': 'false', 'OUTLINE_FROM_START': 'false', 'FLOWER_FILL': '#e9b949', 'OUTLINE_COLOUR': '#fff', 'LINE_COLOUR': '#fff', 'BACKGROUND': '{}', 'INVITE_LINK': 'false'},
    'index-wood-and-glass.html': {'SHOW_GRID': 'true',  'STAINED_GLASS': 'true',  'WOOD': 'true',  'PHOTO_BACKGROUND': 'false', 'OUTLINE_FROM_START': 'false', 'FLOWER_FILL': '#e9b949', 'OUTLINE_COLOUR': '#fff', 'LINE_COLOUR': '#fff', 'BACKGROUND': '{}', 'INVITE_LINK': 'false'},
    # The front door of the website: the stained-glass opening, leading to invitation.html
    'index.html':                {'SHOW_GRID': 'false', 'STAINED_GLASS': 'false', 'WOOD': 'false', 'PHOTO_BACKGROUND': 'true', 'OUTLINE_FROM_START': 'true', 'FLOWER_FILL': '#937c91', 'OUTLINE_COLOUR': 'none', 'LINE_COLOUR': '#491b12',
                                  'BACKGROUND': GLASS_WALL, 'INVITE_LINK': 'true'},
    'index-ceiling.html':        {'SHOW_GRID': 'false', 'STAINED_GLASS': 'false', 'WOOD': 'false', 'PHOTO_BACKGROUND': 'true', 'OUTLINE_FROM_START': 'true', 'FLOWER_FILL': '#e9b949', 'OUTLINE_COLOUR': '#fff', 'LINE_COLOUR': '#fff',
                                  'BACKGROUND': CEILING, 'INVITE_LINK': 'false'},
}

geom = json.dumps(json.loads((HERE / 'geom.json').read_text()),
                  separators=(',', ':')).replace('","', '",\n      "')
letters = json.dumps(json.loads((HERE / 'letters.json').read_text()),
                     separators=(',', ':')).replace('],"', '],\n      "')
base = (HERE / 'template.html').read_text().replace('__GEOM__', geom).replace('__LETTERS__', letters)

for name, flags in VARIANTS.items():
    html = base.replace('__COUNTER__', COUNTER if flags['INVITE_LINK'] == 'true' else '')
    for flag, value in flags.items():
        html = html.replace(f'__{flag}__', value)
    (ROOT / name).write_text(html)
    print(name, len(html))
