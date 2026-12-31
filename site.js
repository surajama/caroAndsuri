// Shared by every page of the wedding website (after invite-art.js).

// Remember that this guest has been through the invitation, so next time index.html sends them straight
// to the home page. This stays in their own browser; nothing is sent anywhere.
try { localStorage.setItem('caro-suri-visited', '1'); } catch (e) { /* storage blocked: the opening simply plays again */ }

document.documentElement.style.setProperty('--grain', GRAIN);
document.documentElement.style.setProperty('--dark-grain', DARK_GRAIN);

// ---- Titles: even out the spacing around S (see letterfit in invite-art.js) ----
for (const title of document.querySelectorAll('h1, h2:not(.event-title h2), .other-days a, .quarter, .spot-name b')) {
  const fitted = letterfit(title.textContent, !title.matches('.quarter, .spot-name b'));
  if (title.querySelector(':not(.amp)') || !fitted.includes('<span')) continue;
  if (title.matches('h1, h2, a')) title.setAttribute('aria-label', title.textContent);   // read out as one word
  title.innerHTML = (title.matches('.hero h1') ? STAR_IN_C : '') + fitted;
}

// ---- Artwork: <div class="cut" data-window="flower" data-photo="glass"> ----
const PHOTOS = {
  glass: { src: 'stained-glass-wall.webp', aspect: 1125 / 2000, fx: 0.4999, fy: 0.4631, spread: 3.04 },  // data-zoom = 8 tiles' width; the wall is 24 wide
  ceiling: { src: 'ceiling.jpg', aspect: 4032 / 3024, fx: 1468 / 3024, fy: 1992 / 4032 },
};
// Friday's panel, behind the title, takes the window's shape, as on the invitation's Mehendi page.
for (const title of document.querySelectorAll('.event--mehendi h2')) {
  title.insertAdjacentHTML('beforeend', '<svg class="panel" aria-hidden="true"><path/></svg>');
  title.classList.add('panelled');
  const panel = title.lastElementChild.firstElementChild;
  new ResizeObserver(() => panel.setAttribute('d', framePanel(title.offsetWidth / 2, title.offsetHeight / 2, title.offsetWidth - 2, title.offsetHeight - 2, 5))).observe(title);
}
for (const cut of document.querySelectorAll('[data-window]')) {
  const { src, aspect, fx, fy, spread = 1 } = PHOTOS[cut.dataset.photo || 'glass'];
  cut.innerHTML = photoWindow(cut.dataset.window, src, Number(cut.dataset.zoom || 900) * spread, aspect, fx, fy);
}

// Close something open when the page is pressed elsewhere. If that press is on a link or button, wait for the whole
// press: iPhones ignore a tap when the screen changes under the finger before it is over.
function closeOutside(close) {
  document.addEventListener('pointerdown', (e) => { if (!e.target.closest('a, button')) close(e.target); });
  document.addEventListener('click', (e) => close(e.target));
}

// ---- The logo menu ----
// Pressing the logo opens it, and it stays open until the next press, a press elsewhere, or Escape.
const menu = document.querySelector('.logo-menu');
const button = menu.querySelector('.logo-button');
function setMenu(open) {
  menu.classList.toggle('open', open);
  menu.querySelector('.menu-panel').inert = !open;   // while closed, its links can't be pressed, tabbed to or read out
  button.setAttribute('aria-expanded', open);
}
const isOpen = () => menu.classList.contains('open');
button.addEventListener('click', () => setMenu(!isOpen()));
closeOutside((target) => { if (isOpen() && !menu.contains(target)) setMenu(false); });
menu.addEventListener('focusout', (e) => { if (e.relatedTarget && !menu.contains(e.relatedTarget)) setMenu(false); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && isOpen()) { setMenu(false); button.focus(); } });

// ---- The "i" beside a dress code ----
// A mouse opens the note by resting on it; a press or tap keeps it open until the next press, a press elsewhere, or Escape.
for (const more of document.querySelectorAll('.more')) {
  const info = more.querySelector('button'), note = more.querySelector('.note');
  let kept = false, leaving;
  const showNote = (open) => {
    clearTimeout(leaving);
    note.hidden = !open;
    info.setAttribute('aria-expanded', open);
    if (!open) { kept = false; return; }
    note.style.setProperty('--shift', '0px');   // then nudge it back onto a narrow screen
    const { left, right } = note.getBoundingClientRect(), edge = 16, room = document.documentElement.clientWidth;
    note.style.setProperty('--shift', `${Math.max(edge - left, Math.min(0, room - edge - right))}px`);
  };
  more.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') showNote(true); });
  more.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && !kept) leaving = setTimeout(showNote, 350, false); });   // time to reach the note
  info.addEventListener('click', () => { const open = !kept; showNote(open); kept = open; });
  closeOutside((target) => { if (!note.hidden && !more.contains(target)) showNote(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !note.hidden) showNote(false); });
}

