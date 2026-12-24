"""What you wear, drawn on you from a table of pixel rows per piece. Its item icon is drawn apart (art/item_icons/), with the same shape and colours;
the newest leather and robes still have theirs made from these rows (icons, fronts).

  plate, leather, robes   the thirty style sets: HEAD, BODY, LEGS rows per tier (side view, facing right)
  held                    swords, shields, bows and staves
  extras                  rare drops, stealth gear, tier 0 weapons, the spyglass and the skilling outfits
  practice                the training gear
  pixels                  the renderer: palettes, rows to pixels, outline and glow
  looks                   every wearable's look (LOOKS), its fight strips and its gloves
  at_work                 skilling outfits, skill gloves and stealth gear in the work scenes (Art/WorkGear)

Rows: a letter per pixel, "." empty, spaces only for reading. 1 2 3 4 are the piece's own colour, light to dark; the other
letters are pixels.FIXED or the piece's own. s and S are your skin (PlayerLook recolours them); z and Z glow.
"""
