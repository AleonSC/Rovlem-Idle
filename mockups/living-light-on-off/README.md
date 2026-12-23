# Living light, on and off

Asked 2026-12-23: "can you mockup every living light next to its non-living-light background (the one that shows when the setting is
toggled off)". Nothing in the game changed; every picture is made from the art it ships, at the strength it uses.

## What the setting being off shows

| Where | Off |
|---|---|
| Trees, Foraging plants, quest steps, Sailing (PC), Combat page | the same scene, held still |
| Other skills | older, plainer art, mostly at 20% strength instead of 45% |
| Fishing waters | the older waters, at 20% |
| Thieving jobs | one plain alley for all of them |
| Construction | one workshop for all 8 stages |
| Sailing (phones) | one harbour for every voyage |
| Devotion (phones) | one plain statue for every god |
| Fight scene | the older tiled strip |
| Questing, Daily tasks, Bank, Shop, Trading Post | no background |
| Reaper's Hall | no background, only a small picture of the counter |

## Pictures

`1-gathering.png` to `6-pages.png` are PC, `7-phones.png` is phones: 121 pairs, 61 of them with phone art. Living light is on the left.

`python3 make.py` (about a minute) also draws the moving page into `out/` (not committed; open it through a local web server).
`make.py page` and `make.py sheets` redo only that part.

## Left out

- Dawn, dusk and night: only the daytime scenes are shown.
- Things that are the same either way or only pass by: the fish, the sun and drifting clouds, Mining's cart, the barn swallow.
- Moving art the setting doesn't control: the strips above lists, the title screen, first-day scenes, cosmetic backgrounds.