// ---- The table of tapas ----
// A plate rises and says what is on it when a mouse rests on it, or with a tap or the keyboard; one at a time.
for (const table of document.querySelectorAll('.table')) {
  const dishes = [...table.querySelectorAll('.dish')];
  let leaving, kept = null;
  const serve = (dish) => {
    clearTimeout(leaving);
    if (dish !== kept) kept = null;
    for (const each of dishes) {
      const card = each.querySelector('.place');
      card.hidden = each !== dish;
      each.querySelector('button').setAttribute('aria-expanded', each === dish);
      if (each !== dish) continue;
      card.style.setProperty('--shift', '0px');   // then nudge it back onto a narrow screen
      const { left, right } = card.getBoundingClientRect(), edge = 14, room = document.documentElement.clientWidth;
      card.style.setProperty('--shift', `${Math.max(edge - left, Math.min(0, room - edge - right))}px`);
    }
  };
  for (const dish of dishes) {
    const plate = dish.querySelector('button');
    dish.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') serve(dish); });
    dish.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && !kept) leaving = setTimeout(serve, 200, null); });
    plate.addEventListener('click', () => { const open = kept !== dish; serve(open ? dish : null); kept = open ? dish : null; });
    plate.addEventListener('focus', () => { if (plate.matches(':focus-visible')) serve(dish); });
    plate.addEventListener('blur', () => { if (!kept) serve(null); });
  }
  closeOutside((target) => { if (!target.closest('.dish')) serve(null); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') serve(null); });
}

// ---- RSVP form ----
// One block of questions per guest. The Saturday dinner choices and dietary needs appear once a guest is coming
// (everyone who comes is assumed to join all three days). A hidden block is also disabled, so it is neither
// required nor sent, but it keeps its answers in case the guest changes their mind.
const form = document.querySelector('.rsvp-form');
if (form) {
  const { email, size, song, passcode } = form.elements;
  const guests = form.querySelector('.guests');
  const [note, problem] = [form.querySelector('.form-note'), form.querySelector('.form-problem')];
  const field = (guest, name) => guest.querySelector(`[data-field="${name}"]`);
  const chosen = (guest, name) => guest.querySelector(`[data-field="${name}"]:checked`)?.value;
  const COURSES = ['starter', 'main', 'dessert'];   // Saturday's dinner; also columns in the Google Sheet
  const toggle = (block, on) => { block.hidden = !on; block.disabled = !on; };

  function addGuest() {
    const guest = document.getElementById('guest').content.firstElementChild.cloneNode(true);
    const n = guests.children.length + 1;
    for (const input of guest.querySelectorAll('[data-field]')) input.name = `${input.dataset.field}-${n}`;
    if (n === 1) field(guest, 'name').autocomplete = 'name';
    guests.append(guest);
  }

  function refresh() {
    const party = Number(size.value);
    while (guests.children.length < party) addGuest();
    [...guests.children].forEach((guest, i) => {
      toggle(guest, i < party);
      const name = field(guest, 'name').value.trim();
      guest.querySelector('legend').textContent = i === 0 ? 'About you' : name || `Guest ${i + 1}`;
      guest.querySelector('.who').textContent = i === 0 ? 'you' : name || 'this guest';
      for (const says of guest.querySelectorAll('.says')) says.textContent = i === 0 ? 'I will' : 'Will';
      const coming = chosen(guest, 'attending') === 'yes';
      for (const block of guest.querySelectorAll('[data-when]')) toggle(block, coming);
      guest.querySelector('.child').hidden = i === 0;   // whoever fills in the form is a grown-up
      toggle(guest.querySelector('.courses'), i === 0 || !chosen(guest, 'child'));
    });
    toggle(form.querySelector('.song'), [...guests.children].some((g) => !g.disabled && chosen(g, 'attending') === 'yes'));
  }

  const answers = () => ({
    email: email.value.trim(),
    passcode: passcode.value,
    song: song.matches(':disabled') ? '' : song.value.trim(),
    guests: [...guests.children].filter((g) => !g.disabled).map((g) => {
      const attending = chosen(g, 'attending') === 'yes';
      return {
        name: field(g, 'name').value.trim(), attending,
        ...Object.fromEntries(COURSES.map((course) => [course, (attending && (chosen(g, 'child') || chosen(g, course))) || ''])),
        dietary: attending ? field(g, 'dietary').value.trim() : '',
      };
    }),
  });

  function thank(reply, emailed) {
    const thanks = document.querySelector('.thanks');
    const heading = document.createElement('h2');
    heading.textContent = 'Thank you! We have your reply.';
    const list = document.createElement('ul');
    for (const g of reply.guests) {
      const item = document.createElement('li');
      item.textContent = `${g.name}: ${g.attending ? `coming. On Saturday: ${[...new Set(COURSES.map((course) => g[course].toLowerCase()))].join(', ')}` : 'not coming'}`;
      list.append(item);
    }
    const copy = document.createElement('p');
    copy.textContent = emailed ? `We’ve sent a copy to ${reply.email}. If you don’t see it soon, please check your spam folder.` : '';
    const change = document.createElement('p');
    change.textContent = 'Need to change something? Fill in the form again with the same email address, for everyone in your party, and we’ll use your newest reply.';
    thanks.replaceChildren(heading, list, ...(emailed ? [copy] : []), change);
    form.hidden = true;
    thanks.hidden = false;
    thanks.focus();
  }

  // Why a reply wasn't sent. The first three are the script's own answers (tools/rsvp/Code.gs); the rest are for when it can't be reached.
  const PROBLEMS = {
    passcode: 'That passcode doesn’t match. Please check it and try again.',
    invalid: 'Something in your answers didn’t come through properly. Please check them and try again.',
    server: 'Something went wrong on our side. Please try again in a few minutes. If it keeps happening, let us know.',
    offline: 'You seem to be offline. Please check your connection and try again.',
    unknown: 'We couldn’t confirm that your reply reached us. Please try again in a moment; sending it twice is fine.',
    closed: 'Online RSVPs aren’t open yet. Please check back soon.',
  };
  function fail(why) {
    if (!PROBLEMS[why]) why = 'unknown';
    const [heading, text] = [document.createElement('strong'), document.createElement('p')];
    heading.textContent = why === 'unknown' ? 'Your RSVP may not have been sent' : 'Your RSVP was not sent';
    text.textContent = `${PROBLEMS[why]} Your answers are still here.`;
    problem.innerHTML = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14"/><path d="M16 8.5v9.5M16 23v.1"/></svg>';
    problem.append(heading, text);
    if (why === 'passcode') { passcode.setAttribute('aria-invalid', 'true'); passcode.focus({ preventScroll: true }); }
    problem.scrollIntoView({ block: 'center' });
  }
  function clearProblem() {
    problem.replaceChildren();
    passcode.removeAttribute('aria-invalid');
  }

  passcode.addEventListener('input', () => passcode.removeAttribute('aria-invalid'));
  form.addEventListener('input', refresh);
  form.addEventListener('change', refresh);
  window.addEventListener('pageshow', refresh); // the browser may restore earlier answers after Back
  refresh();

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearProblem();
    if (!form.dataset.endpoint) return fail('closed');
    const send = form.querySelector('[type="submit"]');
    const reply = answers();
    send.disabled = true;
    note.textContent = 'Sending…';
    try {
      // A plain-text body: Google's web app can't answer the extra check browsers make before sending JSON
      const response = await fetch(form.dataset.endpoint, { method: 'POST', body: JSON.stringify(reply), signal: AbortSignal.timeout(60000) });
      const answer = await response.json();
      if (answer.ok === true) thank(reply, answer.emailed);
      else fail(answer.error);
    } catch (err) {   // no connection, no answer within a minute, or an error page from Google instead of an answer
      fail(navigator.onLine ? 'unknown' : 'offline');
    } finally {
      note.textContent = '';
      send.disabled = false;
    }
  });
}

