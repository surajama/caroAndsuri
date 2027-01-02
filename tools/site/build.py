"""Builds the wedding website's pages (home.html, schedule*.html, travel.html, ...) in the repo root.

Usage (from the repo root):  python3 tools/site/build.py

Words live in content.py; the look lives in site.css; the menu's behaviour and artwork in site.js and
invite-art.js. Edit those, not the generated .html files.
"""
import json
import re
from hashlib import md5
from html import escape
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
from random import Random
from urllib.parse import quote

from content import (CHILDREN, SEVILLA_HISTORY, SEVILLA_INVITATION, ARRIVING, DATES, DAYS, DINNER, DRINK, ENGAGEMENT, ENTRY, ENTRY_INTRO, ENTRY_NOTE, ETIAS, EVENTS, FAQ, FAQ_PHOTO, GETTING_AROUND, GUIDE, GUIDE_DRAWINGS,
                     HOTELS, HOTELS_INTRO, JOURNEYS, JOURNEYS_NOTE, MAP_FAR, MAP_LAYERS, MAP_PLACES,
                     MAP_QUARTERS, MAP_SIGHTS, MAP_VENUES, ROUTES, RSVP_BY, RSVP_ENDPOINT, STORY, TAPAS, TASTE_INTRO, WEDDING_HOTEL, WELCOME, WELCOME_MORE)
from flags import FLAGS
from food import FOOD

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / 'tools' / 'guide'))
import map as city  # tools/guide/map.py
import routes  # tools/guide/routes.py

SOON = '<p class="tbc">Coming soon</p>'

MENU = [('home', 'Home'), ('schedule', 'Schedule'), ('travel', 'Travel & Accommodations'), ('guide', 'Explore Sevilla'),
        ('story', 'Our Story'), ('photos', 'Engagement Photos'), ('faq', 'FAQ'), ('rsvp', 'RSVP')]


def asset(name):
    """The file's address with a mark that changes whenever the file does, so browsers never use an outdated copy."""
    return f'{name}?v={md5((ROOT / name).read_bytes()).hexdigest()[:8]}'


def plain(text):
    """For page titles and descriptions, where styling isn't possible."""
    return text.replace('&', '&amp;')


def esc(text):
    """For words on the page: every ampersand is drawn smaller (.amp in fonts/fonts.css)."""
    return text.replace('&', '<span class="amp">&amp;</span>')


# The colour for small text on each paper, chosen to stay readable (titles use the invitation card's own ink).
READ = dict(burgundy='cream', brown='cream', cream='brown', olive='brown', blue='burgundy', lilac='brown')


def colours(paper, ink):
    return f'--paper: var(--{paper}); --ink: var(--{ink}); --read: var(--{READ[paper]})'


def maps(query, place=''):
    return f'https://www.google.com/maps/search/?api=1&amp;query={quote(query)}' + (f'&amp;query_place_id={place}' if place else '')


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


# The invitation's last movement ends on the home page's wall and bare flower (leave() in invitation.html); the words then fade in here.
ARRIVING_FROM_INVITATION = '''
  <style>@view-transition { navigation: auto; }</style>
  <script>
    try {
      const grain = sessionStorage.getItem('caro-suri-arriving');   // the paper's grain comes along, so the flower has it from the first picture
      if (grain) { sessionStorage.removeItem('caro-suri-arriving'); document.documentElement.classList.add('arriving'); document.documentElement.style.setProperty('--grain', grain); }
    } catch (e) { /* storage blocked: the page simply appears complete */ }
  </script>'''


# Counts visits, without cookies: the numbers are at https://caronsuri.goatcounter.com
# It ignores this computer's preview. index.html and invitation.html carry the same lines.
COUNTER = '''<script data-goatcounter="https://caronsuri.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'''


def page(slug, title, body, body_class='', on_top='cream'):
    # the home page already has the names, large, in the middle
    wordmark = '' if slug == 'home' else '<a class="wordmark" href="home.html">Caro <span class="amp">&amp;</span> Suri</a>'
    # these two pages already say when to reply
    reply = '' if slug in ('home', 'rsvp') else f'<a class="small-caps" href="rsvp.html">RSVP by {RSVP_BY}</a>'
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{plain(title)} · Caro &amp; Suri</title>
  <link rel="icon" href="{asset('logo.svg')}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Ysabeau:ital,wght@0,400;0,500;0,600;1,400;1,500&amp;family=Encode+Sans+Expanded:wght@400;500&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{asset('fonts/fonts.css')}">
  <link rel="stylesheet" href="{asset('site.css')}">{ARRIVING_FROM_INVITATION if slug == 'home' else ''}
</head>
<body class="paper {body_class}" style="--on-top: var(--{on_top})">
  {wordmark}
  <nav class="logo-menu" aria-label="Pages">
    <button type="button" class="logo-button" aria-expanded="false" aria-controls="menu-panel">
      <img src="{asset('logo.svg')}" alt="" width="68" height="68"><span class="logo-word">Menu</span>
    </button>
    <div class="menu-bubble"><div class="menu-panel paper" id="menu-panel" inert><ul>{menu(slug)}</ul></div></div>
  </nav>
  <main>
{body}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      {reply}<a class="small-caps" href="index.html?intro">See the invitation again</a>
    </div>
  </footer>
  <script src="{asset('invite-art.js')}"></script>
  <script src="{asset('site.js')}"></script>
  {COUNTER}
</body>
</html>
'''
    (ROOT / f'{slug}.html').write_text(html)
    print(f'{slug}.html')


def masthead(title, paper, ink, *words):
    words = ''.join(f'<p class="city-story">{w}</p>' for w in words)
    return f'''    <header class="masthead paper" style="{colours(paper, ink)}">
      <div class="wrap"><h1>{esc(title)}</h1>{words}</div>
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

