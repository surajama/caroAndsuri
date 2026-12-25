"""Builds the wedding website's pages (home.html, schedule*.html, travel.html, ...) in the repo root.

Usage (from the repo root):  python3 tools/site/build.py

Words live in content.py; the look lives in site.css; the menu's behaviour and artwork in site.js and
invite-art.js. Edit those, not the generated .html files.
"""
import re
from html import escape
from math import cos, radians, sin
from pathlib import Path
from urllib.parse import quote

from content import (ARRIVING, DATES, DAYS, DISHES, EVENTS, FAQ, FAVOURITES, GUIDE, HOTELS, RSVP_BY, RSVP_ENDPOINT, SHUTTLES, STORY)

ROOT = Path(__file__).resolve().parent.parent.parent
SOON = '<p class="tbc">Coming soon</p>'

MENU = [('home', 'Home'), ('schedule', 'Schedule'), ('travel', 'Travel & Accommodations'), ('guide', 'Guide to Sevilla'),
        ('story', 'Our Story'), ('photos', 'Engagement Photos'), ('faq', 'FAQ'), ('rsvp', 'RSVP')]


def esc(text):
    return text.replace('&', '&amp;')


# The colour for small text on each paper, chosen to stay readable (titles use the invitation card's own ink).
READ = dict(burgundy='cream', brown='cream', cream='brown', olive='brown', blue='burgundy', lilac='brown')


def colours(paper, ink):
    return f'--paper: var(--{paper}); --ink: var(--{ink}); --read: var(--{READ[paper]})'


def maps(query):
    return f'https://www.google.com/maps/search/?api=1&amp;query={quote(query)}'


def link(slug, label, current):
    here = ' aria-current="page"' if slug == current else ''
    return f'<a href="{slug}.html"{here}>{label}</a>'


def menu(current):
    items = ''
    for slug, label in MENU:
        sub = ''
        if slug == 'schedule':
            sub = '<ul>' + ''.join(f'<li>{link(d["slug"], d["name"], current)}</li>' for d in DAYS) + '</ul>'
        items += f'<li>{link(slug, esc(label), current)}{sub}</li>'
    return items


def page(slug, title, body, body_class='', on_top='cream'):
    # the home page already has the names, large, in the middle
    wordmark = '' if slug == 'home' else '<a class="wordmark" href="home.html">Caro &amp; Suri</a>'
    # these two pages already say when to reply
    reply = '' if slug in ('home', 'rsvp') else f'<a href="rsvp.html">RSVP by {RSVP_BY}</a>'
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{esc(title)} · Caro &amp; Suri</title>
  <link rel="icon" href="logo.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Ysabeau:ital,wght@0,400;0,500;0,600;1,400;1,500&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="fonts/fonts.css">
  <link rel="stylesheet" href="site.css">
</head>
<body class="paper {body_class}" style="--on-top: var(--{on_top})">
  {wordmark}
  <nav class="logo-menu" aria-label="Pages">
    <button type="button" class="logo-button" aria-expanded="false" aria-controls="menu-panel">
      <img src="logo.svg" alt="" width="68" height="68"><span class="logo-word">Menu</span>
    </button>
    <div class="menu-panel paper" id="menu-panel"><ul>{menu(slug)}</ul></div>
  </nav>
  <main>
{body}
  </main>
  <footer class="site-footer paper">
    <div class="wrap">
      {reply}<a href="index.html?intro">See the invitation again</a>
    </div>
  </footer>
  <script src="invite-art.js"></script>
  <script src="site.js"></script>
