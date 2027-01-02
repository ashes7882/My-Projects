"""The pictures of the three heroes of the first event, carried inside the page: python guests_book.py   ->   js/kept/guests-art.js"""
import os, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); D = R + 'art3d/nim3/'; F = [f for f in sorted(os.listdir(D)) if f.replace('back', '', 1).replace('sit', '', 1).startswith(('lark', 'rowan', 'marisol'))]
open(R + 'js/kept/guests-art.js', 'w').write('// Written by tools/ink/guests_book.py: Lark, Rowan and Marisol, carried inside the page.\nObject.assign(window.KEPT_ART = window.KEPT_ART || {}, {\n' + ''.join('  %r: "%s",\n' % (f[:-5], base64.b64encode(open(D + f, 'rb').read()).decode()) for f in F) + '});\n'); print(len(F), 'pictures,', sum(os.path.getsize(D + f) for f in F) // 1024, 'KB')
