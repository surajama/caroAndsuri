"""Builds the wedding website's pages (home.html, schedule*.html, travel.html, ...) in the repo root.

Usage (from the repo root):  python3 tools/site/build.py

Words live in content.py; the look lives in site.css; the menu's behaviour and artwork in site.js and
invite-art.js. Edit those, not the generated .html files.
"""
from pathlib import Path
from urllib.parse import quote

from content import (ARRIVING, DAYS, EVENTS, FAQ, FAVOURITES, GUIDE, HOTELS, RSVP_BY, RSVP_ENDPOINT, SHUTTLES, STORY)

ROOT = Path(__file__).resolve().parent.parent.parent
TBC = '<span class="tbc">To be confirmed</span>'

MENU = [('home', 'Home'), ('schedule', 'Schedule'), ('travel', 'Travel & Accommodations'), ('guide', 'Guide to Sevilla'),
        ('story', 'Our Story'), ('photos', 'Engagement Photos'), ('faq', 'FAQ'), ('rsvp', 'RSVP')]


def esc(text):
    return text.replace('&', '&amp;')


def names(day):
    parts = [EVENTS[e]['name'] for e in day['events']]
    # "Wedding Ceremony and Reception", but "Pheras, Reception & Sangeet"
    return esc((', ' if any('&' in p for p in parts) else ' and ').join(parts))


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
            sub = '<ul>' + ''.join(f'<li>{link(d["slug"], f"Day {n}: {names(d)}", current)}</li>' for n, d in enumerate(DAYS, 1)) + '</ul>'
        items += f'<li>{link(slug, esc(label), current)}{sub}</li>'
    return items


def page(slug, title, body, body_class='', on_top='cream'):
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{esc(title)} · Caroline &amp; Suraj</title>
  <link rel="icon" href="logo.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="site.css">
</head>
<body class="paper {body_class}" style="--on-top: var(--{on_top})">
  <a class="wordmark" href="home.html">Caroline &amp; Suraj</a>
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
      <a href="rsvp.html">RSVP by {RSVP_BY}</a>
      <nav aria-label="Invitation"><a href="invitation.html">See the invitation again</a><a href="index.html?intro">Replay the opening</a></nav>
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


def when(event):
    if not event['start']:
        return None
    return event['start'] + (f' to {event["end"]}' if event['end'] else '')


# ---------- Home ----------
def home():
    cards = ''
    for n, day in enumerate(DAYS, 1):
        first = EVENTS[day['events'][0]]
        venue = first['venue']
        listed = ''.join(f'<span>{esc(EVENTS[e]["name"])}</span>' for e in day['events'])
        style = colours(first['paper'], first['ink'])
        cards += f'''
          <li><a class="day-card paper" href="{day['slug']}.html" style="{style}">
            <h3>Day {n}</h3><div class="cut" data-mandala="{first['card']}"></div>
            {listed}<span>{venue}</span></a></li>'''
    page('home', 'Welcome', f'''    <section class="hero paper">
      <div class="cut" data-window="flower" data-photo="glass" data-zoom="900"></div>
      <h1>Caroline &amp; Suraj</h1>
      <p>Three days of celebrations in Sevilla, Spain</p>
    </section>
    <section class="body wrap">
      <p class="lede">We’re getting married, and we’d love you to be there. Here’s everything you need to plan your trip.</p>
      <h2>The celebrations</h2>
      <ol class="days">{cards}
      </ol>
    </section>
    <section class="rsvp-band paper">
      <h2>RSVP by {RSVP_BY}</h2>
      <a class="button" href="rsvp.html">Reply to the invitation</a>
    </section>''')


# ---------- Schedule ----------
def schedule():
    rows = ''
    for n, day in enumerate(DAYS, 1):
        events = [EVENTS[e] for e in day['events']]
        stops = ''.join(f'''
            <div class="stop"><h3>{esc(e['name'])}</h3><p>{e['venue']}</p><p>{when(e) or '<span class="tbc">Time to be confirmed</span>'}</p></div>''' for e in events)
        rows += f'''
        <section class="day-row paper" style="{colours(events[0]['paper'], events[0]['ink'])}">
          <header><h2>Day {n}</h2><p>{events[0]['date'] or '<span class="tbc">Date to be confirmed</span>'}</p>
            <div class="cut" data-mandala="{events[0]['card']}"></div></header>
          <div class="stops paper">{stops}
            <a class="button" href="{day['slug']}.html">Day {n} in detail</a></div>
        </section>'''
    page('schedule', 'Schedule', masthead('Schedule', 'lilac', 'cream', 'flower') + f'''
    <div class="body wrap">{rows}
    </div>''')


