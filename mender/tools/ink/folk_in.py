"""What folk.py has measured, into js/living.js (between /*FOLK*/ and /*KLOF*/): python3 folk_in.py"""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); J = json.load(open(R + 'tools/ink/folk.json')); p = R + 'js/living.js'; s = open(p).read(); i, j = s.index('/*FOLK*/') + 8, s.index('/*KLOF*/')
js = lambda v: re.sub(r'"([A-Za-z_]\w*)":', r'\1: ', json.dumps(v)).replace('"', "'").replace('.0,', ',').replace('.0]', ']')
s = s[:i] + ' Object.assign(PUP, {\n' + ',\n'.join('    %s: %s' % (n, js({k: q for k, q in v.items() if k != 'face9'})) for n, v in J.items()) + ' }); ' + s[j:]; open(p, 'w').write(s); print(len(J))
