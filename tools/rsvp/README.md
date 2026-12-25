# RSVP replies → Google Sheet

`Code.gs` lives inside the "Wedding RSVPs" Google Sheet. The website's form sends each reply to it, and it adds one row
per guest. On the first reply it creates the **Replies** tab and a **Totals** tab (headcounts per day, plates per dish,
dietary needs). If the same email replies again, the older rows stay but are marked "Replaced" and aren't counted.

## Switching it on (once, by the sheet's owner)

1. Open the sheet, then **Extensions → Apps Script**.
2. Delete what's there, paste in all of `Code.gs`, and save.
3. **Deploy → New deployment**, gear icon → **Web app**. Set *Execute as* to **Me** and *Who has access* to **Anyone**. Deploy.
   ("Anyone" lets guests send replies. It doesn't let them see the sheet.)
4. Approve Google's permission request; it covers this one spreadsheet only.
5. Copy the web app address (ends in `/exec`) into `RSVP_ENDPOINT` in `tools/site/content.py`, fill in `DISHES`, and run
   `python3 tools/site/build.py`.

After changing `Code.gs`: **Deploy → Manage deployments → Edit → New version**, which keeps the same address.

Test the script without Google: `node tools/rsvp/test.js tools/rsvp/Code.gs`
