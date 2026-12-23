"""What you wear, drawn on you and as its item icon, from one table of pixel rows per piece, so the two always match.

  plate, leather, robes   the thirty style sets: HEAD, BODY, LEGS rows per tier (side view, facing right)
  held                    swords, shields, bows and staves
  extras                  rare drops, stealth gear, tier 0 weapons, the spyglass and the skilling outfits
  practice                the training gear
  fronts                  bodies and legs from the front, for their icons
  pixels                  the renderer: palettes, rows to pixels, outline and glow
  looks                   every wearable's look (LOOKS), its fight strips and its gloves
  icons                   the 32 px item icons
  at_work                 skilling outfits, skill gloves and stealth gear in the work scenes (Art/WorkGear)

Rows: a letter per pixel, "." empty, spaces only for reading. 1 2 3 4 are the piece's own colour, light to dark; the other
letters are pixels.FIXED or the piece's own. s and S are your skin (PlayerLook recolours them); z and Z glow.
"""