// Everything on the map besides the flowers; `shut(null)` closes an open flower
function explore(map, shut) {
  const pins = [...map.querySelectorAll('.pin')], MAX = 6, wrap = map.closest('.map-wrap'), walks = map.querySelector('.walks');
  const [cityBox, card] = [map.querySelector('.map-city'), map.querySelector('.place')];
  // How far in, and the point of the city (as fractions across and down) at the frame's centre; site.css says where it starts
  let z = 1, [cx, cy] = ['--cx', '--cy'].map((name) => Number(getComputedStyle(map).getPropertyValue(name)));
  let drawn, chosen, closing, running, walk = null;
  let home = [cx, cy];

  function render() {
    map.style.setProperty('--zoom', z);
    const { clientWidth: W, clientHeight: H } = map, w = cityBox.offsetWidth, h = cityBox.offsetHeight;
    const keep = (at, half) => (half > 0.5 ? 0.5 : Math.min(Math.max(at, half), 1 - half));
    cx = keep(cx, W / 2 / w); cy = keep(cy, H / 2 / h);
    map.style.setProperty('--cx', cx); map.style.setProperty('--cy', cy);
    map.classList.toggle('zoomed', z > 1.02); map.classList.toggle('close', z > 2.6);
    map.querySelector('[data-zoom=in]').disabled = z >= MAX - 0.01;
    map.querySelector('[data-zoom=out]').disabled = z <= 1.01;
    map.classList.add('moving');
    clearTimeout(drawn);
    drawn = setTimeout(() => { map.style.setProperty('--drawn', z); map.classList.remove('moving'); nameStreets(); }, 160);   // then the streets are redrawn sharp
    map.style.setProperty('--per', walks.viewBox.baseVal.width / w);
    if (chosen) settle();
  }
  // Zoom to `to`, keeping the point (px, py) of the frame still
  function zoomAt(to, px = map.clientWidth / 2, py = map.clientHeight / 2) {
    to = Math.min(Math.max(to, 1), MAX);
    const w = cityBox.offsetWidth, h = cityBox.offsetHeight, k = to / z, dx = px - map.clientWidth / 2, dy = py - map.clientHeight / 2;
    cx += dx / w * (1 - 1 / k); cy += dy / h * (1 - 1 / k); z = to;
    render();
  }
  function glide(to, px, py) {
    cancelAnimationFrame(running);
    to = Math.min(Math.max(to, 1), MAX);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return zoomAt(to, px, py);
    const from = z, start = performance.now();
    const step = (now) => {
      const t = Math.min(Math.max((now - start) / 340, 0), 1), e = 1 - (1 - t) ** 3;
      zoomAt(from * (to / from) ** e, px, py);
      if (t < 1) running = requestAnimationFrame(step);
    };
    running = requestAnimationFrame(step);
  }
  // Glide until the point (x, y) of the city is at the frame's centre
  function travel(to, x, y) {
    cancelAnimationFrame(running);
    const [z0, x0, y0] = [z, cx, cy], start = performance.now(), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const step = (now) => {
      const t = still ? 1 : Math.min(Math.max((now - start) / 900, 0), 1), e = t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
      z = z0 * (to / z0) ** e;
      const left = Math.abs(to / z0 - 1) < 0.02 ? 1 - e : (1 / z - 1 / to) / (1 / z0 - 1 / to);
      cx = x + (x0 - x) * left; cy = y + (y0 - y) * left;
      render();
      if (t < 1) running = requestAnimationFrame(step);
    };
    running = requestAnimationFrame(step);
  }
  const point = (e) => { const r = map.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };

  // ---- a place's card ----
  function settle() {
    const frame = map.getBoundingClientRect(), at = chosen.getBoundingClientRect();
    const x = at.left + at.width / 2 - frame.left, y = at.top + at.height / 2 - frame.top, w = card.offsetWidth, h = card.offsetHeight;
    if (x < -10 || y < -10 || x > frame.width + 10 || y > frame.height + 10) return choose(null);
    const above = y - h - 26 > 8, key = wrap.querySelector('.layers').getBoundingClientRect(), top = above ? y - h - 24 : y + 24;
    const clear = top < key.bottom - frame.top + 8 && x > key.right - frame.left ? key.right - frame.left + 10 : 10;   // beside the key, not under it
    const left = Math.min(Math.max(x - w / 2, clear), frame.width - w - 10);
    card.style.transform = `translate(${left}px, ${top}px)`;
  }
  function choose(pin) {
    clearTimeout(closing);
    chosen?.classList.remove('on');
    chosen = pin; card.hidden = !pin;
    if (!pin) return;
    pin.classList.add('on');
    const [b, span, em, a, link] = card.children;
    b.replaceChildren(...pin.getAttribute('aria-label').split(/(\d+)/).map((t, i) => (i % 2 ? Object.assign(document.createElement('i'), { textContent: t }) : t)));   // the capitals' 5 looks like an S, so figures wear the text font
    span.textContent = pin.dataset.note; em.textContent = pin.dataset.order ?? '';
    if (pin.dataset.map) a.href = pin.dataset.map; else a.removeAttribute('href');
    if (pin.dataset.link) link.href = pin.dataset.link; else link.removeAttribute('href');
    link.textContent = pin.dataset.linkLabel ?? '';
    settle();
  }
  const later = () => { clearTimeout(closing); closing = setTimeout(choose, 260, null); };
  for (const pin of pins) {
    pin.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && !e.buttons) choose(pin); });
    pin.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') later(); });
    pin.addEventListener('click', () => choose(pin));
    pin.addEventListener('focus', () => {
      if (!pin.matches(':focus-visible')) return;
      const f = map.getBoundingClientRect(), r = pin.getBoundingClientRect();
      if (r.left < f.left || r.right > f.right || r.top < f.top || r.bottom > f.bottom) { cx = parseFloat(pin.style.left) / 100; cy = parseFloat(pin.style.top) / 100; render(); }
      choose(pin);
    });
  }
  card.addEventListener('pointerenter', () => clearTimeout(closing));
  card.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') later(); });
  document.addEventListener('click', (e) => { if (!e.target.closest('.pin, .place, .zoom')) choose(null); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') choose(null); });

  // ---- the key ----
  // It lies on the map. Its heading folds it away; on a phone it starts folded, and folds again once guests choose a walk or turn to the map.
  const legend = wrap.querySelector('.layers'), fold = legend.querySelector('.key-toggle'), narrow = () => map.clientWidth < 700;
  function foldKey(away) { legend.classList.toggle('closed', away); fold.setAttribute('aria-expanded', !away); }
  foldKey(narrow());
  fold.addEventListener('click', () => { foldKey(!legend.classList.contains('closed')); nameStreets(); });
  map.addEventListener('pointerdown', () => { if (narrow()) foldKey(true); });
  const routes = legend.querySelector('.key-title'), list = legend.querySelector('.key-walks');
  routes.addEventListener('click', () => { list.hidden = !list.hidden; routes.setAttribute('aria-expanded', !list.hidden); nameStreets(); });
  // It glows a few times once it is in view, until guests use it
  const beckoner = new IntersectionObserver(([{ isIntersecting }]) => { if (isIntersecting) { legend.classList.add('beckon'); beckoner.disconnect(); } }, { threshold: 0.8 });
  beckoner.observe(legend);
  legend.addEventListener('pointerdown', () => { beckoner.disconnect(); legend.classList.remove('beckon'); });
  legend.addEventListener('animationend', () => legend.classList.remove('beckon'));
  function layer(button) {
    const on = button.getAttribute('aria-pressed') === 'true', name = button.dataset.layer;
    if (name === 'venues') { map.classList.toggle('no-venues', !on); if (!on) shut(null); }
    pins.filter((p) => p.dataset.layer === name).forEach((p, i) => { p.style.transitionDelay = on ? `${i * 35}ms` : ''; p.classList.toggle('off', !on); });
    if (chosen?.dataset.layer === name && !on) choose(null);
  }
  for (const button of wrap.querySelectorAll('.layers [data-layer]')) {
    layer(button);
    button.addEventListener('click', () => { button.setAttribute('aria-pressed', button.getAttribute('aria-pressed') !== 'true'); layer(button); });
  }

  // ---- the walking routes ----
  // One at a time: the map glides to it, its way is shaded in, the street names appear and its card opens
  function showWalk(name) {
    walk = name; shut(null); choose(null);
    if (walk && narrow()) foldKey(true);
    map.classList.toggle('walking', !!walk);
    for (const part of wrap.querySelectorAll('[data-walk]')) {
      const on = part.dataset.walk === walk;
      if (part.matches('.walk')) part.setAttribute('aria-pressed', on);
      else if (part.matches('.walk-card')) part.hidden = !on;
      else if (part.matches('.stop')) part.classList.toggle('off', !on);
      else part.classList.toggle('on', on);
    }
    for (const text of walks.querySelectorAll('.shown')) text.classList.remove('shown');
    if (walk) fitWalk(); else travel(1, ...home);
  }
  function fitWalk() {
    const [x0, y0, x1, y1] = walks.querySelector('.walk-way.on').dataset.box.split(' ').map(Number);
    // the room left between the key and the card
    const frame = map.getBoundingClientRect(), beside = (el) => { const r = el.getBoundingClientRect(); return r.bottom > frame.top + 1 && r.top < frame.bottom - 1 ? r : null; };
    const key = beside(wrap.querySelector('.layers')), card = beside(wrap.querySelector('.walk-card:not([hidden])')), pad = frame.width < 600 ? 44 : 64;
    const over = key && narrow() ? key.bottom - frame.top : 0;          // on a phone the folded key is a small label along the top
    const left = (key && !over ? key.right - frame.left : 0) + pad, right = (card ? card.left - frame.left : frame.width) - pad, top = Math.max(pad, over + 28), bottom = frame.height - (card ? pad : 130);   // on phones, above the zoom buttons
    const w = cityBox.offsetWidth / z, h = cityBox.offsetHeight / z;
    const to = Math.min(Math.max(Math.min((right - left) / ((x1 - x0) * w), (bottom - top) / ((y1 - y0) * h)), 1), MAX);
    travel(to, (x0 + x1) / 2 - ((left + right) / 2 - frame.width / 2) / (w * to), (y0 + y1) / 2 - ((top + bottom) / 2 - frame.height / 2) / (h * to));
  }
  // Each name takes the first of its places with room for it, clear of the way, the stops, the panels and the other names. The walk's own streets
  // choose first and stand beside the shading; the others lie along their street.
  function nameStreets() {
    if (!walk) return;
    const way = walks.querySelector('.walk-way.on'), frame = map.getBoundingClientRect(), per = walks.viewBox.baseVal.width / cityBox.offsetWidth;
    const at = cityBox.getBoundingClientRect(), taken = [], along = [];
    const shade = way.querySelector('.shade'), length = shade.getTotalLength();
    for (let d = 0; d <= length; d += 8 * per) { const p = shade.getPointAtLength(d); along.push([p.x / per, p.y / per]); }
    const blocks = [...wrap.querySelectorAll('.layers, .walk-card:not([hidden]), .zoom, .map:not(.no-venues) .spot button, .map:not(.no-venues) .spot-name')]
      .map((el) => el.getBoundingClientRect()).map((r) => [r.left - at.left, r.top - at.top, r.right - at.left, r.bottom - at.top]);
    for (const pin of map.querySelectorAll('.pin:not(.off)')) {          // measured from their middles, as they may still be growing
      const r = pin.getBoundingClientRect(), x = (r.left + r.right) / 2 - at.left, y = (r.top + r.bottom) / 2 - at.top, half = pin.matches('.ours') ? 20 : pin.querySelector('.loved') ? 20 : pin.matches('.stop') ? 14 : 12;
      blocks.push([x - half, y - half, x + half, y + half]);
    }
    const [l, t] = [frame.left - at.left, frame.top - at.top];
    for (const text of way.querySelectorAll('text')) {
      const own = text.classList.contains('on-walk'), half = text.getComputedTextLength() / per / 2, was = text.dataset.now, room = own ? 3 : 9;
      const options = text.dataset.at.split(';').flatMap((p) => (own ? [`${p} -1`, `${p} 1`] : [`${p} 0`]));
      if (text.classList.contains('shown')) options.sort((a, b) => (b === was) - (a === was));   // stay put if possible
      const found = options.find((option) => {
        const [x, y, angle, side] = option.split(' ').map(Number), a = angle * Math.PI / 180, off = side * 22;
        const dots = [];
        for (let s = -half; ; s = Math.min(s + 9, half)) { dots.push([x / per + s * Math.cos(a) - off * Math.sin(a), y / per + s * Math.sin(a) + off * Math.cos(a)]); if (s >= half) break; }
        const clear = dots.every(([u, v]) => u > l + 10 && v > t + 10 && u < l + frame.width - 10 && v < t + frame.height - 10
          && !blocks.some(([x0, y0, x1, y1]) => u > x0 - room && u < x1 + room && v > y0 - room && v < y1 + room)
          && !along.some(([p, q]) => Math.hypot(u - p, v - q) < (own ? 12 : 14)) && !taken.some(([p, q]) => Math.hypot(u - p, v - q) < 21));
        if (clear) taken.push(...dots);
        return clear;
      });
      if (found) {
        const [x, y, angle, side] = found.split(' ');
        text.setAttribute('transform', `translate(${x} ${y}) rotate(${angle})`);
        text.setAttribute('dy', `${0.31 + side * 1.42}em`);
        text.dataset.now = found;
      }
      text.classList.toggle('shown', !!found);
    }
  }
  for (const button of wrap.querySelectorAll('.walk')) button.addEventListener('click', () => {
    showWalk(button.dataset.walk === walk ? null : button.dataset.walk);
  });
  for (const button of wrap.querySelectorAll('.walk-close')) button.addEventListener('click', () => {
    const toggle = wrap.querySelector('.walk[aria-pressed=true]');
    showWalk(null); toggle?.focus({ preventScroll: true });
  });

  // ---- moving around: drag, pinch, + and -, double-click, or a trackpad pinch ----
  const fingers = new Map();
  let start, dragged = false, spread;
  map.addEventListener('pointerdown', (e) => {
    if (e.button || e.target.closest('.place, .zoom')) return;
    if (!fingers.size) dragged = false;
    fingers.set(e.pointerId, [e.clientX, e.clientY]);
    start = [e.clientX, e.clientY]; spread = null;
    cancelAnimationFrame(running);
  });
  map.addEventListener('pointermove', (e) => {
    const was = fingers.get(e.pointerId);
    if (!was) return;
    if (!dragged && fingers.size === 1 && Math.hypot(e.clientX - start[0], e.clientY - start[1]) < 6) return;
    // Not zoomed in: a finger moving up or down is scrolling the page, so the map stays still
    const scrolls = e.pointerType === 'touch' && z <= 1.02 && fingers.size === 1;
    if (!dragged && scrolls && Math.abs(e.clientY - start[1]) > Math.abs(e.clientX - start[0])) { fingers.delete(e.pointerId); return; }
    if (!dragged) { dragged = true; map.classList.add('dragging'); shut(null); }
    for (const id of fingers.keys()) if (!map.hasPointerCapture(id)) map.setPointerCapture(id);
    fingers.set(e.pointerId, [e.clientX, e.clientY]);
    const n = fingers.size;
    cx -= (e.clientX - was[0]) / n / cityBox.offsetWidth; if (!scrolls) cy -= (e.clientY - was[1]) / n / cityBox.offsetHeight;
    if (n === 2) {
      const [a, b] = [...fingers.values()], now = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (spread) zoomAt(z * now / spread, ...point({ clientX: (a[0] + b[0]) / 2, clientY: (a[1] + b[1]) / 2 }));
      spread = now;
    }
    render();
  });
  const lift = (e) => { fingers.delete(e.pointerId); spread = null; if (!fingers.size) map.classList.remove('dragging'); };
  map.addEventListener('pointerup', lift); map.addEventListener('pointercancel', lift);
  map.addEventListener('click', (e) => { if (dragged && e.detail) { e.stopPropagation(); e.preventDefault(); dragged = false; } }, true);
  map.addEventListener('dblclick', (e) => { if (!e.target.closest('button, a, .place')) glide(z * 1.8, ...point(e)); });
  map.addEventListener('wheel', (e) => { if (!e.ctrlKey) return; e.preventDefault(); shut(null); zoomAt(z * Math.exp(-e.deltaY * 0.012), ...point(e)); }, { passive: false });
  map.querySelector('.zoom').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) glide(b.dataset.zoom === 'in' ? z * 1.7 : z / 1.7); });
  window.addEventListener('resize', render);
  render();
  // On a middling screen the key would cover the westernmost venue, so the map starts a little further over, with room for the walks to unfold
  const west = Math.min(...[...map.querySelectorAll('.map-city .spot')].map((s) => s.getBoundingClientRect().left)), hidden = legend.getBoundingClientRect().right + 130 - west;
  if (!narrow() && hidden > 0) { cx -= hidden / cityBox.offsetWidth; render(); home = [cx, cy]; }
}

