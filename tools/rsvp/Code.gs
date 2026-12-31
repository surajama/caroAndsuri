/**
 * Wedding website RSVPs. Saves replies from the website's RSVP form into this spreadsheet, one row per guest,
 * in a tab of its own ("RSVP Replies"), with the totals in "RSVP Totals". It never changes any other tab.
 * It shares a project with the planning workbook's own code, so every name here starts with "rsvp".
 * Setting it up: see README.md beside this file.
 *
 * @OnlyCurrentDoc
 */
const RSVP_HEADERS = ['Received', 'Status', 'Guest', 'Coming?', 'Starter', 'Main', 'Dessert',
  'Dietary needs or allergies', 'Replied by (email)', 'People in party', 'Song request', 'Confirmation email'];
const RSVP_MAX_PARTY = 6; // including the person replying; the same limit as in tools/site/build.py

// Answers { ok: true, emailed } once the reply is saved (emailed = whether the confirmation email went), or { ok: false, error } with the reason it wasn't:
//   'passcode' = wrong passcode, 'invalid' = something in the reply is missing or odd, 'server' = a problem on our side.
// (Google gives a web app no way to send a 401 or 500, so the reason is in the answer itself. site.js has the words guests see.)
function doPost(e) {
  let reply;
  try {
    const wanted = rsvpPasscode();
    if (!wanted) throw new Error('RSVP_PASSCODE is not set: see Project Settings > Script Properties');
    try {
      const body = e.postData.contents;
      if (body.length > 30000) throw new Error('Reply too long');
      const sent = JSON.parse(body);
      if (rsvpPlainCode(sent.passcode) !== wanted) return rsvpAnswer({ ok: false, error: 'passcode' });
      reply = rsvpCheck(sent);
    } catch (err) {
      console.error(err);
      return rsvpAnswer({ ok: false, error: 'invalid' });
    }
    const lock = LockService.getScriptLock();
    lock.waitLock(20000); // two guests replying at once take turns
    let emailCell;
    try {
      emailCell = rsvpSave(reply);
      SpreadsheetApp.flush(); // make sure it is really in the spreadsheet before saying so
    } finally {
      lock.releaseLock();
    }
    const emailed = rsvpSendEmail(reply);
    try { emailCell.setValue(emailed ? 'Sent' : 'Not sent'); } catch (err) { console.error(err); } // the reply is safe either way
    return rsvpAnswer({ ok: true, emailed });
  } catch (err) {
    console.error(err);
    return rsvpAnswer({ ok: false, error: 'server' });
  }
}

// Opening the web app's address in a browser shows this, to confirm it is switched on.
function doGet() {
  return ContentService.createTextOutput(rsvpPasscode() ? 'The RSVP form is connected.'
    : 'Almost there: add RSVP_PASSCODE in Project Settings > Script Properties.');
}

// The passcode is kept in the project's settings, never in this file: the website's code is public.
function rsvpPasscode() {
  return rsvpPlainCode(PropertiesService.getScriptProperties().getProperty('RSVP_PASSCODE'));
}

// Capitals, spaces and punctuation don't matter
function rsvpPlainCode(value) {
  return String(value || '').toLowerCase().replace(/[^a-z0-9]/g, '');
}

function rsvpAnswer(result) {
  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}

function rsvpCheck(reply) {
  const text = (value, max) => String(value || '').trim().slice(0, max);
  const email = text(reply.email, 200).toLowerCase();
  if (!/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(email)) throw new Error('No valid email');
  if (!Array.isArray(reply.guests) || !reply.guests.length || reply.guests.length > RSVP_MAX_PARTY) throw new Error('Bad party size');
  const guests = reply.guests.map((g) => {
    const attending = g.attending === true;
    const guest = {
      name: text(g.name, 120), attending,
      starter: attending ? text(g.starter, 60) : '',
      main: attending ? text(g.main, 60) : '',
      dessert: attending ? text(g.dessert, 60) : '',
      dietary: attending ? text(g.dietary, 500) : '',
    };
    if (!guest.name) throw new Error('Guest without a name');
    if (attending && !(guest.starter && guest.main && guest.dessert)) throw new Error('Guest without all three courses');
    return guest;
  });
  return { email, song: text(reply.song, 200), guests };
}

