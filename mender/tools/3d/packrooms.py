# Packs place renders and writes their flame positions into js/scene.js. Usage: packrooms.py renders_dir [fallback_dir]
import sys, os, json, re
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = here + '/../..'; os.makedirs(root + '/art3d/room', exist_ok=True)
EXTRA = {'hock': "tall: 1, shine: [0.5, 0.31, '255,215,150', 0.3], haze: '170,200,255'", 'market': "shine: [0.5, 0.16, '255,215,150', 0.16], haze: '255,225,180'", 'alley': "shine: [0.5, 0.36, '255,170,80', 0.4], haze: '255,215,170'", 'title': "tall: 1, tear: [0.68, 0.2], haze: '200,190,255'", 'road': "tear: [0.68, 0.12], haze: '200,190,255'", 'yard': "tear: [0.5, 0.03], haze: '210,185,240'", 'hall': "shine: [0.5, 0.18, '255,190,170', 0.3], haze: '255,220,185'", 'cellar': "shine: [0.5, 0.42, '120,230,205', 0.3], haze: '170,230,210'", 'library': "shine: [0.5, 0.33, '130,170,255', 0.42], haze: '185,205,255'", 'paper': "shine: [0.5, 0.2, '255,250,235', 0.4], haze: '240,238,230', ink: 1", 'page': "shine: [0.5, 0.24, '255,248,228', 0.4], haze: '240,238,230', ink: 1"}
rows = []
for n, extra in EXTRA.items():
    src = next((d for d in sys.argv[1:] if os.path.exists('%s/%s.png' % (d, n))), None)
    if not src: continue
    out = '%s/art3d/room/%s.webp' % (root, n); Image.open('%s/%s.png' % (src, n)).convert('RGB').save(out, 'WEBP', quality=84, method=6); fire = sorted(json.load(open('%s/%s.json' % (src, n))), key=lambda f: -f[2])[:12]; rows.append("    %s: { fire: %s, %s }," % (n, json.dumps(fire), extra)); print(n, src, os.path.getsize(out) // 1024, 'KB', len(fire), 'flames')
p = root + '/js/scene.js'; s = open(p).read(); s = re.sub(r'/\*PLACES\*/.*?/\*END\*/', lambda m: '/*PLACES*/{\n' + '\n'.join(rows) + '\n  }/*END*/', s, count=1, flags=re.S); open(p, 'w').write(s)
