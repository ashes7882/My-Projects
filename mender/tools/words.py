"""Puts the talks of the story into the game, from plain text: python words.py <folder>
<folder>/main1.txt, main2.txt … (the chapters) and tale-<hero>.txt (the memories). Each stage: ######## its name, "blurb: …", then == before, == mid.lines, == after, and one line for each thing that is said: "who: words {directions}". "-" is the narrator.
The names of the stages have to be the ones in the game. Only the words and the directions are replaced; the fights stay as they are."""
import sys, re, json, os
D = sys.argv[1].rstrip('/') + '/'; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../js/kept/')
def read(f):
    st, out, text = None, [], None
    for n, l in enumerate(open(D + f, encoding='utf8').read().split('\n')):
        if not l.strip(): continue
        if l.startswith('text: '): text = l[6:].strip(); continue
        if l.startswith('######## '): st = {'name': l[9:].strip()}; out.append(st); blk = None; continue
        if l.startswith('blurb: '): st['blurb'] = l[7:].strip(); continue
        if l.startswith('== '): blk = st.setdefault(l[3:].strip(), []); continue
        m = re.match(r'^([a-z0-9]+|-): (.*?)(?: (\{[^{}]*\}))?$', l); assert m and blk is not None, (f, n + 1, l); blk.append((None if m[1] == '-' else m[1], m[2].strip(), m[3]))
    return text, out
def end(s, i): # the bracket that closes the one at i
    d, q = 0, None
    while True:
        c = s[i]
        if q:
            if c == '\\': i += 1
            elif c == q: q = None
        elif c in '\'"`': q = c
        elif s.startswith('//', i): i = s.index('\n', i)
        elif s.startswith('/*', i): i = s.index('*/', i) + 1
        elif c in '[{(': d += 1
        elif c in ']})':
            d -= 1
            if d == 0: return i
        i += 1
js = lambda t: json.dumps(t, ensure_ascii=False)
spread = lambda o: re.sub(r'\{(.*)\}', r'{ \1 }', re.sub(r':(?=\S)', ': ', re.sub(r',(?=[a-z]+:)', ', ', o)))
def block(L, pad): return '[\n' + ''.join(pad + '  [' + (js(w) if w else 'null') + ', ' + js(t) + (', ' + spread(o) if o else '') + '],\n' for w, t, o in L) + pad + ']'
def put(s, i, st, pad, stop): # the blocks of one stage, from i on
    for k, key in (('before', 'before: ['), ('mid.lines', 'lines: ['), ('after', 'after: [')):
        if k not in st: continue
        j = s.index(key, i); assert j < stop(s, i), (st['name'], k); a = j + len(key) - 1; b = end(s, a); s = s[:a] + block(st[k], pad) + s[b + 1:]; i = a
    return s, i
def quoted(s, i): q = s[i]; j = i + 1; j = next(k for k in range(j, len(s)) if s[k] == q and s[k - 1] != '\\'); return j
named = lambda s, n, i: min((j for j in (s.find('name: ' + q + n.replace("'", "\\'" if q == "'" else "'") + q, i) for q in '\'"`') if j >= 0), default=-1)
if os.path.exists(D + 'main1.txt'):
    p = R + 'story.js'; s = open(p, encoding='utf8').read(); i = s.index('CHAPTERS')
    for c in range(1, 1 + sum(os.path.exists(D + 'main%d.txt' % n) for n in range(1, 11))):
        for st in read('main%d.txt' % c)[1]:
            j = named(s, st['name'], i); assert j >= 0, st['name']; b = s.index('blurb: ', j) + 7; s = s[:b] + js(st['blurb']) + s[quoted(s, b) + 1:]; s, i = put(s, b, st, ' ' * 8, lambda s, i: (lambda k: k if k > 0 else len(s))(s.find('blurb: ', i + 10)))
    open(p, 'w', encoding='utf8').write(s)
for f in sorted(os.listdir(D)):
    if not f.startswith('tale-'): continue
    h = f[5:-4]; text, L = read(f); p = R + ('tales-lastday.js' if h in ('lark', 'rowan', 'marisol') else 'tales.js'); s = open(p, encoding='utf8').read(); i = re.search(r'\n    %s: \{' % h, s).start(); b = s.index('text: ', i) + 6; s = s[:b] + js(text) + s[quoted(s, b) + 1:]; i = b
    for st in L: j = named(s, st['name'], i); assert j >= 0, (h, st['name']); s, i = put(s, j, st, ' ' * 6, lambda s, i: (lambda k: k if k > 0 else len(s))(s.find('\n      { name: ', i + 5)))
    open(p, 'w', encoding='utf8').write(s)
print('done')