# Ways to travel, chosen by each ARRIVING entry's icon in content.py
TRAVEL_ICONS = {
    'walk': icon('<circle cx="26.500" cy="8" r="3.700"/><path d="M25.500 15q-3.500-.5-4.500 3l-1.800 9.500 6.800 5.500 2.500 10M20.200 23 14 44M25.500 15q2.500.5 3 3.500l1 4 6 3.500M21.500 17.500 15 21.500l-1.500 6.500M28.200 20.500 26.500 28.500"/>'),
    'bus': icon('<path d="M8 36.500H6.500a2 2 0 0 1-2-2V13.500a3 3 0 0 1 3-3H38q3 0 3.600 3L43.500 25v9.500a2 2 0 0 1-2 2H40M17 36.500H31M4.500 25H43.500M13.500 10.500V25M23 10.500V25M32.500 10.500V25M39.500 30h4"/><circle cx="12.500" cy="36.500" r="4.300"/><circle cx="35.500" cy="36.500" r="4.300"/>'),
    'plane': icon('<g transform="rotate(-35 24 24)"><path d="M43.500 24c0-1.700-2.600-3-5.500-3H29.500L19 6.500H14.800L20 21H11.500L7.500 16H4.500l2.200 8-2.200 8h3l4-5H20L14.800 41.500H19L29.500 27H38c2.900 0 5.500-1.300 5.500-3z"/><path d="M36.500 21v6"/></g>'),
    'train': icon('<path d="M4 13H20.500C30.500 13 39.500 20 43.500 27.500 45.500 31.500 43.500 34.500 39.500 34.500H4"/><path d="M4 28H43.700M29.500 15.400V21.500H39M4 18h20.500v5.500H4M11 18v5.500M18 18v5.500M4 40H44M10 34.500V40M20 34.500V40M30 34.500V40"/>'),
    'taxi': icon('<path d="M8.500 34.500H6.500a2 2 0 0 1-2-2V27q0-3 3-3.600L12 22.500l4.500-7.200q1.300-2 3.700-2H28q2.200 0 3.700 1.700L38 22.500l3 .7q2.700.7 2.700 3.500v5.800a2 2 0 0 1-2 2H39.500M17.500 34.500h13"/><circle cx="13" cy="34.500" r="4.300"/><circle cx="35" cy="34.500" r="4.300"/><path d="M12 22.500H38M24.500 13.300v9.200M20 13.300V9h8.500v4.300M21 27h2.500M8 27.500h-3"/>'),
    'passport': icon('<rect x="9.500" y="5" width="29" height="38" rx="3"/><circle cx="24" cy="21" r="8.500"/><path d="M15.500 21h17M24 12.500q-4.600 4-4.600 8.500T24 29.500M24 12.500q4.600 4 4.600 8.500T24 29.500M17.500 36h13"/>'),
}

INFO_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5"/><path d="M12 11v6.200"/><circle class="dot" cx="12" cy="7.200" r="1.050"/></svg>'


def facts(day, *wanted):
    """The day's facts, each with its icon. The words the icons stand for are kept for screen readers."""
    events = [EVENTS[e] for e in day['events']]
    venues = {e['venue']: f'<a href="{maps(e["maps"])}" target="_blank" rel="noopener">{e["venue"]}</a>'
              + (f'<br>{e["address"]}' if e['address'] else '') for e in events}
    dress = day['dress']
    if 'dress+' in wanted:   # with the "i" that opens a fuller description, and the way to the Outfit Inspiration page
        words, last = re.sub('<.*?>', '', dress).rsplit(' ', 1)   # the icon always stays beside the last word
        dress = f'''<span class="more">{words} <span class="whole">{last} <button type="button" aria-expanded="false" aria-controls="dress-more" aria-label="More about the dress code">{INFO_ICON}</button></span>
          <span class="note paper" id="dress-more" hidden>{''.join(f'<span>{p}</span>' for p in day['dress_more'])}</span></span><br><a href="outfits.html#{day['name'].lower()}">Outfit Inspiration</a>'''
    every = dict(date=('Date', calendar_icon(day['date']), day['date']), time=('Time', clock_icon(day['time']), day['time']),
                 dress=('Dress code', CLOTHES[day['dress_icon']], dress), where=('Where', PIN_ICON, '<br>'.join(venues.values())))
    every['dress+'] = every['dress']
    return '<ul class="facts">' + ''.join(
        f'<li>{art}<div><span class="unseen">{label}: </span>{words}</div></li>' for label, art, words in (every[w] for w in wanted)) + '</ul>'


def drawing(day):
    """The line drawing of the day's venue, made by tools/venues."""
    if not day['drawing']:
        return ''
    still, *moving = [(ROOT / 'venues' / f'{name}.svg').read_text().strip() for name in (day['drawing'], *day.get('moving', ()))]
    return f'<div class="venue-art">{still.replace(' class="venue-art"', '', 1)}{"".join(moving)}</div>'


