# The wedding website pages

`home`, `schedule`, `schedule-day-1..3`, `travel`, `guide`, `story`, `photos`, `faq` and `rsvp` (.html, in the repo root)
are generated. Don't edit them by hand.

- **Words, dates, dress codes, Pinterest links, hotels, answers:** `tools/site/content.py`. `None` shows as "to be confirmed".
- **Look:** `site.css`. **Menu, artwork, RSVP form behaviour:** `site.js`. **Invitation artwork, shared:** `invite-art.js`.
- **Engagement photos:** put them in `photos/engagement/`; they replace the placeholder frames in filename order.
- **RSVP form:** not connected. Set `RSVP_ENDPOINT` in `content.py` to a form service's address.

Then rebuild from the repo root:

    python3 tools/site/build.py

`site.js` stores `caro-suri-visited` in the visitor's browser; `index.html` then skips to `home.html`.
`index.html?intro` always plays the opening.