// Adds the rows, and returns the cell that says whether the confirmation email went.
function rsvpSave(reply) {
  const sheet = rsvpSheet();
  const yes = (value) => (value ? 'Yes' : 'No');
  // The leading ' makes Sheets keep a guest's words as plain text, never as a formula, number or date
  const plain = (value) => (value ? "'" + value : '');
  const before = sheet.getLastRow();
  const rows = reply.guests.map((g, i) => [new Date(), 'Current', plain(g.name), yes(g.attending),
    plain(g.starter), plain(g.main), plain(g.dessert), plain(g.dietary), plain(reply.email), i === 0 ? reply.guests.length : '', i === 0 ? plain(reply.song) : '', '']);
  sheet.getRange(before + 1, 1, rows.length, RSVP_HEADERS.length).setValues(rows);
  // An earlier reply from the same email is kept, but no longer counted
  if (before > 1) {
    const old = sheet.getRange(2, 1, before - 1, RSVP_HEADERS.length).getValues();
    old.forEach((row, i) => {
      if (row[1] === 'Current' && String(row[RSVP_HEADERS.indexOf('Replied by (email)')]).toLowerCase() === reply.email) sheet.getRange(i + 2, 2).setValue('Replaced');
    });
  }
  return sheet.getRange(before + 1, RSVP_HEADERS.length);
}

// Finds the RSVP Replies tab, or adds both tabs the first time.
function rsvpSheet() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const found = book.getSheetByName('RSVP Replies');
  if (found) return found;
  const guestList = book.getSheetByName('Guest List');
  const place = guestList ? guestList.getIndex() : book.getSheets().length; // straight after the Guest List, or at the end
  const sheet = book.insertSheet('RSVP Replies', place);
  sheet.getRange(1, 1, 1, RSVP_HEADERS.length).setValues([RSVP_HEADERS]).setFontWeight('bold').setBackground('#d7cfbe');
  sheet.setFrozenRows(1);
  sheet.getRange('A:A').setNumberFormat('d mmm yyyy, h:mm am/pm');
  sheet.setColumnWidth(1, 160).setColumnWidth(3, 180).setColumnWidth(6, 160).setColumnWidth(8, 260).setColumnWidth(9, 220).setColumnWidth(11, 220);

  const totals = book.insertSheet('RSVP Totals', place + 1);
  const count = (column, value) => `=COUNTIFS('RSVP Replies'!B:B,"Current",'RSVP Replies'!${column}:${column},"${value}")`;
  totals.getRange(1, 1, 2, 2).setValues([
    ['People coming', count('D', 'Yes')], ['People not coming', count('D', 'No')]]);
  // How many plates of each choice: starters in A:B, mains in C:D, desserts in E:F
  [['A4', 'E', 'Starter'], ['C4', 'F', 'Main'], ['E4', 'G', 'Dessert']].forEach(([cell, column, course]) =>
    totals.getRange(cell).setFormula(`=IFERROR(QUERY('RSVP Replies'!A:K,"select ${column}, count(C) where B='Current' and ${column}<>'' group by ${column} label ${column} '${course}', count(C) 'Plates'",1),"No ${course.toLowerCase()}s chosen yet")`));
  totals.getRange('H1').setFormula(`=IFERROR(QUERY('RSVP Replies'!A:K,"select C, H, E, F, G where B='Current' and H<>'' label C 'Guest', H 'Dietary needs or allergies', E 'Starter', F 'Main', G 'Dessert'",1),"No dietary needs yet")`);
  totals.getRange('A:A').setFontWeight('bold');
  totals.setColumnWidth(1, 170).setColumnWidth(3, 170).setColumnWidth(5, 170).setColumnWidth(8, 180).setColumnWidth(9, 320);
  return sheet;
}

// ---- The confirmation email ----
// Guests get a copy of their reply. The pictures are the email folder of the website. Only fonts that phones and computers already
// have: Georgia and Verdana, or their closest matches on Android (Noto Serif and Roboto).
const RSVP_SITE = 'https://caroandsuri.com/';
const RSVP_BY = 'January 31, 2027'; // also in tools/site/content.py, like everything in RSVP_DAYS
const RSVP_DAYS = [
  { day: 'Friday', date: 'May 21', events: ['Mehendi & Welcome Party'], time: '7PM to late', venue: 'Faena River Club',
    dress: 'All-white and beige, semi-casual', picture: 'faena.png', paper: '#491b12', ink: '#d7cfbe' },
  { day: 'Saturday', date: 'May 22', events: ['Wedding Ceremony', 'Andalusian Reception'], time: '8PM to late', venue: 'Casa de Pilatos',
    dress: 'Black tie optional', picture: 'pilatos.png', paper: '#d7cfbe', ink: '#2d2011' },
  { day: 'Sunday', date: 'May 23', events: ['Pheras', 'Indian Reception & Sangeet'], time: '6PM to late', venue: 'Hacienda Villanueva del Pitamo',
    dress: 'Colourful Indian attire', picture: 'pitamo.png', paper: '#8494a1', ink: '#491b12' },
];