# ---------- Home ----------
def home():
    cards = ''
    for day in DAYS:
        first = EVENTS[day['events'][0]]
        listed = ''.join(f'<span>{esc(EVENTS[e]["name"])}</span>' for e in day['events'])
        art = re.sub(r'role="img" aria-label="[^"]*"', 'aria-hidden="true"', drawing(day), count=1)  # the whole card is one link: keep its spoken name short
        cards += f'''
          <li><a class="day-card paper" href="{day['slug']}.html" style="{colours(day.get('paper', first['paper']), day.get('ink', first['ink']))}">
            <h3>{day['name']}</h3><span class="date">{day['date'].split(',')[0]}</span><div class="listed">{listed}</div>{art}</a></li>'''
    edge = ', '.join(f'{50 + x:.1f}% {50 + y:.1f}%' for x, y in flower(50))
    page('home', 'Welcome', f'''    <section class="hero">
      <div class="hero-lift"><div class="hero-flower paper" style="clip-path: polygon({edge})">
        <p class="wedding-of">The wedding of</p>
        <h1>Caro <span class="amp">&amp;</span> Suri</h1>
        <p class="when">{DATES}<br>Sevilla, Spain</p>
      </div></div>
      <a class="scroll-down" href="#more" aria-label="See more below"><svg viewBox="0 0 48 27" aria-hidden="true"><path d="M3 3L24 24L45 3"/></svg></a>
    </section>
    <section class="body wrap" id="more">
      <p class="lede">{WELCOME}</p>
      <p class="lede">{WELCOME_MORE}</p>
      <h2>The celebrations</h2>
      <ol class="days">{cards}
      </ol>
    </section>
    <section class="rsvp-band paper">
      <a class="button small-caps" href="rsvp.html">RSVP by {RSVP_BY}</a>
    </section>''')


# ---------- Schedule ----------
def schedule():
    rows = ''
    for day in DAYS:
        events = [EVENTS[e] for e in day['events']]
        listed = ''.join(f"<h3>{esc(e['name'])}</h3>" for e in events)
        rows += f'''
        <section class="day-row paper with-{day['drawing']}" style="{colours(day.get('paper', events[0]['paper']), day.get('ink', events[0]['ink']))}">
          <header><div><h2>{day['name']}</h2>{facts(day, 'date', 'time')}</div>
            {drawing(day)}</header>
          <div class="stops paper"><p class="theme">{day['theme']}</p>{listed}{facts(day, 'dress', 'where')}
            <a class="button" href="{day['slug']}.html"><span class="unseen">{day['name']}: </span>Details</a></div>
        </section>'''
    page('schedule', 'Schedule', masthead('Schedule', 'lilac', 'cream') + f'''
    <div class="body wrap">{rows}
    </div>''')


def details(e):
    words = ''.join(f'<p>{p}</p>' for p in e['about'])
    tip = f'<p class="tip"><b>Tip:</b> {e["tip"]}</p>' if e['tip'] else ''
    rows = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in [('Food and drink', e['food'])] if v)
    return words + (f'<dl>{rows}</dl>' if rows else '') + tip


def event_photo(name, alt):
    src = f'photos/engagement/{name}'
    wide, tall = webp_size(ROOT / f'{src}.webp')
    return (f'\n        <img class="event-photo" src="{src}.webp" srcset="{src}-900.webp 900w, {src}-1200.webp 1200w, {src}.webp {wide}w" '
            f'sizes="(max-width: 760px) 92vw, 620px" width="{wide}" height="{tall}" alt="{plain(alt)}" loading="lazy">')


def day_pages():
    for day in DAYS:
        art = drawing(day)
        others = ''.join(f'<a href="{d["slug"]}.html">{d["name"]}</a>' for d in DAYS if d is not day)
        sections = ''
        for key in day['events']:
            e = EVENTS[key]
            sections += f'''
    <section class="event event--{key} paper" id="{key}" style="{colours(e['paper'], e['ink'])}">
      <div class="wrap">
        <div class="event-title"><h2>{esc(e['name'])}</h2></div>
        <div class="details paper">{details(e)}</div>{event_photo(*e['photo']) if 'photo' in e else ''}
      </div>
    </section>'''
        page(day['slug'], day['name'], f'''    <header class="day-top paper{f' has-drawing with-{day['drawing']}' if art else ''}"><div class="wrap">
      <h1>{day['name']}</h1><p class="theme">{day['theme']}</p>
      {facts(day, 'date', 'time', 'dress+', 'where')}{art}</div></header>{sections}
    <nav class="other-days paper" aria-label="Other days">{others}</nav>''')


def outfits():
    sections = ''.join(f'''
      <section class="outfits" id="{day['name'].lower()}">
        <header>{CLOTHES[day['dress_icon']]}<div><h2>{day['name']}</h2><p class="theme">{day['dress']}</p></div></header>
        {''.join(f'<p>{p}</p>' for p in day['dress_more'])}
        {f'<div class="board"><a href="{day["pinterest"]}" target="_blank" rel="noopener">See {day["name"]}’s outfits on Pinterest</a></div>' if day['pinterest'] else '<p class="tbc">Pictures coming soon</p>'}
      </section>''' for day in DAYS)
    page('outfits', 'Outfit Inspiration', masthead('Outfit Inspiration', 'burgundy', 'cream') + f'''
    <div class="body wrap">{sections}
    </div>''')


# ---------- Information pages ----------
def entries(items, icons=None, look=''):
    """A list of short entries: title, words, and any link. `icons` puts a drawing beside each one."""
    return f'<ul class="entries{look}">' + ''.join(
        f'<li class="has-icon">{drawing}<div><h3>{t}</h3><p>{x}</p>{more}</div></li>' if drawing else f'<li><h3>{t}</h3><p>{x}</p>{more}</li>'
        for (t, x, more), drawing in zip(items, icons or [None] * len(items))) + '</ul>'


def small_drawing(key):
    """The small line drawing of a hotel, sight or dish ('hotels/murillo'), made by tools/venues. The name beside it says what it is, so screen readers skip it."""
    art = (ROOT / 'venues' / f'{key}.svg').read_text().strip()
    return re.sub(r'role="img" aria-label="[^"]*"', 'aria-hidden="true"', art, count=1).replace('class="venue-art"', 'class="small-art"')