// ---- The moon in Friday's drawing rises straight up from behind the roof, beside Taipei 101, as the page is scrolled, and sets again on the way back up ----
for (const moon of document.querySelectorAll('.moon')) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) break; // it is already up
  const art = moon.closest('.venue-art'), halo = moon.querySelector('.halo');
  let now = 0, aim = 0, moving = false;
  const place = (p) => { // 0 behind the roof, 1 high in the sky
    moon.setAttribute('transform', `translate(1024 ${(372 - 394 * p).toFixed(2)})`);
    if (halo) halo.style.opacity = Math.min(1, 0.12 + p * 1.5);
  };
  const step = () => {
    now += (aim - now) * 0.14;
    if (Math.abs(aim - now) < 0.0006) now = aim;
    place(now);
    if (now !== aim) requestAnimationFrame(step); else moving = false;
  };
  const look = () => {
    const { top, height } = art.getBoundingClientRect(), tall = window.innerHeight;
    const from = Math.min(tall - 0.4 * height, top + window.scrollY), to = Math.min(tall * 0.5 - height * 0.35, from - Math.min(tall * 0.24, 150));     // fully up while the whole drawing is still in view
    const t = Math.min(1, Math.max(0, (from - top) / (from - to)));
    aim = t;
    if (!moving && aim !== now) { moving = true; requestAnimationFrame(step); }
  };
  place(0);
  look();
  window.addEventListener('scroll', look, { passive: true });
  window.addEventListener('resize', look);
}

