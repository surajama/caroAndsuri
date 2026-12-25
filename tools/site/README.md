# The wedding website pages

`home`, `schedule`, `schedule-friday`, `schedule-saturday`, `schedule-sunday`, `travel`, `guide`, `story`, `photos`, `faq` and `rsvp` (.html, in the repo root)
are generated. Don't edit them by hand.

- **Words, dates, dress codes, Pinterest links, hotels, answers:** `tools/site/content.py`. Anything still `None` stays off the website until it is filled in. The clock and calendar icons follow the times and dates by themselves.
- **Look:** `site.css`. **Menu, artwork, RSVP form behaviour:** `site.js`. **Invitation artwork, shared:** `invite-art.js`.
- **Engagement photos:** put them in `photos/engagement/`; they replace the placeholder frames in filename order.
- **RSVP form:** replies go to a Google Sheet; see `tools/rsvp/README.md`. Saturday's dishes are `DISHES` in `content.py`.

Then rebuild from the repo root:

    python3 tools/site/build.py

`site.js` stores `caro-suri-visited` in the visitor's browser; `index.html` then skips to `home.html`.
`index.html?intro` always plays the opening.