def passports():
    """A row of flags. Pressing one shows what its passport holders need (site.js), one at a time."""
    link = lambda label, url: f'<p><a href="{url}" target="_blank" rel="noopener">{label}</a></p>'
    flags = rules = ''
    for key, name, words, more in ENTRY:
        flags += f'<li><button type="button" aria-expanded="false" aria-controls="passport-{key}">{FLAGS[key]}<span>{name}</span></button></li>'
        if isinstance(words, str):
            title, about, official = ETIAS
            columns = f'<div><p>{words}</p>{link(*more)}</div>' + (f'<div><h4>{title}</h4><p>{about}</p>{link(*official)}</div>' if 'ETIAS' in words else '')
        else:
            first, *rest = words
            columns = f'<div><p>{first}</p></div><div>{"".join(f"<p>{w}</p>" for w in rest)}{link(*more)}</div>'
        rules += f'<div class="rules" id="passport-{key}" hidden><h3>{name}</h3><div>{columns}</div></div>'
    return f'<div class="passports"><p class="table-hint">Press the flag of your passport to see what you’ll need.</p><ul>{flags}</ul>{rules}</div>'


def travel():
    def band(paper, ink, heading, title, words):
        return (f'<section class="band body paper{" dark" if paper == "burgundy" else ""}" style="--p: var(--{paper}); --t: {ink}; --h: {heading}">'
                f'<div class="wrap"><h2>{title}</h2>{words}</div></section>')
    hotels = (f'<p class="lead-in">{HOTELS_INTRO}</p>' + entries([(h['name'], h['note'], f'<a href="{h["url"]}" target="_blank" rel="noopener">Website</a>') for h in HOTELS], [small_drawing('hotels/' + h['drawing']) for h in HOTELS]) if HOTELS
              else '<p class="tbc">Our recommendations nearby are coming soon</p>')
    journeys = ''.join(f'<li><p class="day">{day}</p><h3>{venue}</h3><ul class="facts">' + ''.join(f'<li>{TRAVEL_ICONS[i]}<div>{x}</div></li>' for i, x in lines) + '</ul></li>'
                       for day, venue, lines in JOURNEYS)
    page('travel', 'Travel & Accommodations', masthead('Travel & Accommodations', 'blue', 'burgundy')
         + band('lilac', '#1a0f08', '#34120b', 'Getting to Sevilla', entries([(t, x, '') for _, t, x in ARRIVING], [TRAVEL_ICONS[i] for i, _, _ in ARRIVING], ' in-threes ways'))
         + band('cream', '#2d2011', '#491b12', 'Before you book', f'''
      <div class="first-read">{''.join(f'<p>{p}</p>' for p in ENTRY_INTRO)}</div>
      {passports()}
      <p class="small-print">{ENTRY_NOTE}</p>''')
         + band('burgundy', '#e9e1d0', '#d7cfbe', 'Where to stay', f'''
      <div class="first-read">{''.join(f'<p>{p}</p>' for p in WEDDING_HOTEL)}</div>
      {hotels}''')
         + band('blue', '#2d1509', '#491b12', 'Between hotels and venues', f'''
      <div class="first-read">{''.join(f'<p>{p}</p>' for p in GETTING_AROUND)}</div>
      <ul class="entries in-threes">{journeys}</ul>
      <p class="small-print">{JOURNEYS_NOTE}</p>'''), on_top='burgundy')


def flower(radius, steps=120):
    """The logo's flower as points: five circles (centre 242 out, radius 241), one petal pointing up."""
    pts = []
    for k in range(steps):
        turn = 2 * pi * k / steps
        off = (turn + pi / 5) % (2 * pi / 5) - pi / 5
        far = (242 * cos(off) + sqrt(241 ** 2 - (242 * sin(off)) ** 2)) / 483 * radius
        pts.append((far * sin(turn), -far * cos(turn)))
    return pts


def star(reach, inner=.6, soft=.2):
    """A five-pointed star with softened corners, as points of a clip-path; full enough to hold a number."""
    tips = [(sin(pi * k / 5) * (inner if k % 2 else 1) * reach, -cos(pi * k / 5) * (inner if k % 2 else 1) * reach) for k in range(10)]
    pts = []
    for k, (x, y) in enumerate(tips):
        (ax, ay), (bx, by) = [(x + (u - x) * soft, y + (v - y) * soft) for u, v in (tips[k - 1], tips[(k + 1) % 10])]
        pts += [((1 - t) ** 2 * ax + 2 * t * (1 - t) * x + t * t * bx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * y + t * t * by) for t in (0, .25, .5, .75, 1)]
    return ', '.join(f'{50 + x:.1f}% {52 + y:.1f}%' for x, y in pts)


def try_this(place):
    """The dish to order there, for its card on the map."""
    return f' data-order="Try the {plain(place["order"])}"' if place.get('order') else ''


def bloom(venue, where=''):
    """A venue on the map: a small flower that opens to show it from above, and its name."""
    day, key = DAYS[venue['day']], venue['drawing']
    art = (ROOT / 'maps' / f'plan-{key}.svg').read_text().strip()
    _, _, size, _ = map(float, re.search(r'viewBox="([^"]+)"', art)[1].split())
    lines = re.sub(r'^<svg[^>]*>|</svg>$', '', art)
    petals = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in flower(size / 2)) + 'z'
    edge = ', '.join(f'{50 + x:.1f}% {50 + y:.1f}%' for x, y in flower(50))
    half = size / 2
    return f'''
        <div class="spot spot--{key}" style="{where}">
          <button type="button" aria-expanded="false" aria-label="{plain(venue['name'])} from above" style="clip-path: polygon({edge})">
            <svg viewBox="{-half} {-half} {size} {size}" aria-hidden="true">
              <defs><clipPath id="petals-{key}"><path d="{petals}"/></clipPath>
              <radialGradient id="haze-{key}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{half}"><stop offset="0"/><stop offset=".5"/><stop offset="1"/></radialGradient></defs>
              <path class="petals" d="{petals}"/>
              <g class="plan" clip-path="url(#petals-{key})">{lines}</g>
              <path class="haze" fill="url(#haze-{key})" d="{petals}"/>
              <path class="rim" d="{petals}"/>
            </svg>
          </button>
          <a class="spot-name" href="{day['slug']}.html"><b>{esc(venue['name'])}</b><span>{day['name']}</span></a>
        </div>'''


