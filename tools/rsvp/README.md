# RSVP replies → the planning spreadsheet

`Code.gs` lives inside Caroline's planning spreadsheet, "Weslanis Get Married". The website's form sends each reply to it, and it
adds one row per guest. On the first reply it adds two tabs after the Guest List: **RSVP Replies** and **RSVP Totals** (who is coming,
plates per starter, main and dessert, dietary needs). It never changes the other tabs. If the same email replies again, the older rows
stay but are marked "Replaced" and aren't counted.

Guests need the passcode to reply. It is checked inside the script and kept in the script's settings. **Never write it in this
repository, which is public.** Capitals, spaces and punctuation don't matter.

Each party gets one confirmation email, from the account that deployed the script. Its pictures are in the website's `email` folder,
made from the website's own artwork. The days, times, venues and dress codes in it are written in `Code.gs`: if they change in
`tools/site/content.py`, change them there too. "Confirmation email" in RSVP Replies says whether it was sent. A regular Gmail account
can write to about 100 addresses a day this way.

## Switching it on (once, by someone who can edit the spreadsheet; best the owner)

1. Open the spreadsheet on a computer, then **Extensions → Apps Script**. If Google shows an error, use a private window signed in to that one account.
2. The workbook has code of its own (its Google Maps formulas): **don't delete or change it**. Next to *Files*, press **+ → Script**, and name it `RSVP`.
3. In the new file, replace the few lines there with all of `Code.gs`, and save.
4. **Project Settings** (the cog on the left) → **Script Properties → Add script property**. Property: `RSVP_PASSCODE`. Value: the passcode. Save.
   To change the passcode later, change it here; nothing else is needed.
   Also add `RSVP_COPY_TO`: the address (or addresses, with commas) that gets a blind copy of every confirmation. Leave it out for none.
5. Back in the editor, choose `rsvpTestEmail` in the bar at the top and press **Run**. Approve Google's request to send email. A sample arrives at `RSVP_COPY_TO`.
6. **Deploy → New deployment**, gear icon → **Web app**. Set *Execute as* to **Me** and *Who has access* to **Anyone**. Deploy.
   ("Anyone" lets guests send replies. It doesn't let them see the spreadsheet.)
7. Approve Google's permission request.
8. Open the web app address (ends in `/exec`). It should say "The RSVP form is connected."
9. Copy the address into `RSVP_ENDPOINT` in `tools/site/content.py` and run
   `python3 tools/site/build.py`.

After changing `Code.gs`: **Deploy → Manage deployments → Edit → New version**, which keeps the same address.

Test the script without Google: `node tools/rsvp/test.js tools/rsvp/Code.gs`
