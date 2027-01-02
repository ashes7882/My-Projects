"""Puts the finished arenas into the page: python arena_book.py <out folder> market loft hall cellar lamp [more places]   ->   js/kept/arena.js and js/kept/arena-1.js ... arena-4.js
arena.js knows every place (a few kilobytes, loaded at the start). The pictures lie in one file a chapter, which js/arena.js fetches while the story is being told; the phone app carries them all.
With a + in front of the first place, only the files of the chapters of these places are written again, and arena.js keeps all the others: python arena_book.py <out folder> +tideroad harbour wreck
Everything is written in base 64 and cut into pieces of at most 180,000 letters, because the phone app hands the game over in pieces (expo/scripts/pack.mjs).
"""
import sys, io, json, base64, os
from PIL import Image
OUT = sys.argv[1].rstrip('/') + '/'; PLACES = sys.argv[2:] or ['market']; ADD = PLACES[0][0] == '+'; PLACES[0] = PLACES[0].lstrip('+'); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); CHAPTER = {n: c for c, L in {1: 'market loft hall cellar lamp', 2: 'wood den pondside storm thinice camp hollow', 3: 'village forge pass road lake street stairs throne', 4: 'grass square bridge under rooftop laundry cells mirrors lamproom towertop', 5: 'tideroad harbour wreck listening church breakwater bellbridge choir seagate deep'}.items() for n in L.split()}
E = {}; BOOK = {}; HEAD = json.loads('{' + open(ROOT + 'js/kept/arena.js').read().split('), {', 1)[1].rsplit(',\n});', 1)[0] + '}') if ADD else {}; CUT = 180000; SIZE = 768; layers = []
def put(k, b): t = base64.b64encode(b).decode(); E.update({k: t} if len(t) <= CUT else {'%s.%d' % (k, i): t[i * CUT:(i + 1) * CUT] for i in range(-(-len(t) // CUT))})
for n in PLACES:
    j = json.load(open(OUT + n + '.json'))
    E = BOOK.setdefault(CHAPTER[n], {}); HEAD[n + '.book'] = str(CHAPTER[n])
    if 'paint' in j: HEAD[n + '.json'] = base64.b64encode(json.dumps(j, separators=(',', ':')).encode()).decode(); HEAD[n + '.paint'] = '1'; put('pic.' + n, open(OUT + n + '.webp', 'rb').read()); continue
    layers += [q for q in j['layers'] if q not in layers]; HEAD[n + '.json'] = base64.b64encode(json.dumps(j, separators=(',', ':')).encode()).decode(); put(n + '.bin', open(OUT + n + '.bin', 'rb').read())
E = BOOK.setdefault(1, {}) if layers else {} # the only built place is the market
for q in layers: f = io.BytesIO(); Image.open(OUT + 'tex/' + q + '.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS).save(f, 'webp', quality=78, method=6); put('tex.' + q, f.getvalue())
def book(name, say, D): open(ROOT + 'js/kept/' + name, 'w').write('// Written by tools/3d/arena_book.py: ' + say + '\nObject.assign((window.KEPT_ARENA = window.KEPT_ARENA || {}), {\n' + ''.join('  %s: %s,\n' % (json.dumps(k), json.dumps(v)) for k, v in D.items()) + '});\n'); print(name, len(D), 'pieces,', sum(len(str(v)) for v in D.values()) // 1024, 'KB')
book('arena.js', 'every place a fight can be in, and which file its pictures lie in. js/arena.js reads it.', HEAD)
for c, D in sorted(BOOK.items()): book('arena-%d.js' % c, 'the pictures of the places of chapter %d. js/arena.js fetches this file when it is needed.' % c, D)