# One drawing for each of the map's layers; the venues' own mark is the flower
LAYER_ICONS = {
    'hotels': '<path d="M8 36V13M8 29H40V36M40 29V25a5 5 0 0 0-5-5H21v9"/><circle cx="14.500" cy="22" r="3.200"/>',
    'restaurants': '<path d="M12.500 8v9.500a5 5 0 0 0 10 0V8M17.500 8V40M31 40V8q6.500 4 6.500 13v6H31"/>',
    'cafes': '<path d="M10 20H33V28a9 9 0 0 1-9 9H19a9 9 0 0 1-9-9zM33 22.500h2.500a4 4 0 0 1 0 8H33M17.500 8q-3 3.200 0 6.400M25.500 8q-3 3.200 0 6.400"/>',
    'sights': '<path d="M8 39H40M12 39V22a12 12 0 0 1 24 0V39M18.500 39V27.500a5.500 5.500 0 1 1 11 0V39"/>',
    'shops': '<path d="M12 18H36L38 40H10zM18 23V14a6 6 0 0 1 12 0v9"/>',
}


def map_places():
    """Every layer's places. The sights' words come from "See & Do" in GUIDE."""
    see = {name: (note, search, *link) for name, note, search, *link in dict(GUIDE)['See & Do']}
    if set(see) != set(MAP_SIGHTS):
        raise SystemExit(f'"See & Do" in GUIDE and MAP_SIGHTS in content.py must list the same places. Differences: {sorted(set(see) ^ set(MAP_SIGHTS))}')
    return dict(MAP_PLACES, sights=[dict(name=n, note=see[n][0], maps=see[n][1], link=see[n][2:], at=at) for n, at in MAP_SIGHTS.items()])


def city_map():
    def mark(layer):
        return f'<i><svg viewBox="0 0 48 48" aria-hidden="true">{LAYER_ICONS[layer]}</svg></i>' if layer in LAYER_ICONS else '<i></i>'

    def put(at):
        x, y = city.place(*at)
        return f'left: {x:.2f}%; top: {y:.2f}%'
    spots = ''.join(bloom(v, put(v['at'])) for v in MAP_VENUES)
    names = ''.join(f'<span class="quarter quarter--{n.split()[0].lower()}" style="{put(at)}">{esc(n)}</span>' for n, at in MAP_QUARTERS)
    places, key, pins = map_places(), '', ''
    for layer, label, on in MAP_LAYERS:
        if layer != 'venues' and not places[layer]:
            continue
        ours = '<em><i class="dot"></i>our wedding hotel</em>' if any(p.get('ours') for p in places.get(layer, [])) else ''
        key += (f'<button type="button" class="layer" data-layer="{layer}" aria-pressed="{str(on).lower()}">{mark(layer)}'
                f'<span>{esc(label)}{ours}</span></button>')
        for p in places.get(layer, []):
            more = ''.join(f' data-link="{url}" data-link-label="{plain(label)}"' for label, url in p.get('link', ()))
            look = 'pin' + (' ours' if p.get('ours') else '') + ('' if on else ' off')
            pins += (f'<button type="button" class="{look}" data-layer="{layer}" style="{put(p["at"])}" aria-label="{plain(p["name"])}" '
                     f'data-note="{plain(p["note"])}" data-map="{maps(p["maps"], p.get("place", ""))}"{try_this(p)}{more}>{mark(layer)}</button>')
    switches, ways, stops, cards = map(''.join, zip(*map(walking_route, ROUTES)))
    petals = ', '.join(f'{50 + x:.1f}% {50 + y:.1f}%' for x, y in flower(50, 60))
    (lat, lon), (clat, clon) = MAP_FAR['at'], (37.3885, -5.9925)
    bearing = degrees(atan2((lon - clon) * cos(radians(lat)), lat - clat))
    return f'''
    <div class="map-wrap" style="--petals: polygon({petals}); --star: polygon({star(56)})">
    <div class="layers" role="group" aria-label="Show on the map">
      <button type="button" class="key-toggle" aria-controls="map-key"><span>Choose what to see</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9.500L12 15.500L18 9.500"/></svg></button>
      <div class="key" id="map-key">{key}
        <button type="button" class="key-title" aria-expanded="false" aria-controls="map-walks">Walking routes<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9.500L12 15.500L18 9.500"/></svg></button>
        <div class="key-walks" id="map-walks" hidden>{switches}<em><i class="star"></i>our favourite stop</em></div>
      </div>
    </div>
    <section class="map" aria-label="Map of Sevilla" style="--km-wide: {city.KM_WIDE:.3f}; --shape: {city.WIDTH:.0f} / {city.HEIGHT:.0f}">
      <div class="map-city">
        <div class="map-ground"><img src="maps/sevilla.svg" alt="">
        <svg class="river-name" viewBox="0 0 {city.WIDTH:.0f} {city.HEIGHT:.0f}" aria-hidden="true">
          <path id="river-line" d="M512 640C515 560 560 520 620 450S760 260 805 195 890 60 925 -20"/>
          <text dy="8"><textPath href="#river-line" startOffset="28%">Río Guadalquivir</textPath></text>
        </svg></div>{names}<svg class="walks" viewBox="0 0 {city.WIDTH:.0f} {city.HEIGHT:.0f}" aria-hidden="true">{ways}</svg>{spots}{pins}{stops}
      </div>
      <div class="map-far">
        <svg class="bubble" viewBox="-150 -150 300 300" aria-hidden="true">
          <clipPath id="far-rim"><circle r="99"/></clipPath>
          <circle r="100"/><path class="roads" clip-path="url(#far-rim)" d="{city.around(lat, lon, 1.5)}"/>
          <g transform="rotate({bearing:.0f})"><path class="arrow" d="M0 -108V-142M-8 -133L0 -142.500 8 -133"/></g>
        </svg>{bloom(MAP_FAR)}
      </div>
      <div class="place" hidden><b></b><span></span><em></em><a target="_blank" rel="noopener">Open in Google Maps</a><a target="_blank" rel="noopener"></a></div>
      <div class="zoom"><button type="button" data-zoom="in" aria-label="Zoom in"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V19M5 12H19"/></svg></button><button type="button" data-zoom="out" aria-label="Zoom out"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12H19"/></svg></button></div>
    </section>{cards}
    </div>
    <p class="map-credit">Map data © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors</p>'''