// ---- Kulfi's tail, in Friday's drawing, sways where it hangs over the edge ----
// It bends along its length like a real one: still at the top, the movement running down to the tip.
for (const tail of document.querySelectorAll('.tail')) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) break;
  const { x: left, y: top, width, height } = tail.viewBox.baseVal, long = height - 24, STEPS = 24;
  const middle = left + width * 0.6;
  const parts = [...tail.querySelectorAll('path')].map((path) => [path, path.getAttribute('d').split('M').slice(1).map((line) => {
    const n = line.match(/-?\d*\.?\d+/g).map(Number), spots = [[n[0], n[1]]];     // the first is a place, the rest are steps from it
    for (let k = 2; k < n.length; k += 2) spots.push([spots.at(-1)[0] + n[k], spots.at(-1)[1] + n[k + 1]]);
    return spots;
  })]);
  let running;
  const sway = (now) => {
    const t = now / 1000, bones = [[middle, top + 12, 0]];
    for (let k = 1; k <= STEPS; k++) {
      const s = k / STEPS, turn = s ** 1.5 * (0.3 * Math.sin(t * 1.35 - 1.7 * s) + 0.1 * Math.sin(t * 0.52 + 1)), [x, y] = bones[k - 1];
      bones.push([x - Math.sin(turn) * long / STEPS, y + Math.cos(turn) * long / STEPS, turn]);
    }
    for (const [path, lines] of parts) {
      path.setAttribute('d', lines.map((spots) => 'M' + spots.map(([x, y]) => {
        const at = Math.min(Math.max((y - top - 12) / long, 0), 0.9999) * STEPS, k = Math.floor(at), u = at - k, a = bones[k], b = bones[k + 1], turn = a[2] + (b[2] - a[2]) * u;
        return `${(a[0] + (b[0] - a[0]) * u + (x - middle) * Math.cos(turn)).toFixed(2)} ${(a[1] + (b[1] - a[1]) * u + (x - middle) * Math.sin(turn)).toFixed(2)}`;
      }).join('L') + 'z').join(''));
    }
    running = requestAnimationFrame(sway);
  };
  new IntersectionObserver(([{ isIntersecting }]) => { cancelAnimationFrame(running); if (isIntersecting) running = requestAnimationFrame(sway); }).observe(tail);
}

