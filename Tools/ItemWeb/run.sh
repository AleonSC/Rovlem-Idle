#!/usr/bin/env bash
# Item web: an interactive page of every item and how it links to others (recipes, drops, uses).
# Writes Tools/ItemWeb/out/ (index.html, data.json, atlas.png) from the real Core and the item sprites.
# View: python3 -m http.server -d Tools/ItemWeb/out 8000, then open http://localhost:8000
# --check: only check that every item has a source (CI runs this; no page, no Pillow needed).
# Needs: apt-get install -y mono-mcs mono-runtime; pip install pillow
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/ItemWeb/out
mcs -warnaserror -nologo -out:Tools/ItemWeb/out/ItemWeb.exe $(find Assets/Scripts/Core -name '*.cs') Tools/ItemWeb/ItemWeb.cs
if [ "${1:-}" = "--check" ]; then
  mono Tools/ItemWeb/out/ItemWeb.exe Tools/ItemWeb/out/data.json --check
  exit
fi
mono Tools/ItemWeb/out/ItemWeb.exe Tools/ItemWeb/out/data.json --check || true
python3 Tools/ItemWeb/atlas.py Tools/ItemWeb/out/data.json Assets/Resources/Art/Items Tools/ItemWeb/out/atlas.png
cp Tools/ItemWeb/index.html Tools/ItemWeb/web.js Tools/ItemWeb/out/