WALK_ICON = '<path d="M17 38C38 40 10 23 24 23S35 25 35 20" stroke-width="3.6" stroke-dasharray="0.1 6.4"/><circle cx="11" cy="38" r="3.2" fill="currentColor"/><path d="M35 19C28 11 29 5 35 5S42 11 35 19Z"/>'


def walking_route(route):
    """One of the Guide's walks: its switch in the map's key, its way and street names on the map, its numbered stops, and its card."""
    stops = [[p for p in MAP_PLACES[layer] if p['name'] == name][which[0] if which else 0] for layer, name, *which in route['stops']]
    legs, lengths = routes.walk([p['at'] for p in stops])
    minutes = round(sum(lengths) / routes.PACE)
    minutes = minutes if minutes < 10 else 5 * round(minutes / 5)
    per = city.PER_KM / 1000
    way = [p for k, points in enumerate(legs) for p in points[1 if k else 0:]]
    on_map = lambda x, y: (x * per, city.HEIGHT - y * per)
    line = 'M' + 'L'.join('{:.1f} {:.1f}'.format(*on_map(*p)) for p in way)
    xs, ys = zip(*way)
    size = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.36
    (left, top), (right, bottom) = on_map(min(xs), max(ys)), on_map(max(xs), min(ys))
    box = f'{left / city.WIDTH:.4f} {top / city.HEIGHT:.4f} {right / city.WIDTH:.4f} {bottom / city.HEIGHT:.4f}'

    pins = [list(routes.metres(*p['at'])) for p in stops]
    apart = size * 0.075
    for _ in range(60):                                # neighbours that would overlap step aside
        for a in range(len(pins)):
            for b in range(a):
                dx, dy = pins[a][0] - pins[b][0], pins[a][1] - pins[b][1]
                gap = hypot(dx, dy) or 1
                if gap < apart:
                    for pin, s in ((pins[a], 1), (pins[b], -1)):
                        pin[0] += s * dx / gap * (apart - gap) / 2
                        pin[1] += s * dy / gap * (apart - gap) / 2
    key = route['layer']
    look = lambda p: 'step loved' if p['name'] in route['favourites'] else 'step'
    marks = ''
    for k, (p, pin) in enumerate(zip(stops, pins), 1):
        x, y = on_map(*pin)
        marks += (f'<button type="button" class="pin stop off" data-walk="{key}" style="left: {x / city.WIDTH * 100:.3f}%; top: {y / city.HEIGHT * 100:.3f}%" '
                  f'aria-label="{plain(p["name"])}" data-note="{plain(p["note"])}" data-map="{maps(p["maps"], p.get("place", ""))}"{try_this(p)}><span class="{look(p)}">{k}</span></button>')
    names = ''.join(
        f'<text{" class=on-walk" if walked else ""} data-at="{";".join("{:.1f} {:.1f} {:.0f}".format(*on_map(x, y), angle) for x, y, angle in places)}">{esc(name)}</text>'
        for name, walked, places in routes.street_labels(way, size))
    drawing = (f'<g class="walk-way" data-walk="{key}" data-box="{box}"><mask id="way-{key}" maskUnits="userSpaceOnUse" x="{left - 20:.0f}" y="{top - 20:.0f}" '
               f'width="{right - left + 40:.0f}" height="{bottom - top + 40:.0f}"><path class="uncover" pathLength="1" d="{line}"/></mask>'
               f'<g mask="url(#way-{key})"><path class="shade" d="{line}"/><path class="way" d="{line}"/></g><g class="street-names">{names}</g></g>')
    switch = (f'<button type="button" class="layer walk" data-walk="{key}" aria-pressed="false" aria-controls="walk-{key}"><i><svg viewBox="0 0 48 48" aria-hidden="true">{WALK_ICON}</svg></i>'
              f'<span>{esc(route["title"])}</span></button>')

    items = ''.join(f'<li><i class="{look(p)}">{k}</i><div><a href="{maps(p["maps"], p.get("place", ""))}" target="_blank" rel="noopener">{esc(p["name"])}</a>'
                    f'<span>{esc(p["note"])}</span>{f"<em>Try the {esc(p["order"])}</em>" if p.get("order") else ""}</div></li>' for k, p in enumerate(stops, 1))
    search = [quote(p['maps']) for p in stops]
    exact = [p['place'] for p in stops]
    directions = (f'https://www.google.com/maps/dir/?api=1&amp;travelmode=walking&amp;origin={search[0]}&amp;origin_place_id={exact[0]}'
                  f'&amp;destination={search[-1]}&amp;destination_place_id={exact[-1]}'
                  f'&amp;waypoints={"%7C".join(search[1:-1])}&amp;waypoint_place_ids={"%7C".join(exact[1:-1])}')
    card = f'''
      <section class="walk-card" id="walk-{key}" data-walk="{key}" aria-label="{plain(route['title'])}" hidden>
        <button type="button" class="walk-close" aria-label="Close this walk"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6L18 18M18 6L6 18"/></svg></button>
        <h2>{esc(route['title'])}</h2>
        <p class="walk-time">About {minutes} minutes on foot, plus {route['extra']}</p>
        <p>{route['words']}</p>
        <ol class="steps">{items}</ol>
        <a class="button solid" href="{directions}" target="_blank" rel="noopener">Open in Google Maps</a>
      </section>'''
    return switch, drawing, marks, card