def details(e):
    dress = e['dress'] or TBC
    pins = (f'<a href="{e["pinterest"]}" target="_blank" rel="noopener">Outfit inspiration on Pinterest</a>' if e['pinterest']
            else '<span class="tbc">Pinterest board to come</span>')
    where = f'{e["venue"]}' + (f'<br>{e["address"]}' if e['address'] else '')
    rows = [
        ('Date', e['date'] or TBC),
        ('Time', when(e) or TBC),
        ('Where', f'<p>{where}</p><p><a href="{maps(e["maps"])}" target="_blank" rel="noopener">Open in Google Maps</a></p>'),
        ('Dress code', f'<p>{dress}</p><p>{pins}</p>'),
        ('Getting there', e['transport'] or TBC),
        ('Food and drink', e['food'] or TBC),
    ]
    if e['know']:
        rows.append(('Good to know', e['know']))
    return ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)


def day_pages():
    for n, day in enumerate(DAYS, 1):
        switch = ''.join(f'<li>{link(d["slug"], f"Day {k}", day["slug"])}</li>' for k, d in enumerate(DAYS, 1))
        sections = ''
        for key in day['events']:
            e = EVENTS[key]
            sprigs = '<div class="sprig"></div><div class="sprig"></div>' if key == 'wedding' else ''
            sections += f'''
    <section class="event event--{key} paper" id="{key}" style="{colours(e['paper'], e['ink'])}">{sprigs}
      <div class="wrap">
        <div class="event-title"><h2>{esc(e['name'])}</h2><div class="cut" data-mandala="{e['card']}"></div><p class="where">{e['venue']}</p></div>
        <div class="details paper"><p>{e['about']}</p><dl>{details(e)}</dl></div>
      </div>
    </section>'''
        page(day['slug'], f'Day {n}', f'''    <header class="day-top paper"><div class="wrap">
      <h1>Day {n}</h1><ul class="day-switch">{switch}<li><a href="schedule.html">Full schedule</a></li></ul></div></header>{sections}''')


# ---------- Information pages ----------
def entries(items):
    return '<ul class="entries">' + ''.join(f'<li><h3>{t}</h3><p>{x}</p>{more}</li>' for t, x, more in items) + '</ul>'


def travel():
    hotels = (entries([(h['name'], h['note'], f'<a href="{h["url"]}" target="_blank" rel="noopener">Website</a>') for h in HOTELS]) if HOTELS
              else '<p class="tbc">Our recommended hotels, and any group rates, are coming soon.</p>')
    page('travel', 'Travel & Accommodations', masthead('Travel & Accommodations', 'blue', 'burgundy', 'gardenOctagon', zoom=700) + f'''
    <div class="body wrap">
      <h2>Getting to Sevilla</h2>
      {entries([(t, x, '') for t, x in ARRIVING])}
      <h2>Where to stay</h2>
      {hotels}
      <h2>Between hotels and venues</h2>
      <p>{SHUTTLES or '<span class="tbc">Transport details are coming soon.</span>'}</p>
    </div>''', on_top='burgundy')


def guide():
    parts = ''
    for heading, places in GUIDE:
        parts += f'<h2>{heading}</h2>' + entries([
            (t, x, f'<a href="{maps(q)}" target="_blank" rel="noopener">Map</a>' if q else '') for t, x, q in places])
    ours = (entries([(f['name'], f['note'], f'<a href="{f["url"]}" target="_blank" rel="noopener">Website</a>') for f in FAVOURITES]) if FAVOURITES
            else '<p class="tbc">The restaurants, bars and corners of the city we love most are coming soon.</p>')
    page('guide', 'Guide to Sevilla', masthead('Guide to Sevilla', 'olive', 'cream', 'fountain', zoom=640) + f'''
    <div class="body wrap">{parts}<h2>Our favourites</h2>{ours}</div>''')


