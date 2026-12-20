# Wiki: smaller page box

Approved: A (grid + card), built in `WikiPanel`. The panel keeps its banner head (only the subtitle goes) instead of
the merged head row, and the "See also" row is not built (the wiki has no related-pages data).

The page box today fills the whole right side but holds a few lines. Two ways to shrink it:

- `wiki-a-grid-card.png`: **A, grid + card.** Results fill the width as a 3-column grid; the page is a slim 340px
  card only as tall as its content. Stats become three tiles (time, extra, done); a "See also" row of link tags.
- `wiki-b-short-page.png`: **B, short page + links.** Today's results list; the page is a short wide card
  (summary | numbers). The space under it shows related pages (more nodes of the skill, where the output is used).

Both: the big WIKI header and the search bar merge into one row; filter chips (Everything, Items, Skills...) under it.

Render: `node shot.js 2`.
