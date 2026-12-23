"""mine.png (one frame of the mining strip's wall), and, with a path,: the page as one file, art inside."""
import base64, os, re, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); art = os.path.join(here, '../../Assets/Resources/Art/')
Image.open(os.path.join(here, '../mining-strip/bg_copper.png')).crop((0, 0, 640, 72)).save(os.path.join(here, 'mine.png'))
if len(sys.argv) > 1:
    read = lambda f: open(os.path.join(here, f), encoding='utf-8').read()
    uri = lambda p: 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
    js, html = read('page.js'), read('index.html')
    ids = set(re.findall(r"'((?:Ui|Items|Nodes|Anim|Backdrops|Characters|Skills)/\w+)'", js))
    ids |= {'Skills/' + i for i in re.findall(r"\['([a-z]+)',['\"][A-Z]", js) if os.path.exists(art + 'Skills/' + i + '.png')}
    ids |= {'Nodes/rock_' + i for i in re.findall(r"\['([a-z]+)','\w+ (?:Rock|Pit)'", js)}
    ids = {i for i in ids if os.path.exists(art + i + '.png')}  # not the half-built names
    data = 'const A={' + ','.join("'%s':'%s'" % (i, uri(art + i + '.png')) for i in sorted(ids)) + "};self.ART=p=>A[p];self.MINE='" + uri(os.path.join(here, 'mine.png')) + "';"
    html = html.replace('<link rel="stylesheet" href="page.css">', '<style>' + read('page.css') + '</style>')
    html = html.replace('<script src="page.js"></script>', '<script>' + data + '</script><script>' + js + '</script>')
    open(sys.argv[1], 'w', encoding='utf-8').write(html)