// ---- The fountain in Saturday's drawing runs while it is on the screen, and starts afresh each time ----
for (const water of document.querySelectorAll('.water')) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) break; // it stays a still drawing of a running fountain
  water.classList.add('dry');
  new IntersectionObserver(([{ isIntersecting, intersectionRatio: seen }]) => {
    if (seen > 0.7) { water.classList.remove('dry'); water.classList.add('runs'); }
    if (!isIntersecting) { water.classList.remove('runs'); water.classList.add('dry'); }
  }, { threshold: [0, 0.75] }).observe(water);
}

// ---- Ralphie's ball in Sunday's drawing rolls in from the edge of the screen (or of its card) when it is scrolled onto ----
for (const ball of document.querySelectorAll('.ball')) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) break; // it is already there
  const away = () => {
    const { left, width } = ball.getBoundingClientRect(), { width: units } = ball.viewBox.baseVal;
    const card = ball.closest('.day-card, .day-row'), edge = card ? ball.closest('.venue-art').getBoundingClientRect().right : window.innerWidth;
    const far = ((edge - left) / width) * units + 4, radius = units / 2 - 2;
    ball.style.setProperty('--from', `${far.toFixed(1)}px`);
    ball.style.setProperty('--turn', `${(far / radius).toFixed(3)}rad`);
    ball.classList.remove('rolls');
    ball.classList.add('away');
  };
  away();
  new IntersectionObserver(([{ isIntersecting }]) => { if (!isIntersecting) away(); }).observe(ball);
  new IntersectionObserver(([{ isIntersecting }]) => {
    if (isIntersecting) { ball.classList.add('rolls'); ball.classList.remove('away'); }
  }, { rootMargin: '0px 0px -8% 0px' }).observe(ball);
}

// ---- Sunday's sky reaches up beside the words: any star that would sit behind a word is put out ----
const sky = document.querySelectorAll(':is(.day-top, .day-row) .twinkle > path, :is(.day-top, .day-row) .twinkle circle');
if (sky.length) {
  const words = document.querySelectorAll('.day-top :is(h1, .theme, .facts li), .day-row header :is(h2, .facts li)');
  const clear = () => {
    const taken = [...words].map((word) => {
      const text = document.createRange();
      text.selectNodeContents(word);
      return text.getBoundingClientRect();
    });
    const lit = [...sky].map((star) => {
      const s = star.getBoundingClientRect();
      return !taken.some((t) => s.right > t.left - 28 && s.left < t.right + 28 && s.bottom > t.top - 10 && s.top < t.bottom + 10);
    });
    sky.forEach((star, i) => {   // a star drawn in two pieces goes out as one
      const pieces = star.matches('path') ? [...star.parentNode.children].map((piece) => lit[[...sky].indexOf(piece)]) : [lit[i]];
      star.style.visibility = pieces.every(Boolean) ? '' : 'hidden';
    });
  };
  clear();
  addEventListener('resize', clear);
  document.fonts.ready.then(clear);
}

// ---- The invitation's prints behind an event, drawn to the size of its section and left out around its title (from invite-art.js) ----
const printBehind = (events, art) => {
  for (const section of document.querySelectorAll(events)) {
    const title = section.querySelector('h2'), svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'print');
    svg.setAttribute('aria-hidden', 'true');
    section.prepend(svg);
    const draw = () => {
      const box = section.getBoundingClientRect(), text = document.createRange(), wide = box.width, high = box.height, small = wide < 761;
      text.selectNodeContents(title);
      const t = text.getBoundingClientRect(), x = t.left - box.left + t.width / 2, y = t.top - box.top + t.height / 2;
      const w = t.width / 2 + (small ? 14 : 22), h = t.height / 2 + (small ? 8 : 16);
      svg.setAttribute('viewBox', `0 0 ${wide} ${high}`);
      const d = section.querySelector('.details').getBoundingClientRect(), gap = small ? 6 : 14;
      const words = { x: d.left - box.left + d.width / 2, y: d.top - box.top + d.height / 2, w: d.width / 2 + gap, h: d.height / 2 + gap };
      svg.innerHTML = art({ wide, high, x, y, w, h, small, words });
    };
    new ResizeObserver(draw).observe(section);
    document.fonts.ready.then(draw);
  }
};
// Saturday's reception: the palace's carved ceiling in fine lines
printBehind('.event--reception', ({ wide, high, x, y, w, h, small }) => ceilingLines({ wide, high, x, y, size: small ? 78 : 116, line: small ? 0.95 : 1.15, free: (pts) => {
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  return !(Math.min(...xs) < x + w && Math.max(...xs) > x - w && Math.min(...ys) < y + h && Math.max(...ys) > y - h);
} }));
// the other two are drawn in the cards' own units, k pixels each: the ceremony's two sprigs with a few crosses and diamonds, and the sangeet's flowers
const scaled = (k, { wide, high, x, y }, keepClear, art) => `<g transform="scale(${k})">${art({ wide: wide / k, high: high / k, x: x / k, y: y / k },
  (px, py, pw, ph) => keepClear.every((box) => Math.abs(px * k - box.x) > box.w + (pw * k) / 2 || Math.abs(py * k - box.y) > box.h + (ph * k) / 2))}</g>`;