def story():
    windows = [('burgundy', 'cream', 'mehendiFrame'), ('olive', 'cream', 'fountain'), ('blue', 'burgundy', 'weddingQuatrefoil')]
    zooms = {'mehendiFrame': 900, 'fountain': 640, 'weddingQuatrefoil': 420}
    chapters = ''.join(f'''
      <section class="chapter">
        <div class="frame paper" style="{colours(p, i)}"><div class="cut" data-window="{w}" data-zoom="{zooms[w]}"></div></div>
        <div><h2>{c['title']}</h2><p>{c['text'] or '<span class="tbc">This part of our story is still being written.</span>'}</p></div>
      </section>''' for c, (p, i, w) in zip(STORY, windows))
    page('story', 'Our Story', masthead('Our Story', 'burgundy', 'cream', 'flower') + f'''
    <div class="body wrap">{chapters}
    </div>''')


def photos():
    folder = ROOT / 'photos' / 'engagement'
    found = sorted(f for f in folder.glob('*') if f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'))
    if found:
        shots = ''.join(f'<img src="photos/engagement/{quote(f.name)}" alt="Caroline and Suraj, engagement photo {k}" loading="lazy">' for k, f in enumerate(found, 1))
        intro = ''
    else:
        looks = [('lilac', 'flower', 900), ('olive', 'square', 460), ('burgundy', 'mehendiFrame', 900), ('blue', 'weddingQuatrefoil', 420), ('brown', 'fountain', 640)]
        shots = ''.join(f'<div class="frame paper" style="{colours(p, "cream")}"><div class="cut" data-window="{w}" data-zoom="{z}"></div></div>' for p, w, z in looks)
        intro = '<p class="lede tbc">Our engagement photos will fill these frames soon.</p>'
    page('photos', 'Engagement Photos', masthead('Engagement Photos', 'lilac', 'cream', 'flower') + f'''
    <div class="body wrap">{intro}<div class="gallery">{shots}</div></div>''')


def faq():
    items = ''.join(f'<details><summary>{q}</summary><p>{a or "<span class=tbc>We’ll answer this one soon.</span>"}</p></details>' for q, a in FAQ)
    page('faq', 'FAQ', masthead('Questions & Answers', 'lilac', 'cream', 'weddingQuatrefoil', zoom=420) + f'''
    <div class="body wrap faq">{items}</div>''')


def rsvp():
    boxes = ''.join(f'<label class="choice"><input type="checkbox" name="events" value="{esc(e["name"])}"> Day {n}: {esc(e["name"])}</label>'
                    for n, day in enumerate(DAYS, 1) for e in (EVENTS[k] for k in day['events']))
    page('rsvp', 'RSVP', masthead('RSVP', 'brown', 'cream', 'flower') + f'''
    <div class="body wrap">
      <p class="lede">Please reply by {RSVP_BY}.</p>
      <form data-endpoint="{RSVP_ENDPOINT or ''}">
        <label>Your full name<input name="name" autocomplete="name" required></label>
        <label>Email<input type="email" name="email" autocomplete="email" required></label>
        <fieldset><legend>Will you be joining us?</legend>
          <label class="choice"><input type="radio" name="attending" value="yes" required> Yes, I’ll be there</label>
          <label class="choice"><input type="radio" name="attending" value="no"> Sorry, I can’t make it</label></fieldset>
        <fieldset><legend>Which events will you come to?</legend>{boxes}</fieldset>
        <label>Names of anyone in your party you’re replying for<textarea name="party" rows="2"></textarea></label>
        <label>Dietary requirements or allergies<textarea name="dietary" rows="2"></textarea></label>
        <label>A song that will get you dancing<input name="song"></label>
        <button class="button" type="submit">Send RSVP</button>
        <p class="form-note" role="status"></p>
      </form>
    </div>''', body_class='rsvp-page')


for build in (home, schedule, day_pages, travel, guide, story, photos, faq, rsvp):
    build()
