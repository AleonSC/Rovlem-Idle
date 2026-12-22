"""Builds index.html from template.html, with the game's sprites inlined."""
import base64, json, pathlib, re
here = pathlib.Path(__file__).parent
art = here.parent.parent / "Assets/Resources/Art"
def uri(p): return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
t = (here / "template.html").read_text()
ids = {i for l in re.findall(r"l:'([^']+)'", t) for i in (e.split(":")[0] for e in l.split())} | {"coins"}
t = t.replace("@art@", json.dumps({i: uri(art / "Items" / (i + ".png")) for i in sorted(ids)}))
(here / "index.html").write_text(t.replace("@bank@", uri(art / "Skills/bank.png")))