printBehind('.event--wedding', (at) => scaled(at.small ? 0.66 : 0.86, at, [at, at.words], (area, clear) => gardenPrint({ ...area, small: at.small, clear })));
printBehind('.event--sangeet', (at) => scaled(at.small ? 0.62 : 0.8, at, [at], (area, clear) =>
  flowerRows({ ...area, ink: SWATCH.burgundy, clear: (x, y) => clear(x, y, FLOWER_ROWS.width, FLOWER_ROWS.height) })));
// The RSVP page has the same flowers all over, a little darker than its brown. This is one repeat of them (.rsvp-page in site.css).
if (document.body.matches('.rsvp-page')) {
  const wide = FLOWER_ROWS.across, high = 2 * FLOWER_ROWS.down;
  const tile = `<svg xmlns="http://www.w3.org/2000/svg" width="${wide * 0.8}" height="${high * 0.8}" viewBox="0 0 ${wide} ${high}">${flowerRows({ wide, high, x: wide / 2, y: high / 2, ink: '#000', clear: () => true })}</svg>`;
  document.body.style.setProperty('--flowers', `url("data:image/svg+xml,${encodeURIComponent(tile)}")`);
}

// ---- Outfit Inspiration: each day's Pinterest board, shown by Pinterest's own display. Without it, the plain link stays ----
const boards = document.querySelectorAll('.board a');
if (boards.length) {
  for (const link of boards) {
    const wide = link.parentNode.clientWidth, across = wide < 480 ? 2 : wide < 760 ? 4 : 6, high = wide < 480 ? 440 : 480;
    link.parentNode.style.minHeight = `${high + 109}px`;   // keep its place, so nothing jumps when the pictures arrive
    Object.assign(link.dataset, { pinDo: 'embedBoard', pinBoardWidth: wide, pinScaleHeight: high, pinScaleWidth: Math.floor((wide - 24) / across) - 4 });
  }
  const pinterest = document.createElement('script');
  pinterest.src = 'https://assets.pinterest.com/js/pinit.js';
  pinterest.addEventListener('error', () => { for (const link of boards) link.parentNode.style.minHeight = ''; });
  document.body.append(pinterest);
  if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();   // "Outfit Inspiration" on a day's page leads to that day
}

// ---- FAQ: Ralph rises from behind Suri's shoulder each time the photo comes into view ----
const ralph = document.querySelector('.ralph');
if (ralph && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  ralph.classList.add('down');
  new IntersectionObserver((news) => {
    const seen = news.at(-1);
    if (seen.intersectionRatio > 0.95) ralph.classList.add('up');
    else if (!seen.isIntersecting) ralph.classList.remove('up');
  }, { threshold: [0, 0.96] }).observe(ralph);
}

// ---- Travel: a flag shows what its passport holders need, one at a time ----
const flags = document.querySelectorAll('.passports button');
for (const flag of flags) {
  flag.addEventListener('click', () => {
    const open = flag.getAttribute('aria-expanded') === 'false';
    for (const each of flags) {
      each.setAttribute('aria-expanded', open && each === flag);
      document.getElementById(each.getAttribute('aria-controls')).hidden = !(open && each === flag);
    }
  });
}

