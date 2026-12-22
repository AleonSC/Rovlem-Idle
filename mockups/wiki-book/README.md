# Wiki as an open book

Status: approved and built (`WikiPanel`, `wiki.uss`, art in `Tools/ArtGen/art/book.py`).

- `1-desktop.png`: the list on the left page (search, rows with dotted leaders, pages that turn), the entry on the
  right page (picture, facts, description, what it gives). The kind filters are bookmark tabs on the left edge.
- `2-phone.png`: portrait. One page at a time: tap a row to turn to its entry, "Back to the list" turns back.

New compared with today's wiki: list pages with Back/Next (today: one scrolling grid of up to 60), a picture of the
entry's place, and the item or node's flavour line instead of the general summary. "Yours" numbers are examples.

Render: `node shot.js 2` (uses the shared chrome in `../wiki-compact`).