// Sends the email and says whether it went. A problem here never loses the RSVP, which is already saved.
function rsvpSendEmail(reply) {
  try {
    const message = Object.assign({ to: reply.email, name: 'Caro & Suri' }, rsvpEmail(reply));
    const copy = PropertiesService.getScriptProperties().getProperty('RSVP_COPY_TO'); // blind copies: one address, or several with commas
    if (copy) message.bcc = copy;
    MailApp.sendEmail(message);
    return true;
  } catch (err) {
    console.error(err);
    return false;
  }
}

// Run this one from the editor to allow the script to send email, and to see a sample. It goes to RSVP_COPY_TO only.
function rsvpTestEmail() {
  const to = PropertiesService.getScriptProperties().getProperty('RSVP_COPY_TO');
  if (!to) throw new Error('First add RSVP_COPY_TO, with your email address, in Project Settings > Script Properties');
  MailApp.sendEmail(Object.assign({ to, name: 'Caro & Suri' }, rsvpEmail({ email: to, song: 'September by Earth, Wind & Fire', guests: [
    { name: 'Ana Sample', attending: true, starter: 'Scallops', main: 'Aubergine tortelloni', dessert: 'Strawberry', dietary: 'No nuts, please' },
    { name: 'Leo Sample', attending: true, starter: 'Children’s menu', main: 'Children’s menu', dessert: 'Children’s menu', dietary: '' },
    { name: 'Rosa Sample', attending: false }] })));
}

