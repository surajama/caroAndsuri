// Shared by every page of the wedding website (after invite-art.js).

// Remember that this guest has been through the invitation, so next time index.html sends them straight
// to the home page. This stays in their own browser; nothing is sent anywhere.
try { localStorage.setItem('caro-suri-visited', '1'); } catch (e) { /* storage blocked: the opening simply plays again */ }

document.documentElement.style.setProperty('--grain', GRAIN);

// ---- Artwork: <div class="cut" data-mandala="2"> or <div class="cut" data-window="flower" data-photo="glass"> ----
const PHOTOS = {
  glass: { src: 'glass-wall.jpg', aspect: 1160 / 1136, fx: 0.4946, fy: 0.5033 },
  ceiling: { src: 'ceiling.jpg', aspect: 4032 / 3024, fx: 1468 / 3024, fy: 1992 / 4032 },
};
for (const cut of document.querySelectorAll('[data-mandala]')) cut.innerHTML = mandala(Number(cut.dataset.mandala));
for (const cut of document.querySelectorAll('[data-window]')) {
  const { src, aspect, fx, fy } = PHOTOS[cut.dataset.photo || 'glass'];
  cut.innerHTML = photoWindow(cut.dataset.window, src, Number(cut.dataset.zoom || 900), aspect, fx, fy);
}
for (const spot of document.querySelectorAll('.sprig')) spot.innerHTML = `<svg viewBox="-90 -115 180 200" aria-hidden="true">${mughalSprig()}</svg>`;

// ---- The logo menu ----
// A mouse resting on the logo opens it; a click or tap opens it and keeps it open until the next click,
// a click elsewhere, or Escape.
const menu = document.querySelector('.logo-menu');
const button = menu.querySelector('.logo-button');
let pinned = false, closing;
function setMenu(open) {
  clearTimeout(closing);
  menu.classList.toggle('open', open);
  button.setAttribute('aria-expanded', open);
  if (!open) pinned = false;
}
const isOpen = () => menu.classList.contains('open');
menu.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') setMenu(true); });
menu.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && !pinned) closing = setTimeout(setMenu, 280, false); });
button.addEventListener('click', () => {
  if (isOpen() && pinned) return setMenu(false);
  setMenu(true);
  pinned = true;
});
document.addEventListener('pointerdown', (e) => { if (isOpen() && !menu.contains(e.target)) setMenu(false); });
menu.addEventListener('focusout', (e) => { if (e.relatedTarget && !menu.contains(e.relatedTarget)) setMenu(false); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && isOpen()) { setMenu(false); button.focus(); } });

// ---- RSVP form ----
// One block of questions per guest. Later questions appear only when they apply: the days once a guest is
// coming, and the dinner choice once they've ticked Saturday. A hidden block is also disabled, so it is
// neither required nor sent, but it keeps its answers in case the guest changes their mind.
const form = document.querySelector('.rsvp-form');
if (form) {
  const DAY_NAMES = JSON.parse(form.dataset.days);
  const { email, size, song, website } = form.elements;
  const guests = form.querySelector('.guests');
  const note = form.querySelector('.form-note');
  const field = (guest, name) => guest.querySelector(`[data-field="${name}"]`);
  const chosen = (guest, name) => guest.querySelector(`[data-field="${name}"]:checked`)?.value;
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
      const coming = chosen(guest, 'attending') === 'yes';
      const when = { attending: coming, saturday: coming && field(guest, 'saturday').checked };
      for (const block of guest.querySelectorAll('[data-when]')) toggle(block, when[block.dataset.when]);
      const anyDay = Object.keys(DAY_NAMES).some((day) => field(guest, day).checked);
      field(guest, Object.keys(DAY_NAMES)[0]).setCustomValidity(coming && !anyDay ? 'Please tick at least one day.' : '');
    });
    toggle(form.querySelector('.song'), [...guests.children].some((g) => !g.disabled && chosen(g, 'attending') === 'yes'));
  }

  const answers = () => ({
    email: email.value.trim(),
    website: website.value,
    song: song.matches(':disabled') ? '' : song.value.trim(),
    guests: [...guests.children].filter((g) => !g.disabled).map((g) => {
      const attending = chosen(g, 'attending') === 'yes';
      const reply = { name: field(g, 'name').value.trim(), attending };
      for (const day of Object.keys(DAY_NAMES)) reply[day] = attending && field(g, day).checked;
      reply.dish = (reply.saturday && chosen(g, 'dish')) || '';
      reply.dietary = attending ? field(g, 'dietary').value.trim() : '';
      return reply;
    }),
  });

  function thank(reply) {
    const thanks = document.querySelector('.thanks');
    const heading = document.createElement('h2');
    heading.textContent = 'Thank you! We have your reply.';
    const list = document.createElement('ul');
    for (const g of reply.guests) {
      const item = document.createElement('li');
      const days = Object.keys(DAY_NAMES).filter((day) => g[day]).map((day) => DAY_NAMES[day]).join(', ');
      item.textContent = `${g.name}: ${g.attending ? days + (g.dish ? ` (${g.dish})` : '') : 'not coming'}`;
      list.append(item);
    }
    const change = document.createElement('p');
    change.textContent = 'Need to change something? Fill in the form again with the same email address, for everyone in your party, and we’ll use your newest reply.';
    thanks.replaceChildren(heading, list, change);
    form.hidden = true;
    thanks.hidden = false;
    thanks.focus();
  }

  form.addEventListener('input', refresh);
  form.addEventListener('change', refresh);
  window.addEventListener('pageshow', refresh); // the browser may restore earlier answers after Back
  refresh();

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.dataset.endpoint) { note.textContent = 'Online RSVPs aren’t open yet, so this reply was not sent. Please check back soon.'; return; }
    const send = form.querySelector('[type="submit"]');
    const reply = answers();
    send.disabled = true;
    note.textContent = 'Sending…';
    try {
      // A plain-text body: Google's web app can't answer the extra check browsers make before sending JSON
      const response = await fetch(form.dataset.endpoint, { method: 'POST', body: JSON.stringify(reply) });
      if (!(await response.json()).ok) throw new Error('not saved');
      note.textContent = '';
      thank(reply);
    } catch (err) {
      note.textContent = 'Something went wrong and we may not have your reply. Please try again in a moment; sending twice is fine.';
    } finally {
      send.disabled = false;
    }
  });
}
