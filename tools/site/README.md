# The wedding website pages

`home`, `schedule`, `schedule-friday`, `schedule-saturday`, `schedule-sunday`, `travel`, `guide`, `story`, `photos`, `faq` and `rsvp` (.html, in the repo root)
are generated. Don't edit them by hand.

- **Words, dates, dress codes, Pinterest links, hotels, answers:** `tools/site/content.py`. Anything still `None` stays off the website until it is filled in. The clock and calendar icons follow the times and dates by themselves.
- **Look:** `site.css`. **Menu, artwork, RSVP form behaviour:** `site.js`. **Invitation artwork, shared:** `invite-art.js`. **The drawing on its cover:** `invite-cover.js`. **The logo turning into the ampersand:** `invite-morph.js`, made by `tools/landing/morph.py`.
- **Dress codes:** `dress` is the short line; `dress_more` is what its "i" opens, also shown on the Outfit Inspiration page (`outfits.html`).
- **The Guide's map:** its layers and places are `MAP_LAYERS`, `MAP_PLACES` and `MAP_SIGHTS` in `content.py`. A layer appears in the key once it has a place. The streets are drawn by `tools/guide/map.py`.
- **Engagement photos:** put them in `photos/engagement/`; they replace the placeholder frames in filename order.
- **RSVP form:** replies go to a Google Sheet; see `tools/rsvp/README.md`. Saturday's dinner is `DINNER` in `content.py`, with its drawings in `food.py`.

Then rebuild from the repo root:

    python3 tools/site/build.py

`site.js` stores `caro-suri-visited` in the visitor's browser; `index.html` then skips to `home.html`.
`index.html?intro` always plays the opening.
