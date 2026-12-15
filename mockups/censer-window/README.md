# Censer window mockup (Devotion)

Approved and implemented (`Widgets/CenserBar.cs`). The censer row between the scene and Your Gods goes away; a censer icon sits top right of the scene.
- `censer-1-icon.png`: the icon. Lit: gold edge, a burns-left bar along its bottom and a count badge (14). Hover shows the
  incense, its effect, burns left and Auto-light.
- `censer-2-window.png`: click opens the Censer window: the lit stick card (effect, burns bar), Auto-light, Put out,
  and the incense list with Light (the lit one reads "Lit").
- `censer-3-empty.png`: nothing burning: the icon goes grey with no badge; the window says "Nothing burning".

Drawn over a screenshot of the game (`base.png`). Render: `node shot.js 2`.