def tapas():
    """The table under "Taste": a checked cloth, a candle and a plate for every dish, which tells guests about itself."""
    spots = json.loads((ROOT / 'venues' / 'tapas' / 'table.json').read_text())

    def at(thing):
        return ' '.join(f'--{a}{b}: {v}{"" if a == "z" else "%"};' for b, places in ((1, spots['wide']), (2, spots['tall'])) for a, v in zip('xywz', places[thing]))

    def picture(name):
        size = re.search(r'viewBox="\S+ \S+ (\S+) (\S+)"', (ROOT / 'venues' / 'tapas' / f'{name}.svg').read_text())
        return f'<img src="{asset(f"venues/tapas/{name}.svg")}" width="{size[1]}" height="{size[2]}" alt="">'
    dishes = ''.join(f'<li class="on-table dish" style="{at(key)}"><button type="button" aria-expanded="false" aria-controls="dish-{key}" aria-label="{plain(name)}">{picture(key)}</button>'
                     f'<div class="place" id="dish-{key}" hidden><b>{esc(name)}</b><span>{esc(words)}</span></div></li>' for name, words, key in TAPAS)
    name, words = DRINK
    for k in (1, 2):   # both glasses are the same drink, so the keyboard and screen readers get only the first
        dishes += (f'<li class="on-table dish" style="{at(f"glass-{k}")}"{" aria-hidden=true" if k > 1 else ""}><button type="button" aria-expanded="false" aria-controls="drink-{k}" aria-label="{name}"{" tabindex=-1" if k > 1 else ""}>'
                   f'{picture("glass")}</button><div class="place" id="drink-{k}" hidden><b>{name}</b><span>{words}</span></div></li>')
    flame = (ROOT / 'venues' / 'tapas' / 'flame.svg').read_text().strip()
    return f'''<h2>Taste</h2>
      <p class="table-hint">{TASTE_INTRO}</p>
      <div class="table">
        <picture><source media="(max-width: 560px)" srcset="{asset('venues/tapas/cloth-tall.svg')}">{picture('cloth')}</picture>
        <div class="on-table" style="{at('candle')}" aria-hidden="true">{picture('candle')}</div><div class="on-table" style="{at('flame')}" aria-hidden="true">{flame}</div>
        <ul>{dishes}</ul>
      </div>'''


def guide():
    parts = ''
    for heading, places in GUIDE:
        parts += f'<h2>{heading}</h2><div class="sights">' + entries([
            (t, x, ''.join(f'<a href="{url}" target="_blank" rel="noopener">{label}</a>' for label, url in [*([('Map', maps(q))] if q else []), *link]))
            for t, x, q, *link in places],
            [small_drawing('guide/' + GUIDE_DRAWINGS[t]) for t, *_ in places] if all(t in GUIDE_DRAWINGS for t, *_ in places) else None) + '</div>'
    page('guide', 'Explore Sevilla', masthead('Explore Sevilla', 'olive', 'cream', SEVILLA_HISTORY, SEVILLA_INVITATION) + city_map() + f'''
    <div class="body wrap">{parts}{tapas()}</div>''')


def story():
    """A map of the world, then the two drawings, with a red thread that site.js runs down the page to the ring."""
    dice = Random(8)

    def twinkle(x, y, r):
        at = lambda q, a: f'{x + q * cos(a):.1f} {y + q * sin(a):.1f}'
        d = ''.join(f'{"L" if k else "M"}{at(r * (1 if k % 2 else .7), k * pi / 2)}Q{at(r * .15, (k + .5) * pi / 2)} {at(r * (.7 if k % 2 else 1), (k + 1) * pi / 2)}'
                    for k in range(4)) + 'Z'
        return f'<path class="twinkle" style="animation-duration:{dice.uniform(2.6, 5.2):.1f}s;animation-delay:-{dice.uniform(0, 5):.1f}s" d="{d}"/>'
    stars = ''.join(twinkle(*s) for s in ((90, 300, 8), (220, 120, 6), (330, 440, 10), (470, 200, 7), (550, 500, 6), (660, 80, 8),
                                          (720, 500, 8), (860, 400, 7), (600, 340, 6), (920, 140, 6), (160, 40, 5)))
    world = (ROOT / 'tools' / 'site' / 'world.html').read_text().split('-->', 1)[1].strip().replace('{logo}', asset('logo.svg'))

    def drawing(c):
        w, h = c['size']
        return f'<img class="art" id="{c["key"]}" src="{asset(f"story/{c['art']}.webp")}" width="{w}" height="{h}" alt="{plain(c["alt"])}">'

    def words(c):
        return f'<div class="say"><h2>{c["title"]}</h2><p class="theme">{c["place"]}</p>{"".join(f"<p>{p}</p>" for p in c["text"])}</div>'
    met, asked = STORY
    page('story', 'Our Story', f'''    <div class="tale">
      <svg class="red-thread" aria-hidden="true"><path/><g class="gem"><path d="M0-15V-9M-8-12.5l3 5M8-12.5l-3 5"/></g></svg>
      <section class="met">
        <h1>Our Story</h1>
        {world}
        <svg class="stars" viewBox="0 0 1000 750" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{stars}</svg>
        {drawing(met)}
        {words(met)}
      </section>
      <section class="asked">
        {drawing(asked)}
        <div class="mist"></div>
        {words(asked)}
      </section>
    </div>''', on_top='burgundy')


