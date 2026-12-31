"""Puts the finished arenas into the page: python arena_book.py <out folder> market loft hall cellar lamp [more places]   ->   js/kept/arena.js
Everything is written in base 64 and cut into pieces of at most 180,000 letters, because the phone app hands the game over in pieces (expo/scripts/pack.mjs).
"""
import sys, io, json, base64, os
from PIL import Image
OUT = sys.argv[1].rstrip('/') + '/'; PLACES = sys.argv[2:] or ['market']; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); E = {}; CUT = 180000; SIZE = 768; layers = []
def put(k, b): t = base64.b64encode(b).decode(); E.update({k: t} if len(t) <= CUT else {'%s.%d' % (k, i): t[i * CUT:(i + 1) * CUT] for i in range(-(-len(t) // CUT))})
for n in PLACES:
    j = json.load(open(OUT + n + '.json'))
    if 'paint' in j: E[n + '.json'] = base64.b64encode(json.dumps(j, separators=(',', ':')).encode()).decode(); E[n + '.paint'] = '1'; put('pic.' + n, open(OUT + n + '.webp', 'rb').read()); continue
    layers += [q for q in j['layers'] if q not in layers]; E[n + '.json'] = base64.b64encode(json.dumps(j, separators=(',', ':')).encode()).decode(); put(n + '.bin', open(OUT + n + '.bin', 'rb').read())
for q in layers: f = io.BytesIO(); Image.open(OUT + 'tex/' + q + '.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS).save(f, 'webp', quality=78, method=6); put('tex.' + q, f.getvalue())
open(ROOT + 'js/kept/arena.js', 'w').write('// Written by tools/3d/arena_book.py: the 3D places and their surfaces, carried inside the page. js/arena.js unpacks them.\nwindow.KEPT_ARENA = {\n' + ''.join('  %s: %s,\n' % (json.dumps(k), json.dumps(v)) for k, v in E.items()) + '};\n')
print(len(E), 'pieces,', sum(len(str(v)) for v in E.values()) // 1024, 'KB')