// ---- The Guide's map ----
// A venue's flower opens when a mouse rests on the flower itself (not its name), or with a tap or the keyboard.
// A place's pin shows its card the same way. The key switches layers on and off, and the map zooms and drags.
for (const map of document.querySelectorAll('.map')) {
  const spots = [...map.querySelectorAll('.spot')];
  let opening, closing;

  // Slide an opening flower just far enough for the whole of it, and its name, to fit on the map
  const fit = (spot) => {
    const frame = map.getBoundingClientRect();
    const at = spot.getBoundingClientRect();
    const half = spot.querySelector('button').offsetWidth / 2;
    const name = spot.querySelector('.spot-name').offsetHeight;
    const into = (from, low, high) => (low > high ? (low + high) / 2 : Math.min(Math.max(from, low), high)) - from;
    spot.style.setProperty('--dx', `${into(at.left, frame.left + half + 8, frame.right - half - 8)}px`);
    spot.style.setProperty('--dy', `${into(at.top, frame.top + half + 8, frame.bottom - half * 0.9 - name - 14)}px`);
  };
  const show = (chosen) => {
    clearTimeout(opening);
    clearTimeout(closing);
    if (chosen) fit(chosen);
    for (const spot of spots) {
      spot.classList.toggle('open', spot === chosen);
      spot.querySelector('button').setAttribute('aria-expanded', spot === chosen);
    }
    map.classList.toggle('has-open', !!chosen);
    map.classList.toggle('near-open', !!chosen && !chosen.closest('.map-far'));
  };

  for (const spot of spots) {
    const button = spot.querySelector('button');
    let wasOpen = false;
    // A short wait, so a mouse just passing over a flower doesn't set it off
    // and only where the flower stands when closed, so one that slides past the mouse on its way back stays closed
    let waiting = false;
    const wake = (e) => {
      if (e.pointerType !== 'mouse' || waiting || spot.classList.contains('open')) return;
      const { left, top } = spot.getBoundingClientRect();
      if (Math.hypot(e.clientX - left, e.clientY - top) > button.offsetWidth * getComputedStyle(spot).getPropertyValue('--rest') * 0.53) return;
      clearTimeout(opening);
      waiting = true;
      opening = setTimeout(() => { waiting = false; show(spot); }, 120);
    };
    button.addEventListener('pointerenter', wake);
    button.addEventListener('pointermove', wake);
    button.addEventListener('pointerleave', () => { if (waiting) clearTimeout(opening); waiting = false; });
    spot.addEventListener('pointerenter', () => { if (spot.classList.contains('open')) clearTimeout(closing); });
    spot.addEventListener('pointerleave', (e) => {
      if (e.pointerType === 'mouse' && spot.classList.contains('open')) { clearTimeout(closing); closing = setTimeout(show, 220); }
    });
    button.addEventListener('pointerdown', (e) => { wasOpen = e.pointerType !== 'mouse' && spot.classList.contains('open'); });
    button.addEventListener('click', (e) => {
      if (!e.detail) wasOpen = spot.classList.contains('open'); // pressed with the keyboard
      show(wasOpen ? null : spot);
    });
    spot.addEventListener('focusout', (e) => { if (e.relatedTarget && !spot.contains(e.relatedTarget)) show(null); });
  }
  closeOutside((target) => { if (!target.closest('.spot')) show(null); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') show(null); });
  // Phones also report a resize when their toolbars slide away during a scroll: only a new width counts
  let width = window.innerWidth;
  window.addEventListener('resize', () => { if (window.innerWidth !== width) { width = window.innerWidth; show(null); } });
  explore(map, show);
}

// ---- Our Story: the red thread runs down the page as it is scrolled, from the first date on the map to the ring in Suri's hand ----
const tale = document.querySelector('.tale');
if (tale) {
  const thread = tale.querySelector('.red-thread > path'), gem = tale.querySelector('.gem');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let reached = []; // for each step along the thread, how far down the page it has got
  let length = 0;

  const draw = () => {
    const seen = window.innerHeight * 0.78 - tale.getBoundingClientRect().top, step = reached.findIndex((y) => y > seen);
    const done = still || step < 0;
    thread.style.strokeDashoffset = done ? 0 : length * (1 - step / (reached.length - 1));
    gem.classList.toggle('lit', done);
  };

  const lay = () => {
    const page = tale.getBoundingClientRect(), wide = page.width;
    // a point inside something on the page, given as shares of its width and height
    const inside = (name) => {
      const { left, top, width, height } = tale.querySelector(name).getBoundingClientRect();
      return (x, y) => [left - page.left + x * width, top - page.top + y * height];
    };
    const world = inside('.world'), taipei = inside('.met .art'), words = inside('.met .say'), forest = inside('.asked .art'), asked = inside('.asked');
    const loop = ([x, y], r, way) => [-4.5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 4.5].map((k) => {
      const turn = (k * Math.PI) / 6;
      return [x + way * r * (0.5 * turn - Math.sin(turn)), y + 0.8 * r * Math.cos(turn)];
    });
    const below = (x, [, y]) => [wide * x, y];
    const small = wide <= 760, ring = forest(0.4762, 0.5975), r = small ? 5 : 9, end = words(0, 1)[1];
    const stops = small ? [
      [wide + 8, inside('.places')(1, 1)[1] + 14], below(0.9, taipei(0, 0.06)), taipei(1, 0.28), taipei(1.07, 0.5), taipei(1, 0.8),
      below(0.95, words(0, 0.1)), below(0.95, words(0, 0.6)), ...loop([wide * 0.7, end - 34], 14, -1), [wide * 0.3, end - 14],
      ...[[0.06, 38], [0.3, 86], [0.8, 98], [0.95, 190]].map(([x, y]) => [wide * x, asked(0, 0)[1] + y]),
      forest(0.88, 0.12), forest(0.8, 0.33), forest(0.56, 0.47),
    ] : [
      world(0.908, 0.481), below(0.952, world(0, 0.516)), below(0.966, world(0, 0.642)), below(0.962, taipei(0, -0.1)), below(0.9, taipei(0, 0.045)),
      ...loop(below(0.74, taipei(0, 0.11)), wide * 0.024, -1), below(0.6, taipei(0, 0.22)), taipei(1.09, 0.36), taipei(1, 0.55), [taipei(1.04, 0)[0], Math.max(taipei(0, 0.8)[1], end + 4)],
      [wide * 0.63, end + 58], ...loop([wide * 0.79, end + 52], wide * 0.02, 1), [wide * 0.93, end + 110],
      below(0.86, asked(0, 0.02)), below(0.55, asked(0, 0.1)), below(0.37, asked(0, 0.21)), below(0.39, asked(0, 0.4)),
      forest(0.13, 0.47), forest(0.28, 0.428), forest(0.41, 0.424), forest(0.472, 0.49),
    ];
    stops.push([ring[0] + (small ? 3 : 5), ring[1] - 3.2 * r], [ring[0], ring[1] - 2 * r]);

    // a curve through every stop, evenly bent through long and short steps alike (centripetal Catmull-Rom)
    const gap = (a, b) => Math.max(Math.hypot(a[0] - b[0], a[1] - b[1]), 0.01) ** 0.5;
    let d = `M${stops[0]}`;
    for (let i = 0; i < stops.length - 1; i += 1) {
      const from = stops[i], to = stops[i + 1], before = stops[i - 1], after = stops[i + 2], b = gap(from, to);
      const bends = [0, 1].map((k) => {
        const straight = to[k] - from[k];
        const a = before && gap(before, from), c = after && gap(to, after);
        const leave = before ? b * ((from[k] - before[k]) / a - (to[k] - before[k]) / (a + b) + straight / b) : straight;
        const arrive = after ? b * (straight / b - (after[k] - from[k]) / (b + c) + (after[k] - to[k]) / c) : straight;
        return [from[k] + leave / 3, to[k] - arrive / 3];
      });
      d += `C${bends[0][0]},${bends[1][0]} ${bends[0][1]},${bends[1][1]} ${to}`;
    }
    d += `a${r},${r} 0 1 1 -.1,0`; // the end of the thread is the ring
    thread.setAttribute('d', d);
    gem.setAttribute('transform', `translate(${ring[0]} ${ring[1] - r}) scale(${r / 8})`);
    length = thread.getTotalLength();
    thread.style.strokeDasharray = length;
    let lowest = 0;
    reached = Array.from({ length: 401 }, (_, i) => (lowest = Math.max(lowest, thread.getPointAtLength((length * i) / 400).y)));
    draw();
  };
  lay();
  new ResizeObserver(lay).observe(tale); // also when the lettering arrives
  window.addEventListener('scroll', draw, { passive: true });
}