def photos():
    """One screenful at a time, each sliding over the last: see .show in site.css."""
    def shot(name, keep, sizes, first=False):
        src = f'photos/engagement/{name}'
        wide, tall = webp_size(ROOT / f'{src}.webp')
        return (f'<figure><img src="{src}.webp" srcset="{src}-900.webp 900w, {src}-1200.webp 1200w, {src}.webp {wide}w" sizes="{sizes}" width="{wide}" height="{tall}" '
                f'style="object-position: {keep}" alt="Caro and Suri, engagement photo" {'fetchpriority="high"' if first else 'fetchpriority="low"'}></figure>')
    (opening,), *sets, (last,) = ENGAGEMENT
    phone = '(max-aspect-ratio: 1/1) and (max-width: 600px) 400px, (max-aspect-ratio: 1/1) max(100vw, 67vh)'   # 1200 pixels are plenty on a phone
    third = phone + ', max(34vw, 67vh)'
    page('photos', 'Engagement Photos', f'''    <div class="show">
      <header class="opening">{shot(*opening, phone + ', max(100vw, 67vh)', True)}<div><h1>Engagement Photos</h1><p class="small-caps">Taipei, 2026</p></div></header>
      {''.join(f'<section class="set">{"".join(shot(*s, third) for s in shots)}</section>' for shots in sets)}
      <section class="set last">{shot(*last, phone + ', 54vh')}<p class="small-caps">Photographs by Ray Photography</p></section>
    </div>''')


def webp_size(path):
    """Width and height, so that the page keeps its shape while the pictures load."""
    head = path.read_bytes()[:30]
    if head[12:16] == b'VP8X':
        return tuple(int.from_bytes(head[k:k + 3], 'little') + 1 for k in (24, 27))
    return tuple(int.from_bytes(head[k:k + 2], 'little') & 0x3fff for k in (26, 28))


def faq():
    items = ''.join(f'<section><h2>{group}</h2>' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in asked if a) + '</section>'
                    for group, asked in FAQ)
    page('faq', 'FAQ', masthead('Q&A for the Confused', 'lilac', 'cream') + f'''
    <div class="body wrap faq">{items}
      <figure class="warning">{event_photo(*FAQ_PHOTO[:2])}<div class="ralph"><img src="{asset('photos/engagement/ralph-peeking.webp')}" alt="Ralph the dog, looking at you over Suri’s shoulder" width="420" height="372"></div><figcaption>{FAQ_PHOTO[2]}</figcaption></figure></div>''')


MAX_PARTY = 6   # including the person replying; tools/rsvp/Code.gs has the same limit


def rsvp():
    """One block of questions per guest, cloned from the template by site.js as the party grows."""
    courses = ''.join(
        f'<fieldset class="course"><legend>{course.capitalize()}</legend>' + ''.join(
            f'<label class="choice"><input type="radio" data-field="{course}" value="{escape(name)}" required> {icon(FOOD[art])}<span>{escape(name)}</span></label>'
            for name, art in choices) + '</fieldset>' for course, choices in DINNER.items())
    sizes = '<option value="1">Just me</option>' + ''.join(f'<option value="{n}">{n} people, including me</option>' for n in range(2, MAX_PARTY + 1))
    page('rsvp', 'RSVP', masthead('RSVP', 'brown', 'cream') + f'''
    <div class="body wrap">
      <p class="lede">Please kindly reply by <span class="whole">{RSVP_BY}.</span></p>
      <form class="rsvp-form" data-endpoint="{RSVP_ENDPOINT or ''}">
        <label>Your email<input type="email" name="email" autocomplete="email" maxlength="200" required></label>
        <label>Who are you replying for?<select name="size">{sizes}</select></label>
        <div class="guests"></div>
        <fieldset class="song" hidden disabled><label>A song that will get you dancing<input name="song" maxlength="200"></label></fieldset>
        <label class="passcode">Passcode<input name="passcode" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="60" required></label>
        <div class="form-problem" role="alert"></div>
        <button class="button" type="submit">Send RSVP</button>
        <p class="form-note" role="status"></p>
      </form>
      <div class="thanks" tabindex="-1" hidden></div>
      <template id="guest">
        <fieldset class="guest">
          <legend></legend>
          <label>Full name<input data-field="name" maxlength="120" required></label>
          <fieldset><legend>Will <span class="who"></span> be joining us?</legend>
            <label class="choice"><input type="radio" data-field="attending" value="yes" required> <span><span class="says">I will</span> be there to celebrate</span></label>
            <label class="choice"><input type="radio" data-field="attending" value="no"> <span><span class="says">I will</span> be toasting you from afar</span></label></fieldset>
          <fieldset data-when="attending" hidden disabled><legend>Dinner at Saturday’s Andalusian Reception</legend>
            <label class="choice child"><input type="checkbox" data-field="child" value="{CHILDREN}"> <span>This guest is a child and would like the children’s menu</span></label>
            <fieldset class="courses">{courses}</fieldset></fieldset>
          <fieldset data-when="attending" hidden disabled><label>Dietary requirements or allergies<textarea data-field="dietary" rows="2" maxlength="500"></textarea></label></fieldset>
        </fieldset>
      </template>
    </div>''', body_class='rsvp-page')


for build in (home, schedule, day_pages, outfits, travel, guide, story, photos, faq, rsvp):
    build()