</body>
</html>
'''
    (ROOT / f'{slug}.html').write_text(html)
    print(f'{slug}.html')


def masthead(title, paper, ink, window, photo='glass', zoom=900):
    return f'''    <header class="masthead paper" style="{colours(paper, ink)}">
      <div class="wrap"><h1>{esc(title)}</h1><div class="cut" data-window="{window}" data-photo="{photo}" data-zoom="{zoom}"></div></div>
    </header>'''


# ---------- Fine-line icons for a day's facts ----------
def icon(drawing):
    return f'<svg class="icon" viewBox="0 0 48 48" aria-hidden="true">{drawing}</svg>'


def calendar_icon(date):
    """A calendar page showing the day of the month in `date` ('May 21, 2027')."""
    number = re.search(r'\d+', date)[0]
    return icon('<rect x="6" y="9" width="36" height="33" rx="3"/><path d="M6 18.5H42M15 5v8M33 5v8"/>'
                f'<text x="24" y="36.6">{number}</text>')


def clock_icon(time):
    """A clock whose hands show the start time in `time` ('7PM to late' or '7:30PM to late')."""
    hour, minute = re.match(r'(\d+)(?::(\d+))?', time).groups()
    minute = int(minute or 0)

    def hand(degrees, length):
        return f'M24 24L{24 + length * sin(radians(degrees)):.2f} {24 - length * cos(radians(degrees)):.2f}'
    ticks = 'M24 6v3M24 39v3M6 24h3M39 24h3'
    return icon(f'<circle cx="24" cy="24" r="18"/><path d="{ticks}"/>'
                f'<path d="{hand(int(hour) % 12 * 30 + minute / 2, 8.5)}{hand(minute * 6, 13)}"/><circle class="dot" cx="24" cy="24" r="1.3"/>')


# What to wear, chosen by each day's dress_icon in content.py
CLOTHES = {
    'shirt': icon('<path d="M17 7L8.5 10.5 2.5 21l7.5 4.300 3-4V42h22V21.300l3 4 7.500-4.300-6-10.500L31 7"/>'
                  '<path d="M17 7Q24 10 31 7M17 7l7 7.500-5.500 5L14.500 8M31 7l-7 7.500 5.500 5L33.500 8M24 14.500V42"/>'
                  '<g class="dot"><circle cx="27" cy="24.500" r="1"/><circle cx="27" cy="30.500" r="1"/><circle cx="27" cy="36.500" r="1"/></g>'),
    # a dinner jacket: bow tie, shawl lapels, one button, a pocket square
    'tuxedo': icon('<path d="M17.5 6.500L9.500 10Q7 11.200 6.500 14L3.500 37l6 1.200L13 21V42.500H35V21l3.500 17.200 6-1.200L41.500 14Q41 11.200 38.500 10L30.500 6.500"/>'
                   '<path d="M17.500 6.500Q18.500 19 24 28.500 29.500 19 30.500 6.500M17.500 6.500Q12.500 11 13.800 16 16.500 24 24 28.500 31.500 24 34.200 16 35.500 11 30.500 6.500M24 28.500V42.500M30.500 25.500h3"/>'
                   '<path class="dot" d="M24 10.800L19.200 7.500v6.600zM24 10.800l4.800-3.300v6.600z"/><circle class="dot" cx="26.300" cy="31.500" r="1"/>'),
    # a long tunic: band collar, buttoned placket, side slits
    'kurta': icon('<path d="M20 3.500L14.500 6Q12.300 7 11.700 9.300L7 29.500l4.600 1.200L16.300 16 14.300 45h19.400L31.700 16l4.700 14.700L41 29.500 36.300 9.300Q35.700 7 33.500 6L28 3.500"/>'
                  '<path d="M20 3.500Q24 5.800 28 3.500M20 3.500l.4 3Q24 8.800 27.600 6.500L28 3.500M22 7.800V21.500l2 2.200 2-2.200V7.800M17.400 45l.6-11M30.600 45L30 34M7.800 26.300l4.700 1.300M40.200 26.300l-4.700 1.300"/>'
                  '<g class="dot"><circle cx="24" cy="11.500" r=".85"/><circle cx="24" cy="15.300" r=".85"/><circle cx="24" cy="19.100" r=".85"/></g>'),
}
PIN_ICON = icon('<path d="M24 43C17 33.500 11.500 26.500 11.500 18.500a12.500 12.500 0 0 1 25 0C36.500 26.500 31 33.500 24 43z"/><circle cx="24" cy="18.500" r="4.500"/>')


def facts(day, *wanted):
    """The day's facts, each with its icon. The words the icons stand for are kept for screen readers."""
    events = [EVENTS[e] for e in day['events']]
    venues = {e['venue']: f'<a href="{maps(e["maps"])}" target="_blank" rel="noopener">{e["venue"]}</a>'
              + (f'<br>{e["address"]}' if e['address'] else '') for e in events}
    dress = day['dress'] + (f'<br><a href="{day["pinterest"]}" target="_blank" rel="noopener">Outfit inspiration</a>' if day['pinterest'] else '')
    every = dict(date=('Date', calendar_icon(day['date']), day['date']), time=('Time', clock_icon(day['time']), day['time']),
                 dress=('Dress code', CLOTHES[day['dress_icon']], dress), where=('Where', PIN_ICON, '<br>'.join(venues.values())))
    return '<ul class="facts">' + ''.join(
        f'<li>{art}<div><span class="unseen">{label}: </span>{words}</div></li>' for label, art, words in (every[w] for w in wanted)) + '</ul>'


def drawing(day):
    """The line drawing of the day's venue, made by tools/venues."""
    return (ROOT / 'venues' / f'{day["drawing"]}.svg').read_text().strip() if day['drawing'] else ''


# ---------- Home ----------
def home():
    cards = ''
    for day in DAYS:
        first = EVENTS[day['events'][0]]
        listed = ''.join(f'<span>{esc(EVENTS[e]["name"])}</span>' for e in day['events'])
        art = re.sub(r'role="img" aria-label="[^"]*"', 'aria-hidden="true"', drawing(day), count=1)  # the whole card is one link: keep its spoken name short
        cards += f'''
          <li><a class="day-card paper" href="{day['slug']}.html" style="{colours(first['paper'], first['ink'])}">
            <h3>{day['name']}</h3><span class="date">{day['date'].split(',')[0]}</span><div class="listed">{listed}</div>{art}</a></li>'''
    page('home', 'Welcome', f'''    <section class="hero paper">
      <div class="cut" data-window="flower" data-photo="glass" data-zoom="900"></div>
      <h1>Caro &amp; Suri</h1>
      <p>{DATES}<br>Sevilla, Spain</p>
    </section>
    <section class="body wrap">
      <p class="lede">We’re getting married, and we’d love you to be there.</p>
      <h2>The celebrations</h2>
      <ol class="days">{cards}
      </ol>
    </section>
    <section class="rsvp-band paper">
      <a class="button" href="rsvp.html">RSVP by {RSVP_BY}</a>
    </section>''')


# ---------- Schedule ----------
def schedule():
    rows = ''
    for day in DAYS:
        events = [EVENTS[e] for e in day['events']]
        listed = ''.join(f"<h3>{esc(e['name'])}</h3>" for e in events)
        rows += f'''
        <section class="day-row paper" style="{colours(events[0]['paper'], events[0]['ink'])}">
          <header><div><h2>{day['name']}</h2>{facts(day, 'date', 'time')}</div>
            {drawing(day)}</header>
          <div class="stops paper"><p class="theme">{day['theme']}</p>{listed}{facts(day, 'dress', 'where')}
            <a class="button" href="{day['slug']}.html"><span class="unseen">{day['name']}: </span>Details</a></div>
        </section>'''
    page('schedule', 'Schedule', masthead('Schedule', 'lilac', 'cream', 'flower') + f'''
    <div class="body wrap">{rows}
    </div>''')


def details(e):
    know = f'<p>{e["know"]}</p>' if e['know'] else ''
    rows = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in [('Getting there', e['transport']), ('Food and drink', e['food'])] if v)
    return f'<p>{e["about"]}</p>{know}' + (f'<dl>{rows}</dl>' if rows else '')


def day_pages():
    for day in DAYS:
        art = drawing(day)
        others = ''.join(f'<a href="{d["slug"]}.html">{d["name"]}</a>' for d in DAYS if d is not day)
        sections = ''
        for key in day['events']:
            e = EVENTS[key]
            sprigs = '<div class="sprig"></div><div class="sprig"></div>' if key == 'wedding' else ''
            sections += f'''
    <section class="event event--{key} paper" id="{key}" style="{colours(e['paper'], e['ink'])}">{sprigs}
      <div class="wrap">
        <div class="event-title"><h2>{esc(e['name'])}</h2><div class="cut" data-mandala="{e['card']}"></div></div>
        <div class="details paper">{details(e)}</div>
      </div>
    </section>'''
        page(day['slug'], day['name'], f'''    <header class="day-top paper{' has-drawing' if art else ''}"><div class="wrap">
      <h1>{day['name']}</h1><p class="theme">{day['theme']}</p>
      {facts(day, 'date', 'time', 'dress', 'where')}{art}</div></header>{sections}
    <nav class="other-days paper" aria-label="Other days">{others}</nav>''')


# ---------- Information pages ----------
def entries(items):
    return '<ul class="entries">' + ''.join(f'<li><h3>{t}</h3><p>{x}</p>{more}</li>' for t, x, more in items) + '</ul>'


def travel():
    hotels = (entries([(h['name'], h['note'], f'<a href="{h["url"]}" target="_blank" rel="noopener">Website</a>') for h in HOTELS]) if HOTELS
              else SOON)
    page('travel', 'Travel & Accommodations', masthead('Travel & Accommodations', 'blue', 'burgundy', 'gardenOctagon', zoom=700) + f'''
    <div class="body wrap">
      <h2>Getting to Sevilla</h2>
      {entries([(t, x, '') for t, x in ARRIVING])}
      <h2>Where to stay</h2>
      {hotels}
      <h2>Between hotels and venues</h2>
      {f'<p>{SHUTTLES}</p>' if SHUTTLES else SOON}
    </div>''', on_top='burgundy')


def guide():
    parts = ''
    for heading, places in GUIDE:
        parts += f'<h2>{heading}</h2>' + entries([
            (t, x, f'<a href="{maps(q)}" target="_blank" rel="noopener">Map</a>' if q else '') for t, x, q in places])
    ours = (entries([(f['name'], f['note'], f'<a href="{f["url"]}" target="_blank" rel="noopener">Website</a>') for f in FAVOURITES]) if FAVOURITES
            else SOON)
    page('guide', 'Guide to Sevilla', masthead('Guide to Sevilla', 'olive', 'cream', 'fountain', zoom=640) + f'''
    <div class="body wrap">{parts}<h2>Our favourites</h2>{ours}</div>''')


def story():
    windows = [('burgundy', 'cream', 'mehendiFrame'), ('olive', 'cream', 'fountain'), ('blue', 'burgundy', 'weddingQuatrefoil')]
    zooms = {'mehendiFrame': 900, 'fountain': 640, 'weddingQuatrefoil': 420}
    chapters = ''.join(f'''
      <section class="chapter">
        <div class="frame paper" style="{colours(p, i)}"><div class="cut" data-window="{w}" data-zoom="{zooms[w]}"></div></div>
        <div><h2>{c['title']}</h2>{f"<p>{c['text']}</p>" if c['text'] else SOON}</div>
      </section>''' for c, (p, i, w) in zip(STORY, windows))
    page('story', 'Our Story', masthead('Our Story', 'burgundy', 'cream', 'flower') + f'''
    <div class="body wrap">{chapters}
    </div>''')


def photos():
    folder = ROOT / 'photos' / 'engagement'
    found = sorted(f for f in folder.glob('*') if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'))
    if found:
        shots = ''.join(f'<img src="photos/engagement/{quote(f.name)}" alt="Caro and Suri, engagement photo {k}" loading="lazy">' for k, f in enumerate(found, 1))
        intro = ''
    else:
        looks = [('lilac', 'flower', 900), ('olive', 'square', 460), ('burgundy', 'mehendiFrame', 900), ('blue', 'weddingQuatrefoil', 420), ('brown', 'fountain', 640)]
        shots = ''.join(f'<div class="frame paper" style="{colours(p, "cream")}"><div class="cut" data-window="{w}" data-zoom="{z}"></div></div>' for p, w, z in looks)
        intro = '<p class="lede tbc">Coming soon</p>'
    page('photos', 'Engagement Photos', masthead('Engagement Photos', 'lilac', 'cream', 'flower') + f'''
    <div class="body wrap">{intro}<div class="gallery">{shots}</div></div>''')


def faq():
    items = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ if a)
    page('faq', 'FAQ', masthead('Questions & Answers', 'lilac', 'cream', 'weddingQuatrefoil', zoom=420) + f'''
    <div class="body wrap faq">{items}</div>''')


MAX_PARTY = 12


def rsvp():
    """One block of questions per guest, cloned from the template by site.js as the party grows."""
    if RSVP_ENDPOINT and not DISHES:
        raise SystemExit('Add the real choices to DISHES in content.py before connecting the RSVP form.')
    dishes = DISHES or [dict(name=f'Dish {n}', note='to be confirmed') for n in (1, 2, 3)]
    plates = ''.join(f'<label class="choice"><input type="radio" data-field="dish" value="{escape(d["name"])}" required> '
                     f'<span>{escape(d["name"])}{f" <em>{escape(d["note"])}</em>" if d["note"] else ""}</span></label>' for d in dishes)
    sizes = '<option value="1">Just me</option>' + ''.join(f'<option value="{n}">{n} people, including me</option>' for n in range(2, MAX_PARTY + 1))
    page('rsvp', 'RSVP', masthead('RSVP', 'brown', 'cream', 'flower') + f'''
    <div class="body wrap">
      <p class="lede">Please reply by {RSVP_BY}.</p>
      <form class="rsvp-form" data-endpoint="{RSVP_ENDPOINT or ''}">
        <label>Your email<input type="email" name="email" autocomplete="email" maxlength="200" required></label>
        <label>Who are you replying for?<select name="size">{sizes}</select></label>
        <div class="guests"></div>
        <fieldset class="song" hidden disabled><label>A song that will get you dancing<input name="song" maxlength="200"></label></fieldset>
        <label class="trap" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
        <button class="button" type="submit">Send RSVP</button>
        <p class="form-note" role="status"></p>
      </form>
      <div class="thanks" tabindex="-1" hidden></div>
      <template id="guest">
        <fieldset class="guest">
          <legend></legend>
          <label>Full name<input data-field="name" maxlength="120" required></label>
          <fieldset><legend>Will <span class="who"></span> be joining us?</legend>
            <label class="choice"><input type="radio" data-field="attending" value="yes" required> <span>Yes</span></label>
            <label class="choice"><input type="radio" data-field="attending" value="no"> <span>Sorry, not this time</span></label></fieldset>
          <fieldset data-when="attending" hidden disabled><legend>Dinner at Saturday’s reception</legend>{plates}</fieldset>
          <fieldset data-when="attending" hidden disabled><label>Dietary requirements or allergies<textarea data-field="dietary" rows="2" maxlength="500"></textarea></label></fieldset>
        </fieldset>
      </template>
    </div>''', body_class='rsvp-page')


for build in (home, schedule, day_pages, travel, guide, story, photos, faq, rsvp):
    build()
