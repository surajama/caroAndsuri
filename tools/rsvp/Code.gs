/**
 * Saves replies from the wedding website's RSVP form into this Google Sheet, one row per guest.
 * Setting it up: see README.md beside this file.
 *
 * @OnlyCurrentDoc
 */
const HEADERS = ['Received', 'Status', 'Guest', 'Coming?', 'Saturday dish',
  'Dietary needs or allergies', 'Replied by (email)', 'People in party', 'Song request'];
const MAX_PARTY = 12;

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000); // two guests replying at once take turns
    const body = e.postData.contents;
    if (body.length > 30000) throw new Error('Reply too long');
    const reply = JSON.parse(body);
    if (!reply.website) save(check(reply)); // only spam robots fill in the hidden "website" box
    return answer({ ok: true });
  } catch (err) {
    console.error(err);
    return answer({ ok: false });
  } finally {
    lock.releaseLock();
  }
}

// Opening the web app's address in a browser shows this, to confirm it is switched on.
function doGet() {
  return ContentService.createTextOutput('The RSVP form is connected.');
}

function answer(result) {
  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}

function check(reply) {
  const text = (value, max) => String(value || '').trim().slice(0, max);
  const email = text(reply.email, 200).toLowerCase();
  if (!/^\S+@\S+\.\S+$/.test(email)) throw new Error('No valid email');
  if (!Array.isArray(reply.guests) || !reply.guests.length || reply.guests.length > MAX_PARTY) throw new Error('Bad party size');
  const guests = reply.guests.map((g) => {
    const attending = g.attending === true;
    const guest = {
      name: text(g.name, 120), attending,
      dish: attending ? text(g.dish, 120) : '',
      dietary: attending ? text(g.dietary, 500) : '',
    };
    if (!guest.name) throw new Error('Guest without a name');
    if (attending && !guest.dish) throw new Error('Guest without a Saturday dish');
    return guest;
  });
  return { email, song: text(reply.song, 200), guests };
}

function save(reply) {
  const sheet = repliesSheet();
  const yes = (value) => (value ? 'Yes' : 'No');
  // The leading ' makes Sheets keep a guest's words as plain text, never as a formula, number or date
  const plain = (value) => (value ? "'" + value : '');
  const before = sheet.getLastRow();
  const rows = reply.guests.map((g, i) => [new Date(), 'Current', plain(g.name), yes(g.attending),
    plain(g.dish), plain(g.dietary), plain(reply.email), i === 0 ? reply.guests.length : '', i === 0 ? plain(reply.song) : '']);
  sheet.getRange(before + 1, 1, rows.length, HEADERS.length).setValues(rows);
  // An earlier reply from the same email is kept, but no longer counted
  if (before > 1) {
    const old = sheet.getRange(2, 1, before - 1, HEADERS.length).getValues();
    old.forEach((row, i) => {
      if (row[1] === 'Current' && String(row[6]).toLowerCase() === reply.email) sheet.getRange(i + 2, 2).setValue('Replaced');
    });
  }
}

// Finds the Replies tab, or sets the spreadsheet up the first time.
function repliesSheet() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const found = book.getSheetByName('Replies');
  if (found) return found;
  const first = book.getSheets()[0];
  const sheet = first.getLastRow() === 0 ? first.setName('Replies') : book.insertSheet('Replies');
  sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold').setBackground('#d7cfbe');
  sheet.setFrozenRows(1);
  sheet.getRange('A:A').setNumberFormat('d mmm yyyy, h:mm am/pm');
  sheet.setColumnWidth(1, 160).setColumnWidth(3, 180).setColumnWidth(5, 180).setColumnWidth(6, 260).setColumnWidth(7, 220).setColumnWidth(9, 220);

  const totals = book.insertSheet('Totals');
  const count = (column, value) => `=COUNTIFS(Replies!B:B,"Current",Replies!${column}:${column},"${value}")`;
  totals.getRange(1, 1, 2, 2).setValues([
    ['People coming', count('D', 'Yes')], ['People not coming', count('D', 'No')]]);
  totals.getRange('A4').setFormula(`=IFERROR(QUERY(Replies!A:I,"select E, count(C) where B='Current' and E<>'' group by E label E 'Saturday dish', count(C) 'Plates'",1),"No dishes chosen yet")`);
  totals.getRange('D1').setFormula(`=IFERROR(QUERY(Replies!A:I,"select C, E, F where B='Current' and F<>'' label C 'Guest', E 'Saturday dish', F 'Dietary needs or allergies'",1),"No dietary needs yet")`);
  totals.getRange('A:A').setFontWeight('bold');
  totals.setColumnWidth(1, 200).setColumnWidth(4, 180).setColumnWidth(5, 180).setColumnWidth(6, 320);
  return sheet;
}
