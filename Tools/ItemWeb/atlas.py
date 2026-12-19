"""Packs every item sprite (Assets/Resources/Art/Items/<id>.png) into one sheet, 26 a row, in data.json's item order."""
import json, sys
from PIL import Image

data, art, out = sys.argv[1:4]
items = json.load(open(data, encoding="utf-8"))["items"]
cols = 26
sheet = Image.new("RGBA", (cols * 32, (len(items) + cols - 1) // cols * 32))
for k, it in enumerate(items):
    sheet.paste(Image.open(f"{art}/{it['id']}.png").convert("RGBA"), (k % cols * 32, k // cols * 32))
sheet.save(out, optimize=True)