// The email in two versions: the designed one, and plain words for apps that show only those.
function rsvpEmail(reply) {
  const safe = (value) => String(value).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`); // a guest's words are never read as HTML
  const [burgundy, brown, cream, lilac] = ['#491b12', '#2d2011', '#d7cfbe', '#937c91'];
  const serif = "font-family:Georgia,'Noto Serif',serif;font-variant-numeric:lining-nums;";
  const caps = 'font-family:Verdana,Roboto,sans-serif;font-weight:normal;text-transform:uppercase;letter-spacing:2px;';
  const text = (words, color = brown, size = 17) => `<div style="${serif}font-size:${size}px;line-height:${Math.round(size * 1.5)}px;color:${color};">${words}</div>`;
  const label = (words, color = burgundy) => `<div style="${caps}font-size:11px;line-height:18px;color:${color};">${words}</div>`;
  const gap = (height) => `<div style="height:${height}px;line-height:${height}px;font-size:0;">&nbsp;</div>`;
  const picture = (file, width, alt, style) => `<img src="${RSVP_SITE}email/${file}" width="${width}" alt="${alt}" style="display:block;border:0;${style}">`;
  const table = (rows) => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">${rows}</table>`;
  const row = (inside, paper = cream, space = '0 36px 34px') => `<tr><td align="center" class="pad" bgcolor="${paper}" style="background-color:${paper};padding:${space};text-align:center;">${inside}</td></tr>`;
  const button = (words, page) => `<a href="${RSVP_SITE}${page}" style="${caps}display:inline-block;font-size:12px;line-height:18px;color:${cream};background-color:${burgundy};text-decoration:none;padding:13px 26px;border-radius:99px;">${words}</a>`;

  const coming = reply.guests.some((g) => g.attending);
  const hello = `Dear ${reply.guests[0].name.split(/\s+/)[0]}, we have your reply${coming ? ' and can’t wait to celebrate with you' : '. We’ll miss you, and we’ll be thinking of you'}. Here’s a copy of what you sent us.`;
  const change = `Need to change something? Fill in the form again with this email address, for everyone in your party, by ${RSVP_BY}. We’ll use your newest reply.`;
  const status = (g) => (g.attending ? 'Joining us in Sevilla' : 'Toasting us from afar');
  const courses = (g) => [['Starter', g.starter], ['Main', g.main], ['Dessert', g.dessert]];
  const oneMenu = (g) => g.starter === g.main && g.main === g.dessert; // the children's menu is sent as all three courses

  const dinner = (g) => gap(14) + label('Saturday’s dinner') + (oneMenu(g) ? text(safe(g.main)) : table(`<tr>${courses(g).map(([course, dish]) =>
    `<td width="33%" align="center" valign="top" style="padding:8px 4px 0;text-align:center;">${picture(`${encodeURIComponent(dish.toLowerCase().replace(/ /g, '-'))}.png`, 56, '', 'margin:0 auto;')}${text(`<i>${course}</i>`, brown, 14)}${text(safe(dish))}</td>`).join('')}</tr>`));
  const guest = (g) => row(text(safe(g.name), burgundy, 25) + text(status(g)) + (g.attending ? dinner(g) : '')
    + (g.dietary ? gap(16) + label('Dietary requirements or allergies') + text(safe(g.dietary)) : ''));
  const day = (d) => `<tr><td bgcolor="${d.paper}" style="background-color:${d.paper};">${table(`<tr><td width="50%" valign="middle" class="day" style="padding:26px 8px 26px 36px;">${
    text(d.day, d.ink, 25)}${text(d.date, d.ink)}${gap(6)}${d.events.map((name) => label(safe(name), d.ink)).join('')}${gap(8)}${text([d.time, d.venue, d.dress].join('<br>'), d.ink, 16)}</td><td width="50%" valign="bottom" style="padding:18px 18px 0 0;">${
    picture(d.picture, 264, `Drawing of ${d.venue}`, 'width:100%;max-width:264px;height:auto;margin-left:auto;')}</td></tr>`)}</td></tr>`;

  const htmlBody = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only"><title>We have your RSVP</title>
<style>body{margin:0;padding:0}@media (max-width:480px){.outer{padding:0!important}.pad{padding-left:24px!important;padding-right:24px!important}.day{padding-left:24px!important}}</style></head>
<body style="margin:0;padding:0;background-color:${brown};"><div style="display:none;max-height:0;overflow:hidden;">Here’s a copy of what you sent us.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="${brown}" style="background-color:${brown};"><tr><td align="center" class="outer" style="padding:32px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" bgcolor="${cream}" style="width:100%;max-width:600px;background-color:${cream};">
<tr><td>${picture('header.jpg', 600, 'The wedding of Caro &amp; Suri. May 21 - 23, 2027, Sevilla, Spain', 'width:100%;height:auto;')}</td></tr>
${row(picture('thank-you.png', 252, 'THANK YOU', 'width:252px;height:auto;margin:0 auto;') + gap(8) + text(safe(hello), brown, 19), cream, '36px 36px 38px')}
${reply.guests.map(guest).join('\n')}
${reply.song ? row(label('A song that will get you dancing') + text(safe(reply.song))) : ''}
${row(text(change, brown, 18) + gap(18) + button('Change my reply', 'rsvp.html'), lilac, '30px 36px 34px')}
${coming ? RSVP_DAYS.map(day).join('\n') + row(text('Hotels, travel tips and the full schedule are all on our website.') + gap(18) + button('Plan your trip', 'travel.html'), cream, '32px 36px 34px') : ''}
<tr><td>${picture('footer.jpg', 600, '', 'width:100%;height:auto;')}</td></tr>
</table></td></tr></table></body></html>`;

  const body = [hello,
    ...reply.guests.map((g) => [g.name, status(g),
      g.attending && (oneMenu(g) ? `Saturday’s dinner: ${g.main}` : courses(g).map(([course, dish]) => `${course}: ${dish}`).join('\n')),
      g.dietary && `Dietary requirements or allergies: ${g.dietary}`].filter(Boolean).join('\n')),
    reply.song && `A song that will get you dancing: ${reply.song}`,
    `${change}\n${RSVP_SITE}rsvp.html`,
    ...(coming ? RSVP_DAYS.map((d) => [`${d.day}, ${d.date}`, d.events.join(', '), d.time, d.venue, d.dress].join('\n')) : []),
    'Caro & Suri'].filter(Boolean).join('\n\n');
  return { subject: coming ? 'Catch you under the Sevilla stars! We have your RSVP.' : 'We have your RSVP.', htmlBody, body };
}
