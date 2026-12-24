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
// Until the form is connected to somewhere that stores replies (data-endpoint), it says so instead of pretending.
const form = document.querySelector('form[data-endpoint]');
if (form) form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const note = form.querySelector('.form-note');
  if (!form.dataset.endpoint) { note.textContent = 'Online RSVPs aren’t open yet, so this reply was not sent. Please check back soon.'; return; }
  note.textContent = 'Sending…';
  try {
    const reply = await fetch(form.dataset.endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
    if (!reply.ok) throw new Error(reply.status);
    form.reset();
    note.textContent = 'Thank you! We have your reply.';
  } catch (err) {
    note.textContent = 'Something went wrong and your reply was not sent. Please try again in a moment.';
  }
});
